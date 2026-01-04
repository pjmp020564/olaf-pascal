#!/usr/bin/env python3
"""
Generic Git Contributor Analysis Tool
Analyzes contributor patterns, bus factor, and knowledge distribution risks for any Git repository.
"""

import argparse
import subprocess
import json
import logging
import os
import sys
from datetime import datetime, timedelta
from collections import defaultdict, Counter
from pathlib import Path
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
import statistics

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ContributorAnalyzer:
    def __init__(self, repo_path, analysis_period_months=12, output_file=None, sample_size=50, multi_repo_mode=False):
        self.repo_path = Path(repo_path).resolve() if not multi_repo_mode else repo_path  # Can be list for multi-repo
        self.analysis_period_months = analysis_period_months
        self.output_file = output_file
        self.sample_size = sample_size
        self.multi_repo_mode = multi_repo_mode
        self.since_date = (datetime.now() - timedelta(days=30 * analysis_period_months)).strftime('%Y-%m-%d')
        
        # Define domain mappings (enhanced for microservices)
        self.domain_patterns = {
            'api': ['api', 'endpoint', 'route', 'controller', 'handler', 'rest', 'graphql', 'grpc'],
            'core': ['core', 'kernel', 'engine', 'foundation', 'base', 'framework', 'platform'],
            'data': ['model', 'entity', 'schema', 'database', 'db', 'storage', 'repository', 'dao', 'orm'],
            'ui': ['ui', 'view', 'component', 'template', 'frontend', 'client', 'web', 'mobile', 'desktop'],
            'test': ['test', 'spec', 'mock', 'fixture', 'e2e', 'integration', 'unit'],
            'config': ['config', 'setting', 'env', 'property', 'yaml', 'toml', 'ini'],
            'util': ['util', 'helper', 'common', 'shared', 'lib', 'tool', 'misc'],
            'infra': ['infra', 'deploy', 'docker', 'k8s', 'ci', 'build', 'script', 'pipeline', 'terraform'],
            'service': ['service', 'microservice', 'server', 'worker', 'job', 'batch'],
            'security': ['auth', 'security', 'crypto', 'token', 'jwt', 'oauth', 'permission'],
            'messaging': ['message', 'queue', 'event', 'stream', 'kafka', 'rabbitmq', 'sqs'],
            'monitoring': ['metric', 'log', 'trace', 'alert', 'monitor', 'health', 'prometheus'],
            'network': ['network', 'http', 'tcp', 'socket', 'proxy', 'gateway', 'loadbalancer']
        }
        
        # Service detection patterns for microservices
        self.service_patterns = {
            'user_service': ['user', 'account', 'profile', 'auth'],
            'order_service': ['order', 'purchase', 'cart', 'checkout', 'payment'],
            'product_service': ['product', 'catalog', 'inventory', 'item'],
            'notification_service': ['notification', 'email', 'sms', 'push', 'alert'],
            'analytics_service': ['analytics', 'reporting', 'metric', 'insight', 'dashboard'],
            'file_service': ['file', 'upload', 'download', 'storage', 'media', 'asset'],
            'search_service': ['search', 'index', 'elastic', 'solr', 'query'],
            'integration_service': ['integration', 'webhook', 'api', 'gateway', 'proxy']
        }
        
        # Verify repository exists and is a git repo (skip for multi-repo mode)
        if not multi_repo_mode:
            if isinstance(self.repo_path, str):
                self.repo_path = Path(self.repo_path).resolve()
            if not self.repo_path.exists():
                raise ValueError(f"Repository path does not exist: {repo_path}")
            
            git_dir = self.repo_path / '.git'
            if not git_dir.exists():
                raise ValueError(f"Not a git repository: {repo_path}")
    
    def run_git_command(self, cmd):
        """Execute git command and return output"""
        try:
            result = subprocess.run(
                cmd, 
                cwd=self.repo_path, 
                capture_output=True, 
                text=True, 
                encoding='utf-8',
                errors='replace',
                check=True
            )
            return result.stdout.strip() if result.stdout else ""
        except subprocess.CalledProcessError as e:
            logger.error(f"Git command failed: {' '.join(cmd)}")
            logger.error(f"Error: {e.stderr}")
            return ""
    
    def get_contributor_stats(self):
        """Get basic contributor statistics"""
        logger.info("Analyzing contributor statistics...")
        
        # Get all commits since analysis period
        total_commits_cmd = ['git', 'log', '--oneline', f'--since={self.since_date}']
        total_commits = len(self.run_git_command(total_commits_cmd).split('\n')) if self.run_git_command(total_commits_cmd) else 0
        
        # Get contributor commit counts
        contributors_cmd = ['git', 'log', '--pretty=format:%an', f'--since={self.since_date}']
        contributors_output = self.run_git_command(contributors_cmd)
        
        if not contributors_output:
            return {}, 0, {}
        
        contributor_commits = Counter(contributors_output.split('\n'))
        
        # Get contributor emails for identification
        contributors_with_email_cmd = ['git', 'log', '--pretty=format:%an|%ae', f'--since={self.since_date}']
        contributors_with_email = self.run_git_command(contributors_with_email_cmd)
        
        contributor_emails = {}
        for line in contributors_with_email.split('\n'):
            if '|' in line:
                name, email = line.split('|', 1)
                contributor_emails[name] = email
        
        return contributor_commits, total_commits, contributor_emails
    
    def identify_bots_and_automation(self, contributor_commits, contributor_emails):
        """Identify automated contributors (bots, CI/CD)"""
        bot_patterns = [
            r'.*\[bot\].*',
            r'.*bot.*',
            r'github-actions.*',
            r'renovate.*',
            r'dependabot.*',
            r'.*automation.*',
            r'.*ci.*',
            r'.*deploy.*'
        ]
        
        bots = {}
        humans = {}
        
        for contributor, commits in contributor_commits.items():
            email = contributor_emails.get(contributor, '')
            is_bot = any(re.match(pattern, contributor.lower()) or re.match(pattern, email.lower()) 
                        for pattern in bot_patterns)
            
            if is_bot:
                bots[contributor] = commits
            else:
                humans[contributor] = commits
        
        return humans, bots
    
    def calculate_bus_factor(self, human_commits, total_human_commits):
        """Calculate bus factor - minimum contributors needed for 50% of commits"""
        if not human_commits:
            return 0, []
        
        sorted_contributors = sorted(human_commits.items(), key=lambda x: x[1], reverse=True)
        cumulative_commits = 0
        bus_factor = 0
        critical_contributors = []
        
        for contributor, commits in sorted_contributors:
            cumulative_commits += commits
            bus_factor += 1
            critical_contributors.append((contributor, commits, commits/total_human_commits))
            
            if cumulative_commits >= total_human_commits * 0.5:
                break
        
        return bus_factor, critical_contributors
    
    def analyze_commit_messages(self):
        """Analyze commit messages to identify bug-related activity"""
        logger.info("Analyzing commit messages for bug patterns...")
        
        # Get commit messages with file changes
        cmd = ['git', 'log', '--name-only', '--pretty=format:%H|%s', f'--since={self.since_date}']
        output = self.run_git_command(cmd)
        
        if not output:
            return {}, {}
        
        file_bug_counts = Counter()
        file_total_changes = Counter()
        bug_indicators = [
            'bug', 'fix', 'defect', 'issue', 'problem', 'error', 'crash',
            'patch', 'hotfix', 'regression', 'failure', 'exception',
            'segfault', 'memory leak', 'null pointer', 'overflow',
            'correction', 'repair', 'resolve', 'debug'
        ]
        
        lines = output.split('\n')
        current_commit = None
        current_message = None
        current_files = []
        
        for line in lines:
            if '|' in line and line.count('|') == 1:
                # New commit: save previous commit data
                if current_commit and current_files:
                    message_lower = current_message.lower()
                    is_bug_related = any(indicator in message_lower for indicator in bug_indicators)
                    
                    for file_path in current_files:
                        file_total_changes[file_path] += 1
                        if is_bug_related:
                            file_bug_counts[file_path] += 1
                
                # Start new commit
                current_commit, current_message = line.split('|', 1)
                current_files = []
            elif line.strip() and current_commit:
                # File path for current commit
                current_files.append(line.strip())
        
        # Process last commit
        if current_commit and current_files:
            message_lower = current_message.lower()
            is_bug_related = any(indicator in message_lower for indicator in bug_indicators)
            
            for file_path in current_files:
                file_total_changes[file_path] += 1
                if is_bug_related:
                    file_bug_counts[file_path] += 1
        
        logger.info(f"Found {len(file_bug_counts)} files with bug-related changes out of {len(file_total_changes)} total changed files")
        return file_bug_counts, file_total_changes
    
    def analyze_file_complexity(self, files_to_analyze):
        """Analyze code complexity for specified files"""
        logger.info("Analyzing file complexity...")
        
        complexity_scores = {}
        
        for file_path in files_to_analyze[:20]:  # Limit to 20 files for performance
            try:
                full_path = self.repo_path / file_path
                if not full_path.exists():
                    continue
                
                # Simple complexity metrics
                complexity_score = 0
                
                # File size (lines of code)
                try:
                    with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = f.readlines()
                        loc = len(lines)
                        
                        # Base complexity from file size
                        if loc > 1000:
                            complexity_score += 30
                        elif loc > 500:
                            complexity_score += 20
                        elif loc > 200:
                            complexity_score += 10
                        elif loc > 50:
                            complexity_score += 5
                        
                        # Count complexity indicators
                        for line in lines:
                            line_lower = line.lower()
                            
                            # Nested structures
                            if any(keyword in line for keyword in ['if', 'for', 'while', 'try', 'catch', 'switch']):
                                complexity_score += 1
                            
                            # Complex logic
                            if any(pattern in line for pattern in ['&&', '||', '??', '?:']):
                                complexity_score += 2
                            
                            # Function definitions
                            if 'def ' in line or 'function ' in line:
                                complexity_score += 3
                            
                            # Classes
                            if 'class ' in line:
                                complexity_score += 5
                            
                            # Comments (good for documentation)
                            if line.strip().startswith('#') or line.strip().startswith('//') or line.strip().startswith('/*'):
                                complexity_score -= 1
                
                except Exception:
                    # If we can't read the file, assume high complexity
                    complexity_score = 50
                
                complexity_scores[file_path] = max(0, complexity_score)  # Ensure non-negative
                
            except Exception as e:
                logger.warning(f"Could not analyze complexity for {file_path}: {e}")
                continue
        
        logger.info(f"Analyzed complexity for {len(complexity_scores)} files")
        return complexity_scores
    
    def analyze_code_risk_hotspots(self):
        """Identify code risk hotspots: high churn, bug-prone, complex files"""
        logger.info("Analyzing code risk hotspots...")
        
        # Get file change patterns
        file_bug_counts, file_total_changes = self.analyze_commit_messages()
        
        if not file_total_changes:
            logger.warning("No file changes found in analysis period")
            return {}
        
        # Analyze complexity for top changed files
        top_files = list(file_total_changes.keys())[:50]  # Top 50 most changed files
        complexity_scores = self.analyze_file_complexity(top_files)
        
        # Calculate risk scores
        risk_hotspots = {}
        
        for file_path, total_changes in file_total_changes.items():
            bug_count = file_bug_counts.get(file_path, 0)
            bug_ratio = bug_count / total_changes if total_changes > 0 else 0
            complexity = complexity_scores.get(file_path, 0)
            
            # Risk score calculation
            risk_score = 0
            
            # High churn risk
            if total_changes > 50:
                risk_score += 30
            elif total_changes > 20:
                risk_score += 20
            elif total_changes > 10:
                risk_score += 10
            
            # Bug-prone risk
            if bug_ratio > 0.3:  # 30%+ of changes are bug fixes
                risk_score += 40
            elif bug_ratio > 0.2:  # 20%+ bug fixes
                risk_score += 25
            elif bug_ratio > 0.1:  # 10%+ bug fixes
                risk_score += 15
            
            # Complexity risk
            if complexity > 50:
                risk_score += 30
            elif complexity > 30:
                risk_score += 20
            elif complexity > 15:
                risk_score += 10
            
            risk_hotspots[file_path] = {
                'total_changes': total_changes,
                'bug_count': bug_count,
                'bug_ratio': bug_ratio,
                'complexity_score': complexity,
                'risk_score': risk_score,
                'risk_level': self._calculate_risk_level(risk_score)
            }
        
        return risk_hotspots
    
    def _calculate_risk_level(self, risk_score):
        """Calculate risk level from risk score"""
        if risk_score >= 80:
            return "CRITICAL"
        elif risk_score >= 60:
            return "HIGH"
        elif risk_score >= 40:
            return "MEDIUM"
        elif risk_score >= 20:
            return "LOW"
        else:
            return "MINIMAL"
    
    def detect_service_type(self, repo_path=None):
        """Detect microservice type based on repository structure and patterns"""
        if repo_path is None:
            repo_path = self.repo_path
        
        # Ensure repo_path is a Path object
        if isinstance(repo_path, str):
            repo_path = Path(repo_path)
        
        if self.multi_repo_mode:
            repo_path = Path(repo_path)
        
        service_indicators = Counter()
        
        # Analyze repository name
        repo_name = repo_path.name.lower()
        for service_type, patterns in self.service_patterns.items():
            for pattern in patterns:
                if pattern in repo_name:
                    service_indicators[service_type] += 3  # Higher weight for repo name
        
        # Analyze directory structure
        if not self.multi_repo_mode and repo_path.exists():
            try:
                for item in repo_path.iterdir():
                    if item.is_dir():
                        dir_name = item.name.lower()
                        for service_type, patterns in self.service_patterns.items():
                            for pattern in patterns:
                                if pattern in dir_name:
                                    service_indicators[service_type] += 2
            except Exception:
                pass
        
        # Analyze file patterns (if single repo)
        if not self.multi_repo_mode and repo_path.exists():
            try:
                files_cmd = ['git', 'ls-files']
                if hasattr(self, 'run_git_command'):
                    files_output = self.run_git_command(files_cmd)
                    if files_output:
                        for file_path in files_output.split('\n'):
                            file_lower = file_path.lower()
                            for service_type, patterns in self.service_patterns.items():
                                for pattern in patterns:
                                    if pattern in file_lower:
                                        service_indicators[service_type] += 1
            except Exception:
                pass
        
        if service_indicators:
            return service_indicators.most_common(1)[0][0]
        return 'generic_service'
    
    def analyze_file_ownership(self):
        """Analyze file ownership patterns using strategic sampling"""
        logger.info("Analyzing file ownership patterns...")
        
        # Get strategic file sample
        sample_files = self.get_strategic_file_sample()
        
        if not sample_files:
            return {}
        
        file_ownership = {}
        
        # Analyze ownership in parallel
        def analyze_single_file(file_path):
            try:
                blame_cmd = ['git', 'blame', '--line-porcelain', file_path]
                blame_output = self.run_git_command(blame_cmd)
                
                if blame_output:
                    authors = []
                    for line in blame_output.split('\n'):
                        if line.startswith('author '):
                            author = line[7:]  # Remove 'author ' prefix
                            authors.append(author)
                    
                    if authors:
                        author_counts = Counter(authors)
                        total_lines = len(authors)
                        domain = self.map_file_to_domain(file_path)
                        
                        return {
                            'file_path': file_path,
                            'domain': domain,
                            'total_lines': total_lines,
                            'authors': dict(author_counts),
                            'primary_author': author_counts.most_common(1)[0] if author_counts else None
                        }
            except Exception as e:
                logger.warning(f"Could not analyze ownership for {file_path}: {e}")
                return None
        
        # Process files in parallel
        with ThreadPoolExecutor(max_workers=4) as executor:
            future_to_file = {executor.submit(analyze_single_file, f): f for f in sample_files}
            
            for future in as_completed(future_to_file):
                result = future.result()
                if result:
                    file_ownership[result['file_path']] = result
        
        return file_ownership
    
    def analyze_commit_patterns(self, human_commits):
        """Analyze commit patterns over time"""
        logger.info("Analyzing commit patterns...")
        
        # Get commit dates for top contributors
        top_contributors = sorted(human_commits.items(), key=lambda x: x[1], reverse=True)[:10]
        
        commit_patterns = {}
        for contributor, _ in top_contributors:
            dates_cmd = ['git', 'log', '--author=' + contributor, '--pretty=format:%ad', '--date=short', f'--since={self.since_date}']
            dates_output = self.run_git_command(dates_cmd)
            
            if dates_output:
                dates = dates_output.split('\n')
                commit_patterns[contributor] = {
                    'total_commits': len(dates),
                    'first_commit': min(dates) if dates else None,
                    'last_commit': max(dates) if dates else None,
                    'commit_dates': dates
                }
        
        return commit_patterns
    
    def analyze_domain_ownership(self, file_ownership):
        """Analyze knowledge distribution across domains"""
        logger.info("Analyzing domain-level knowledge distribution...")
        
        domain_analysis = {}
        
        # Skip domain analysis if we have too few files analyzed
        if len(file_ownership) < 5:
            logger.info(f"Skipping domain analysis - only {len(file_ownership)} files analyzed")
            return {
                'other': {
                    'file_count': len(file_ownership),
                    'total_lines': sum(f.get('total_lines', 0) for f in file_ownership.values()),
                    'unique_authors': len(set(author for f in file_ownership.values() for author in f.get('authors', {}).keys())),
                    'bus_factor': len(set(author for f in file_ownership.values() for author in f.get('authors', {}).keys())),
                    'critical_authors': [],
                    'single_owner_files': 0,
                    'single_owner_ratio': 0,
                    'top_contributor_ratio': 0,
                    'risk_level': 'LOW',
                    'note': 'Insufficient data for meaningful domain analysis'
                }
            }
        
        # Group files by domain
        domain_files = defaultdict(list)
        for file_path, ownership in file_ownership.items():
            domain = ownership.get('domain', 'other')
            domain_files[domain].append(ownership)
        
        # Analyze each domain
        for domain, files in domain_files.items():
            if not files:
                continue
            
            # Skip domains with very few files
            if len(files) < 2:
                logger.info(f"Skipping domain '{domain}' - only {len(files)} files")
                continue
            
            # Calculate domain-level metrics
            domain_commits = 0
            domain_lines = 0
            domain_authors = Counter()
            domain_primary_authors = []
            
            for file_data in files:
                domain_lines += file_data['total_lines']
                for author, count in file_data['authors'].items():
                    domain_authors[author] += count
                
                if file_data['primary_author']:
                    domain_primary_authors.append(file_data['primary_author'][0])
            
            # Skip domains with very few lines of code
            if domain_lines < 100:
                logger.info(f"Skipping domain '{domain}' - only {domain_lines} lines")
                continue
            
            # Calculate domain bus factor
            total_author_lines = sum(domain_authors.values())
            cumulative_lines = 0
            domain_bus_factor = 0
            domain_critical_authors = []
            
            for author, lines in sorted(domain_authors.items(), key=lambda x: x[1], reverse=True):
                cumulative_lines += lines
                domain_bus_factor += 1
                domain_critical_authors.append((author, lines, lines/total_author_lines))
                
                if cumulative_lines >= total_author_lines * 0.5:
                    break
            
            # Calculate risk metrics
            single_owner_files = sum(1 for f in files 
                                   if f['primary_author'] and 
                                   f['primary_author'][1] / f['total_lines'] > 0.8)
            
            domain_analysis[domain] = {
                'file_count': len(files),
                'total_lines': domain_lines,
                'unique_authors': len(domain_authors),
                'bus_factor': domain_bus_factor,
                'critical_authors': domain_critical_authors,
                'single_owner_files': single_owner_files,
                'single_owner_ratio': single_owner_files / len(files),
                'top_contributor_ratio': domain_critical_authors[0][2] if domain_critical_authors else 0,
                'risk_level': self._calculate_domain_risk(domain_bus_factor, single_owner_files / len(files))
            }
        
        return domain_analysis
    
    def _calculate_domain_risk(self, bus_factor, single_owner_ratio):
        """Calculate risk level for a domain (more nuanced thresholds)"""
        risk_score = 0
        
        # Bus factor risk (adjusted thresholds)
        if bus_factor == 1:
            risk_score += 30  # Reduced from 40
        elif bus_factor == 2:
            risk_score += 15  # Reduced from 25
        elif bus_factor == 3:
            risk_score += 5   # Reduced from 15
        
        # Single owner risk (adjusted thresholds)
        if single_owner_ratio >= 0.9:  # 90%+ single ownership
            risk_score += 40
        elif single_owner_ratio >= 0.8:  # 80%+ single ownership
            risk_score += 25
        elif single_owner_ratio >= 0.6:  # 60%+ single ownership
            risk_score += 10
        
        # Convert score to risk level (adjusted thresholds)
        if risk_score >= 70:
            return "CRITICAL"
        elif risk_score >= 45:
            return "HIGH"
        elif risk_score >= 20:
            return "MEDIUM"
        else:
            return "LOW"
    
    def generate_risk_assessment(self, bus_factor, critical_contributors, total_human_commits, file_ownership, domain_analysis):
        """Generate risk assessment based on analysis"""
        risk_level = "LOW"
        recommendations = []
        
        if bus_factor == 1:
            risk_level = "CRITICAL"
            recommendations.extend([
                "Immediate knowledge documentation required",
                "Emergency succession planning needed",
                "Cross-training program implementation"
            ])
        elif bus_factor <= 2:
            risk_level = "HIGH"
            recommendations.extend([
                "Knowledge transfer sessions required",
                "Distributed code review implementation",
                "Backup contributor identification"
            ])
        elif bus_factor <= 3:
            risk_level = "MEDIUM"
            recommendations.extend([
                "Regular knowledge sharing sessions",
                "Documentation improvement",
                "Contributor development program"
            ])
        
        # Check for domain-specific risks
        critical_domains = [domain for domain, analysis in domain_analysis.items() 
                          if analysis['risk_level'] in ['CRITICAL', 'HIGH']]
        
        if critical_domains:
            recommendations.append(f"Address critical knowledge domains: {', '.join(critical_domains)}")
        
        # Check for single-owner files
        single_owner_files = []
        for file_path, ownership in file_ownership.items():
            if ownership['primary_author']:
                primary_author, primary_lines = ownership['primary_author']
                ownership_percentage = primary_lines / ownership['total_lines']
                if ownership_percentage > 0.8:  # 80% ownership threshold
                    single_owner_files.append({
                        'file': file_path,
                        'owner': primary_author,
                        'ownership_percentage': ownership_percentage,
                        'domain': ownership.get('domain', 'other')
                    })
        
        if single_owner_files:
            recommendations.append("Address single-owner files with high ownership concentration")
        
        return {
            'risk_level': risk_level,
            'bus_factor': bus_factor,
            'recommendations': recommendations,
            'single_owner_files': single_owner_files[:10],  # Limit to top 10
            'critical_domains': critical_domains
        }
    
    def analyze_single_repo(self, repo_path):
        """Analyze a single repository (used by multi-repo mode)"""
        logger.info(f"Starting single repo analysis for: {repo_path}")
        
        # Temporarily set repo_path for single repo analysis
        original_repo_path = self.repo_path
        original_multi_repo = self.multi_repo_mode
        
        self.repo_path = Path(repo_path).resolve()
        self.multi_repo_mode = False
        
        try:
            logger.info(f"Getting contributor stats for {repo_path}...")
            # Get basic statistics
            contributor_commits, total_commits, contributor_emails = self.get_contributor_stats()
            
            if not contributor_commits:
                logger.warning(f"No commits found in {repo_path}")
                return {
                    'repo_path': str(repo_path),
                    'error': 'No commits found in the specified period',
                    'service_type': self.detect_service_type(repo_path)
                }
            
            logger.info(f"Found {len(contributor_commits)} contributors in {repo_path}")
            
            # Separate humans from bots
            logger.info(f"Identifying bots vs humans for {repo_path}...")
            human_commits, bot_commits = self.identify_bots_and_automation(contributor_commits, contributor_emails)
            total_human_commits = sum(human_commits.values())
            total_bot_commits = sum(bot_commits.values())
            
            logger.info(f"Found {len(human_commits)} human contributors in {repo_path}")
            
            # Calculate bus factor
            logger.info(f"Calculating bus factor for {repo_path}...")
            bus_factor, critical_contributors = self.calculate_bus_factor(human_commits, total_human_commits)
            
            # Analyze file ownership
            logger.info(f"Analyzing file ownership for {repo_path}...")
            file_ownership = self.analyze_file_ownership()
            
            # Analyze domain-level ownership
            logger.info(f"Analyzing domain ownership for {repo_path}...")
            domain_analysis = self.analyze_domain_ownership(file_ownership)
            
            # Generate risk assessment
            logger.info(f"Generating risk assessment for {repo_path}...")
            risk_assessment = self.generate_risk_assessment(bus_factor, critical_contributors, total_human_commits, file_ownership, domain_analysis)
            
            logger.info(f"Completed analysis for {repo_path}: bus factor {bus_factor}, {len(human_commits)} contributors")
            
            return {
                'repo_path': str(repo_path),
                'service_type': self.detect_service_type(repo_path),
                'total_commits': total_commits,
                'total_human_commits': total_human_commits,
                'total_bot_commits': total_bot_commits,
                'unique_human_contributors': len(human_commits),
                'bus_factor': bus_factor,
                'human_commits': dict(human_commits),
                'bot_commits': dict(bot_commits),
                'contributor_emails': contributor_emails,
                'critical_contributors': critical_contributors,
                'file_ownership': file_ownership,
                'domain_analysis': domain_analysis,
                'risk_assessment': risk_assessment
            }
        
        finally:
            # Restore original state
            self.repo_path = original_repo_path
            self.multi_repo_mode = original_multi_repo
    
    def analyze_multiple_repos(self, repo_paths):
        """Analyze multiple repositories and provide consolidated insights"""
        logger.info(f"Starting multi-repo analysis for {len(repo_paths)} repositories...")
        
        consolidated_results = {
            'summary': {
                'total_repositories': len(repo_paths),
                'analysis_period_months': self.analysis_period_months,
                'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            },
            'repositories': {},
            'cross_repo_analysis': {},
            'service_types': {},
            'domain_distribution': {},
            'recommendations': []
        }
        
        all_contributors = Counter()
        all_human_commits = Counter()
        all_bot_commits = Counter()
        total_commits_across_repos = 0
        service_type_counts = Counter()
        domain_risk_counts = Counter()
        
        # Analyze each repository
        for i, repo_path in enumerate(repo_paths, 1):
            logger.info(f"Analyzing repository {i}/{len(repo_paths)}: {repo_path}")
            
            try:
                repo_result = self.analyze_single_repo(repo_path)
                
                if 'error' in repo_result:
                    logger.warning(f"Could not analyze {repo_path}: {repo_result['error']}")
                    consolidated_results['repositories'][str(repo_path)] = repo_result
                    continue
                
                # Store repository results
                repo_name = Path(repo_path).name
                consolidated_results['repositories'][repo_name] = repo_result
                
                logger.info(f"Completed analysis for {repo_name}: {repo_result['unique_human_contributors']} contributors, bus factor {repo_result['bus_factor']}")
                
                # Aggregate cross-repo metrics
                all_human_commits.update(repo_result['human_commits'])
                all_bot_commits.update(repo_result['bot_commits'])
                total_commits_across_repos += repo_result['total_commits']
                
                # Track service types
                service_type = repo_result.get('service_type', 'generic_service')
                service_type_counts[service_type] += 1
                
                # Track domain risks
                for domain, analysis in repo_result['domain_analysis'].items():
                    risk_level = analysis.get('risk_level', 'LOW')
                    domain_risk_counts[f"{domain}_{risk_level}"] += 1
                
            except Exception as e:
                logger.error(f"Error analyzing {repo_path}: {e}")
                consolidated_results['repositories'][str(repo_path)] = {
                    'error': str(e),
                    'repo_path': str(repo_path)
                }
        
        # Calculate cross-repo bus factor
        total_human_commits_across_repos = sum(all_human_commits.values())
        cross_repo_bus_factor, cross_repo_critical_contributors = self.calculate_bus_factor(all_human_commits, total_human_commits_across_repos)
        
        # Identify cross-repo knowledge concentration risks
        cross_repo_specialists = {}
        for contributor, commits in all_human_commits.items():
            repo_count = 0
            for repo_name, repo_data in consolidated_results['repositories'].items():
                if 'human_commits' in repo_data and contributor in repo_data['human_commits']:
                    repo_count += 1
            if repo_count > 1:
                cross_repo_specialists[contributor] = {
                    'total_commits': commits,
                    'repo_count': repo_count,
                    'commit_percentage': commits / total_human_commits_across_repos
                }
        
        # Consolidated results
        consolidated_results['cross_repo_analysis'] = {
            'total_commits': total_commits_across_repos,
            'total_human_commits': total_human_commits_across_repos,
            'total_bot_commits': sum(all_bot_commits.values()),
            'unique_contributors': len(all_human_commits),
            'cross_repo_bus_factor': cross_repo_bus_factor,
            'cross_repo_critical_contributors': cross_repo_critical_contributors,
            'cross_repo_specialists': dict(sorted(cross_repo_specialists.items(), key=lambda x: x[1]['total_commits'], reverse=True)[:10]),
            'multi_repo_contributors': len([c for c, d in cross_repo_specialists.items() if d['repo_count'] > 1])
        }
        
        consolidated_results['service_types'] = dict(service_type_counts)
        consolidated_results['domain_distribution'] = dict(domain_risk_counts)
        
        # Generate multi-repo recommendations
        consolidated_results['recommendations'] = self._generate_multi_repo_recommendations(consolidated_results)
        
        return consolidated_results
    
    def _generate_multi_repo_recommendations(self, results):
        """Generate recommendations specific to multi-repo environments"""
        recommendations = []
        cross_analysis = results['cross_repo_analysis']
        
        # Cross-repo bus factor risks
        if cross_analysis['cross_repo_bus_factor'] <= 2:
            recommendations.append("CRITICAL: Cross-repo bus factor is very low - consider cross-training across repositories")
        
        # Cross-repo specialist risks
        if cross_analysis['multi_repo_contributors'] < 3:
            recommendations.append("WARNING: Very few contributors work across multiple repositories - knowledge silos detected")
        
        # Service type concentration risks
        service_types = results['service_types']
        if len(service_types) > 1:
            dominant_service = max(service_types.items(), key=lambda x: x[1])[0]
            if service_types[dominant_service] > len(service_types) * 0.6:
                recommendations.append(f"Consider standardizing patterns across {dominant_service} repositories")
        
        # Domain risk patterns
        critical_domains = [domain for domain, count in results['domain_distribution'].items() if 'CRITICAL' in domain]
        if len(critical_domains) > len(results['repositories']) * 0.3:
            recommendations.append("Multiple repositories have critical domain risks - consider domain-wide knowledge sharing initiatives")
        
        return recommendations
    
    def generate_multi_repo_report(self, consolidated_results):
        """Generate comprehensive multi-repo analysis report"""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        
        report = f"""# Multi-Repository Contributors Analysis

Analysis performed on: {timestamp}  
Total Repositories: {consolidated_results['summary']['total_repositories']}  
Analysis Period: {consolidated_results['summary']['analysis_period_months']} months

## Executive Summary

This multi-repo analysis identified:
- **Cross-Repository Bus Factor**: {consolidated_results['cross_repo_analysis']['cross_repo_bus_factor']}
- **Total Contributors**: {consolidated_results['cross_repo_analysis']['unique_contributors']}
- **Multi-Repo Contributors**: {consolidated_results['cross_repo_analysis']['multi_repo_contributors']}
- **Service Types**: {len(consolidated_results['service_types'])}

## Cross-Repository Risk Assessment

### Overall Metrics

| Metric | Value |
|--------|-------|
| Total Commits | {consolidated_results['cross_repo_analysis']['total_commits']:,} |
| Human Commits | {consolidated_results['cross_repo_analysis']['total_human_commits']:,} |
| Bot Commits | {consolidated_results['cross_repo_analysis']['total_bot_commits']:,} |
| Cross-Repo Bus Factor | {consolidated_results['cross_repo_analysis']['cross_repo_bus_factor']} |
| Multi-Repo Contributors | {consolidated_results['cross_repo_analysis']['multi_repo_contributors']} |

### Cross-Repository Critical Contributors
"""
        
        for i, (contributor, commits, percentage) in enumerate(consolidated_results['cross_repo_analysis']['cross_repo_critical_contributors'], 1):
            report += f"{i}. **{contributor}**: {commits} commits ({percentage*100:.1f}%)\n"
        
        report += """

### Cross-Repository Specialists (contributors working across multiple repos)

| Contributor | Total Commits | Repositories | % of Total Work |
|-------------|---------------|--------------|----------------|
"""
        
        for contributor, data in list(consolidated_results['cross_repo_analysis']['cross_repo_specialists'].items())[:10]:
            report += f"| {contributor} | {data['total_commits']} | {data['repo_count']} | {data['commit_percentage']*100:.1f}% |\n"
        
        report += f"""

## Service Type Distribution

| Service Type | Count | Percentage |
|--------------|-------|------------|
"""
        
        total_repos = sum(consolidated_results['service_types'].values())
        for service_type, count in sorted(consolidated_results['service_types'].items(), key=lambda x: x[1], reverse=True):
            percentage = count / total_repos * 100
            report += f"| {service_type.replace('_', ' ').title()} | {count} | {percentage:.1f}% |\n"
        
        report += """

## Repository-by-Repository Analysis

"""
        
        for repo_name, repo_data in consolidated_results['repositories'].items():
            if 'error' in repo_data:
                report += f"""
### {repo_name}

**ERROR**: {repo_data['error']}

"""
            else:
                report += f"""
### {repo_name}

**Service Type**: {repo_data.get('service_type', 'unknown').replace('_', ' ').title()}  
**Bus Factor**: {repo_data['bus_factor']}  
**Contributors**: {repo_data['unique_human_contributors']}  
**Commits**: {repo_data['total_commits']:,}

#### Domain Risk Overview
"""
                
                for domain, analysis in repo_data['domain_analysis'].items():
                    # Skip domains with insufficient data
                    if analysis.get('note') == 'Insufficient data for meaningful domain analysis':
                        continue
                    risk_level = analysis.get('risk_level', 'LOW')
                    report += f"- **{domain.title()}**: {risk_level} (Bus Factor: {analysis['bus_factor']})\n"
                
                report += "\n"
        
        report += f"""

## Multi-Repository Recommendations

"""
        
        for i, recommendation in enumerate(consolidated_results['recommendations'], 1):
            report += f"{i}. {recommendation}\n"
        
        report += f"""

## Risk Mitigation Strategies

### Immediate Actions (0-30 days)
1. **Cross-Repository Documentation**: Document critical knowledge from cross-repo specialists
2. **Knowledge Sharing Sessions**: Establish regular sessions between repository teams
3. **Standardization**: Align patterns across similar service types

### Medium-term Actions (1-3 months)
1. **Cross-Training Programs**: Rotate contributors between repositories
2. **Domain Communities**: Establish domain-specific communities of practice
3. **Service Templates**: Create standardized templates for common service types

### Long-term Strategy (3-12 months)
1. **Knowledge Management Platform**: Implement organization-wide knowledge capture
2. **Contributor Development**: Build T-shaped contributors with cross-repo expertise
3. **Risk Monitoring**: Regular multi-repo risk assessments

---
*Generated by OLAF Multi-Repository Contributor Analyzer*
"""
        
        return report
    
    def create_genai_knowledge_pack(self, risk_hotspots):
        """Create structured output for GenAI agents to analyze and explain bugs"""
        
        # Filter for meaningful analysis (minimum commit thresholds)
        MIN_COMMITS_FOR_ANALYSIS = 10  # Require at least 10 commits
        MIN_BUG_FIXES_FOR_ANALYSIS = 5  # Require at least 5 bug fixes
        
        # Group files by risk level and related functionality
        critical_files = [(f, d) for f, d in risk_hotspots.items() 
                         if d['risk_level'] == 'CRITICAL' and d['total_changes'] >= MIN_COMMITS_FOR_ANALYSIS]
        high_files = [(f, d) for f, d in risk_hotspots.items() 
                     if d['risk_level'] == 'HIGH' and d['total_changes'] >= MIN_COMMITS_FOR_ANALYSIS]
        
        # Group related files by directory structure
        file_groups = defaultdict(list)
        
        for file_path, data in critical_files + high_files:
            # Extract logical grouping from path
            parts = Path(file_path).parts
            if len(parts) >= 3:
                group = '/'.join(parts[-3:-1])  # Use last 2 directory levels
            else:
                group = 'root'
            
            file_groups[group].append((file_path, data))
        
        # Filter groups to only include meaningful ones
        meaningful_groups = {}
        for group_name, files in file_groups.items():
            total_changes = sum(f[1]['total_changes'] for f in files)
            total_bug_fixes = sum(f[1]['bug_count'] for f in files)
            
            # Only include groups with meaningful activity
            if total_changes >= MIN_COMMITS_FOR_ANALYSIS and total_bug_fixes >= MIN_BUG_FIXES_FOR_ANALYSIS:
                meaningful_groups[group_name] = files
        
        knowledge_pack = {
            'metadata': {
                'repository': str(self.repo_path),
                'analysis_period_months': self.analysis_period_months,
                'analysis_date': datetime.now().isoformat(),
                'total_files_analyzed': len(risk_hotspots),
                'critical_files': len(critical_files),
                'high_files': len(high_files),
                'meaningful_groups': len(meaningful_groups),
                'min_commits_threshold': MIN_COMMITS_FOR_ANALYSIS,
                'min_bug_fixes_threshold': MIN_BUG_FIXES_FOR_ANALYSIS
            },
            'file_groups': {},
            'genai_prompts': []
        }
        
        # Process each meaningful file group
        for group_name, files in meaningful_groups.items():
            group_data = {
                'group_name': group_name,
                'files': [],
                'group_risk_score': 0,
                'total_changes': 0,
                'total_bug_fixes': 0,
                'avg_bug_ratio': 0,
                'analysis_confidence': 'HIGH'  # Based on meaningful data
            }
            
            for file_path, data in files:
                file_info = {
                    'file_path': file_path,
                    'risk_level': data['risk_level'],
                    'risk_score': data['risk_score'],
                    'total_changes': data['total_changes'],
                    'bug_count': data['bug_count'],
                    'bug_ratio': data['bug_ratio'],
                    'complexity_score': data['complexity_score'],
                    'genai_analysis_request': self._create_file_analysis_prompt(file_path, data),
                    'analysis_confidence': 'HIGH' if data['total_changes'] >= MIN_COMMITS_FOR_ANALYSIS else 'LOW'
                }
                
                group_data['files'].append(file_info)
                group_data['group_risk_score'] += data['risk_score']
                group_data['total_changes'] += data['total_changes']
                group_data['total_bug_fixes'] += data['bug_count']
            
            if files:
                group_data['avg_bug_ratio'] = group_data['total_bug_fixes'] / group_data['total_changes']
                group_data['genai_group_analysis_request'] = self._create_group_analysis_prompt(group_name, group_data)
            
            knowledge_pack['file_groups'][group_name] = group_data
        
        # Add overall analysis prompts
        knowledge_pack['genai_prompts'].extend([
            {
                'type': 'overall_analysis',
                'prompt': self._create_overall_analysis_prompt(knowledge_pack),
                'priority': 'high'
            },
            {
                'type': 'bug_pattern_analysis',
                'prompt': self._create_bug_pattern_prompt(knowledge_pack),
                'priority': 'high'
            },
            {
                'type': 'knowledge_capture_strategy',
                'prompt': self._create_knowledge_capture_prompt(knowledge_pack),
                'priority': 'medium'
            }
        ])
        
        return knowledge_pack
    
    def _create_file_analysis_prompt(self, file_path, data):
        """Create a specific prompt for analyzing a single high-risk file"""
        confidence_note = "\n**Note**: Analysis based on meaningful activity (10+ commits)" if data['total_changes'] >= 10 else "\n**Note**: Limited data - results may not be statistically significant"
        
        return f"""Analyze the bug patterns and provide explanations for this high-risk file:

**File**: {file_path}
**Risk Level**: {data['risk_level']}
**Total Changes**: {data['total_changes']}
**Bug Fixes**: {data['bug_count']} ({data['bug_ratio']:.1%} of changes)
**Complexity Score**: {data['complexity_score']}{confidence_note}

Please provide:
1. **Bug Pattern Analysis**: What types of bugs commonly occur in this file?
2. **Root Cause Analysis**: Why does this file have a high bug ratio?
3. **Code Structure Issues**: What structural problems contribute to bugs?
4. **Knowledge Gaps**: What knowledge is missing that causes these bugs?
5. **Prevention Strategies**: How can similar bugs be prevented in the future?
6. **Explanation Template**: Create a template for explaining this file's logic to new developers.

Focus on practical, actionable insights that can help reduce the bug rate and improve code quality."""
    
    def _create_group_analysis_prompt(self, group_name, group_data):
        """Create a prompt for analyzing a group of related files"""
        file_list = '\n'.join([f"- {f['file_path']} ({f['risk_level']}, {f['bug_ratio']:.1%} bug ratio, {f['total_changes']} commits)" for f in group_data['files']])
        
        return f"""Analyze this group of related high-risk files:

**Group**: {group_name}
**Files**: {len(group_data['files'])}
**Total Changes**: {group_data['total_changes']}
**Total Bug Fixes**: {group_data['total_bug_fixes']}
**Average Bug Ratio**: {group_data['avg_bug_ratio']:.1%}
**Analysis Confidence**: {group_data['analysis_confidence']} (based on meaningful activity thresholds)
**Files**: {file_list}

Please provide:
1. **Group Pattern Analysis**: What common issues exist across these files?
2. **Architecture Problems**: Are there architectural issues affecting this group?
3. **Shared Knowledge Gaps**: What knowledge is missing across this group?
4. **Cross-File Dependencies**: How do bugs in one file affect others?
5. **Group Refactoring Strategy**: How can this group be improved?
6. **Documentation Strategy**: What documentation would help prevent bugs in this group?

Focus on systemic issues and group-level solutions. The analysis is based on statistically significant data (10+ commits per file, 5+ bug fixes per group)."""
    
    def _create_overall_analysis_prompt(self, knowledge_pack):
        """Create an overall analysis prompt for the entire repository"""
        return f"""Provide a comprehensive analysis of the code quality and bug patterns in this repository:

**Repository**: {knowledge_pack['metadata']['repository']}
**Period**: {knowledge_pack['metadata']['analysis_period_months']} months
**Total Files Analyzed**: {knowledge_pack['metadata']['total_files_analyzed']}
**Critical Files**: {knowledge_pack['metadata']['critical_files']}
**High Risk Files**: {knowledge_pack['metadata']['high_files']}
**File Groups**: {len(knowledge_pack['file_groups'])}

Please provide:
1. **Overall Code Quality Assessment**: What is the current state of code quality?
2. **Bug Pattern Trends**: What are the most common types of bugs?
3. **Risk Hotspot Analysis**: Which areas need immediate attention?
4. **Process Improvement Recommendations**: How can the development process be improved?
5. **Knowledge Management Strategy**: What knowledge needs to be captured?
6. **GenAI Integration Plan**: How can GenAI best assist with this codebase?

Focus on strategic recommendations for improving code quality and reducing bugs."""
    
    def _create_bug_pattern_prompt(self, knowledge_pack):
        """Create a prompt specifically for bug pattern analysis"""
        return f"""Analyze the bug patterns across all high-risk files and provide actionable insights:

**Repository**: {knowledge_pack['metadata']['repository']}
**Total Bug Fixes**: {sum(g['total_bug_fixes'] for g in knowledge_pack['file_groups'].values())}

Please provide:
1. **Bug Classification**: Categorize the types of bugs (UI, logic, data, etc.)
2. **Recurring Patterns**: What bugs keep happening?
3. **Bug Prevention Checklist**: Create a checklist to prevent common bugs
4. **Testing Strategy**: What tests would catch these bugs early?
5. **Code Review Guidelines**: What should reviewers focus on?
6. **GenAI Prompt Templates**: Create templates for GenAI to help with bug prevention

Focus on practical, implementable bug prevention strategies."""
    
    def _create_knowledge_capture_prompt(self, knowledge_pack):
        """Create a prompt for knowledge capture strategy"""
        return f"""Design a comprehensive knowledge capture strategy for this repository:

**Repository**: {knowledge_pack['metadata']['repository']}
**High-Risk Groups**: {len(knowledge_pack['file_groups'])}

Please provide:
1. **Knowledge Prioritization**: Which knowledge should be captured first?
2. **Documentation Structure**: How should the knowledge be organized?
3. **GenAI Integration**: How can GenAI help capture and maintain this knowledge?
4. **Knowledge Transfer Plan**: How to transfer knowledge to team members?
5. **Maintenance Strategy**: How to keep the knowledge up-to-date?
6. **Success Metrics**: How to measure the effectiveness of knowledge capture?

Focus on creating a sustainable knowledge management system."""
    
    def create_code_risk_report(self, risk_hotspots):
        """Create code risk analysis report"""
        
        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        
        # Sort files by risk score
        sorted_hotspots = sorted(risk_hotspots.items(), key=lambda x: x[1]['risk_score'], reverse=True)
        
        # Calculate summary statistics
        total_files = len(risk_hotspots)
        critical_files = len([f for f, data in risk_hotspots.items() if data['risk_level'] == 'CRITICAL'])
        high_files = len([f for f, data in risk_hotspots.items() if data['risk_level'] == 'HIGH'])
        
        total_changes = sum(data['total_changes'] for data in risk_hotspots.values())
        total_bug_fixes = sum(data['bug_count'] for data in risk_hotspots.values())
        avg_bug_ratio = sum(data['bug_ratio'] for data in risk_hotspots.values()) / len(risk_hotspots) if risk_hotspots else 0
        
        report = f"""# Code Risk Analysis Report

Analysis performed on: {timestamp}  
Repository: {self.repo_path}  
Period analyzed: {self.analysis_period_months} months (since {self.since_date})

## Executive Summary

This analysis identified code risk hotspots by analyzing:
- **File Churn**: Most frequently modified files
- **Bug Patterns**: Files with high bug fix ratios from commit messages
- **Code Complexity**: Files with complex structure and logic

### Summary Statistics

| Metric | Value |
|--------|-------|
| Total Files Analyzed | {total_files} |
| Critical Risk Files | {critical_files} |
| High Risk Files | {high_files} |
| Total Changes | {total_changes:,} |
| Bug Fix Changes | {total_bug_fixes:,} |
| Average Bug Ratio | {avg_bug_ratio:.1%} |

## Critical Risk Hotspots

| File | Risk Level | Changes | Bug Fixes | Bug Ratio | Complexity | Risk Score |
|------|------------|---------|-----------|-----------|------------|------------|
"""
        
        # Add critical and high risk files
        for file_path, data in sorted_hotspots[:20]:  # Top 20 files
            if data['risk_level'] in ['CRITICAL', 'HIGH']:
                report += f"| {file_path} | {data['risk_level']} | {data['total_changes']} | {data['bug_count']} | {data['bug_ratio']:.1%} | {data['complexity_score']} | {data['risk_score']} |\n"
        
        report += f"""

## Detailed Risk Analysis

### 🔴 Critical Risk Files (Immediate Attention Required)

"""
        
        critical_files_data = [(f, d) for f, d in sorted_hotspots if d['risk_level'] == 'CRITICAL']
        if critical_files_data:
            for file_path, data in critical_files_data[:10]:
                report += f"""
#### {file_path}

- **Risk Score**: {data['risk_score']}
- **Total Changes**: {data['total_changes']}
- **Bug Fixes**: {data['bug_count']} ({data['bug_ratio']:.1%} of changes)
- **Complexity Score**: {data['complexity_score']}

**Risk Factors**:
"""
                
                risk_factors = []
                if data['total_changes'] > 50:
                    risk_factors.append(f"- Very high churn ({data['total_changes']} changes)")
                elif data['total_changes'] > 20:
                    risk_factors.append(f"- High churn ({data['total_changes']} changes)")
                
                if data['bug_ratio'] > 0.3:
                    risk_factors.append(f"- Extremely bug-prone ({data['bug_ratio']:.1%} bug fixes)")
                elif data['bug_ratio'] > 0.2:
                    risk_factors.append(f"- Bug-prone ({data['bug_ratio']:.1%} bug fixes)")
                
                if data['complexity_score'] > 50:
                    risk_factors.append(f"- Very high complexity (score: {data['complexity_score']})")
                elif data['complexity_score'] > 30:
                    risk_factors.append(f"- High complexity (score: {data['complexity_score']})")
                
                report += "\n".join(risk_factors)
                report += "\n\n"
        else:
            report += "\nNo critical risk files found.\n\n"
        
        report += f"""
### 🟡 High Risk Files (Monitor Closely)

"""
        
        high_files_data = [(f, d) for f, d in sorted_hotspots if d['risk_level'] == 'HIGH']
        if high_files_data:
            for file_path, data in high_files_data[:10]:
                report += f"""
#### {file_path}

- **Risk Score**: {data['risk_score']}
- **Total Changes**: {data['total_changes']}
- **Bug Fixes**: {data['bug_count']} ({data['bug_ratio']:.1%} of changes)
- **Complexity Score**: {data['complexity_score']}

"""
        else:
            report += "\nNo high risk files found.\n\n"
        
        report += f"""
## Recommendations

### Immediate Actions (0-30 days)
1. **Code Review**: Implement mandatory code review for CRITICAL risk files
2. **Documentation**: Add comprehensive documentation for complex logic in critical files
3. **Refactoring**: Consider breaking down highly complex critical files
4. **Testing**: Increase test coverage for bug-prone files

### Medium-term Actions (1-3 months)
1. **Architecture Review**: Evaluate if critical files need architectural improvements
2. **Knowledge Transfer**: Document historical bugs and their solutions
3. **Automated Testing**: Add integration tests for high-churn areas
4. **Code Quality Tools**: Implement static analysis for early bug detection

### Long-term Strategy (3-12 months)
1. **Technical Debt Reduction**: Systematically address complexity in critical files
2. **Monitoring**: Implement runtime monitoring for historically problematic areas
3. **Knowledge Management**: Create living documentation for complex components
4. **Process Improvement**: Review development processes that lead to high bug ratios

## Methodology

This analysis uses the following approach:
1. **Commit Message Analysis**: Identifies bug-related commits using keyword detection
2. **File Churn Analysis**: Tracks frequency of changes per file
3. **Complexity Analysis**: Evaluates code structure and logical complexity
4. **Risk Scoring**: Combines multiple factors to identify risk hotspots

---
*Generated by OLAF Code Risk Analyzer*
"""
        
        return report
    
    def generate_report(self):
        """Generate comprehensive code risk analysis report"""
        logger.info(f"Starting code risk analysis for: {self.repo_path}")
        logger.info(f"Analysis period: {self.analysis_period_months} months (since {self.since_date})")
        
        # Analyze code risk hotspots
        risk_hotspots = self.analyze_code_risk_hotspots()
        
        if not risk_hotspots:
            logger.warning("No code risk hotspots found in the specified period")
            return
        
        # Generate both reports
        human_report = self.create_code_risk_report(risk_hotspots)
        genai_pack = self.create_genai_knowledge_pack(risk_hotspots)
        
        # Save human-readable report
        if self.output_file:
            output_path = Path(self.output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(human_report)
            logger.info(f"Code risk report saved to: {output_path}")
            
            # Save GenAI knowledge pack
            genai_path = output_path.with_suffix('.genai.json')
            with open(genai_path, 'w', encoding='utf-8') as f:
                json.dump(genai_pack, f, indent=2)
            logger.info(f"GenAI knowledge pack saved to: {genai_path}")
        else:
            print(human_report)
            print("\n" + "="*50 + "\n")
            print("GENAI KNOWLEDGE PACK (JSON format):\n")
            print(json.dumps(genai_pack, indent=2))

def main():
    parser = argparse.ArgumentParser(description='Analyze Git repository contributor patterns and risks')
    parser.add_argument('repo_path', nargs='+', help='Path to Git repository(ies). Can be single repo or multiple repos')
    parser.add_argument('-m', '--months', type=int, default=12, 
                       help='Analysis period in months (default: 12)')
    parser.add_argument('-o', '--output', help='Output file path (default: stdout)')
    parser.add_argument('-s', '--sample-size', type=int, default=50,
                       help='Number of files to analyze per repo (default: 50)')
    parser.add_argument('--multi-repo', action='store_true',
                       help='Enable multi-repo analysis mode')
    parser.add_argument('-v', '--verbose', action='store_true', 
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Determine if multi-repo mode
    multi_repo_mode = args.multi_repo or len(args.repo_path) > 1
    
    try:
        repo_paths = args.repo_path if multi_repo_mode else args.repo_path[0]
        analyzer = ContributorAnalyzer(repo_paths, args.months, args.output, args.sample_size, multi_repo_mode)
        analyzer.generate_report()
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
