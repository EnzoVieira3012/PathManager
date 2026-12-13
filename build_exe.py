#!/usr/bin/env python3
"""Build standalone EXE using PyInstaller."""
import os
import shutil
import subprocess
import sys
from pathlib import Path


def build_exe():
    """Build standalone executable with PyInstaller."""
    root = Path(__file__).parent
    dist_dir = root / "dist"
    build_dir = root / "build"

    # Clean previous builds
    for d in [dist_dir, build_dir]:
        if d.exists():
            shutil.rmtree(d)

    # PyInstaller command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "pathmanager",
        "--onefile",
        "--clean",
        "--noconfirm",
        # "--icon", "pathmanager.ico" if (root / "pathmanager.ico").exists() else "NONE",
        "--add-data", f"{root}/pathmanager;pathmanager",
        "--hidden-import", "winreg",
        "--hidden-import", "ctypes",
        "--hidden-import", "ctypes.wintypes",
        "--hidden-import", "rich",
        "--collect-all", "rich",
        "--collect-all", "click",
        "--hidden-import", "pathmanager.path_manager",
        "--hidden-import", "pathmanager.project",
        "--hidden-import", "pathmanager.ui",
        "pathmanager/cli.py",
    ]

    print("Building standalone EXE...")
    result = subprocess.run(cmd, cwd=root)

    if result.returncode == 0:
        exe_path = dist_dir / "pathmanager.exe"
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"[OK] Build successful: {exe_path} ({size_mb:.1f} MB)")
            return 0
        else:
            print("✗ EXE not found after build")
            return 1
    else:
        print("✗ Build failed")
        return result.returncode


if __name__ == "__main__":
    sys.exit(build_exe())