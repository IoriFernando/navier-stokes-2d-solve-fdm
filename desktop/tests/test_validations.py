"""Aceite do Marco 5: manifesto rastreável, evidências reais e ausência explícita."""

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from desktop.backend.validation_repository import ValidationRepository


class ValidationRepositoryTest(unittest.TestCase):
    def setUp(self):
        self.repository = ValidationRepository()

    def test_catalog_is_traceable(self):
        entries = self.repository.list_validations()
        self.assertEqual(len(entries), 8)
        self.assertGreaterEqual(sum(entry["status"] == "verified" for entry in entries), 7)
        for entry in entries:
            self.assertTrue(entry["source_exists"], entry["id"])
            self.assertTrue(entry["artifacts"], entry["id"])
            self.assertTrue(all("path" in artifact and "exists" in artifact for artifact in entry["artifacts"]))
            self.assertTrue(all(metric["source"] == entry["source"] for metric in entry["metrics"]))

    def test_detail_image_and_export(self):
        with tempfile.TemporaryDirectory(dir="build") as directory:
            repository = ValidationRepository(exports_root=directory)
            detail = repository.get_validation("taylor-green")
            self.assertEqual(detail["status"], "verified")
            self.assertTrue(any(artifact.get("image_data", "").startswith("data:image/")
                                for artifact in detail["artifacts"]))
            exported = repository.export_validation("taylor-green")
            with zipfile.ZipFile(exported["path"]) as archive:
                manifest = json.loads(archive.read("validation.json"))
                self.assertEqual(manifest["id"], "taylor-green")
                self.assertIn("experiments/fortran/resultados/taylor_green/validacao_taylor_green.json",
                              archive.namelist())

    def test_missing_metric_is_not_verified(self):
        with tempfile.TemporaryDirectory(dir="build") as directory:
            root = Path(directory)
            source = root / "source.json"
            source.write_text('{"approved": true}', encoding="utf-8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"schema_version": 1, "validations": [{
                "id": "missing", "category": "núcleo numérico", "title": "Ausente",
                "objective": "", "method": "", "parameters": {}, "criteria": [],
                "metrics": [{"id": "missing", "label": "Métrica", "path": "not_here", "unit": ""}],
                "artifacts": ["source.json"], "limitations": "", "source": "source.json",
                "reproduction_config": None}]}, ensure_ascii=False), encoding="utf-8")
            repository = ValidationRepository(root=root, manifest=manifest)
            self.assertEqual(repository.list_validations()[0]["status"], "not_verified")
            with self.assertRaises(ValueError): repository.export_validation("missing")


if __name__ == "__main__":
    unittest.main()
