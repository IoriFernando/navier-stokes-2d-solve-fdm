"""Aceite do Marco 7: contexto acadêmico e integridade dinâmica."""

import unittest

from desktop.backend.about_repository import AboutRepository
from desktop.backend.simulation_manager import component_path


class AboutTest(unittest.TestCase):
    def test_about_uses_current_environment_and_no_fake_identity(self):
        data = AboutRepository().data(component_path())
        self.assertIn("Navier", data["title"])
        self.assertEqual(data["authors"], [])
        self.assertIsNone(data["advisor"])
        self.assertIsInstance(data["versions"]["python"], str)
        self.assertTrue(data["integrity"]["validation_manifest"])
        self.assertEqual(data["integrity"]["validation_total"], 8)
        self.assertGreaterEqual(data["integrity"]["verified_validations"], 7)
        self.assertTrue(data["method"])


    def test_home_cases_use_real_fields(self):
        from desktop.backend.solver_adapter import home_cases
        cases = {item["id"]: item for item in home_cases()}
        self.assertEqual(list(cases), ["taylor_green", "caso1", "caso4_01"])
        for label in ("taylor_green", "caso1", "caso4_01"):
            self.assertTrue(cases[label]["animation"].startswith("data:image/gif;base64,"))
        for item in cases.values():
            self.assertIsNotNone(item["frame"])
            self.assertEqual(len(item["frame"]["z"]), 64)
        self.assertIn("Re = 1000", cases["caso1"]["facts"])
        self.assertAlmostEqual(cases["caso1"]["frame"]["time"], 1.05, places=12)


if __name__ == "__main__":
    unittest.main()
