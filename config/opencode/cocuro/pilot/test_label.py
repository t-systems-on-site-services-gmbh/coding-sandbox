import unittest

from label import display_label


class DisplayLabelTest(unittest.TestCase):
    def test_trims_a_label(self):
        self.assertEqual(display_label(" Projekt "), "Projekt")

    def test_uses_fallback_for_empty_input(self):
        self.assertEqual(display_label(""), "(ohne Titel)")
