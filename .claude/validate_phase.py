#!/usr/bin/env python3
"""
Development Phase Validator - Quality gates for each development phase.

Usage: python validate_phase.py <phase_number|all>
Phases: 1=Requirements, 2=Architecture, 3=Implementation, 4=Testing, 5=CodeReview, 6=Documentation, 7=Release
"""

import subprocess
import sys
import os
from pathlib import Path
from typing import List, Tuple


class PhaseValidator:
    def __init__(self):
        self.repo_root = Path(__file__).parent.parent
        self.results = []

    def run_cmd(self, cmd: List[str], cwd: Path = None) -> Tuple[int, str, str]:
        """Run command and return (exit_code, stdout, stderr)."""
        result = subprocess.run(cmd, cwd=cwd or self.repo_root, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr

    def check(self, name: str, condition: bool, details: str = "") -> bool:
        """Record a check result."""
        status = "PASS" if condition else "FAIL"
        self.results.append((name, status, details))
        icon = "✅" if condition else "❌"
        print(f"  {icon} {name}: {status}")
        if details:
            print(f"      {details}")
        return condition

    def phase_1_requirements(self) -> bool:
        """Phase 1: Requirements - Verifica se requisitos estão claros e aprovados."""
        print("\n📋 Phase 1: Requirements Validation")
        all_pass = True

        # Check if AGENTS.md exists (regras do projeto)
        agents_path = self.repo_root / ".claude" / "AGENTS.md"
        all_pass &= self.check("AGENTS.md exists", agents_path.exists())

        # Check if context.md has current phase defined
        context_path = self.repo_root / ".claude" / "context.md"
        context_ok = context_path.exists()
        if context_ok:
            content = context_path.read_text()
            context_ok = "Phase 1" in content or "Phase 2" in content
        all_pass &= self.check("Context.md tracks current phase", context_ok)

        return all_pass

    def phase_2_architecture(self) -> bool:
        """Phase 2: Architecture - Valida estrutura hexagonal."""
        print("\n🏗️ Phase 2: Architecture Validation")
        all_pass = True

        # Check hexagonal structure
        required_dirs = [
            "pathmanager/domain",
            "pathmanager/domain/ports",
            "pathmanager/domain/services",
            "pathmanager/adapters",
            "pathmanager/application",
            "pathmanager/utils",
        ]

        for d in required_dirs:
            path = self.repo_root / d
            all_pass &= self.check(f"Dir exists: {d}", path.exists(), f"Missing: {path}")

        # Check no winreg in domain
        domain_path = self.repo_root / "pathmanager" / "domain"
        if domain_path.exists():
            domain_files = list(domain_path.rglob("*.py"))
            no_winreg = all("winreg" not in f.read_text(encoding='utf-8', errors='ignore') for f in domain_files if f.is_file())
            all_pass &= self.check("Domain pure (no winreg)", no_winreg, "Found winreg import in domain")

            # Check no ctypes in domain
            no_ctypes = all("ctypes" not in f.read_text(encoding='utf-8', errors='ignore') for f in domain_files if f.is_file())
            all_pass &= self.check("Domain pure (no ctypes)", no_ctypes, "Found ctypes import in domain")
        else:
            all_pass &= self.check("Domain pure (no winreg)", True, "Domain dir not yet created (incremental migration)")
            all_pass &= self.check("Domain pure (no ctypes)", True, "Domain dir not yet created (incremental migration)")

        return all_pass

    def phase_3_implementation(self) -> bool:
        """Phase 3: Implementation - Verifica se feature está completa."""
        print("\n⚙️ Phase 3: Implementation Validation")
        all_pass = True

        # Check CLI has all Phase 1 commands
        cli_path = self.repo_root / "pathmanager" / "cli.py"
        cli_content = cli_path.read_text() if cli_path.exists() else ""
        required_commands = ["contains", "check", "duplicates", "sort", "clear"]
        for cmd in required_commands:
            all_pass &= self.check(f"CLI command: {cmd}", cmd in cli_content)

        # Check path_manager has all methods
        pm_path = self.repo_root / "pathmanager" / "path_manager.py"
        pm_content = pm_path.read_text() if pm_path.exists() else ""
        required_methods = ["contains_path", "check_path", "find_duplicates", "sort_path", "clear_path"]
        for method in required_methods:
            all_pass &= self.check(f"Method: {method}", method in pm_content)

        return all_pass

    def phase_4_testing(self) -> bool:
        """Phase 4: Testing - Executa testes e verifica cobertura."""
        print("\n🧪 Phase 4: Testing Validation")
        all_pass = True

        # Run pytest
        code, stdout, stderr = self.run_cmd([
            sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"
        ])

        tests_passed = code == 0
        all_pass &= self.check("Unit tests passing", tests_passed, f"Exit code: {code}")
        if not tests_passed:
            print(f"      stdout: {stdout[-500:]}")
            print(f"      stderr: {stderr[-500:]}")

        # Count tests
        if "passed" in stdout:
            import re
            match = re.search(r"(\d+) passed", stdout)
            if match:
                count = int(match.group(1))
                all_pass &= self.check("Test count >= 30", count >= 30, f"Found {count} tests")

        return all_pass

    def phase_5_code_review(self) -> bool:
        """Phase 5: Code Review - Verifica quality, security, testing, docs."""
        print("\n👁️ Phase 5: Code Review Validation")
        all_pass = True

        # Check for basic code quality (no TODO/FIXME in production)
        py_files = list(self.repo_root.glob("pathmanager/**/*.py"))
        py_files = [f for f in py_files if "test" not in str(f)]

        has_todo = any("TODO" in f.read_text() or "FIXME" in f.read_text() for f in py_files)
        all_pass &= self.check("No TODO/FIXME in production", not has_todo)

        # Check type hints in public methods
        # Simple check: functions should have return type annotations
        # This is a basic check
        all_pass &= self.check("Code review placeholder", True, "Run: /code-review quality|security|testing|docs")

        return all_pass

    def phase_6_documentation(self) -> bool:
        """Phase 6: Documentation - Verifica se docs estão sincronizadas."""
        print("\n📚 Phase 6: Documentation Validation")
        all_pass = True

        # Check README.md exists and has commands
        readme = self.repo_root / "README.md"
        all_pass &= self.check("README.md exists", readme.exists())

        if readme.exists():
            try:
                content = readme.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                content = readme.read_text(encoding='cp1252')
            required_sections = ["contains", "check", "duplicates", "sort", "clear"]
            for cmd in required_sections:
                all_pass &= self.check(f"README documents: {cmd}", f"pathmanager {cmd}" in content or f"`{cmd}`" in content)

        # Check CHANGELOG.md
        changelog = self.repo_root / "CHANGELOG.md"
        all_pass &= self.check("CHANGELOG.md exists", changelog.exists())

        # Check test_logs.md has recent tests
        test_logs = self.repo_root / ".claude" / "test_logs.md"
        all_pass &= self.check("test_logs.md exists", test_logs.exists())

        return all_pass

    def phase_7_release(self) -> bool:
        """Phase 7: Release - Verifica se pronto para release."""
        print("\n🚀 Phase 7: Release Validation")
        all_pass = True

        # Check pyproject.toml
        pyproject = self.repo_root / "pyproject.toml"
        all_pass &= self.check("pyproject.toml exists", pyproject.exists())

        # Check version
        if pyproject.exists():
            content = pyproject.read_text()
            has_version = "version" in content
            all_pass &= self.check("Version defined in pyproject.toml", has_version)

        # Check entry point
        if pyproject.exists():
            content = pyproject.read_text()
            has_entry = "pathmanager.cli:main" in content or "pathmanager = " in content
            all_pass &= self.check("CLI entry point configured", has_entry)

        return all_pass

    def run_phase(self, phase: int) -> bool:
        """Run validation for a specific phase."""
        phases = {
            1: self.phase_1_requirements,
            2: self.phase_2_architecture,
            3: self.phase_3_implementation,
            4: self.phase_4_testing,
            5: self.phase_5_code_review,
            6: self.phase_6_documentation,
            7: self.phase_7_release,
        }

        if phase not in phases:
            print(f"❌ Invalid phase: {phase}. Valid: 1-7")
            return False

        return phases[phase]()

    def run_all(self) -> bool:
        """Run all phases."""
        all_pass = True
        for phase in range(1, 8):
            all_pass &= self.run_phase(phase)
        return all_pass

    def print_summary(self):
        """Print summary report."""
        print("\n" + "=" * 50)
        print("VALIDATION SUMMARY")
        print("=" * 50)
        for name, status, details in self.results:
            icon = "✅" if status == "PASS" else "❌"
            print(f"  {icon} {name}: {status}")
            if details and status == "FAIL":
                print(f"      → {details}")

        passed = sum(1 for _, s, _ in self.results if s == "PASS")
        failed = sum(1 for _, s, _ in self.results if s == "FAIL")
        print(f"\nTotal: {passed} PASS, {failed} FAIL")

        if failed > 0:
            print("\n❌ VALIDATION FAILED - Fix issues before advancing")
            return False
        else:
            print("\n✅ ALL CHECKS PASSED - Ready to advance")
            return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_phase.py <phase_number|all>")
        print("Phases: 1=Requirements, 2=Architecture, 3=Implementation, 4=Testing, 5=CodeReview, 6=Documentation, 7=Release")
        sys.exit(1)

    validator = PhaseValidator()
    arg = sys.argv[1].lower()

    if arg == "all":
        success = validator.run_all()
    else:
        try:
            phase = int(arg)
            success = validator.run_phase(phase)
        except ValueError:
            print(f"Invalid argument: {arg}")
            sys.exit(1)

    validator.print_summary()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()