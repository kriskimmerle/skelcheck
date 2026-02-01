# skelcheck

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**skelcheck** is a zero-dependency Python project packaging validator that checks your projects against modern packaging best practices (PEP 517/518/621).

## Features

- ✅ **Zero dependencies** - Pure Python stdlib (uses `tomllib` from Python 3.11+)
- ✅ **18 validation rules** covering PEP 517, 518, and 621
- ✅ **Smart grading** - Get an overall packaging health score (A-F)
- ✅ **Multiple output formats** - Human-readable text or JSON
- ✅ **CI/CD ready** - `--check` mode for continuous integration
- ✅ **Single file** - Easy to vendor or include in your tooling

## Installation

### Using pip
```bash
pip install skelcheck
```

### Standalone (no installation)
```bash
# Download and run directly
curl -O https://raw.githubusercontent.com/kriskimmerle/skelcheck/main/skelcheck.py
python3 skelcheck.py /path/to/your/project
```

## Quick Start

```bash
# Check current directory
skelcheck

# Check specific project
skelcheck /path/to/my/project

# JSON output for tooling integration
skelcheck --format json

# CI mode (exit 1 if errors found)
skelcheck --check

# Show all available rules
skelcheck --list-rules

# Only show errors (quiet mode)
skelcheck --quiet

# Ignore specific rules
skelcheck --ignore SK015 --ignore SK010
```

## Validation Rules

skelcheck implements 18 rules across three severity levels:

### Errors (must fix)
- **SK001**: Missing pyproject.toml
- **SK002**: Missing [build-system] table (PEP 518)
- **SK003**: Missing project name (PEP 621)
- **SK004**: Missing project version

### Warnings (should fix)
- **SK005**: Missing description
- **SK006**: Missing license
- **SK007**: Missing requires-python
- **SK009**: Missing README reference
- **SK012**: setup.py without pyproject.toml (legacy)
- **SK014**: Missing .gitignore
- **SK016**: Invalid classifiers

### Info (nice to have)
- **SK008**: Missing classifiers
- **SK010**: Missing authors
- **SK011**: Missing repository URL
- **SK013**: Both setup.py and pyproject.toml (potential confusion)
- **SK015**: Missing tests directory
- **SK017**: Missing entry points
- **SK018**: Stale setup.cfg

Run `skelcheck --list-rules` for the complete list with descriptions.

## Example Output

```
skelcheck - Python Packaging Validator
============================================================
Project: /Users/you/myproject
Overall Grade: B

⚠ WARNING (2)
------------------------------------------------------------
  [SK005] Missing description
  No 'description' field
  Fix: Add 'description = "Brief package description"' under [project]

  [SK014] Missing .gitignore
  No .gitignore file
  Fix: Create .gitignore with common Python patterns (__pycache__, *.pyc, etc.)

============================================================
Summary: 2 issue(s) found
  Errors: 0 | Warnings: 2 | Info: 0
```

## JSON Output

Use `--format json` for programmatic access:

```json
{
  "project": "/path/to/project",
  "grade": "B",
  "findings": [
    {
      "rule_id": "SK005",
      "severity": "warning",
      "title": "Missing description",
      "description": "No 'description' field",
      "fix": "Add 'description = \"Brief package description\"' under [project]"
    }
  ],
  "summary": {
    "total": 1,
    "errors": 0,
    "warnings": 1,
    "info": 0
  }
}
```

## Grading System

skelcheck assigns an overall grade based on findings:

- **A** (90-100): Excellent - follows all best practices
- **B** (80-89): Good - minor improvements suggested
- **C** (70-79): Fair - some important issues to address
- **D** (60-69): Poor - multiple critical issues
- **F** (<60): Failing - major packaging problems

Scoring:
- Each ERROR: -20 points
- Each WARNING: -5 points
- Each INFO: -2 points

## Use Cases

### Local Development
```bash
# Quick check before committing
skelcheck

# Focus on critical issues
skelcheck --severity error
```

### CI/CD Integration

**GitHub Actions**:
```yaml
- name: Validate packaging
  run: |
    python3 skelcheck.py --check
```

**Pre-commit hook**:
```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: skelcheck
        name: skelcheck
        entry: python3 skelcheck.py
        language: system
        pass_filenames: false
```

### Project Auditing
```bash
# Audit multiple projects
for proj in ~/projects/*; do
  echo "Checking $proj..."
  skelcheck "$proj" --format json > "${proj}/packaging-report.json"
done
```

## Requirements

- Python 3.11+ (for `tomllib` standard library support)
- No external dependencies

## Why skelcheck?

Modern Python packaging (PEP 517/518/621) is powerful but complex. skelcheck helps you:

1. **Catch issues early** - Before publishing to PyPI
2. **Learn best practices** - Each finding includes a fix suggestion
3. **Maintain quality** - Integrate into CI/CD pipelines
4. **Stay modern** - Validates against current PEPs, not legacy setuptools patterns

## Comparison with Other Tools

- **twine check**: Only validates built distributions
- **check-manifest**: Focuses on MANIFEST.in (legacy)
- **pyroma**: Checks PyPI metadata but requires package installation
- **skelcheck**: Validates modern pyproject.toml-based projects without installation

## Development

```bash
# Clone the repo
git clone https://github.com/kriskimmerle/skelcheck.git
cd skelcheck

# Test against examples
python3 skelcheck.py examples/good_project  # Should get A/B grade
python3 skelcheck.py examples/bad_project   # Should find many issues

# Test against skelcheck itself (dogfooding!)
python3 skelcheck.py .
```

## Contributing

Issues and pull requests welcome! This project follows:

- [PEP 517](https://peps.python.org/pep-0517/) - Build system
- [PEP 518](https://peps.python.org/pep-0518/) - Build dependencies
- [PEP 621](https://peps.python.org/pep-0621/) - Project metadata

## License

MIT License - see [LICENSE](LICENSE) file

## Credits

Created by [Kris Kimmerle](https://github.com/kriskimmerle)

Inspired by the Python packaging ecosystem's evolution toward declarative configuration and modern standards.

## See Also

- [Python Packaging User Guide](https://packaging.python.org/)
- [PyPA Specifications](https://packaging.python.org/specifications/)
- [PEP 621 - Project Metadata](https://peps.python.org/pep-0621/)
