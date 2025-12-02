#!/usr/bin/env python3
"""
Code Analyzer CLI - Modular Plugin System

Usage:
    python analyzer_cli.py impact <file> [--deps dependencies.json]
    python analyzer_cli.py test <file> [--deps dependencies.json]
    python analyzer_cli.py monolith <file>
    python analyzer_cli.py reverse-deps <file> [--deps dependencies.json] [--depth 3]
    python analyzer_cli.py package-analyzer <package> [--deps dependencies.json]
    python analyzer_cli.py explain-deps <file> [--deps dependencies.json]
    python analyzer_cli.py plan-refactoring <file>
    python analyzer_cli.py full <file> [--deps dependencies.json]
    python analyzer_cli.py list-plugins
"""

import sys
import os
from pathlib import Path
import json

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from plugin_system import registry

# Import plugins to register them
from plugins import (
    impact_analyzer, 
    test_runner, 
    monolith_detector,
    reverse_deps,
    package_analyzer,
    dependency_explainer,
    refactoring_planner
)


def print_header(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def print_section(title):
    print(f"\n{'─'*60}")
    print(f"  {title}")
    print(f"{'─'*60}")


def run_impact_analysis(target_file, dep_graph_path):
    """Run impact analysis on target file"""
    print_header("IMPACT ANALYSIS")
    
    result = registry.run(
        "impact-analyzer",
        target_file=target_file,
        dependency_graph_path=dep_graph_path
    )
    
    if not result.success:
        print(f"❌ Error: {', '.join(result.errors)}")
        return None
    
    data = result.data
    
    print(f"📝 Target File: {data['target_file']}")
    print(f"🎯 Impact Level: {data['impact_level'].upper()}")
    print(f"📊 Total Affected: {data['total_affected']} files")
    
    if data['direct_importers']:
        print_section(f"Direct Importers ({len(data['direct_importers'])})")
        for f in data['direct_importers'][:10]:
            print(f"  → {f}")
        if len(data['direct_importers']) > 10:
            print(f"  ... and {len(data['direct_importers']) - 10} more")
    
    if data['test_files']:
        print_section(f"Test Files ({len(data['test_files'])})")
        for f in data['test_files']:
            print(f"  🧪 {f}")
    
    if result.warnings:
        print_section("Warnings")
        for w in result.warnings:
            print(f"  {w}")
    
    return data


def run_test_analysis(affected_files, project_root="."):
    """Run test analysis on affected files"""
    print_header("TEST ANALYSIS")
    
    result = registry.run(
        "test-runner",
        affected_files=affected_files,
        project_root=project_root,
        run_tests=False,  # Don't actually run tests in demo
        generate_missing=True
    )
    
    if not result.success:
        print(f"❌ Error: {', '.join(result.errors)}")
        return None
    
    data = result.data
    
    print(f"📦 Language: {data['language']}")
    print(f"📄 Source Files: {len(data['source_files'])}")
    print(f"✅ Existing Tests: {len(data['existing_tests'])}")
    print(f"❌ Missing Tests: {len(data['missing_tests'])}")
    
    if data['existing_tests']:
        print_section("Existing Test Files")
        for f in data['existing_tests']:
            print(f"  ✓ {f}")
    
    if data['missing_tests']:
        print_section("Files Without Tests")
        for f in data['missing_tests']:
            print(f"  ⚠️  {f}")
    
    if data['generated_tests']:
        print_section("Generated Test Stubs")
        for gen in data['generated_tests']:
            print(f"  📝 {gen['test_file']}")
            print(f"     (for {gen['source_file']})")
    
    if result.warnings:
        print_section("Warnings")
        for w in result.warnings:
            print(f"  {w}")
    
    return data


def run_monolith_detection(target_file):
    """Run monolith detection on target file"""
    print_header("MONOLITH DETECTION")
    
    result = registry.run(
        "monolith-detector",
        target_file=target_file,
        max_lines=300,
        max_functions=15,
        max_dependencies=15
    )
    
    if not result.success:
        print(f"❌ Error: {', '.join(result.errors)}")
        return None
    
    data = result.data
    metrics = data['metrics']
    
    print(f"📝 File: {metrics['file']}")
    print(f"💻 Language: {metrics['language']}")
    print(f"🏗️  Is Monolith: {'YES' if data['is_monolith'] else 'NO'}")
    print(f"📊 Complexity Score: {metrics['complexity_score']}/100")
    print(f"⚡ Priority: {data['refactoring_priority'].upper()}")
    
    print_section("Metrics")
    print(f"  Lines (total): {metrics['total_lines']}")
    print(f"  Lines (code): {metrics['code_lines']}")
    print(f"  Functions: {len(metrics['functions'])}")
    print(f"  Classes: {len(metrics['classes'])}")
    print(f"  Imports: {metrics['imports']}")
    
    if metrics['functions']:
        print_section(f"Functions ({len(metrics['functions'])})")
        for func in metrics['functions'][:10]:
            print(f"  {func['name']} (line {func['line']})")
        if len(metrics['functions']) > 10:
            print(f"  ... and {len(metrics['functions']) - 10} more")
    
    if data['suggestions']:
        print_section(f"Refactoring Suggestions ({len(data['suggestions'])})")
        for i, sug in enumerate(data['suggestions'][:5], 1):
            print(f"\n  {i}. {sug['type'].upper()} [{sug['priority']}]")
            print(f"     Reason: {sug['reason']}")
            print(f"     Action: {sug['action']}")
            if 'functions' in sug:
                print(f"     Functions: {', '.join(sug['functions'][:5])}")
        if len(data['suggestions']) > 5:
            print(f"\n  ... and {len(data['suggestions']) - 5} more suggestions")
    
    if result.warnings:
        print_section("Warnings")
        for w in result.warnings:
            print(f"  {w}")
    
    return data


def run_full_analysis(target_file, dep_graph_path, project_root="."):
    """Run all analyses in sequence"""
    print_header("FULL CODE ANALYSIS")
    print(f"Target: {target_file}\n")
    
    # 1. Monolith detection
    monolith_result = run_monolith_detection(target_file)
    
    # 2. Impact analysis
    impact_result = run_impact_analysis(target_file, dep_graph_path)
    
    if impact_result:
        # 3. Test analysis on affected files
        all_affected = (
            [impact_result['target_file']] +
            impact_result['direct_importers'][:10]  # Limit for demo
        )
        test_result = run_test_analysis(all_affected, project_root)
    
    # Summary
    print_header("ANALYSIS SUMMARY")
    
    if monolith_result:
        print(f"🏗️  Monolith Risk: {monolith_result['refactoring_priority'].upper()}")
        print(f"    Complexity: {monolith_result['metrics']['complexity_score']}/100")
    
    if impact_result:
        print(f"\n🎯 Impact: {impact_result['impact_level'].upper()}")
        print(f"    Affected Files: {impact_result['total_affected']}")
    
    if test_result:
        print(f"\n🧪 Test Coverage:")
        print(f"    Existing: {len(test_result['existing_tests'])}")
        print(f"    Missing: {len(test_result['missing_tests'])}")
    
    print("\n" + "="*60)


def run_reverse_deps(target_file, dep_graph_path, depth=3):
    """Run reverse dependency analysis"""
    print_header("REVERSE DEPENDENCY ANALYSIS")
    
    result = registry.run(
        "reverse-deps",
        target=target_file,  # Plugin expects 'target', not 'target_file'
        dependency_graph_path=dep_graph_path,
        max_depth=depth,
        include_transitive=True,
        show_paths=True
    )
    
    if not result.success:
        print(f"❌ Error: {', '.join(result.errors)}")
        return None
    
    data = result.data
    
    print(f"📝 Target: {data['target']}")
    print(f"🎯 Impact Level: {data['impact_level'].upper()}")
    print(f"📊 Coupling Score: {data['coupling_score']}/100")
    
    if data['direct_dependents']:
        print_section(f"Direct Dependents ({len(data['direct_dependents'])})")
        for f in data['direct_dependents'][:10]:
            print(f"  ← {f}")
        if len(data['direct_dependents']) > 10:
            print(f"  ... and {len(data['direct_dependents']) - 10} more")
    
    if data['transitive_dependents']:
        print_section(f"Transitive Dependents ({len(data['transitive_dependents'])})")
        for f in data['transitive_dependents'][:10]:
            print(f"  ⇐ {f}")
        if len(data['transitive_dependents']) > 10:
            print(f"  ... and {len(data['transitive_dependents']) - 10} more")
    
    if data['dependency_paths']:
        print_section(f"Dependency Paths (showing {min(3, len(data['dependency_paths']))})")
        for file_path, paths in list(data['dependency_paths'].items())[:3]:
            print(f"\n  {file_path}:")
            for path in paths[:2]:
                print(f"    → {' → '.join(path)}")
    
    if result.warnings:
        print_section("Warnings")
        for w in result.warnings:
            print(f"  {w}")
    
    return data


def run_package_analysis(package_name, dep_graph_path):
    """Run package-level coupling analysis"""
    print_header("PACKAGE ANALYSIS")
    
    result = registry.run(
        "package-analyzer",
        package_name=package_name,
        dependency_graph_path=dep_graph_path
    )
    
    if not result.success:
        print(f"❌ Error: {', '.join(result.errors)}")
        return None
    
    data = result.data
    metrics = data['metrics']
    
    print(f"📦 Package: {data['package']}")
    print(f"📊 Files: {data['file_count']}")
    print(f"📈 Coupling Score: {metrics['coupling_score']}/100")
    print(f"🎯 Instability: {metrics['instability']:.2f}")
    print(f"📝 Stability: {metrics['stability_assessment']}")
    
    print_section("Coupling Metrics")
    print(f"  Ca (Afferent): {metrics['afferent_coupling']} files import from this package")
    print(f"  Ce (Efferent): This package imports from {metrics['efferent_coupling']} other packages")
    print(f"  Fan Ratio: {metrics['fan_ratio']:.2f}")
    
    if data['package_rankings']:
        print_section("Package Rankings")
        for i, rank in enumerate(data['package_rankings'][:5], 1):
            print(f"  {i}. {rank['package']}")
            print(f"     Dependents: {rank['dependents']}, Files: {rank['files']}")
    
    if data['suggestions']:
        print_section(f"Refactoring Suggestions ({len(data['suggestions'])})")
        for i, sug in enumerate(data['suggestions'], 1):
            print(f"\n  {i}. {sug['type'].upper()}")
            print(f"     Priority: {sug['priority']}")
            print(f"     Issue: {sug['issue']}")
            print(f"     Recommendation: {sug['recommendation']}")
    
    if result.warnings:
        print_section("Warnings")
        for w in result.warnings:
            print(f"  {w}")
    
    return data


def run_dependency_explanation(target_file, dep_graph_path):
    """Run educational dependency explanation"""
    print_header("DEPENDENCY EXPLANATION")
    
    result = registry.run(
        "explain-deps",
        target_file=target_file,
        dependency_graph_path=dep_graph_path,
        explain_purpose=True,
        assess_risk=True,
        show_alternatives=False
    )
    
    if not result.success:
        print(f"❌ Error: {', '.join(result.errors)}")
        return None
    
    data = result.data
    
    print(f"📝 File: {data['file']}")
    print(f"📊 Total Dependencies: {data['total_dependencies']}")
    
    if data['internal_dependencies']:
        print_section(f"Internal Dependencies ({data['internal_count']})")
        for dep in data['internal_dependencies'][:5]:
            print(f"\n  ✓ {dep['dependency']}")
            print(f"    Category: {dep['category']}")
            if 'purpose' in dep:
                print(f"    Purpose: {dep['purpose']}")
            if 'risk_assessment' in dep:
                print(f"    Risk: {dep['risk_assessment']}")
        if data['internal_count'] > 5:
            print(f"\n  ... and {data['internal_count'] - 5} more")
    
    if data['external_dependencies']:
        print_section(f"External Dependencies ({data['external_count']})")
        for dep in data['external_dependencies'][:5]:
            print(f"\n  → {dep['dependency']}")
            print(f"    Category: {dep['category']}")
            if 'purpose' in dep:
                print(f"    Purpose: {dep['purpose']}")
            if 'risk_assessment' in dep:
                print(f"    Risk: {dep['risk_assessment']}")
        if data['external_count'] > 5:
            print(f"\n  ... and {data['external_count'] - 5} more")
    
    if data['assessment']:
        print_section("Overall Assessment")
        assessment = data['assessment']
        print(f"  Health: {assessment['health']}")
        print(f"  Comment: {assessment['comment']}")
        print(f"  Balance: {assessment['balance']}")
        print(f"  Internal: {assessment['internal_ratio']}%")
        print(f"  External: {assessment['external_ratio']}%")
    
    if data.get('alternatives'):
        print_section("Alternative Approaches")
        for alt in data['alternatives']:
            print(f"\n  Issue: {alt['issue']}")
            print(f"  Alternative: {alt['alternative']}")
            print(f"  Benefit: {alt['benefit']}")
    
    return data


def run_refactoring_plan(target_file):
    """Generate refactoring plan for monolithic file"""
    print_header("REFACTORING PLAN")
    
    result = registry.run(
        "refactoring-planner",
        target_file=target_file
    )
    
    if not result.success:
        print(f"❌ Error: {', '.join(result.errors)}")
        return None
    
    data = result.data
    
    print(f"📝 File: {data['file']}")
    print(f"🔧 Total Functions: {data['total_functions']}")
    
    # Show function groups
    if data['groups']:
        print_section(f"Function Groups ({len(data['groups'])})")
        for group_name, functions in data['groups'].items():
            print(f"\n  📦 {group_name} ({len(functions)} functions)")
            for func in functions[:5]:
                print(f"     • {func}")
            if len(functions) > 5:
                print(f"     ... and {len(functions) - 5} more")
    
    # Show extraction order
    if data['extraction_order']:
        print_section("Suggested Extraction Order")
        for i, item in enumerate(data['extraction_order'], 1):
            coupling_indicator = "🟢" if item['coupling'] < 3 else "🟡" if item['coupling'] < 6 else "🔴"
            print(f"\n  {i}. {item['group']} {coupling_indicator}")
            print(f"     Coupling: {item['coupling']} internal calls")
            print(f"     Recommendation: {item['recommendation']}")
    
    # Show call graph summary
    if data['call_graph']:
        call_count = sum(len(calls) for calls in data['call_graph'].values())
        print_section(f"Call Graph ({call_count} internal calls)")
        # Show top callers
        top_callers = sorted(
            data['call_graph'].items(), 
            key=lambda x: len(x[1]), 
            reverse=True
        )[:5]
        for caller, callees in top_callers:
            print(f"  {caller} → {len(callees)} calls")
            for callee in callees[:3]:
                print(f"     • {callee}")
            if len(callees) > 3:
                print(f"     ... and {len(callees) - 3} more")
    
    # Show shared dependencies
    if data['shared_dependencies']:
        print_section("Shared Dependencies")
        for dep, count in list(data['shared_dependencies'].items())[:10]:
            print(f"  {dep}: used by {count} functions")
    
    if result.warnings:
        print_section("Warnings")
        for w in result.warnings:
            print(f"  {w}")
    
    return data


def list_plugins():
    """List all available plugins"""
    print_header("AVAILABLE PLUGINS")
    
    plugins = registry.list_plugins()
    
    for i, plugin in enumerate(plugins, 1):
        print(f"{i}. {plugin['name']}")
        print(f"   {plugin['description']}")
        print(f"   Required: {', '.join(plugin['required_params'])}")
        if plugin['optional_params']:
            print(f"   Optional: {', '.join(plugin['optional_params'])}")
        print()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "list-plugins":
        list_plugins()
    
    elif command == "impact":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py impact <file> [--deps dependencies.json]")
            sys.exit(1)
        
        target_file = sys.argv[2]
        dep_graph = "dependencies.json"
        
        if "--deps" in sys.argv:
            dep_graph = sys.argv[sys.argv.index("--deps") + 1]
        
        run_impact_analysis(target_file, dep_graph)
    
    elif command == "test":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py test <file> [--deps dependencies.json]")
            sys.exit(1)
        
        target_file = sys.argv[2]
        dep_graph = "dependencies.json"
        
        if "--deps" in sys.argv:
            dep_graph = sys.argv[sys.argv.index("--deps") + 1]
        
        # Get affected files first
        result = registry.run(
            "impact-analyzer",
            target_file=target_file,
            dependency_graph_path=dep_graph
        )
        
        if result.success:
            all_affected = [result.data['target_file']] + result.data['direct_importers'][:10]
            run_test_analysis(all_affected)
    
    elif command == "monolith":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py monolith <file>")
            sys.exit(1)
        
        target_file = sys.argv[2]
        run_monolith_detection(target_file)
    
    elif command == "reverse-deps":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py reverse-deps <file> [--deps dependencies.json] [--depth 3]")
            sys.exit(1)
        
        target_file = sys.argv[2]
        dep_graph = "dependencies.json"
        depth = 3
        
        if "--deps" in sys.argv:
            dep_graph = sys.argv[sys.argv.index("--deps") + 1]
        if "--depth" in sys.argv:
            depth = int(sys.argv[sys.argv.index("--depth") + 1])
        
        run_reverse_deps(target_file, dep_graph, depth)
    
    elif command == "package-analyzer":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py package-analyzer <package> [--deps dependencies.json]")
            sys.exit(1)
        
        package = sys.argv[2]
        dep_graph = "dependencies.json"
        
        if "--deps" in sys.argv:
            dep_graph = sys.argv[sys.argv.index("--deps") + 1]
        
        run_package_analysis(package, dep_graph)
    
    elif command == "explain-deps":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py explain-deps <file> [--deps dependencies.json]")
            sys.exit(1)
        
        target_file = sys.argv[2]
        dep_graph = "dependencies.json"
        
        if "--deps" in sys.argv:
            dep_graph = sys.argv[sys.argv.index("--deps") + 1]
        
        run_dependency_explanation(target_file, dep_graph)
    
    elif command == "plan-refactoring":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py plan-refactoring <file>")
            sys.exit(1)
        
        target_file = sys.argv[2]
        run_refactoring_plan(target_file)
    
    elif command == "full":
        if len(sys.argv) < 3:
            print("Usage: python analyzer_cli.py full <file> [--deps dependencies.json]")
            sys.exit(1)
        
        target_file = sys.argv[2]
        dep_graph = "dependencies.json"
        
        if "--deps" in sys.argv:
            dep_graph = sys.argv[sys.argv.index("--deps") + 1]
        
        run_full_analysis(target_file, dep_graph)
    
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
