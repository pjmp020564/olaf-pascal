"""
Code Quality Scorer Plugin

Scores files based on multiple quality metrics to prioritize refactoring candidates:
1. Halstead Metrics - Code comprehension difficulty
2. Cyclomatic Complexity - Testability (>25 = hard to test)
3. Test Coverage - Missing unit tests
4. Refactoring Impact Score - Combined metric

Higher scores = higher priority for refactoring.
"""

from typing import Dict, Any, List, Tuple
from pathlib import Path
import re
import math

from plugin_system import Plugin, PluginResult, register_plugin


@register_plugin
class CodeQualityScorer(Plugin):
    
    @property
    def name(self) -> str:
        return "code-quality-scorer"
    
    @property
    def description(self) -> str:
        return "Scores files by comprehension difficulty, testability, and test coverage"
    
    def get_required_params(self) -> List[str]:
        return ["files"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {
            "complexity_threshold": 25,
            "test_pattern": "*_test.go",  # or "*_test.py", "*Test.java"
            "include_halstead": True,
            "include_complexity": True,
            "include_test_coverage": True
        }
    
    def analyze(self, files: List[str], complexity_threshold: int = 25,
                test_pattern: str = "*_test.go", include_halstead: bool = True,
                include_complexity: bool = True, include_test_coverage: bool = True) -> PluginResult:
        
        try:
            scored_files = []
            
            for file_path in files:
                if not Path(file_path).exists():
                    continue
                
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                score_data = {
                    "file": file_path,
                    "scores": {}
                }
                
                # 1. Halstead Metrics (comprehension difficulty)
                if include_halstead:
                    halstead = self._calculate_halstead_metrics(content, file_path)
                    score_data["halstead"] = halstead
                    score_data["scores"]["comprehension_difficulty"] = halstead["difficulty"]
                
                # 2. Cyclomatic Complexity (testability)
                if include_complexity:
                    complexity = self._calculate_cyclomatic_complexity(content, file_path)
                    score_data["complexity"] = complexity
                    score_data["scores"]["testability_score"] = min(100, (complexity["max_complexity"] / complexity_threshold) * 100)
                
                # 3. Test Coverage (has tests?)
                if include_test_coverage:
                    test_coverage = self._check_test_coverage(file_path, test_pattern)
                    score_data["test_coverage"] = test_coverage
                    score_data["scores"]["test_gap_score"] = 100 if not test_coverage["has_tests"] else 0
                
                # Calculate composite refactoring impact score
                impact_score = self._calculate_impact_score(score_data["scores"])
                score_data["refactoring_impact_score"] = impact_score
                score_data["priority"] = self._get_priority_level(impact_score)
                
                scored_files.append(score_data)
            
            # Sort by impact score (highest first)
            scored_files.sort(key=lambda x: x["refactoring_impact_score"], reverse=True)
            
            results = {
                "total_files_analyzed": len(scored_files),
                "scored_files": scored_files,
                "top_candidates": scored_files[:5],  # Top 5 refactoring priorities
                "thresholds": {
                    "complexity_threshold": complexity_threshold
                }
            }
            
            return PluginResult(
                plugin_name=self.name,
                success=True,
                data=results
            )
            
        except Exception as e:
            return PluginResult(
                plugin_name=self.name,
                success=False,
                data={},
                errors=[f"Scoring failed: {str(e)}"]
            )
    
    def _calculate_halstead_metrics(self, content: str, file_path: str) -> Dict:
        """
        Calculate Halstead complexity metrics:
        - Difficulty: How hard to understand
        - Effort: Mental effort to understand
        - Time: Estimated time to understand (seconds)
        
        Based on operators and operands in code.
        """
        extension = Path(file_path).suffix
        
        # Extract operators and operands (simplified)
        if extension == '.go':
            operators = self._count_go_operators(content)
            operands = self._count_go_operands(content)
        elif extension == '.py':
            operators = self._count_python_operators(content)
            operands = self._count_python_operands(content)
        else:
            # Generic fallback
            operators = {'unique': 20, 'total': 100}
            operands = {'unique': 30, 'total': 150}
        
        # Halstead metrics
        n1 = operators['unique']  # Unique operators
        n2 = operands['unique']   # Unique operands
        N1 = operators['total']   # Total operators
        N2 = operands['total']    # Total operands
        
        vocabulary = n1 + n2
        length = N1 + N2
        
        if n1 == 0 or n2 == 0:
            return {
                "difficulty": 0,
                "effort": 0,
                "time_seconds": 0,
                "volume": 0
            }
        
        volume = length * math.log2(vocabulary) if vocabulary > 0 else 0
        difficulty = (n1 / 2) * (N2 / n2) if n2 > 0 else 0
        effort = difficulty * volume
        time_seconds = effort / 18  # Stroud number
        
        return {
            "difficulty": round(difficulty, 2),
            "effort": round(effort, 2),
            "time_seconds": round(time_seconds, 2),
            "volume": round(volume, 2),
            "vocabulary": vocabulary,
            "length": length
        }
    
    def _count_go_operators(self, content: str) -> Dict:
        """Count Go operators"""
        operators = [
            r'\+', r'-', r'\*', r'/', r'%', r'&', r'\|', r'\^', r'<<', r'>>',
            r'==', r'!=', r'<', r'>', r'<=', r'>=', r'&&', r'\|\|', r'!',
            r'=', r':=', r'<-', r'\.', r',', r';', r':', r'\(', r'\)', r'\{', r'\}'
        ]
        
        total = 0
        unique_set = set()
        
        for op in operators:
            matches = re.findall(op, content)
            total += len(matches)
            if matches:
                unique_set.add(op)
        
        return {'unique': len(unique_set), 'total': total}
    
    def _count_go_operands(self, content: str) -> Dict:
        """Count Go operands (identifiers, literals)"""
        # Simplified: count identifiers and literals
        identifiers = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', content)
        numbers = re.findall(r'\b\d+\b', content)
        strings = re.findall(r'"[^"]*"', content)
        
        all_operands = identifiers + numbers + strings
        unique_operands = set(all_operands)
        
        return {'unique': len(unique_operands), 'total': len(all_operands)}
    
    def _count_python_operators(self, content: str) -> Dict:
        """Count Python operators"""
        operators = [
            r'\+', r'-', r'\*', r'/', r'//', r'%', r'\*\*',
            r'==', r'!=', r'<', r'>', r'<=', r'>=',
            r'and', r'or', r'not', r'in', r'is',
            r'=', r'\.', r',', r':', r'\(', r'\)', r'\[', r'\]', r'\{', r'\}'
        ]
        
        total = 0
        unique_set = set()
        
        for op in operators:
            matches = re.findall(op, content)
            total += len(matches)
            if matches:
                unique_set.add(op)
        
        return {'unique': len(unique_set), 'total': total}
    
    def _count_python_operands(self, content: str) -> Dict:
        """Count Python operands"""
        identifiers = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', content)
        numbers = re.findall(r'\b\d+\.?\d*\b', content)
        strings = re.findall(r'["\']([^"\']*)["\']', content)
        
        all_operands = identifiers + numbers + strings
        unique_operands = set(all_operands)
        
        return {'unique': len(unique_operands), 'total': len(all_operands)}
    
    def _calculate_cyclomatic_complexity(self, content: str, file_path: str) -> Dict:
        """
        Calculate cyclomatic complexity:
        - Counts decision points (if, for, while, case, &&, ||)
        - Higher = harder to test
        """
        extension = Path(file_path).suffix
        
        # Decision keywords
        if extension == '.go':
            patterns = [r'\bif\b', r'\bfor\b', r'\bcase\b', r'\bswitch\b', r'&&', r'\|\|']
        elif extension == '.py':
            patterns = [r'\bif\b', r'\belif\b', r'\bfor\b', r'\bwhile\b', r'\band\b', r'\bor\b']
        else:
            patterns = [r'\bif\b', r'\bfor\b', r'\bwhile\b', r'\bcase\b']
        
        total_decisions = 0
        for pattern in patterns:
            total_decisions += len(re.findall(pattern, content))
        
        # Approximate complexity (simplified McCabe)
        # Real implementation would parse AST
        complexity = total_decisions + 1
        
        # Estimate per-function complexity (very rough)
        func_count = len(re.findall(r'\bfunc\b', content)) or 1
        avg_complexity = complexity / func_count
        
        return {
            "total_complexity": complexity,
            "avg_complexity": round(avg_complexity, 2),
            "max_complexity": complexity,  # Simplified: assume worst case
            "decision_points": total_decisions
        }
    
    def _check_test_coverage(self, file_path: str, test_pattern: str) -> Dict:
        """Check if file has corresponding test file"""
        path = Path(file_path)
        
        # Common test patterns
        test_patterns = [
            path.parent / f"{path.stem}_test{path.suffix}",
            path.parent / f"test_{path.stem}{path.suffix}",
            path.parent / "tests" / f"{path.stem}_test{path.suffix}",
            path.parent / "tests" / f"test_{path.stem}{path.suffix}",
        ]
        
        has_tests = any(p.exists() for p in test_patterns)
        
        return {
            "has_tests": has_tests,
            "possible_test_files": [str(p) for p in test_patterns if p.exists()]
        }
    
    def _calculate_impact_score(self, scores: Dict) -> float:
        """
        Calculate composite refactoring impact score (0-100).
        Higher = more benefit from refactoring.
        """
        weights = {
            "comprehension_difficulty": 0.4,  # 40% - hardest to understand
            "testability_score": 0.4,          # 40% - hardest to test
            "test_gap_score": 0.2              # 20% - missing tests
        }
        
        total_score = 0
        for metric, weight in weights.items():
            if metric in scores:
                total_score += scores[metric] * weight
        
        return round(total_score, 2)
    
    def _get_priority_level(self, impact_score: float) -> str:
        """Convert impact score to priority level"""
        if impact_score >= 75:
            return "CRITICAL"
        elif impact_score >= 50:
            return "HIGH"
        elif impact_score >= 25:
            return "MEDIUM"
        else:
            return "LOW"


if __name__ == "__main__":
    from plugin_system import registry
    import sys
    import json
    
    if len(sys.argv) < 2:
        print("Usage: python code_quality_scorer.py <file1> [file2] ...")
        sys.exit(1)
    
    files = sys.argv[1:]
    
    result = registry.run(
        "code-quality-scorer",
        files=files,
        complexity_threshold=25
    )
    
    if result.success:
        data = result.data
        print(f"\n📊 CODE QUALITY SCORING")
        print(f"Files analyzed: {data['total_files_analyzed']}\n")
        
        print("🎯 Top Refactoring Candidates:\n")
        for i, file_data in enumerate(data['top_candidates'], 1):
            print(f"{i}. {file_data['file']}")
            print(f"   Priority: {file_data['priority']}")
            print(f"   Impact Score: {file_data['refactoring_impact_score']}/100")
            
            if 'halstead' in file_data:
                print(f"   Halstead Difficulty: {file_data['halstead']['difficulty']}")
            
            if 'complexity' in file_data:
                print(f"   Cyclomatic Complexity: {file_data['complexity']['max_complexity']}")
            
            if 'test_coverage' in file_data:
                has_tests = "✅" if file_data['test_coverage']['has_tests'] else "❌"
                print(f"   Has Tests: {has_tests}")
            
            print()
    else:
        print(f"❌ Error: {result.errors}")
