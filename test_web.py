"""Optional browser regression tests for the standalone Pages calculator."""

import os
import unittest
from pathlib import Path

from road_wear import axle_wear, format_axle_wear, multiplier, relative_wear
from test_road_wear import FIXTURES

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


@unittest.skipUnless(sync_playwright, "Browser tests require Playwright and Chromium")
class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        cls.browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
        self.boxes = self.page.locator("fieldset").all()
        self.result = self.page.locator("#axleWear")

    def enter(self, box, loads):
        fields = box.locator("input")
        while fields.count() < len(loads):
            box.get_by_text("+ Add axle").click()
        while fields.count() > len(loads):
            box.get_by_text("Remove").last.click()
        for field, load in zip(fields.all(), loads):
            field.fill(str(load))

    def test_quick_mode(self):
        page = self.page
        self.assertTrue(page.locator("#quick").is_visible())
        self.assertEqual(page.inner_text("#wear"), "5.06×")
        page.fill("#comparison", "3000")
        self.assertEqual(page.inner_text("#wear"), multiplier(relative_wear(3000)))
        page.get_by_text("Compare by axle load").click()
        page.get_by_text("Quick car comparison").click()
        page.click("#swap")
        self.assertEqual(page.inner_text("#wear"), "0.06×")
        page.fill("#reference", "0")
        self.assertEqual(page.inner_text("#wear"), "—")
        page.click("#reset")
        self.assertEqual(page.inner_text("#wear"), "5.06×")

    def test_axle_results(self):
        self.page.get_by_text("Compare by axle load").click()
        ref, comparison = self.boxes
        self.enter(ref, [900, 600])
        for loads, expected in FIXTURES:
            self.enter(comparison, loads)
            ratio = axle_wear(loads, [900, 600])
            self.assertAlmostEqual(ratio, expected)
            self.assertEqual(self.result.inner_text(), format_axle_wear(ratio))
            self.assertEqual(comparison.locator("strong").inner_text(), f"Total: {sum(loads):,} kg")
        self.enter(ref, [6000, 10000])
        reverse = axle_wear([6000, 5000, 5000], [6000, 10000])
        self.assertEqual(self.result.inner_text(), format_axle_wear(reverse))

    def test_invalid_loads(self):
        self.page.get_by_text("Compare by axle load").click()
        for box in self.boxes:
            self.enter(box, [900, 600])
        for box in self.boxes:
            for loads in [[0], [-1], [""], []]:
                self.enter(box, loads)
                self.assertEqual(self.result.inner_text(), "—")
                self.assertTrue(box.locator("small").inner_text())
            self.enter(box, [900, 600])
        for value in ["NaN", "Infinity", "-Infinity"]:
            with self.assertRaisesRegex(Exception, "positive, finite"):
                self.page.evaluate(f"axleScore([900, {value}])")
