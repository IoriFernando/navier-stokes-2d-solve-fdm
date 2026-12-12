"""Catálogo somente leitura das evidências experimentais versionadas."""

import base64
import json
import os
import re
import zipfile
from pathlib import Path

MANIFEST = Path("desktop/validation_manifest.json")
ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]*\Z")


def _root():
    return Path(os.environ.get("NS_SIM_RESOURCE_ROOT", "")) if os.environ.get("NS_SIM_RESOURCE_ROOT") else (
        Path(__import__("sys")._MEIPASS) if getattr(__import__("sys"), "frozen", False)
        else Path(__file__).resolve().parents[2])


class ValidationRepository:
    def __init__(self, root=None, manifest=None, exports_root=None):
        self.root = (Path(root) if root else _root()).resolve()
        self.manifest_path = (Path(manifest) if manifest else self.root / MANIFEST).resolve()
        self.exports = (Path(exports_root) if exports_root else self.root / "validation-exports").resolve()

    def _definitions(self):
        data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        if data.get("schema_version") != 1 or not isinstance(data.get("validations"), list):
            raise ValueError("Manifesto de validações inválido.")
        return data["validations"]

    def _definition(self, validation_id):
        if not isinstance(validation_id, str) or not ID_PATTERN.fullmatch(validation_id):
            raise ValueError("ID de validação inválido.")
        for item in self._definitions():
            if item.get("id") == validation_id:
                return item
        raise ValueError("Validação não encontrada.")

    def _path(self, relative):
        if not isinstance(relative, str) or Path(relative).is_absolute():
            raise ValueError("Artefato fora da raiz do projeto.")
        path = (self.root / relative).resolve()
        if path != self.root and self.root not in path.parents:
            raise ValueError("Artefato fora da raiz do projeto.")
        return path

    @staticmethod
    def _value(data, path):
        current = data
        for part in path.split("."):
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current

    def _source_data(self, source):
        path = self._path(source)
        if not path.is_file() or path.suffix.lower() != ".json":
            return path, None
        try:
            return path, json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return path, None

    def _materialize(self, definition, include_image=False):
        source_path, source_data = self._source_data(definition["source"])
        artifacts = []
        for relative in definition.get("artifacts", []):
            path = self._path(relative)
            item = dict(path=relative, exists=path.is_file(), bytes=path.stat().st_size if path.is_file() else None,
                        kind=path.suffix.lower().lstrip(".") or "file")
            if include_image and item["exists"] and path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}[path.suffix.lower()]
                item["image_data"] = "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")
            artifacts.append(item)
        metrics = []
        complete = source_path.is_file() and source_data is not None
        for metric in definition.get("metrics", []):
            value = self._value(source_data, metric.get("path", "")) if source_data is not None else None
            if value is None:
                complete = False
            metrics.append(dict(id=metric.get("id"), label=metric.get("label"), value=value,
                                unit=metric.get("unit"), source=definition["source"], path=metric.get("path")))
        status = "verified" if complete and all(item["exists"] for item in artifacts) else "not_verified"
        materialized = dict(definition)
        materialized.update(status=status, source_exists=source_path.is_file(), metrics=metrics,
                            artifacts=artifacts, source_data_available=source_data is not None)
        return materialized

    def list_validations(self):
        return [self._materialize(item) for item in self._definitions()]

    def get_validation(self, validation_id):
        return self._materialize(self._definition(validation_id), include_image=True)

    def export_validation(self, validation_id):
        validation = self.get_validation(validation_id)
        if validation["status"] == "not_verified":
            raise ValueError("Validação sem evidência completa não pode ser exportada como verificada.")
        self.exports.mkdir(parents=True, exist_ok=True)
        target = self.exports / f"validation-{validation_id}.zip"
        temporary = target.with_suffix(".tmp")
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for artifact in validation["artifacts"]:
                path = self._path(artifact["path"])
                archive.write(path, artifact["path"])
            archive.writestr("validation.json", json.dumps(validation, ensure_ascii=False, indent=2))
        temporary.replace(target)
        return dict(path=str(target), files=len(validation["artifacts"]) + 1, bytes=target.stat().st_size)
