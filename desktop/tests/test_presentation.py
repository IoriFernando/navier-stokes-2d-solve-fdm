"""Aceite do Marco 8: a tela cheia não toca nas execuções."""

import unittest
from unittest import mock

from desktop.backend.api import Api


class FakeWindow:
    def __init__(self):
        self.toggles = 0

    def toggle_fullscreen(self):
        self.toggles += 1


class PresentationTest(unittest.TestCase):
    def test_fullscreen_toggles_window_only_on_change(self):
        api = Api()
        window = FakeWindow()
        runs_before = (dict(api.simulations.runs), dict(api.comparisons.runs))
        with mock.patch("webview.windows", [window]):
            self.assertEqual(api.set_fullscreen(True), {"fullscreen": True})
            self.assertEqual(api.set_fullscreen(True), {"fullscreen": True})
            self.assertEqual(api.set_fullscreen(False), {"fullscreen": False})
        self.assertEqual(window.toggles, 2)
        self.assertEqual((api.simulations.runs, api.comparisons.runs), runs_before)

    def test_fullscreen_without_window_fails_explicitly(self):
        with mock.patch("webview.windows", []):
            with self.assertRaises(RuntimeError):
                Api().set_fullscreen(True)


if __name__ == "__main__":
    unittest.main()
