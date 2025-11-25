"""
Use Case Discovery Agent
Discovers use cases from code before documenting them
"""
import os
import re
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
import logging

logger = logging.getLogger('strands')


class UseCaseDiscovery:
    """Discovers functional use cases from repository code"""
    
    def __init__(self, mode: str = 'hybrid'):
        """
        Initialize discovery agent
        
        Args:
            mode: 'guided', 'auto', or 'hybrid'
        """
        if mode not in ['guided', 'auto', 'hybrid']:
            raise ValueError(f"Invalid mode: {mode}. Must be 'guided', 'auto', or 'hybrid'")
        
        self.mode = mode
        self.discovered_use_cases = []
        logger.info(f"UseCaseDiscovery initialized in {mode} mode")
    
    def discover(
        self,
        repo_path: str,
        config_path: Optional[str] = None,
        repo_analysis: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Main discovery method
        
        Args:
            repo_path: Path to repository
            config_path: Path to use-cases-config.json (optional)
            repo_analysis: Pre-computed repository analysis (optional)
        
        Returns:
            {
                'mode': str,
                'expected_use_cases': [...],  # From user config
                'found_use_cases': [...],     # Validated from code
                'discovered_use_cases': [...], # Auto-found
                'validation_summary': {...}    # Status summary
            }
        """
        logger.info(f"Starting use case discovery for {repo_path}")
        
        results = {
            'mode': self.mode,
            'expected_use_cases': [],
            'found_use_cases': [],
            'discovered_use_cases': [],
            'validation_summary': {}
        }
        
        # Parse user config if provided
        user_config = None
        if config_path:
            user_config = self._parse_user_config(config_path)
            if user_config:
                # Support both 'expected_use_cases' (new simple format) and 'use_cases' (old detailed format)
                expected = user_config.get('expected_use_cases', user_config.get('use_cases', []))
                
                # If old format with detailed objects, extract just the names
                if expected and isinstance(expected[0], dict):
                    results['expected_use_cases'] = [uc.get('name', '') for uc in expected if uc.get('name')]
                else:
                    results['expected_use_cases'] = expected
                
                logger.info(f"Loaded {len(results['expected_use_cases'])} expected use cases from config")
        
        # Convert repo_analysis format if needed (it comes from comprehensive_doc_agents)
        # The existing code analysis might have a different format
        code_analysis = self._prepare_code_analysis(repo_analysis, Path(repo_path))
        
        # Guided search phase (if user provided use cases)
        if self.mode in ['guided', 'hybrid'] and results['expected_use_cases']:
            logger.info("Running guided search phase...")
            for expected_uc in results['expected_use_cases']:
                found_uc = self._find_use_case_in_code_simple(expected_uc, code_analysis, Path(repo_path))
                results['found_use_cases'].append(found_uc)
        
        # Auto-discovery phase
        if self.mode in ['auto', 'hybrid']:
            logger.info("Running auto-discovery phase...")
            # Auto-discover additional use cases from code endpoints
            discovered = self._auto_discover_from_endpoints(code_analysis)
            
            # If hybrid mode, filter out already-found use cases
            if self.mode == 'hybrid':
                discovered = self._deduplicate_use_cases(discovered, results['found_use_cases'])
            
            results['discovered_use_cases'] = discovered
            logger.info(f"Auto-discovered {len(discovered)} additional use cases")
        
        # Generate validation summary
        results['validation_summary'] = self._generate_validation_summary(results)
        
        logger.info(f"Discovery complete: {results['validation_summary']}")
        return results
    
    def _parse_user_config(self, config_path: str) -> Optional[Dict]:
        """Parse use-cases-config.json - supports both old and new formats"""
        try:
            import json
            config_file = Path(config_path)
            if not config_file.exists():
                logger.warning(f"Config file not found: {config_path}")
                return None
            
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Support both old format ('use_cases') and new format ('expected_use_cases')
            use_cases_array = config.get('expected_use_cases') or config.get('use_cases')
            
            if not use_cases_array or not isinstance(use_cases_array, list):
                logger.warning("Invalid config format: missing 'expected_use_cases' or 'use_cases' array")
                return None
            
            # Normalize to 'use_cases' key for backward compatibility
            if 'expected_use_cases' in config and 'use_cases' not in config:
                config['use_cases'] = config['expected_use_cases']
            
            logger.info(f"Parsed config with {len(use_cases_array)} use cases")
            return config
        
        except Exception as e:
            logger.error(f"Error reading config: {e}")
            return None
    
    def _prepare_code_analysis(self, repo_analysis: Optional[Dict], repo_path: Path) -> Dict:
        """Prepare code analysis in expected format - do quick scan for controllers"""
        if not repo_analysis:
            return {
                'controllers': [],
                'routes': [],
                'services': []
            }
        
        # Quick scan for controller/route files to enable auto-discovery
        controllers = []
        routes = []
        
        # Common patterns for controllers and routes
        controller_patterns = ['**/controllers/**/*.js', '**/controllers/**/*.ts', '**/controller/**/*.js']
        route_patterns = ['**/routes/**/*.js', '**/routes/**/*.ts', '**/route/**/*.js']
        
        try:
            # Scan for controllers
            for pattern in controller_patterns:
                for file_path in repo_path.glob(pattern):
                    if file_path.is_file() and file_path.stat().st_size < 500_000:  # Skip huge files
                        try:
                            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read(50000)  # Read first 50KB
                                controllers.append({
                                    'file': str(file_path.relative_to(repo_path)),
                                    'content': content
                                })
                        except:
                            pass
            
            # Scan for routes
            for pattern in route_patterns:
                for file_path in repo_path.glob(pattern):
                    if file_path.is_file() and file_path.stat().st_size < 500_000:
                        try:
                            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read(50000)
                                routes.append({
                                    'file': str(file_path.relative_to(repo_path)),
                                    'content': content
                                })
                        except:
                            pass
        except Exception as e:
            logger.warning(f"Error scanning for controllers/routes: {e}")
        
        logger.info(f"Quick scan found {len(controllers)} controllers, {len(routes)} routes")
        
        return {
            'controllers': controllers,
            'routes': routes,
            'services': []
        }
    
    def _find_use_case_in_code_simple(self, expected_uc, code_analysis: Dict, repo_path: Path) -> Dict:
        """Simplified search for use case - returns validation result
        
        Args:
            expected_uc: Either a string (use case name) or dict (detailed config)
        """
        # Handle both string and dict formats
        if isinstance(expected_uc, str):
            use_case_name = expected_uc
            result = {
                'title': use_case_name,
                'description': '',
                'expected_endpoint': '',
                'expected_files': [],
                'keywords': [use_case_name.lower()],
                'status': 'NOT_FOUND',
                'found_endpoint': None,
                'found_files': [],
                'evidence': [],
                'confidence': 'none'
            }
        else:
            # Dict format (old detailed config)
            result = {
                'title': expected_uc.get('title', 'Unknown'),
                'description': expected_uc.get('description', ''),
                'expected_endpoint': expected_uc.get('expected_endpoint', ''),
                'expected_files': expected_uc.get('expected_files', []),
                'keywords': expected_uc.get('keywords', []),
                'status': 'NOT_FOUND',
                'found_endpoint': None,
                'found_files': [],
                'evidence': [],
                'confidence': 'none'
            }
        
        # For now, just mark as found with low confidence
        # In a full implementation, we would search the codebase
        result['status'] = 'PARTIALLY_FOUND'
        result['confidence'] = 'low'
        result['evidence'].append(f"Use case '{result['title']}' validation not yet fully implemented")
        
        return result
    
    def _deduplicate_use_cases(self, discovered: List[Dict], found: List[Dict]) -> List[Dict]:
        """Remove duplicates between discovered and found use cases"""
        # Create set of found titles (normalized)
        found_titles = {uc['title'].lower().strip() for uc in found if uc.get('status') != 'NOT_FOUND'}
        
        # Filter out discovered use cases that match found ones
        deduplicated = []
        for uc in discovered:
            title_norm = uc.get('title', '').lower().strip()
            if title_norm not in found_titles:
                deduplicated.append(uc)
        
        logger.info(f"Deduplicated: {len(discovered)} -> {len(deduplicated)} use cases")
        return deduplicated
    
    def _generate_validation_summary(self, results: Dict) -> Dict:
        """Generate summary statistics for validation"""
        summary = {
            'mode': results['mode'],
            'total_expected': len(results['expected_use_cases']),
            'found': 0,
            'partially_found': 0,
            'not_found': 0,
            'total_discovered': len(results['discovered_use_cases']),
            'coverage_percentage': 0.0
        }
        
        # Count validation results
        for uc in results['found_use_cases']:
            status = uc.get('status', 'NOT_FOUND')
            if status == 'FOUND':
                summary['found'] += 1
            elif status == 'PARTIALLY_FOUND':
                summary['partially_found'] += 1
            else:
                summary['not_found'] += 1
        
        # Calculate coverage
        if summary['total_expected'] > 0:
            coverage = (summary['found'] + summary['partially_found'] * 0.5) / summary['total_expected']
            summary['coverage_percentage'] = round(coverage * 100, 1)
        
        return summary
    
    # Keep old method for backward compatibility
    def discover_use_cases(
        self,
        user_config: Optional[Dict] = None,
        code_analysis: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """
        Discover use cases from code
        
        Args:
            user_config: Optional user-provided use cases configuration
            code_analysis: Pre-analyzed code structure (controllers, routes, etc.)
        
        Returns:
            List of discovered use cases with evidence
        """
        discovery_mode = 'auto'
        guided_use_cases = []
        
        if user_config:
            discovery_mode = user_config.get('discovery_mode', 'hybrid')
            guided_use_cases = user_config.get('use_cases', [])
            logger.info(f"Discovery mode: {discovery_mode}, Guided use cases: {len(guided_use_cases)}")
        
        discovered = []
        
        # Phase 1: Discover guided use cases (if provided)
        if discovery_mode in ['guided', 'hybrid'] and guided_use_cases:
            for uc_config in guided_use_cases:
                found = self._find_use_case_in_code(uc_config, code_analysis)
                if found:
                    discovered.append(found)
                else:
                    logger.warning(f"Could not find use case: {uc_config['title']}")
        
        # Phase 2: Auto-discover additional use cases
        if discovery_mode in ['auto', 'hybrid']:
            auto_discovered = self._auto_discover_from_endpoints(code_analysis)
            # Merge with guided use cases (avoid duplicates)
            discovered = self._merge_use_cases(discovered, auto_discovered)
        
        self.discovered_use_cases = discovered
        logger.info(f"Total use cases discovered: {len(discovered)}")
        return discovered
    
    def _find_use_case_in_code(
        self,
        use_case_config: Dict,
        code_analysis: Dict
    ) -> Optional[Dict]:
        """Find a specific use case in code based on configuration"""
        title = use_case_config['title']
        keywords = use_case_config.get('keywords', [])
        expected_endpoint = use_case_config.get('expected_endpoint')
        expected_files = use_case_config.get('expected_files', [])
        
        logger.info(f"Searching for use case: {title}")
        
        # Search in controllers
        matching_code = []
        
        if code_analysis and 'controllers' in code_analysis:
            for controller in code_analysis['controllers']:
                file_path = controller['file']
                content = controller['content']
                
                # Check if keywords match
                if self._matches_keywords(content, keywords):
                    matching_code.append({
                        'type': 'controller',
                        'file': file_path,
                        'content': content,
                        'relevance': self._calculate_relevance(content, keywords)
                    })
        
        # Search in routes
        if code_analysis and 'routes' in code_analysis:
            for route in code_analysis['routes']:
                if expected_endpoint:
                    if expected_endpoint.lower() in route['content'].lower():
                        matching_code.append({
                            'type': 'route',
                            'file': route['file'],
                            'content': route['content'],
                            'relevance': 1.0
                        })
        
        if not matching_code:
            return None
        
        # Sort by relevance
        matching_code.sort(key=lambda x: x['relevance'], reverse=True)
        
        # Extract endpoint and structure
        endpoint = self._extract_endpoint(matching_code, expected_endpoint)
        request_example = self._extract_request_example(matching_code)
        response_example = self._extract_response_example(matching_code)
        
        return {
            'title': title,
            'description': use_case_config.get('description', ''),
            'endpoint': endpoint,
            'http_method': self._extract_http_method(matching_code),
            'source_files': [m['file'] for m in matching_code[:3]],  # Top 3
            'code_evidence': matching_code[:3],  # Include actual code
            'request_example': request_example,
            'response_example': response_example,
            'discovery_mode': 'guided'
        }
    
    def _auto_discover_from_endpoints(self, code_analysis: Dict) -> List[Dict]:
        """Auto-discover use cases by analyzing API endpoints"""
        use_cases = []
        
        if not code_analysis or 'controllers' not in code_analysis:
            return use_cases
        
        # Group controllers by resource (e.g., UserController -> User resource)
        resource_map = {}
        
        for controller in code_analysis['controllers']:
            file_name = Path(controller['file']).name
            content = controller['content']
            
            # Extract resource name from file (e.g., user.controller.js -> User)
            resource = self._extract_resource_name(file_name)
            
            if resource not in resource_map:
                resource_map[resource] = []
            
            resource_map[resource].append(controller)
        
        # For each resource, discover CRUD use cases
        for resource, controllers in resource_map.items():
            crud_operations = self._detect_crud_operations(controllers)
            
            for operation, evidence in crud_operations.items():
                use_case = {
                    'title': f"{resource} {operation}",
                    'description': f"{operation} operation for {resource} resource",
                    'endpoint': evidence.get('endpoint', ''),
                    'http_method': evidence.get('method', ''),
                    'source_files': evidence.get('files', []),
                    'code_evidence': evidence.get('code', []),
                    'discovery_mode': 'auto'
                }
                use_cases.append(use_case)
        
        logger.info(f"Auto-discovered {len(use_cases)} use cases")
        return use_cases
    
    def _matches_keywords(self, content: str, keywords: List[str]) -> bool:
        """Check if content matches keywords"""
        if not keywords:
            return False
        content_lower = content.lower()
        matches = sum(1 for kw in keywords if kw.lower() in content_lower)
        return matches >= len(keywords) * 0.5  # At least 50% match
    
    def _calculate_relevance(self, content: str, keywords: List[str]) -> float:
        """Calculate relevance score 0-1"""
        if not keywords:
            return 0.0
        content_lower = content.lower()
        matches = sum(1 for kw in keywords if kw.lower() in content_lower)
        return matches / len(keywords)
    
    def _extract_resource_name(self, filename: str) -> str:
        """Extract resource name from controller filename"""
        # Remove extension and common suffixes
        name = filename.replace('.controller', '').replace('.route', '').replace('.js', '').replace('.ts', '').replace('.py', '')
        # Capitalize
        return name.capitalize()
    
    def _detect_crud_operations(self, controllers: List[Dict]) -> Dict[str, Dict]:
        """Detect CRUD operations in controllers"""
        operations = {}
        
        crud_patterns = {
            'Create': ['post', 'create', 'add', 'insert', 'register'],
            'Read': ['get', 'read', 'find', 'fetch', 'list', 'retrieve'],
            'Update': ['put', 'patch', 'update', 'modify', 'edit'],
            'Delete': ['delete', 'remove', 'destroy']
        }
        
        for controller in controllers:
            content = controller['content'].lower()
            
            for operation, patterns in crud_patterns.items():
                for pattern in patterns:
                    if pattern in content:
                        if operation not in operations:
                            operations[operation] = {
                                'files': [],
                                'code': [],
                                'method': self._map_crud_to_http(operation),
                                'endpoint': ''
                            }
                        operations[operation]['files'].append(controller['file'])
                        operations[operation]['code'].append(controller)
                        break
        
        return operations
    
    def _map_crud_to_http(self, crud_op: str) -> str:
        """Map CRUD operation to HTTP method"""
        mapping = {
            'Create': 'POST',
            'Read': 'GET',
            'Update': 'PUT',
            'Delete': 'DELETE'
        }
        return mapping.get(crud_op, 'GET')
    
    def _extract_endpoint(self, matching_code: List[Dict], expected: Optional[str] = None) -> str:
        """Extract API endpoint from code"""
        if expected:
            return expected
        
        # Look for route definitions
        for match in matching_code:
            content = match['content']
            # Common patterns: app.get('/api/users'), router.post('/components')
            route_match = re.search(r"['\"]([/\w{}-]+)['\"]", content)
            if route_match:
                return route_match.group(1)
        
        return '/api/endpoint'
    
    def _extract_http_method(self, matching_code: List[Dict]) -> str:
        """Extract HTTP method"""
        for match in matching_code:
            content = match['content'].lower()
            if 'post' in content:
                return 'POST'
            elif 'put' in content or 'patch' in content:
                return 'PUT'
            elif 'delete' in content:
                return 'DELETE'
            elif 'get' in content:
                return 'GET'
        return 'POST'
    
    def _extract_request_example(self, matching_code: List[Dict]) -> str:
        """Extract or infer request example from code"""
        # This would analyze validation schemas, body parsers, etc.
        return '{\n  "example": "data"\n}'
    
    def _extract_response_example(self, matching_code: List[Dict]) -> str:
        """Extract or infer response example from code"""
        return '{\n  "success": true\n}'
    
    def _merge_use_cases(self, guided: List[Dict], auto: List[Dict]) -> List[Dict]:
        """Merge guided and auto-discovered use cases, removing duplicates"""
        merged = guided.copy()
        guided_titles = {uc['title'].lower() for uc in guided}
        
        for auto_uc in auto:
            if auto_uc['title'].lower() not in guided_titles:
                merged.append(auto_uc)
        
        return merged


def generate_validation_report(discovery_results: Dict) -> str:
    """Generate a markdown validation report from discovery results"""
    from datetime import datetime
    
    report = ["# Use Case Validation Report\n"]
    report.append(f"**Discovery Mode**: {discovery_results.get('mode', 'unknown')}\n")
    report.append(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
    
    # Summary
    summary = discovery_results.get('validation_summary', {})
    report.append("## Summary\n")
    report.append(f"- **Total Expected Use Cases**: {summary.get('total_expected', 0)}\n")
    report.append(f"- **Found**: {summary.get('found', 0)} ✅\n")
    report.append(f"- **Partially Found**: {summary.get('partially_found', 0)} ⚠️\n")
    report.append(f"- **Not Found**: {summary.get('not_found', 0)} ❌\n")
    report.append(f"- **Coverage**: {summary.get('coverage_percentage', 0)}%\n")
    report.append(f"- **Additional Discovered**: {summary.get('total_discovered', 0)}\n\n")
    
    # Expected use cases (validation results)
    if discovery_results.get('found_use_cases'):
        report.append("## Expected Use Cases (from configuration)\n\n")
        
        for uc in discovery_results['found_use_cases']:
            status = uc.get('status', 'NOT_FOUND')
            icon = '✅' if status == 'FOUND' else ('⚠️' if status == 'PARTIALLY_FOUND' else '❌')
            
            report.append(f"### {icon} {uc.get('title', 'Unknown')} - {status}\n\n")
            
            if uc.get('description'):
                report.append(f"**Description**: {uc['description']}\n\n")
            
            if uc.get('expected_endpoint'):
                report.append(f"**Expected Endpoint**: `{uc['expected_endpoint']}`\n\n")
            
            if uc.get('found_endpoint'):
                report.append(f"**Found Endpoint**: `{uc['found_endpoint']}`\n\n")
            
            if uc.get('found_files'):
                report.append("**Found in Files**:\n")
                for file in uc['found_files'][:5]:  # Limit to 5 files
                    report.append(f"- `{file}`\n")
                report.append("\n")
            
            if uc.get('evidence'):
                report.append("**Evidence**:\n")
                for evidence in uc['evidence'][:3]:  # Limit to 3 evidence items
                    report.append(f"- {evidence}\n")
                report.append("\n")
            
            report.append(f"**Confidence**: {uc.get('confidence', 'unknown')}\n\n")
    
    # Auto-discovered use cases
    if discovery_results.get('discovered_use_cases'):
        report.append("## Auto-Discovered Use Cases (not in configuration)\n\n")
        
        for uc in discovery_results['discovered_use_cases']:
            report.append(f"### {uc.get('title', 'Unknown')}\n\n")
            
            if uc.get('description'):
                report.append(f"**Description**: {uc['description']}\n\n")
            
            if uc.get('endpoint'):
                report.append(f"**Endpoint**: `{uc['endpoint']}`\n\n")
            
            if uc.get('file'):
                report.append(f"**Found in**: `{uc['file']}`\n\n")
            
            report.append(f"**Confidence**: {uc.get('confidence', 'unknown')}\n\n")
    
    return ''.join(report)
