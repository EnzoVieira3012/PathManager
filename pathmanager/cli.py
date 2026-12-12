"""CLI entry point for PathManager."""

import argparse
import sys
from pathlib import Path

from .path_manager import PathManager


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="pathmanager",
        description="Manage Windows PATH environment variables",
    )
    parser.add_argument(
        "--version", action="version", version="%(prog)s 0.1.0"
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
        "--force", action="store_true",
        help="Skip confirmation prompt"
    )

    args = parser.parse_args()

    pm = PathManager()

    try:
        if args.command == "list":
            return pm.list_paths(args.scope)
        elif args.command == "add":
            return pm.add_path(args.path, args.scope, args.validate)
        elif args.command == "remove":
            return pm.remove_path(args.path, args.scope)
        elif args.command == "backup":
            return pm.backup(args.scope, args.output)
        elif args.command == "restore":
            return pm.restore(args.backup_file, args.scope)
        elif args.command == "contains":
            return pm.contains_path(args.path, args.scope)
        elif args.command == "check":
            return pm.check_path(args.scope)
        elif args.command == "duplicates":
            return pm.find_duplicates(args.scope)
        elif args.command == "sort":
            return pm.sort_path(args.scope)
        elif args.command == "clear":
            return pm.clear_path(args.scope, args.dry_run, args.force)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())