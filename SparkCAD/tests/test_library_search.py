import unittest

from app.ui.library_panel import filter_component_items


class LibraryFilterTests(unittest.TestCase):
    def test_filter_matches_display_name_and_component_type(self):
        items = [
            ("Controllers", "Arduino Uno R3", "arduino_uno"),
            ("Passives",    "LED",            "led"),
            ("Actuators",  "Servo SG90",     "servo"),
        ]

        self.assertEqual(
            filter_component_items(items, "ardu"),
            [("Controllers", "Arduino Uno R3", "arduino_uno")],
        )
        self.assertEqual(
            filter_component_items(items, "led"),
            [("Passives", "LED", "led")],
        )
        self.assertEqual(
            filter_component_items(items, "sg90"),
            [("Actuators", "Servo SG90", "servo")],
        )
        self.assertEqual(filter_component_items(items, "missing"), [])

    def test_empty_query_returns_all_items(self):
        items = [
            ("Controllers", "Arduino Uno R3", "arduino_uno"),
            ("Passives",    "LED",            "led"),
        ]
        self.assertEqual(filter_component_items(items, ""), items)

    def test_case_insensitive_search(self):
        items = [
            ("Controllers", "Arduino Nano", "arduino_nano"),
        ]
        self.assertEqual(
            filter_component_items(items, "NANO"),
            [("Controllers", "Arduino Nano", "arduino_nano")],
        )



if __name__ == "__main__":
    unittest.main()
