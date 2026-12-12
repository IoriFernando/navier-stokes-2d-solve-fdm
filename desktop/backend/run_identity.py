"""Identidade dos artefatos que produziram uma execução local."""

import hashlib
import subprocess
import sys
from pathlib import Path


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run_identity(fortran_executable):
    result = {"fortran_executable_sha256": _sha256(fortran_executable)}
    if getattr(sys, "frozen", False):
        result["app_executable_sha256"] = _sha256(sys.executable)
    else:
        root = Path(__file__).resolve().parents[2]
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                                capture_output=True, text=True, check=False)
        if commit.returncode == 0:
            result["source_commit"] = commit.stdout.strip()
            changes = subprocess.run(["git", "status", "--porcelain"], cwd=root,
                                     capture_output=True, text=True, check=False)
            if changes.returncode == 0:
                result["source_dirty"] = bool(changes.stdout)
    return result
