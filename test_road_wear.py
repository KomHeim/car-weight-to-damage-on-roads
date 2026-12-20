import subprocess
import sys
import unittest
from pathlib import Path

from road_wear import relative_wear


class RoadWearTests(unittest.TestCase):
    def test_equal_weights(self):
        self.assertEqual(relative_wear(1500, 1500), 1)

    def test_double_weight(self):
        self.assertEqual(relative_wear(2000, 1000), 16)

    def test_half_weight(self):
        self.assertEqual(relative_wear(1000, 2000), 1 / 16)

    def test_default_example(self):
        self.assertEqual(relative_wear(2250), 5.0625)

    def test_invalid_weights(self):
        for kg in [0, -1, float("inf"), float("nan")]:
            with self.subTest(kg=kg):
                with self.assertRaises(ValueError):
                    relative_wear(kg, 1000)
                with self.assertRaises(ValueError):
                    relative_wear(1000, kg)


class CommandLineTests(unittest.TestCase):
    def run_cli(self, *args):
        script = Path(__file__).with_name("road_wear.py")
        return subprocess.run([sys.executable, script, *args], capture_output=True, text=True)

    def test_compare_multiple_cars(self):
        result = self.run_cli("1000", "1250", "2000", "--reference", "1000")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1,000 kg", result.stdout)
        self.assertIn("2.44×", result.stdout)
        self.assertIn("16.00×", result.stdout)

    def test_reject_invalid_input(self):
        for value in ["0", "-1", "10000", "1.5", "car"]:
            with self.subTest(value=value):
                result = self.run_cli(value)
                self.assertEqual(result.returncode, 2)
                self.assertIn("1 to 9999 kg", result.stderr)


if __name__ == "__main__":
    unittest.main()
