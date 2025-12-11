# Maintainability Index (MI) Tool

## Overview

The `olaf-hotspotizer-mi.py` script computes the **Maintainability Index** for code files, providing a comprehensive metric that combines:
- **Cyclomatic Complexity** (code structure complexity)
- **Halstead Volume** (code volume/difficulty)
- **Lines of Code** (code size)

## Formula

```
MI = MAX(0, (171 - 5.2 * ln(Halstead Volume) - 0.23 * Cyclomatic Complexity - 16.2 * ln(LOC)) * 100 / 171)
```

## MI Score Interpretation

| MI Range | Category | Meaning |
|----------|----------|---------|
| 85-100 | Excellent | Highly maintainable code |
| 65-84 | Good | Moderately maintainable |
| 50-64 | Needs Attention | Difficult to maintain |
| 0-49 | Critical | Very difficult to maintain |

## Usage

### Basic Usage

```bash
cd /path/to/repo
python .olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer-mi.py \
    --repo-path . \
    --input-json .olaf/work/analysis/hotspots.json \
    --output-json .olaf/work/analysis/hotspots-mi.json
```

### Complete Workflow

```bash
# Step 1: Run basic hotspot analysis
python .olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer.py \
    --repo-path . \
    --months-back 6 \
    --top 20

# Step 2: Enrich with MI (runs cyclo + halstead automatically)
python .olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer-mi.py \
    --repo-path . \
    --input-json .olaf/work/analysis/hotspots.json \
    --output-json .olaf/work/analysis/hotspots-mi.json
```

## Output Format

The output JSON contains enriched hotspot data:

```json
[
  {
    "file": "src/config.js",
    "modifications": 45,
    "loc": 312,
    "conditional_count": 28,
    "conditional_density": 0.089,
    "risk_score": 125.43,
    "cyclomatic_complexity": 32,
    "halstead_volume": 1245.67,
    "maintainability_index": 42.3,
    "mi_category": "critical"
  }
]
```

## Integration with Refactoring Tools

The MI tool is automatically used by `refactor-hotspots` command when available:

```bash
python cli.py refactor-hotspots \
    --repo-path /path/to/repo \
    --top 5 \
    --auto-refactor
```

The tool will:
1. Compute MI **before** refactoring
2. Apply refactoring changes
3. Recompute MI **after** refactoring
4. Show MI improvement (higher is better!)

## Example Output

```
📊 METRICS COMPARISON:
┌─ File Count
│  Before: 1 file
│  After:  5 files (+4)
│
├─ 🌟 Maintainability Index (0-100, higher is better)
│  Before: 42.3
│  After:  68.5
│  Change: +26.2 (+61.9%) ✅
│
├─ Total Risk
│  Before: 125.43
│  After:  87.12
│  Change: -38.31 (-30.5%)
```

## Why MI is Better Than Individual Metrics

### Problems with Individual Metrics:
- **Risk Score alone**: Doesn't account for code quality, only change frequency
- **Cyclomatic Complexity alone**: Ignores code size and volume
- **LOC alone**: More code != more complexity

### MI Advantages:
- **Combines multiple dimensions** into single score
- **Industry standard** metric (used by Visual Studio, SonarQube)
- **Predictive**: Low MI correlates with higher defect rates
- **Actionable**: Clear interpretation (85-100 good, <50 critical)
- **Better for refactoring**: Shows true improvement when splitting files

## Dependencies

The MI tool automatically invokes:
- `olaf-hotspotizer-cyclo.py` - for cyclomatic complexity
- `olaf-hotspotizer-halstead.py` - for Halstead metrics

Both must be present in the same directory.

## References

- [Microsoft Maintainability Index Documentation](https://docs.microsoft.com/en-us/visualstudio/code-quality/code-metrics-values)
- Oman, P., & Hagemeister, J. (1992). "Metrics for assessing a software system's maintainability"
