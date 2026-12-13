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
from rich.prompt import Confirm, Prompt
from rich.text import Text
from rich.theme import Theme
from rich.align import Align
from rich.columns import Columns
from rich.rule import Rule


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

            self._stderr_console.print(f"[{scope.capitalize()}] PATH entries ({len(paths)}): ")
            self._stderr_console.print(table)
        else:
            # No-color mode: plain text output
            self._stderr_console.print(f"{scope.capitalize()} PATH entries ({len(paths)}): ")
            for i, path in enumerate(paths, 1):
                from pathlib import Path
                exists = Path(path).exists()
                status = "[OK]" if exists else "[MISSING]"
                self._stderr_console.print(f"  {i:3d}. [{status}] {path} ")  # noqa: E231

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

            self._stderr_console.print(f"[{scope.capitalize()}] PATH validation: ")
            self._stderr_console.print(table)

            valid_count = len(paths) - missing_count
            self._stderr_console.print(
                f"\nSummary: {len(paths)} total, "
                f"[path.missing]{missing_count} missing[/path.missing], "
                f"[path.valid]{valid_count} valid[/path.valid]"
            )
        else:
            # No-color mode
            self._stderr_console.print(f"{scope.capitalize()} PATH validation: ")
            missing_count = 0
            for i, path in enumerate(paths, 1):
                from pathlib import Path
                exists = Path(path).exists()
                if not exists:
                    missing_count += 1
                status = "[OK]" if exists else "[MISSING]"
                self._stderr_console.print(f"  {i:3d}. [{status}] {path} ")  # noqa: E231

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
            self._stderr_console.print(f"[warning]Duplicates in {scope} PATH: [/warning]")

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
            self._stderr_console.print(f"Duplicates in {scope} PATH: ")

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

            self._stderr_console.print(f"[{scope.capitalize()}] environment variables: ")
            self._stderr_console.print(table)
            self._stderr_console.print(f"\nTotal: {len(env_vars)} variables")
        else:
            self._stderr_console.print(f"{scope.capitalize()} environment variables: ")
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

    # ===== Interactive CLI Methods =====

    def print_welcome(self, path_count: int = 0, env_count: int = 0) -> None:
        """Print welcome screen when no args provided."""
        self._stderr_console.print()

        # Title panel
        title = Text("PathManager", style="bold cyan")
        subtitle = Text("Windows Environment Manager", style="dim")
        version = Text("v1.0.0", style="bold green")

        header = Panel(
            Align.center(Text.assemble(title, "\n", subtitle, "\n", version)),
            border_style="cyan",
            padding=(1, 2)
        )
        self._stderr_console.print(header)
        self._stderr_console.print()

        # Stats
        stats_table = Table(show_header=False, box=None, padding=(0, 2))
        stats_table.add_column(style="bold white")
        stats_table.add_column(style="cyan")
        stats_table.add_row("PATH ENTRIES", str(path_count))
        stats_table.add_row("ENV VARIABLES", str(env_count))

        self._stderr_console.print(Panel(
            stats_table,
            title="[bold]Quick Stats[/bold]",
            border_style="dim",
            padding=(0, 1)
        ))
        self._stderr_console.print()

        # Quick start
        quick_start = Text.assemble(
            ("Quick Start\n", "bold"),
            ("pathmanager list --scope user\n", "green"),
            ("pathmanager add \"C:\\\\Python312\\\\Scripts\"\n", "green"),
            ("pathmanager doctor\n", "green"),
        )
        self._stderr_console.print(Panel(
            quick_start,
            title="[bold]Quick Start[/bold]",
            border_style="dim",
            padding=(1, 2)
        ))

        # Footer
        self._stderr_console.print()
        self._stderr_console.print(Align.center(
            Text("Documentation: github.com/EnzoVieira3012/PathManager", style="dim")
        ))
        self._stderr_console.print()

    def print_path_table(self, scope: str, paths: list, invalid_paths: list = None) -> None:
        """Print PATH entries as an interactive table."""
        if not paths:
            self._stderr_console.print(Panel(
                f"No PATH entries in {scope} scope",
                title=f"[{scope.upper()}] PATH Entries",
                border_style="dim"
            ))
            return

        table = Table(show_header=True, header_style="bold cyan", border_style="dim")
        table.add_column("#", style="bold white", width=4, justify="right")
        table.add_column("Directory", style="white", overflow="fold")
        table.add_column("Status", style="bold", width=12)

        invalid_set = set(invalid_paths) if invalid_paths else set()

        for i, path in enumerate(paths, 1):
            if path in invalid_set:
                status = Text("MISSING", style="bold red")
            else:
                status = Text("VALID", style="bold green")

            # Truncate long paths
            display_path = path if len(path) <= 80 else path[:77] + "..."
            table.add_row(str(i), display_path, status)

        total = len(paths)
        invalid_count = len(invalid_set)

        self._stderr_console.print(Panel(
            table,
            title=f"[bold]{scope.upper()}[/bold] PATH Entries  •  Showing {total} entries",
            subtitle=f"TOTAL: {total} | INVALID: {invalid_count}",
            border_style="cyan",
            padding=(1, 2)
        ))

    def print_add_result(self, path: str, scope: str, success: bool, already_exists: bool = False) -> None:
        """Print ADD operation result."""
        if already_exists:
            panel = Panel(
                Text.assemble(
                    ("Directory already exists\n\n", "bold yellow"),
                    (path, "cyan"),
                    ("\n\nalready registered in PATH.", "white"),
                    ("\n\nNo changes made", "dim")
                ),
                title="[yellow]DIRECTORY ALREADY EXISTS[/yellow]",
                border_style="yellow",
                padding=(1, 2)
            )
            self._stderr_console.print(panel)
            return

        if success:
            panel = Panel(
                Text.assemble(
                    ("Operation completed\n\n", "bold green"),
                    (path, "cyan"),
                    ("\n\n", "white"),
                    ("Directory successfully added to PATH.", "white"),
                    ("\n\nYou may need to restart existing terminals.", "dim")
                ),
                title="[green]PATH UPDATED SUCCESSFULLY[/green]",
                border_style="green",
                padding=(1, 2)
            )
        else:
            panel = Panel(
                Text.assemble(
                    ("Failed to add directory\n\n", "bold red"),
                    (path, "cyan"),
                    ("\n\nCheck permissions and try again.", "white")
                ),
                title="[red]OPERATION FAILED[/red]",
                border_style="red",
                padding=(1, 2)
            )

        self._stderr_console.print(panel)

    def confirm_remove(self, path: str, scope: str) -> bool:
        """Show confirmation dialog for remove operation."""
        message = Text.assemble(
            ("Are you sure you want to remove this directory from PATH?\n\n", "white"),
            (path, "cyan"),
            (f"\n\nScope: {scope.upper()}", "dim")
        )

        panel = Panel(
            message,
            title="[yellow]CONFIRM REMOVAL[/yellow]",
            border_style="yellow",
            padding=(1, 2)
        )
        self._stderr_console.print(panel)

        return Confirm.ask(
            "[prompt]Remove?[/prompt]",
            default=False,
            console=self._stderr_console
        )

    def print_doctor_report(self, results: dict) -> None:
        """Print comprehensive doctor diagnostics report."""
        self._stderr_console.print()

        # Header
        self._stderr_console.print(Rule("[bold cyan]ENVIRONMENT DIAGNOSTICS[/bold cyan]"))
        self._stderr_console.print()

        # Running checks animation
        with self.progress_context() as progress:
            task = progress.add_task("[cyan]Running system checks...", total=len(results["checks"]))
            for check in results["checks"]:
                progress.update(task, advance=1, description=f"[cyan]Checking {check['check'].replace('_', ' ')}...")
                import time
                time.sleep(0.05)

        # Results table
        table = Table(show_header=True, header_style="bold cyan", border_style="dim")
        table.add_column("Check", style="white", width=30)
        table.add_column("Status", style="bold", width=12)
        table.add_column("Details", style="dim", overflow="fold")

        status_styles = {
            "OK": ("PASS", "green"),
            "WARN": ("WARNING", "yellow"),
            "ERROR": ("ERROR", "red")
        }

        for check in results["checks"]:
            status_text, style = status_styles.get(check["status"], ("UNKNOWN", "white"))
            table.add_row(
                check["check"].replace('_', ' ').title(),
                Text(status_text, style=style),
                check["message"]
            )

        self._stderr_console.print(Panel(
            table,
            title="[bold]PATH Configuration[/bold]",
            border_style="cyan",
            padding=(1, 2)
        ))
        self._stderr_console.print()

        # Summary cards
        s = results["summary"]
        cards = [
            (Text("PASSED", style="bold green"), Text(str(s['ok']), style="bold green"), "green"),
            (Text("WARNING", style="bold yellow"), Text(str(s['warn']), style="bold yellow"), "yellow"),
            (Text("ERROR", style="bold red"), Text(str(s['error']), style="bold red"), "red"),
        ]

        card_panels = []
        for label, count, color in cards:
            card_panels.append(Panel(
                Align.center(Text.assemble(count, "\n", label)),
                border_style=color,
                padding=(1, 2),
                width=20
            ))

        self._stderr_console.print(Columns(card_panels, equal=True, expand=True))
        self._stderr_console.print()

        # Final message
        if s["error"] > 0:
            msg = Text.assemble(
                (f"{s['error']} issue", "bold red"),
                ("s" if s['error'] > 1 else "", "bold red"),
                (" require", "white"),
                ("s" if s['error'] > 1 else "", "white"),
                (" attention.", "bold red")
            )
            self._stderr_console.print(Panel(
                Align.center(msg),
                border_style="red",
                padding=(1, 2)
            ))
        elif s["warn"] > 0:
            msg = Text.assemble(
                (f"{s['warn']} warning", "bold yellow"),
                ("s" if s['warn'] > 1 else "", "bold yellow"),
                (" found. Review recommended.", "white")
            )
            self._stderr_console.print(Panel(
                Align.center(msg),
                border_style="yellow",
                padding=(1, 2)
            ))
        else:
            msg = Text("All checks passed - PATH configuration is healthy", style="bold green")
            self._stderr_console.print(Panel(
                Align.center(msg),
                border_style="green",
                padding=(1, 2)
            ))

    def interactive_menu(self, options: list, title: str = "Select an option") -> int:
        """Show interactive menu and return selected index."""
        self._stderr_console.print()

        menu_table = Table(show_header=False, box=None, padding=(0, 2))
        menu_table.add_column(style="bold cyan", width=4)
        menu_table.add_column(style="white")

        for i, opt in enumerate(options, 1):
            menu_table.add_row(f"{i}.", opt)

        self._stderr_console.print(Panel(
            menu_table,
            title=f"[bold]{title}[/bold]",
            border_style="dim",
            padding=(1, 2)
        ))

        while True:
            choice = Prompt.ask(
                "[prompt]Enter choice[/prompt]",
                choices=[str(i) for i in range(1, len(options) + 1)],
                console=self._stderr_console
            )
            return int(choice) - 1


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
