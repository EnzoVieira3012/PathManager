"""Rich-based UI module for PathManager CLI.

Vendorable, zero-config Rich interface with Aurora theme.
Respects NO_COLOR, FORCE_COLOR, TERM=dumb, and --color flag.
"""

import sys
import os
from typing import Optional, List, Any
from dataclasses import dataclass

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Confirm
from rich.text import Text
from rich.theme import Theme


# Aurora theme colors
AURORA_THEME = Theme({
    "info": "cyan",
    "success": "green",
    "warning": "yellow",
    "error": "red bold",
    "dim": "bright_black",
    "path.valid": "green",
    "path.missing": "red",
    "path.duplicate": "yellow",
    "header": "bold cyan",
    "banner.title": "bold magenta",
    "banner.subtitle": "bright_black",
    "table.header": "bold cyan",
    "table.row": "white",
    "prompt": "cyan",
    "json": "bright_black",
})


@dataclass
class ColorConfig:
    """Color configuration for the UI."""
    enabled: bool = True
    force: bool = False


def detect_color_support(color_config: Optional[ColorConfig] = None) -> bool:
    """Detect if color output should be enabled.

    Priority:
    1. --color=always -> True
    2. --color=never -> False
    3. NO_COLOR env var -> False
    4. FORCE_COLOR env var -> True
    5. TERM=dumb -> False
    6. stdout.isatty() -> True
    7. Default -> False (safe for CI)
    """
    # Check explicit flags first
    if color_config:
        if color_config.force:
            return True
        if not color_config.enabled:
            return False

    # Check environment variables
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    if os.environ.get("TERM") == "dumb":
        return False

    # Check TTY
    return sys.stdout.isatty()


