"""CLI entry point for PathManager."""

import argparse
import sys
import json
from pathlib import Path

from .path_manager import PathManager, PathManagerError, AdminRequiredError
from .ui import UI, get_ui, ColorConfig
from rich.prompt import Prompt
from rich.panel import Panel
from typing import Dict, List


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser with all commands."""
    parser = argparse.ArgumentParser(
        prog="pathmanager",
        description="Manage Windows PATH environment variables",
    )
    parser.add_argument(
        "--version", action="version", version="%(prog)s 1.0.0"
    )

    # Global color/JSON flags
    parser.add_argument(
        "--color",
        choices=["auto", "always", "never"],
        default="auto",
        help="Color output mode (default: auto)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output JSON to stdout (clean, no styling)"
    )
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Suppress banner on startup"
    )

    # Global color/JSON flags
    parser.add_argument(
        "--color",
        choices=["auto", "always", "never"],
        default="auto",
        help="Color output mode (default: auto)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output JSON to stdout (clean, no styling)"
    )
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Suppress banner on startup"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # list command
    list_parser = subparsers.add_parser("list", help="List PATH entries")
    list_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    # add command
    add_parser = subparsers.add_parser("add", help="Add directory to PATH")
    add_parser.add_argument("path", type=Path, help="Directory to add")
    add_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )
    add_parser.add_argument(
        "--validate", action="store_true", default=True,
        help="Validate path exists (default: true)"
    )
    add_parser.add_argument(
        "--no-validate", dest="validate", action="store_false",
        help="Skip path validation"
    )

    # remove command
    remove_parser = subparsers.add_parser("remove", help="Remove directory from PATH")
    remove_parser.add_argument("path", type=Path, help="Directory to remove")
    remove_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )
    remove_parser.add_argument(
        "--yes", "-y", action="store_true",
        help="Skip confirmation prompt"
    )

    # backup command
    backup_parser = subparsers.add_parser("backup", help="Backup current PATH")
    backup_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )
    backup_parser.add_argument(
        "-o", "--output", type=Path, help="Output file (default: stdout)"
    )

    # restore command
    restore_parser = subparsers.add_parser("restore", help="Restore PATH from backup")
    restore_parser.add_argument("backup_file", type=Path, help="Backup file to restore")
    restore_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    # diff command
    diff_parser = subparsers.add_parser("diff", help="Compare two backup files")
    diff_parser.add_argument("backup_file1", type=Path, help="First backup file")
    diff_parser.add_argument("backup_file2", type=Path, help="Second backup file")

    # undo command
    undo_parser = subparsers.add_parser("undo", help="Undo last PATH modification")
    undo_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    # history command
    history_parser = subparsers.add_parser("history", help="Show PATH modification history")
    history_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )
    history_parser.add_argument(
        "--limit", type=int, default=20,
        help="Maximum number of entries to show (default: 20, 0 for all)"
    )

    # profile command
    profile_parser = subparsers.add_parser("profile", help="Manage named PATH profiles")
    profile_subparsers = profile_parser.add_subparsers(dest="profile_action", required=True)

    profile_save = profile_subparsers.add_parser("save", help="Save current PATH as named profile")
    profile_save.add_argument("name", help="Profile name")
    profile_save.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    profile_load = profile_subparsers.add_parser("load", help="Load PATH from named profile")
    profile_load.add_argument("name", help="Profile name")
    profile_load.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    profile_subparsers.add_parser("list", help="List all saved profiles")

    profile_delete = profile_subparsers.add_parser("delete", help="Delete a saved profile")
    profile_delete.add_argument("name", help="Profile name")

    # contains command
    contains_parser = subparsers.add_parser("contains", help="Check if directory exists in PATH")
    contains_parser.add_argument("path", type=Path, help="Directory to check")
    contains_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    # check command
    check_parser = subparsers.add_parser("check", help="Validate PATH entries (check filesystem existence)")
    check_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    # duplicates command
    duplicates_parser = subparsers.add_parser("duplicates", help="Find duplicate PATH entries")
    duplicates_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    # sort command
    sort_parser = subparsers.add_parser("sort", help="Sort PATH entries alphabetically")
    sort_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )

    # clear command
    clear_parser = subparsers.add_parser("clear", help="Remove invalid (missing) PATH entries")
    clear_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="PATH scope (default: user)"
    )
    clear_parser.add_argument(
        "--dry-run", action="store_true",
        help="Show what would be removed without making changes"
    )
    clear_parser.add_argument(
        "--force", "-y", "--yes", action="store_true",
        help="Skip confirmation prompt (CI automation)"
    )

    # doctor command
    doctor_parser = subparsers.add_parser("doctor", help="Run diagnostics on PATH configuration")
    doctor_parser.add_argument(
        "--scope", choices=["user", "system", "both"], default="both",
        help="PATH scope to check (default: both)"
    )
    doctor_parser.add_argument(
        "--max-length", type=int, default=2048,
        help="Maximum PATH length warning threshold (default: 2048)"
    )

    # env command group
    env_parser = subparsers.add_parser("env", help="Manage environment variables")
    env_subparsers = env_parser.add_subparsers(dest="env_command", required=True)

    # env list
    env_list_parser = env_subparsers.add_parser("list", help="List all environment variables")
    env_list_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="Environment scope (default: user)"
    )

    # env get
    env_get_parser = env_subparsers.add_parser("get", help="Get environment variable value")
    env_get_parser.add_argument("name", help="Variable name")
    env_get_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="Environment scope (default: user)"
    )

    # env set
    env_set_parser = env_subparsers.add_parser("set", help="Set environment variable")
    env_set_parser.add_argument("name", help="Variable name")
    env_set_parser.add_argument("value", help="Variable value")
    env_set_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="Environment scope (default: user)"
    )

    # env delete
    env_delete_parser = env_subparsers.add_parser("delete", help="Delete environment variable")
    env_delete_parser.add_argument("name", help="Variable name")
    env_delete_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="Environment scope (default: user)"
    )
    env_delete_parser.add_argument(
        "--force", "-y", "--yes", action="store_true",
        help="Skip confirmation prompt (CI automation)"
    )

    # env rename
    env_rename_parser = env_subparsers.add_parser("rename", help="Rename environment variable")
    env_rename_parser.add_argument("old_name", help="Current variable name")
    env_rename_parser.add_argument("new_name", help="New variable name")
    env_rename_parser.add_argument(
        "--scope", choices=["user", "system"], default="user",
        help="Environment scope (default: user)"
    )

    return parser


def get_color_config(args) -> ColorConfig:
    """Convert --color arg to ColorConfig."""
    if args.color == "always":
        return ColorConfig(enabled=True, force=True)
    elif args.color == "never":
        return ColorConfig(enabled=False, force=False)
    else:  # auto
        return ColorConfig(enabled=True, force=False)


def print_json_result(ui: UI, data: dict) -> None:
    """Print JSON result to stdout."""
    ui.print_json(data)


def run_interactive_mode() -> int:
    """Run interactive TUI mode for BAT file double-click."""
    ui = get_ui()
    pm = PathManager()

    while True:
        try:
            # Get current stats
            user_paths = pm._read_path("user")
            sys_paths = pm._read_path("system")
            path_count = len(user_paths) + len(sys_paths)
            user_env = pm._read_env_vars("user")
            sys_env = pm._read_env_vars("system")
            env_count = len(user_env) + len(sys_env)
        except Exception:
            path_count = 0
            env_count = 0

        ui.print_welcome(path_count, env_count)

        options = [
            "List PATH entries (user)",
            "List PATH entries (system)",
            "Add directory to PATH",
            "Remove directory from PATH",
            "Run doctor diagnostics",
            "Show history",
            "Manage profiles",
            "Exit"
        ]

        choice = ui.interactive_menu(options, "Main Menu")

        if choice == 0:  # List user PATH
            paths = pm._read_path("user")
            invalid_paths = [p for p in paths if not Path(p).exists()]
            ui.print_path_table("user", paths, invalid_paths)
            input("\nPress Enter to continue...")

        elif choice == 1:  # List system PATH
            paths = pm._read_path("system")
            invalid_paths = [p for p in paths if not Path(p).exists()]
            ui.print_path_table("system", paths, invalid_paths)
            input("\nPress Enter to continue...")

        elif choice == 2:  # Add directory
            path_str = Prompt.ask(
                "[prompt]Enter directory path[/prompt]",
                console=ui._stderr_console
            )
            if path_str:
                scope = Prompt.ask(
                    "[prompt]Scope[/prompt]",
                    choices=["user", "system"],
                    default="user",
                    console=ui._stderr_console
                )
                result, already_exists = pm.add_path(Path(path_str), scope)
                ui.print_add_result(path_str, scope, result == 0, already_exists)
                input("\nPress Enter to continue...")

        elif choice == 3:  # Remove directory
            scope = Prompt.ask(
                "[prompt]Scope[/prompt]",
                choices=["user", "system"],
                default="user",
                console=ui._stderr_console
            )
            paths = pm._read_path(scope)
            if not paths:
                print(f"No PATH entries in {scope} scope")
                input("\nPress Enter to continue...")
                continue

            # Show current paths for selection
            ui.print_path_table(scope, paths)

            path_str = Prompt.ask(
                "[prompt]Enter directory to remove (or number from list)[/prompt]",
                console=ui._stderr_console
            )
            if path_str:
                # Check if it's a number
                try:
                    idx = int(path_str) - 1
                    if 0 <= idx < len(paths):
                        path_str = paths[idx]
                except ValueError:
                    pass  # Use as-is

                confirmed = ui.confirm_remove(path_str, scope)
                if confirmed:
                    result = pm.remove_path(Path(path_str), scope)
                    if result == 0:
                        print(f"Removed from {scope} PATH: {path_str}")
                    else:
                        print(f"Failed to remove: {path_str}")
                else:
                    print("Removal cancelled")
                input("\nPress Enter to continue...")

        elif choice == 4:  # Run doctor
            results = pm.doctor("both", 2048, True)
            ui.print_doctor_report(results)
            input("\nPress Enter to continue...")

        elif choice == 5:  # Show history
            user_history = pm.history_list("user", limit=10, json_output=True)
            sys_history = pm.history_list("system", limit=10, json_output=True)

            from rich.table import Table
            table = Table(show_header=True, header_style="bold cyan", border_style="dim")
            table.add_column("Scope", style="bold")
            table.add_column("Timestamp", style="dim")
            table.add_column("Action", style="white")
            table.add_column("Entries", justify="right")
            table.add_column("Preview", style="dim", overflow="fold")

            for entry in user_history:
                table.add_row("USER", entry["timestamp"][:19], entry["action"], str(entry["entries"]), entry["paths_preview"])
            for entry in sys_history:
                table.add_row("SYSTEM", entry["timestamp"][:19], entry["action"], str(entry["entries"]), entry["paths_preview"])

            ui._stderr_console.print(Panel(table, title="[bold]History (Last 10)[/bold]", border_style="cyan", padding=(1, 2)))
            input("\nPress Enter to continue...")

        elif choice == 6:  # Manage profiles
            profiles = pm.profile_list(json_output=True)
            if profiles:
                from rich.table import Table
                table = Table(show_header=True, header_style="bold cyan", border_style="dim")
                table.add_column("Name", style="bold")
                table.add_column("Scope", style="white")
                table.add_column("Entries", justify="right")
                table.add_column("Created", style="dim")

                for p in profiles:
                    table.add_row(p["name"], p["scope"], str(p["entries"]), p["created_at"][:19])

                ui._stderr_console.print(Panel(table, title="[bold]Saved Profiles[/bold]", border_style="cyan", padding=(1, 2)))
            else:
                print("No profiles found")

            prof_options = ["Save current PATH as profile", "Load profile", "Delete profile", "Back"]
            prof_choice = ui.interactive_menu(prof_options, "Profile Management")

            if prof_choice == 0:  # Save
                name = Prompt.ask("[prompt]Profile name[/prompt]", console=ui._stderr_console)
                if name:
                    scope = Prompt.ask("[prompt]Scope[/prompt]", choices=["user", "system"], default="user", console=ui._stderr_console)
                    pm.profile_save(name, scope)
            elif prof_choice == 1:  # Load
                if profiles:
                    name = Prompt.ask("[prompt]Profile name[/prompt]", console=ui._stderr_console)
                    if name:
                        scope = Prompt.ask("[prompt]Scope[/prompt]", choices=["user", "system"], default="user", console=ui._stderr_console)
                        pm.profile_load(name, scope)
            elif prof_choice == 2:  # Delete
                if profiles:
                    name = Prompt.ask("[prompt]Profile name[/prompt]", console=ui._stderr_console)
                    if name:
                        pm.profile_delete(name)
            input("\nPress Enter to continue...")

        elif choice == 7:  # Exit
            print("Goodbye!")
            return 0

    return 0


def main() -> int:
    parser = create_parser()

    if len(sys.argv) == 1:
        # Show welcome screen when no args
        ui = get_ui()
        # Get current PATH counts for welcome screen
        try:
            pm = PathManager()
            user_paths = pm._read_path("user")
            sys_paths = pm._read_path("system")
            user_env = pm._read_env_vars("user")
            sys_env = pm._read_env_vars("system")
            path_count = len(user_paths) + len(sys_paths)
            env_count = len(user_env) + len(sys_env)
        except Exception:
            path_count = 0
            env_count = 0
        ui.print_welcome(path_count, env_count)
        return 0

    # Check for --interactive flag before parsing (for BAT file)
    if "--interactive" in sys.argv or "-i" in sys.argv:
        sys.argv.remove("--interactive") if "--interactive" in sys.argv else sys.argv.remove("-i")
        return run_interactive_mode()

    args = parser.parse_args()

    # Initialize UI with color config
    color_config = get_color_config(args)
    ui = UI(color=color_config.enabled, force_color=color_config.force)

    # Print banner unless --no-banner or --json
    if not args.no_banner and not args.json:
        ui.print_banner()

    pm = PathManager()

    try:
        if args.command == "list":
            paths = pm._read_path(args.scope)
            # Check for invalid (missing) directories
            invalid_paths = [p for p in paths if not Path(p).exists()]
            if args.json:
                print_json_result(ui, {"scope": args.scope, "paths": paths})
            else:
                ui.print_path_table(args.scope, paths, invalid_paths)
            return 0

        elif args.command == "add":
            result, already_exists = pm.add_path(args.path, args.scope, args.validate)
            if args.json:
                print_json_result(ui, {"success": result == 0, "path": str(args.path), "scope": args.scope, "already_exists": already_exists})
            else:
                ui.print_add_result(str(args.path.resolve()), args.scope, result == 0, already_exists)
            return result

        elif args.command == "remove":
            if not args.yes:
                path_str = str(args.path.resolve())
                confirmed = ui.confirm_remove(path_str, args.scope)
                if not confirmed:
                    print("Removal cancelled", file=sys.stderr)
                    return 1

            result = pm.remove_path(args.path, args.scope)
            if args.json:
                print_json_result(ui, {"success": result == 0, "path": str(args.path), "scope": args.scope})
            return result

        elif args.command == "backup":
            # For backup, we need to capture the JSON output
            if args.output:
                result = pm.backup(args.scope, args.output)
                if args.json:
                    print_json_result(ui, {"success": result == 0, "scope": args.scope, "output": str(args.output)})
                return result
            else:
                # When no output file, pm.backup prints to stdout - need to capture for JSON
                # We'll read paths and output ourselves for JSON mode
                paths = pm._read_path(args.scope)
                data = {
                    "version": 2,
                    "scope": args.scope,
                    "paths": paths,
                    "created_at": __import__('datetime').datetime.utcnow().isoformat() + "Z",
                }
                import hashlib
                data_copy = data.copy()
                content = json.dumps(data_copy, sort_keys=True, separators=(",", ":"))
                data["checksum"] = f"sha256: {hashlib.sha256(content.encode()).hexdigest()}"

                if args.json:
                    print_json_result(ui, data)
                else:
                    ui.stderr_console.print(json.dumps(data, indent=2))
                return 0

        elif args.command == "restore":
            result = pm.restore(args.backup_file, args.scope)
            if args.json:
                print_json_result(ui, {"success": result == 0, "backup_file": str(args.backup_file), "scope": args.scope})
            return result

        elif args.command == "diff":
            result = pm.diff_backups(args.backup_file1, args.backup_file2)
            if args.json:
                # For JSON output, we'd need to capture the diff output
                # For now, diff only works in visual mode
                pass
            return result

        elif args.command == "undo":
            return pm.undo(args.scope)

        elif args.command == "history":
            return pm.history(args.scope, args.limit)

        elif args.command == "profile":
            if args.profile_action == "save":
                return pm.profile_save(args.name, args.scope)
            elif args.profile_action == "load":
                return pm.profile_load(args.name, args.scope)
            elif args.profile_action == "list":
                result = pm.profile_list(json_output=args.json)
                if args.json and isinstance(result, list):
                    print_json_result(ui, {"profiles": result})
                    return 0
                return result if isinstance(result, int) else 0
            elif args.profile_action == "delete":
                return pm.profile_delete(args.name)
            else:
                print(f"Unknown profile action: {args.profile_action}", file=sys.stderr)
                return 1

        elif args.command == "doctor":
            if args.json:
                return pm.doctor(args.scope, args.max_length, args.json)
            else:
                results = pm.doctor(args.scope, args.max_length, True)
                ui.print_doctor_report(results)
                return 0

        elif args.command == "contains":
            paths = pm._read_path(args.scope)
            path_str = str(args.path.resolve()).rstrip("\\/")
            found = any(p.rstrip("\\/").lower() == path_str.lower() for p in paths)

            if args.json:
                print_json_result(ui, {"found": found, "path": str(args.path), "scope": args.scope})
            else:
                if found:
                    ui.print_success(f"Found in {args.scope} PATH: {path_str}")
                else:
                    ui.print_error(f"Not found in {args.scope} PATH: {path_str}")
            return 0 if found else 1

        elif args.command == "check":
            paths = pm._read_path(args.scope)
            if args.json:
                results = []
                missing_count = 0
                for path in paths:
                    from pathlib import Path as PathLib
                    exists = PathLib(path).exists()
                    if not exists:
                        missing_count += 1
                    results.append({"path": path, "exists": exists})
                print_json_result(ui, {
                    "scope": args.scope,
                    "total": len(paths),
                    "missing": missing_count,
                    "valid": len(paths) - missing_count,
                    "entries": results
                })
                return 1 if missing_count > 0 else 0
            else:
                return pm.check_path(args.scope)

        elif args.command == "duplicates":
            paths = pm._read_path(args.scope)
            seen: Dict[str, List[int]] = {}
            for i, path in enumerate(paths):
                norm = path.rstrip("\\/").lower()
                if norm not in seen:
                    seen[norm] = []
                seen[norm].append(i)
            duplicates = {norm: indices for norm, indices in seen.items() if len(indices) > 1}

            if args.json:
                dup_list = []
                for norm, indices in duplicates.items():
                    dup_list.append({"path": paths[indices[0]], "indices": [i + 1 for i in indices]})
                print_json_result(ui, {
                    "scope": args.scope,
                    "duplicates": dup_list,
                    "total_duplicate_paths": len(duplicates),
                    "total_extra_entries": sum(len(v) - 1 for v in duplicates.values())
                })
                return 1 if duplicates else 0
            else:
                return pm.find_duplicates(args.scope)

        elif args.command == "sort":
            paths = pm._read_path(args.scope)
            sorted_paths = sorted(paths, key=lambda p: p.lower())
            changed = sorted_paths != paths
            if changed:
                pm._write_path(args.scope, sorted_paths)
            if args.json:
                print_json_result(ui, {
                    "success": True,
                    "scope": args.scope,
                    "changed": changed,
                    "entries": len(sorted_paths)
                })
            return 0

        elif args.command == "clear":
            result = pm.clear_path(args.scope, args.dry_run, args.force)
            if args.json:
                paths = pm._read_path(args.scope)
                missing = [(i, p) for i, p in enumerate(paths) if not Path(p).exists()]
                print_json_result(ui, {
                    "success": result == 0,
                    "scope": args.scope,
                    "dry_run": args.dry_run,
                    "would_remove": len(missing),
                    "removed": 0 if args.dry_run else len(missing)
                })
            return result

        elif args.command == "env":
            if args.env_command == "list":
                env_vars = pm._read_env_vars(args.scope)
                if args.json:
                    print_json_result(ui, {"scope": args.scope, "variables": env_vars})
                else:
                    ui.print_env_list(args.scope, env_vars)
                return 0

            elif args.env_command == "get":
                env_vars = pm._read_env_vars(args.scope)
                value = None
                actual_name = args.name
                if args.name in env_vars:
                    value = env_vars[args.name]
                else:
                    for key, val in env_vars.items():
                        if key.lower() == args.name.lower():
                            value = val
                            actual_name = key
                            break

                if args.json:
                    print_json_result(ui, {
                        "found": value is not None,
                        "name": actual_name if value else args.name,
                        "value": value,
                        "scope": args.scope
                    })
                return 0 if value is not None else 1

            elif args.env_command == "set":
                result = pm.set_env(args.name, args.value, args.scope)
                if args.json:
                    print_json_result(ui, {"success": result == 0, "name": args.name, "scope": args.scope})
                return result

            elif args.env_command == "delete":
                result = pm.delete_env(args.name, args.scope, args.force)
                if args.json:
                    print_json_result(ui, {"success": result == 0, "name": args.name, "scope": args.scope})
                return result

            elif args.env_command == "rename":
                result = pm.rename_env(args.old_name, args.new_name, args.scope)
                if args.json:
                    print_json_result(ui, {"success": result == 0, "old_name": args.old_name, "new_name": args.new_name, "scope": args.scope})
                return result

    except AdminRequiredError as e:
        if args.json:
            print_json_result(ui, {"success": False, "error": str(e), "code": "ADMIN_REQUIRED"})
        else:
            ui.print_error(str(e))
        return 1
    except PathManagerError as e:
        if args.json:
            print_json_result(ui, {"success": False, "error": str(e), "code": type(e).__name__})
        else:
            ui.print_error(str(e))
        return 1
    except Exception as e:
        if args.json:
            print_json_result(ui, {"success": False, "error": str(e), "code": "UNEXPECTED_ERROR"})
        else:
            ui.print_error(f"Unexpected error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
