"""
deps.py - Dependency auto-installer.
Run before importing any third-party packages.
Only PyQt6 is required beyond the stdlib.
"""
import sys
import subprocess
import importlib

REQUIRED = [
    ("PyQt6", "PyQt6"),
]


def ensure_dependencies() -> None:
    """Check and install missing dependencies via pip."""
    missing = []
    for import_name, pip_name in REQUIRED:
        try:
            importlib.import_module(import_name)
        except ImportError:
            missing.append(pip_name)

    if not missing:
        return

    print(f"[deps] Installing missing packages: {missing}")
    for pkg in missing:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", pkg],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"[deps] FAILED to install {pkg}:\n{result.stderr}")
            sys.exit(1)
        else:
            print(f"[deps] Installed {pkg} successfully.")
