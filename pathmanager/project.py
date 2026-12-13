"""Project configuration management for PathManager."""

import os
import hashlib
from pathlib import Path
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field

try:
    import tomllib
except ImportError:
    import tomli as tomllib


@dataclass(frozen=True)
class ProjectConfig:
    """Project configuration for PathManager."""

    profile_name: Optional[str] = None
    scope: str = "user"
    auto_load: bool = False
    env_vars: Dict[str, str] = field(default_factory=dict)
    path_add: List[str] = field(default_factory=list)

    @classmethod
    def from_toml(cls, data: dict) -> "ProjectConfig":
        """Create ProjectConfig from parsed TOML data."""
        profile = data.get("profile", {})
        env = data.get("env", {})
        paths = data.get("paths", {})

        return cls(
            profile_name=profile.get("name"),
            scope=profile.get("scope", "user"),
            auto_load=profile.get("auto_load", False),
            env_vars=env,
            path_add=paths.get("add", []),
        )


class ProjectConfigManager:
    """Manage project configurations."""

    CONFIG_FILENAME = "pathmanager.toml"
    TRUST_DIR = Path(os.environ.get("APPDATA", Path.home())) / "PathManager" / "trusted"

    def __init__(self):
        self.TRUST_DIR.mkdir(parents=True, exist_ok=True)

    def find_config(self, start_path: Optional[Path] = None) -> Optional[Path]:
        """Find pathmanager.toml in current or parent directories."""
        if start_path is None:
            start_path = Path.cwd()

        current = start_path.resolve()
        while current != current.parent:
            config_file = current / self.CONFIG_FILENAME
            if config_file.exists():
                return config_file
            current = current.parent
        return None

    def load_config(self, config_path: Path) -> ProjectConfig:
        """Load and parse pathmanager.toml."""
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(config_path, "rb") as f:
            data = tomllib.load(f)

        return ProjectConfig.from_toml(data)

    def create_default_config(self, config_path: Path) -> None:
        """Create a default pathmanager.toml."""
        default_toml = '''# PathManager Project Configuration
# This file configures project-specific PATH and environment settings

[profile]
# Name of the profile to auto-load (must exist in PathManager profiles)
# name = "dev"
# Scope: "user" or "system"
scope = "user"
# Auto-load this profile when entering the project directory (requires trust)
auto_load = false

[env]
# Environment variables to set when loading this project
# MY_VAR = "value"
# ANOTHER_VAR = "another_value"

[paths]
# Additional PATH entries to add when loading this project
# add = [
#     "./venv/Scripts",
#     "./node_modules/.bin",
# ]
'''
        config_path.write_text(default_toml)

    def _get_trust_hash(self, project_dir: Path) -> str:
        """Generate trust hash for a project directory."""
        return hashlib.sha256(str(project_dir.resolve()).encode()).hexdigest()[:16]

    def is_trusted(self, project_dir: Path) -> bool:
        """Check if a project directory is trusted."""
        trust_file = self.TRUST_DIR / self._get_trust_hash(project_dir)
        return trust_file.exists()

    def trust(self, project_dir: Path) -> None:
        """Trust a project directory."""
        trust_file = self.TRUST_DIR / self._get_trust_hash(project_dir)
        trust_file.write_text(str(project_dir.resolve()))

    def untrust(self, project_dir: Path) -> bool:
        """Untrust a project directory. Returns True if was trusted."""
        trust_file = self.TRUST_DIR / self._get_trust_hash(project_dir)
        if trust_file.exists():
            trust_file.unlink()
            return True
        return False

    def list_trusted(self) -> List[Path]:
        """List all trusted project directories."""
        trusted = []
        for trust_file in self.TRUST_DIR.glob("*"):
            try:
                content = trust_file.read_text().strip()
                if content:
                    trusted.append(Path(content))
            except OSError:
                continue
        return sorted(trusted, key=str)


