"""Measure Task Manager layout through a running Chromium browser."""

import argparse
import json
import platform
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_observation import observe_until


WIDTHS = (320, 375, 480, 481, 768, 1280)
SCENARIOS = {
    "empty": (),
    "ordinary": ("Read the test plan", "Review results"),
    "long": ("Coordinate the release checklist for the end-of-quarter demonstration",
             "AD361_Confirmation_Evidence_2026_Regression_Review_Complete"),
}
# Offscreen content below the fold is allowed: this study measures horizontal reflow.
MEASURE_LAYOUT = """
() => {
    const viewport = document.documentElement.clientWidth;
    const bounds = [...document.querySelectorAll('h1, input, button, .tm-item-title, .tm-status')]
      .map(el => {
        const rect = el.getBoundingClientRect();
        return {
          item: el.matches('input') ? 'Title input' : el.textContent.trim(),
          left: Number(rect.left.toFixed(2)), right: Number(rect.right.toFixed(2)),
          width: Number(rect.width.toFixed(2))
        };
      });
    return {viewport, document_width: document.documentElement.scrollWidth, bounds};
}
"""


def evaluate(page, titles):
    for title in titles:
        page.get_by_role("textbox").fill(title)
        page.get_by_role("button", name="Add Task").click()
    if titles:
        page.get_by_role("listitem").first.get_by_role("button", name="Complete", exact=True).click()
        observe_until(lambda: page.get_by_text("1 of 2 tasks completed", exact=True).is_visible(), True)
    # Interactions may scroll an overflowing page to its last button. Measure at the starting edge.
    page.evaluate("window.scrollTo(0, 0)")
    measured = page.evaluate(MEASURE_LAYOUT)
    width = measured["viewport"]
    failures = []
    if measured["document_width"] > width + 1:
        failures.append(f"Document is {measured['document_width']} px wide at {width} px")
    for element in measured["bounds"]:
        if element["left"] < -1 or element["right"] > width + 1 or element["width"] <= 0:
            failures.append(f"{element['item']!r} spans x={element['left']}…{element['right']}")
    rows = page.get_by_role("listitem")
    if rows.count() != len(titles):
        failures.append("Incorrect number of visible tasks")
    if titles and not page.get_by_text("1 of 2 tasks completed", exact=True).is_visible():
        failures.append("First row could not be marked complete")
    return measured, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:5173")
    parser.add_argument("--browser-executable", help="Optional Chromium executable")
    parser.add_argument("--label", default="local")
    parser.add_argument("--output", type=Path, help="Optional JSON measurement report")
    parser.add_argument("--screenshot", type=Path, help="Save the actual 320 px ordinary state")
    args = parser.parse_args()
    cases = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser_executable)
        browser_version = browser.version
        for width in WIDTHS:
            for scenario, titles in SCENARIOS.items():
                page = browser.new_page(viewport={"width": width, "height": 780}, device_scale_factor=1)
                try:
                    page.goto(args.url)
                    page.get_by_role("textbox").wait_for()
                    measurement, failures = evaluate(page, titles)
                    if width == 320 and scenario == "ordinary" and args.screenshot:
                        page.mouse.move(0, 0)
                        page.screenshot(path=str(args.screenshot), animations="disabled", caret="hide")
                finally:
                    page.close()
                case = {"id": f"RF-{width}-{scenario}", "width": width, "scenario": scenario,
                        "status": "FAIL" if failures else "PASS", "observed": measurement,
                        "failures": failures}
                cases.append(case)
                print(f"{case['status']:4}  {case['id']:16}  document width {measurement['document_width']}")
        browser.close()
    passed = sum(case["status"] == "PASS" for case in cases)
    print(f"{passed}/{len(cases)} passed")
    if args.output:
        result = {"build": args.label, "executed_utc": datetime.now(timezone.utc).isoformat(),
                  "browser": f"Chromium {browser_version}", "python": platform.python_version(),
                  "playwright": version("playwright"), "passed": passed, "executed": len(cases),
                  "cases": cases}
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return int(passed != len(cases))


if __name__ == "__main__":
    raise SystemExit(main())
