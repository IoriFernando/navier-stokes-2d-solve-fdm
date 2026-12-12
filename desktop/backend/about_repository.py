"""Informações acadêmicas e integridade calculadas a partir do repositório local."""

import json
import platform
import sys
from importlib import metadata
from pathlib import Path

from .run_identity import run_identity
from .solver_adapter import repository_data
from .validation_repository import ValidationRepository


def _version(package):
    try:
        return metadata.version(package)
    except metadata.PackageNotFoundError:
        return None


class AboutRepository:
    def __init__(self, root=None):
        self.root = Path(root).resolve() if root else repository_data("").resolve()

    def data(self, fortran_executable):
        manifest = ValidationRepository(root=self.root)
        validations = manifest.list_validations()
        package = json.loads((self.root / "desktop" / "frontend" / "package.json").read_text(encoding="utf-8"))
        audit = self.root / "experiments" / "fortran" / "resultados" / "auditoria_final" / "integridade.json"
        audit_data = json.loads(audit.read_text(encoding="utf-8")) if audit.is_file() else None
        return {
            "title": "Implementação Numérica das Equações de Navier–Stokes em Fortran Utilizando o Método das Diferenças Finitas",
            "institution": None,
            "authors": [],
            "advisor": None,
            "institution_note": "Autoria, orientação e instituição não estão registradas nos arquivos integrados.",
            "method": ["Diferenças finitas", "Malha escalonada periódica", "AB2 com partida Euler", "CN/ADI", "Poisson FFT2", "Método de projeção"],
            "reference": "Danaila et al., An Introduction to Scientific Computing, capítulo 12, Fluid Dynamics.",
            "academic_sources": ["README.md", "docs/roteiro-de-desenvolvimento.md", "docs/monografia/"],
            "versions": {
                "python": platform.python_version(), "numpy": _version("numpy"), "matplotlib": _version("matplotlib"),
                "pywebview": _version("pywebview"), "pyinstaller": _version("pyinstaller"),
                "frontend": package.get("version"), "react": package.get("dependencies", {}).get("react"),
                "vite": package.get("devDependencies", {}).get("vite"),
            },
            "environment": {"os": platform.platform(), "machine": platform.machine()},
            "integrity": {
                "run_component": fortran_executable.is_file(),
                "run_case": (fortran_executable.parent / "run_case.exe").is_file(),
                "validation_manifest": manifest.manifest_path.is_file(),
                "verified_validations": sum(item["status"] == "verified" for item in validations),
                "validation_total": len(validations),
                "audit_artifact": audit.is_file(),
                "audit_approved": audit_data.get("aprovado") if isinstance(audit_data, dict) else None,
                "provenance": run_identity(fortran_executable),
            },
            "limitations": ["Indicadores de integridade refletem os arquivos presentes neste ambiente.",
                            "Autoria e orientação ficam indisponíveis até que sejam registradas no projeto."],
        }