class EnvironmentSnapshot:
    """Capture and compare full environment state."""

    def __init__(self, path_manager):
        self.pm = path_manager

    def create(self, scope: str = "both") -> Dict[str, Any]:
        """Create a full environment snapshot."""
        scopes = ["user", "system"] if scope == "both" else [scope]

        snapshot = {
            "timestamp": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
            "scopes": {},
        }

        for s in scopes:
            paths = self.pm._read_path(s)
            env_vars = self.pm._read_env_vars(s)
            doctor_results = self.pm.doctor(s, json_output=True)

            snapshot["scopes"][s] = {
                "path": paths,
                "env": env_vars,
                "doctor": doctor_results,
            }

        return snapshot

    def save(self, snapshot: Dict[str, Any], output: Path) -> None:
        """Save snapshot to JSON file."""
        import json
        output.write_text(json.dumps(snapshot, indent=2))

    def load(self, snapshot_file: Path) -> Dict[str, Any]:
        """Load snapshot from JSON file."""
        import json
        return json.loads(snapshot_file.read_text())

    def compare(self, snapshot1: Dict[str, Any], snapshot2: Dict[str, Any]) -> Dict[str, Any]:
        """Compare two snapshots and return differences."""
        diff = {
            "timestamp": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
            "scopes": {},
        }

        all_scopes = set(snapshot1.get("scopes", {}).keys()) | set(snapshot2.get("scopes", {}).keys())

        for scope in all_scopes:
            s1 = snapshot1.get("scopes", {}).get(scope, {})
            s2 = snapshot2.get("scopes", {}).get(scope, {})

            paths1 = set(s1.get("path", []))
            paths2 = set(s2.get("path", []))

            env1 = s1.get("env", {})
            env2 = s2.get("env", {})

            diff["scopes"][scope] = {
                "path": {
                    "added": sorted(paths2 - paths1),
                    "removed": sorted(paths1 - paths2),
                    "unchanged": sorted(paths1 & paths2),
                },
                "env": {
                    "added": {k: v for k, v in env2.items() if k not in env1},
                    "removed": {k: v for k, v in env1.items() if k not in env2},
                    "changed": {k: {"old": env1[k], "new": env2[k]} for k in env1 if k in env2 and env1[k] != env2[k]},
                    "unchanged": {k: v for k, v in env1.items() if k in env2 and env1[k] == v},
                },
            }

        return diff

    def format_diff(self, diff: Dict[str, Any]) -> str:
        """Format diff for human-readable output."""
        lines = ["Environment Snapshot Comparison", "=" * 50, ""]

        for scope, data in diff.get("scopes", {}).items():
            lines.append(f"Scope: {scope.upper()}")
            lines.append("-" * 30)

            # PATH diff
            p = data.get("path", {})
            if p.get("added"):
                lines.append(f"  PATH Added ({len(p['added'])}):")
                for path in p["added"]:
                    lines.append(f"    + {path}")
            if p.get("removed"):
                lines.append(f"  PATH Removed ({len(p['removed'])}):")
                for path in p["removed"]:
                    lines.append(f"    - {path}")
            if p.get("unchanged"):
                lines.append(f"  PATH Unchanged ({len(p['unchanged'])}): [hidden]")

            # Env diff
            e = data.get("env", {})
            if e.get("added"):
                lines.append(f"  Env Added ({len(e['added'])}):")
                for k, v in e["added"].items():
                    lines.append(f"    + {k}={v}")
            if e.get("removed"):
                lines.append(f"  Env Removed ({len(e['removed'])}):")
                for k, v in e["removed"].items():
                    lines.append(f"    - {k}={v}")
            if e.get("changed"):
                lines.append(f"  Env Changed ({len(e['changed'])}):")
                for k, v in e["changed"].items():
                    lines.append(f"    ~ {k}: {v['old']} -> {v['new']}")
            if e.get("unchanged"):
                lines.append(f"  Env Unchanged ({len(e['unchanged'])}): [hidden]")

            lines.append("")

        return "\n".join(lines)
