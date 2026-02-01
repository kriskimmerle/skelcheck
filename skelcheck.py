#!/opt/homebrew/bin/python3.12
"""
skelcheck - Python project packaging validator

Validates Python projects against modern packaging best practices (PEP 517/518/621).
Zero dependencies, stdlib only.
"""

import sys
import os
import argparse
import json
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum

# Require Python 3.11+ for tomllib
if sys.version_info < (3, 11):
    print("Error: skelcheck requires Python 3.11+ for tomllib support", file=sys.stderr)
    sys.exit(1)

import tomllib


class Severity(Enum):
    """Finding severity levels."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

    def __lt__(self, other):
        order = {Severity.INFO: 0, Severity.WARNING: 1, Severity.ERROR: 2}
        return order[self] < order[other]


@dataclass
class Rule:
    """Packaging validation rule."""
    id: str
    severity: Severity
    title: str
    description: str
    fix: str


@dataclass
class Finding:
    """Validation finding."""
    rule_id: str
    severity: Severity
    title: str
    description: str
    fix: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            'rule_id': self.rule_id,
            'severity': self.severity.value,
            'title': self.title,
            'description': self.description,
            'fix': self.fix
        }


# Define all validation rules
RULES = [
    Rule("SK001", Severity.ERROR, "Missing pyproject.toml",
         "Project has no pyproject.toml file",
         "Create a pyproject.toml file following PEP 621"),
    
    Rule("SK002", Severity.ERROR, "Missing build-system",
         "pyproject.toml lacks [build-system] table (PEP 518)",
         "Add [build-system] with requires and build-backend fields"),
    
    Rule("SK003", Severity.ERROR, "Missing project name",
         "[project] table missing 'name' field (PEP 621)",
         "Add 'name = \"your-package-name\"' under [project]"),
    
    Rule("SK004", Severity.ERROR, "Missing project version",
         "No 'version' field and no 'dynamic = [\"version\"]'",
         "Add 'version = \"0.1.0\"' under [project] or use dynamic versioning"),
    
    Rule("SK005", Severity.WARNING, "Missing description",
         "No 'description' field",
         "Add 'description = \"Brief package description\"' under [project]"),
    
    Rule("SK006", Severity.WARNING, "Missing license",
         "No 'license' field in pyproject.toml AND no LICENSE file",
         "Add 'license = {text = \"MIT\"}' or create a LICENSE file"),
    
    Rule("SK007", Severity.WARNING, "Missing requires-python",
         "No 'requires-python' field (users won't know compatibility)",
         "Add 'requires-python = \">=3.11\"' under [project]"),
    
    Rule("SK008", Severity.INFO, "Missing classifiers",
         "No 'classifiers' list (PyPI discoverability)",
         "Add 'classifiers' array with trove classifiers"),
    
    Rule("SK009", Severity.WARNING, "Missing README reference",
         "No 'readme' field pointing to README",
         "Add 'readme = \"README.md\"' under [project]"),
    
    Rule("SK010", Severity.INFO, "Missing authors",
         "No 'authors' field",
         "Add 'authors = [{name = \"Your Name\", email = \"you@example.com\"}]'"),
    
    Rule("SK011", Severity.INFO, "Missing repository URL",
         "No 'urls' table or missing repository/homepage URL",
         "Add [project.urls] with Repository or Homepage"),
    
    Rule("SK012", Severity.WARNING, "setup.py without pyproject.toml",
         "Legacy setup.py exists but no pyproject.toml (should migrate)",
         "Create pyproject.toml and migrate setup.py configuration"),
    
    Rule("SK013", Severity.INFO, "Both setup.py and pyproject.toml",
         "Both exist, potential confusion",
         "Consider removing setup.py if it's only for backwards compatibility"),
    
    Rule("SK014", Severity.WARNING, "Missing .gitignore",
         "No .gitignore file",
         "Create .gitignore with common Python patterns (__pycache__, *.pyc, etc.)"),
    
    Rule("SK015", Severity.INFO, "Missing tests directory",
         "No tests/ or test/ directory",
         "Create tests/ directory with test files"),
    
    Rule("SK016", Severity.WARNING, "Invalid classifiers",
         "Classifiers that don't match PyPI's trove classifier format",
         "Use valid trove classifiers from https://pypi.org/classifiers/"),
    
    Rule("SK017", Severity.INFO, "Missing entry points",
         "Package has a __main__.py or cli.py but no [project.scripts] entry point",
         "Add [project.scripts] with your CLI command"),
    
    Rule("SK018", Severity.INFO, "Stale setup.cfg",
         "setup.cfg exists alongside modern pyproject.toml (likely leftover)",
         "Migrate setup.cfg configuration to pyproject.toml and remove it"),
]

RULES_BY_ID = {rule.id: rule for rule in RULES}


class ProjectValidator:
    """Validates Python project packaging."""

    def __init__(self, project_dir: Path):
        self.project_dir = project_dir
        self.findings: List[Finding] = []
        self.pyproject_data: Optional[Dict] = None

    def validate(self, ignore_rules: List[str]) -> List[Finding]:
        """Run all validation checks."""
        # Check for pyproject.toml first
        pyproject_path = self.project_dir / "pyproject.toml"
        has_pyproject = pyproject_path.is_file()

        if not has_pyproject:
            self._add_finding("SK001")
        else:
            # Try to parse pyproject.toml
            try:
                with open(pyproject_path, "rb") as f:
                    self.pyproject_data = tomllib.load(f)
            except Exception as e:
                self._add_finding("SK001", f"pyproject.toml exists but failed to parse: {e}")
                return self.findings

            # Check pyproject.toml contents
            self._check_build_system()
            self._check_project_metadata()

        # Check file structure
        self._check_file_structure()

        # Filter out ignored rules
        self.findings = [f for f in self.findings if f.rule_id not in ignore_rules]

        return self.findings

    def _add_finding(self, rule_id: str, custom_desc: Optional[str] = None):
        """Add a finding based on rule ID."""
        rule = RULES_BY_ID[rule_id]
        self.findings.append(Finding(
            rule_id=rule.id,
            severity=rule.severity,
            title=rule.title,
            description=custom_desc or rule.description,
            fix=rule.fix
        ))

    def _check_build_system(self):
        """Check [build-system] table."""
        if "build-system" not in self.pyproject_data:
            self._add_finding("SK002")

    def _check_project_metadata(self):
        """Check [project] metadata."""
        if "project" not in self.pyproject_data:
            self._add_finding("SK003")
            self._add_finding("SK004")
            self._add_finding("SK005")
            self._add_finding("SK007")
            self._add_finding("SK009")
            return

        project = self.pyproject_data["project"]

        # SK003: name
        if "name" not in project:
            self._add_finding("SK003")

        # SK004: version
        dynamic = project.get("dynamic", [])
        if "version" not in project and "version" not in dynamic:
            self._add_finding("SK004")

        # SK005: description
        if "description" not in project:
            self._add_finding("SK005")

        # SK006: license (check both pyproject and LICENSE file)
        has_license_field = "license" in project
        has_license_file = self._has_license_file()
        if not has_license_field and not has_license_file:
            self._add_finding("SK006")

        # SK007: requires-python
        if "requires-python" not in project:
            self._add_finding("SK007")

        # SK008: classifiers
        if "classifiers" not in project:
            self._add_finding("SK008")
        else:
            # SK016: validate classifiers format
            classifiers = project.get("classifiers", [])
            invalid = [c for c in classifiers if not self._is_valid_classifier(c)]
            if invalid:
                self._add_finding("SK016", f"Invalid classifiers: {', '.join(invalid)}")

        # SK009: readme
        if "readme" not in project:
            self._add_finding("SK009")

        # SK010: authors
        if "authors" not in project and "maintainers" not in project:
            self._add_finding("SK010")

        # SK011: urls (repository/homepage)
        urls = project.get("urls", {})
        has_repo_url = any(k.lower() in ["repository", "homepage", "source"] for k in urls.keys())
        if not urls or not has_repo_url:
            self._add_finding("SK011")

        # SK017: entry points (check for __main__.py or cli.py without scripts)
        if self._has_cli_files() and "scripts" not in project:
            self._add_finding("SK017")

    def _check_file_structure(self):
        """Check project file structure."""
        # SK012 & SK013: setup.py checks
        has_setup_py = (self.project_dir / "setup.py").is_file()
        has_pyproject = (self.project_dir / "pyproject.toml").is_file()

        if has_setup_py and not has_pyproject:
            self._add_finding("SK012")
        elif has_setup_py and has_pyproject:
            self._add_finding("SK013")

        # SK014: .gitignore
        if not (self.project_dir / ".gitignore").is_file():
            self._add_finding("SK014")

        # SK015: tests directory
        if not (self.project_dir / "tests").is_dir() and not (self.project_dir / "test").is_dir():
            self._add_finding("SK015")

        # SK018: setup.cfg
        if (self.project_dir / "setup.cfg").is_file() and has_pyproject:
            self._add_finding("SK018")

    def _has_license_file(self) -> bool:
        """Check for LICENSE file variants."""
        license_names = ["LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING", "COPYING.txt"]
        return any((self.project_dir / name).is_file() for name in license_names)

    def _has_cli_files(self) -> bool:
        """Check for CLI entry point files."""
        # Look for __main__.py in common locations
        candidates = [
            self.project_dir / "__main__.py",
            self.project_dir / "src" / "__main__.py",
        ]
        
        # Also check for cli.py patterns
        for path in self.project_dir.rglob("*"):
            if path.is_file() and path.name in ["__main__.py", "cli.py", "main.py"]:
                return True
        
        return False

    def _is_valid_classifier(self, classifier: str) -> bool:
        """Basic validation of classifier format."""
        # Trove classifiers follow "Category :: Subcategory" pattern
        # This is a simple check - a full validator would check against the official list
        if " :: " not in classifier:
            return False
        parts = classifier.split(" :: ")
        return all(part.strip() for part in parts)


def calculate_grade(findings: List[Finding]) -> str:
    """Calculate overall packaging health grade (A-F)."""
    errors = sum(1 for f in findings if f.severity == Severity.ERROR)
    warnings = sum(1 for f in findings if f.severity == Severity.WARNING)
    infos = sum(1 for f in findings if f.severity == Severity.INFO)

    # Scoring system
    score = 100
    score -= errors * 20  # Each error: -20 points
    score -= warnings * 5  # Each warning: -5 points
    score -= infos * 2     # Each info: -2 points

    score = max(0, score)

    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"


def format_text_output(findings: List[Finding], grade: str, project_dir: Path) -> str:
    """Format findings as human-readable text."""
    output = []
    output.append(f"skelcheck - Python Packaging Validator")
    output.append(f"=" * 60)
    output.append(f"Project: {project_dir}")
    output.append(f"Overall Grade: {grade}")
    output.append("")

    if not findings:
        output.append("✓ No issues found! Your project follows packaging best practices.")
        return "\n".join(output)

    # Group by severity
    by_severity = {
        Severity.ERROR: [],
        Severity.WARNING: [],
        Severity.INFO: []
    }
    for finding in findings:
        by_severity[finding.severity].append(finding)

    # Display findings
    for severity in [Severity.ERROR, Severity.WARNING, Severity.INFO]:
        items = by_severity[severity]
        if not items:
            continue

        icon = "✗" if severity == Severity.ERROR else "⚠" if severity == Severity.WARNING else "ℹ"
        output.append(f"{icon} {severity.value.upper()} ({len(items)})")
        output.append("-" * 60)

        for finding in items:
            output.append(f"  [{finding.rule_id}] {finding.title}")
            output.append(f"  {finding.description}")
            output.append(f"  Fix: {finding.fix}")
            output.append("")

    # Summary
    output.append("=" * 60)
    output.append(f"Summary: {len(findings)} issue(s) found")
    errors = len(by_severity[Severity.ERROR])
    warnings = len(by_severity[Severity.WARNING])
    infos = len(by_severity[Severity.INFO])
    output.append(f"  Errors: {errors} | Warnings: {warnings} | Info: {infos}")

    return "\n".join(output)


def format_json_output(findings: List[Finding], grade: str, project_dir: Path) -> str:
    """Format findings as JSON."""
    output = {
        "project": str(project_dir),
        "grade": grade,
        "findings": [f.to_dict() for f in findings],
        "summary": {
            "total": len(findings),
            "errors": sum(1 for f in findings if f.severity == Severity.ERROR),
            "warnings": sum(1 for f in findings if f.severity == Severity.WARNING),
            "info": sum(1 for f in findings if f.severity == Severity.INFO)
        }
    }
    return json.dumps(output, indent=2)


def list_rules():
    """Print all available rules."""
    print("skelcheck - Available Rules")
    print("=" * 80)
    print()

    by_severity = {
        Severity.ERROR: [],
        Severity.WARNING: [],
        Severity.INFO: []
    }
    for rule in RULES:
        by_severity[rule.severity].append(rule)

    for severity in [Severity.ERROR, Severity.WARNING, Severity.INFO]:
        rules = by_severity[severity]
        print(f"{severity.value.upper()} ({len(rules)} rules)")
        print("-" * 80)
        for rule in rules:
            print(f"  {rule.id}: {rule.title}")
            print(f"  {rule.description}")
            print()
        print()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="skelcheck - Python project packaging validator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  skelcheck                    # Check current directory
  skelcheck /path/to/project   # Check specific project
  skelcheck --format json      # Output as JSON
  skelcheck --check            # Exit 1 if errors found (CI mode)
  skelcheck --list-rules       # Show all validation rules
        """
    )

    parser.add_argument(
        "project_dir",
        nargs="?",
        default=".",
        help="Project directory to validate (default: current directory)"
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)"
    )
    parser.add_argument(
        "--severity",
        choices=["info", "warning", "error"],
        help="Minimum severity to show"
    )
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        metavar="RULE_ID",
        help="Ignore specific rules (repeatable)"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 if any errors found (CI mode)"
    )
    parser.add_argument(
        "--list-rules",
        action="store_true",
        help="Show all available rules and exit"
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Only show errors"
    )

    args = parser.parse_args()

    # Handle --list-rules
    if args.list_rules:
        list_rules()
        sys.exit(0)

    # Resolve project directory
    project_dir = Path(args.project_dir).resolve()
    if not project_dir.is_dir():
        print(f"Error: {project_dir} is not a directory", file=sys.stderr)
        sys.exit(1)

    # Run validation
    validator = ProjectValidator(project_dir)
    findings = validator.validate(ignore_rules=args.ignore)

    # Apply severity filter
    if args.severity:
        min_severity = Severity(args.severity)
        findings = [f for f in findings if f.severity.value == min_severity.value or f.severity > min_severity]
    
    # Apply quiet mode (errors only)
    if args.quiet:
        findings = [f for f in findings if f.severity == Severity.ERROR]

    # Calculate grade
    grade = calculate_grade(findings)

    # Output results
    if args.format == "json":
        print(format_json_output(findings, grade, project_dir))
    else:
        print(format_text_output(findings, grade, project_dir))

    # Check mode: exit 1 if errors found
    if args.check:
        has_errors = any(f.severity == Severity.ERROR for f in findings)
        sys.exit(1 if has_errors else 0)


if __name__ == "__main__":
    main()
