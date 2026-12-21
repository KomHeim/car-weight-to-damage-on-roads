import subprocess
import sys
import unittest
from pathlib import Path

from road_wear import axle_score, axle_wear, relative_wear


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


FIXTURES = [
    ([900, 600], 1),
    ([1350, 900], 5.0625),
    ([6000, 10000], 14376.988672521318),
    ([6000, 5000, 5000], 3240.42255313733),
]


class AxleTests(unittest.TestCase):
    def test_synthetic_examples(self):
        for loads, expected in FIXTURES:
            with self.subTest(loads=loads):
                self.assertAlmostEqual(axle_wear(loads, [900, 600]), expected)
        self.assertAlmostEqual(axle_wear([6000, 10000], [6000, 5000, 5000]), 4.44, places=2)

    def test_proportional_split_matches_quick_mode(self):
        self.assertEqual(axle_wear([1350, 900], [900, 600]), relative_wear(2250, 1500))
        self.assertEqual(axle_score([1.5, 2]), 1.5 ** 4 + 16)

    def test_invalid_loads(self):
        for loads in [[], [0], [1, -2], [float("inf")], [float("nan")], [1e100]]:
            with self.subTest(loads=loads):
                with self.assertRaises(ValueError):
                    axle_wear(loads, [900])
                with self.assertRaises(ValueError):
                    axle_wear([900], loads)


class CommandLineTests(unittest.TestCase):
    def run_cli(self, *args):
        script = Path(__file__).with_name("road_wear.py")
        return subprocess.run([sys.executable, script, *args], capture_output=True, text=True)

    def test_default_reference(self):
        result = self.run_cli("2250")
        self.assertIn("Reference: 1,500 kg", result.stdout)
        self.assertIn("5.06×", result.stdout)

    def test_axle_cli(self):
        result = self.run_cli("--reference-axles", "900", "600", "--axles", "6000", "10000")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("16,000 kg", result.stdout)
        self.assertIn("Estimated relative pavement wear per pass: 14,376.9887×", result.stdout)
        for args in [[], ["--reference", "1500"], ["--reference-axles", "nan"],
                     ["--reference-axles", "900", "--reference", "1500"]]:
            self.assertEqual(self.run_cli("--axles", "900", *args).returncode, 2)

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