class UI:
    """Main UI class providing Rich-based console output."""

    def __init__(self, color: Optional[bool] = None, force_color: bool = False):
        """Initialize UI with color configuration.

        Args:
            color: None=auto, True=always, False=never
            force_color: Force color even in non-TTY (legacy)
        """
        self.color_config = ColorConfig(
            enabled=color if color is not None else True,
            force=force_color
        )
        self._use_color = detect_color_support(self.color_config)
        theme = AURORA_THEME if self._use_color else None
        self._console = Console(
            theme=theme,
            color_system="truecolor" if self._use_color else None,
            force_terminal=self._use_color,
            legacy_windows=False,
        )
        self._stderr_console = Console(
            theme=theme,
            color_system="truecolor" if self._use_color else None,
            force_terminal=self._use_color,
            legacy_windows=False,
            stderr=True,
        )

    @property
    def console(self) -> Console:
        """Get stdout console (for JSON/output data)."""
        return self._console

    @property
    def stderr_console(self) -> Console:
        """Get stderr console (for visual messages)."""
        return self._stderr_console

    def print_json(self, data: Any) -> None:
        """Print JSON to stdout (clean, no styling)."""
        import json
        self._console.print(json.dumps(data, indent=2))

    def print_banner(self, title: str = "PathManager", subtitle: str = "Windows PATH Environment Manager") -> None:
        """Print application banner."""
        banner_text = Text()
        banner_text.append(title + "\n", style="banner.title")
        banner_text.append(subtitle, style="banner.subtitle")
        panel = Panel(banner_text, border_style="magenta", padding=(0, 2))
        self._stderr_console.print(panel)

    def print_info(self, message: str) -> None:
        """Print info message to stderr."""
        if self._use_color:
            self._stderr_console.print(f"[info]ℹ[/info] {message}")
        else:
            self._stderr_console.print(f"[INFO] {message}")

    def print_success(self, message: str) -> None:
        """Print success message to stderr."""
        if self._use_color:
            self._stderr_console.print(f"[success]✓[/success] {message}")
        else:
            self._stderr_console.print(f"[OK] {message}")

    def print_warning(self, message: str) -> None:
        """Print warning message to stderr."""
        if self._use_color:
            self._stderr_console.print(f"[warning]⚠[/warning] {message}")
        else:
            self._stderr_console.print(f"[WARN] {message}")

    def print_error(self, message: str) -> None:
        """Print error message to stderr."""
        if self._use_color:
            self._stderr_console.print(f"[error]✗[/error] {message}")
        else:
            self._stderr_console.print(f"[ERROR] {message}")

    def print_path_list(self, scope: str, paths: List[str]) -> None:
        """Print PATH entries as a styled table."""
        if not paths:
            self._stderr_console.print(f"No entries in {scope} PATH")
            return

        if self._use_color:
            table = Table(show_header=True, header_style="table.header", border_style="dim")
            table.add_column("#", style="dim", width=4, justify="right")
            table.add_column("Status", width=10, justify="center")
            table.add_column("Path", style="table.row", overflow="fold")

            for i, path in enumerate(paths, 1):
                from pathlib import Path
                exists = Path(path).exists()
                status = "[path.valid]✓ OK[/path.valid]" if exists else "[path.missing]✗ MISSING[/path.missing]"
                table.add_row(str(i), status, path)

            self._stderr_console.print(f"[{scope.capitalize()}] PATH entries ({len(paths)}):")
            self._stderr_console.print(table)
        else:
            # No-color mode: plain text output
            self._stderr_console.print(f"{scope.capitalize()} PATH entries ({len(paths)}):")
            for i, path in enumerate(paths, 1):
                from pathlib import Path
                exists = Path(path).exists()
                status = "[OK]" if exists else "[MISSING]"
                self._stderr_console.print(f"  {i:3d}. [{status}] {path}")

    def print_check_result(self, scope: str, paths: List[str]) -> int:
        """Print PATH validation results. Returns exit code."""
        if not paths:
            self._stderr_console.print(f"No entries in {scope} PATH")
            return 0

        if self._use_color:
            table = Table(show_header=True, header_style="table.header", border_style="dim")
            table.add_column("#", style="dim", width=4, justify="right")
            table.add_column("Status", width=10, justify="center")
            table.add_column("Path", style="table.row", overflow="fold")

            missing_count = 0
            for i, path in enumerate(paths, 1):
                from pathlib import Path
                exists = Path(path).exists()
                if not exists:
                    missing_count += 1
                status = "[path.valid]✓ OK[/path.valid]" if exists else "[path.missing]✗ MISSING[/path.missing]"
                table.add_row(str(i), status, path)

            self._stderr_console.print(f"[{scope.capitalize()}] PATH validation:")
            self._stderr_console.print(table)

            valid_count = len(paths) - missing_count
            self._stderr_console.print(
                f"\nSummary: {len(paths)} total, "
                f"[path.missing]{missing_count} missing[/path.missing], "
                f"[path.valid]{valid_count} valid[/path.valid]"
            )
        else:
            # No-color mode
            self._stderr_console.print(f"{scope.capitalize()} PATH validation:")
            missing_count = 0
            for i, path in enumerate(paths, 1):
                from pathlib import Path
                exists = Path(path).exists()
                if not exists:
                    missing_count += 1
                status = "[OK]" if exists else "[MISSING]"
                self._stderr_console.print(f"  {i:3d}. [{status}] {path}")

            valid_count = len(paths) - missing_count
            self._stderr_console.print(
                f"\nSummary: {len(paths)} total, {missing_count} missing, {valid_count} valid"
            )
        return 1 if missing_count > 0 else 0

    def print_duplicates(self, scope: str, duplicates: dict) -> int:
        """Print duplicate PATH entries. Returns exit code."""
        if not duplicates:
            self._stderr_console.print(f"No duplicates found in {scope} PATH")
            return 0

        if self._use_color:
            self._stderr_console.print(f"[warning]Duplicates in {scope} PATH:[/warning]")

            for norm, indices in duplicates.items():
                self._stderr_console.print(f"  [path.duplicate]{norm}[/path.duplicate]")
                for idx in indices:
                    self._stderr_console.print(f"    Entry {idx + 1}")

            total_dupes = sum(len(v) - 1 for v in duplicates.values())
            self._stderr_console.print(
                f"\nTotal: {len(duplicates)} duplicate paths, "
                f"[path.duplicate]{total_dupes} extra entries[/path.duplicate]"
            )
        else:
            self._stderr_console.print(f"Duplicates in {scope} PATH:")

            for norm, indices in duplicates.items():
                self._stderr_console.print(f"  {norm}")
                for idx in indices:
                    self._stderr_console.print(f"    Entry {idx + 1}")

            total_dupes = sum(len(v) - 1 for v in duplicates.values())
            self._stderr_console.print(
                f"\nTotal: {len(duplicates)} duplicate paths, {total_dupes} extra entries"
            )
        return 1

    def print_env_list(self, scope: str, env_vars: dict) -> None:
        """Print environment variables as a styled table."""
        if not env_vars:
            self._stderr_console.print(f"No environment variables in {scope} scope")
            return

        if self._use_color:
            table = Table(show_header=True, header_style="table.header", border_style="dim")
            table.add_column("Name", style="bold cyan", width=30)
            table.add_column("Value", style="white", overflow="fold")

            for name in sorted(env_vars.keys(), key=str.lower):
                value = env_vars[name]
                display_value = value if len(value) <= 100 else value[:97] + "..."
                table.add_row(name, display_value)

            self._stderr_console.print(f"[{scope.capitalize()}] environment variables:")
            self._stderr_console.print(table)
            self._stderr_console.print(f"\nTotal: {len(env_vars)} variables")
        else:
            self._stderr_console.print(f"{scope.capitalize()} environment variables:")
            for name in sorted(env_vars.keys(), key=str.lower):
                value = env_vars[name]
                display_value = value if len(value) <= 100 else value[:97] + "..."
                self._stderr_console.print(f"  {name}={display_value}")
            self._stderr_console.print(f"\nTotal: {len(env_vars)} variables")

    def confirm(self, message: str, default: bool = False) -> bool:
        """Show confirmation prompt on stderr."""
        return Confirm.ask(
            f"[prompt]{message}[/prompt]",
            default=default,
            console=self._stderr_console
        )

    def progress_context(self) -> Progress:
        """Create a progress context for long-running operations."""
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self._stderr_console,
            transient=True,
        )


# Global UI instance (lazy initialization)
_ui_instance: Optional[UI] = None


def get_ui(color: Optional[bool] = None, force_color: bool = False) -> UI:
    """Get or create global UI instance."""
    global _ui_instance
    if _ui_instance is None:
        _ui_instance = UI(color=color, force_color=force_color)
    return _ui_instance


def set_ui(ui: UI) -> None:
    """Set global UI instance (for testing)."""
    global _ui_instance
    _ui_instance = ui