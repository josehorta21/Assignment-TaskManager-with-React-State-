"""Scan the rendered workspace and its transient states using axe's WCAG A/AA rules."""

import argparse
import json
import platform
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


AXE = Path(__file__).resolve().parents[1] / "node_modules/axe-core/axe.min.js"
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22a", "wcag22aa"]
VIEWPORTS = [(1280, 800), (320, 780)]
SCAN = """async tags => {
    const result = await axe.run(document, {runOnly: {type: 'tag', values: tags}});
    const findings = rules => rules.map(({id, impact, nodes}) => ({
        id, impact, elements: nodes.map(node => ({
            target: node.target, reason: node.failureSummary || node.any[0]?.message ||
                node.all[0]?.message || node.none[0]?.message
        }))
    }));
    return {
        evaluatedRuleIds: ['passes', 'violations', 'incomplete', 'inapplicable']
            .flatMap(key => result[key].map(rule => rule.id)),
        passedRules: result.passes.length, inapplicableRules: result.inapplicable.length,
        violations: findings(result.violations), incomplete: findings(result.incomplete)
    };
}"""


def scan(page, label, states):
    result = page.evaluate(SCAN, TAGS)
    if not result["passedRules"]:
        raise RuntimeError(f"No rule produced a passing observation for {label}")
    states.append({"state": label, **result})
    print(f"{label}: {len(result['violations'])} violations, {len(result['incomplete'])} incomplete")


def prepare(browser, url, viewport, blocked=False):
    page = browser.new_page(viewport={"width": viewport[0], "height": viewport[1]})
    if blocked:
        page.add_init_script("""Object.defineProperty(window, 'localStorage', {
            get() { throw new DOMException('Storage blocked for this test', 'SecurityError'); }
        })""")
    page.goto(url)
    expect(page.get_by_role("heading", name="Task Manager", exact=True)).to_be_visible()
    page.add_script_tag(path=AXE)
    return page


def examine(browser, url, viewport):
    states = []
    page = prepare(browser, url, viewport)
    try:
        engine = page.evaluate("tags => ({version: axe.version, rules: axe.getRules(tags).map(r => r.ruleId).sort()})", TAGS)
        scan(page, "empty", states)
        new_task = page.get_by_role("textbox", name="New task")
        for title in ["Read the plan", "Share results"]:
            new_task.fill(title)
            new_task.press("Enter")
            expect(page.get_by_text(title, exact=True)).to_be_visible()
        item = page.get_by_role("listitem").filter(has_text="Read the plan")
        item.get_by_role("button", name="Edit", exact=True).click()
        edit = page.get_by_role("textbox", name="Task title")
        expect(edit).to_be_focused()
        scan(page, "editing", states)
        edit.fill("   ")
        page.get_by_role("button", name="Save", exact=True).click()
        expect(edit).to_have_attribute("aria-invalid", "true")
        expect(page.get_by_role("alert")).to_have_text("Enter a task title.")
        scan(page, "invalid edit", states)
        page.get_by_role("button", name="Cancel", exact=True).click()
        item.get_by_role("button", name="Complete", exact=True).click()
        completed = page.get_by_role("button", name="Completed", exact=True)
        completed.click()
        expect(completed).to_have_attribute("aria-pressed", "true")
        expect(page.get_by_role("listitem")).to_have_count(1)
        scan(page, "completed filter", states)
        new_task.fill("New pending task")
        new_task.press("Enter")
        expect(page.get_by_role("button", name="Show pending tasks")).to_be_visible()
        scan(page, "filtered addition notice", states)
        item.get_by_role("button", name="Delete", exact=True).click()
        undo = page.get_by_role("button", name="Undo deletion", exact=True)
        expect(undo).to_be_focused()
        expect(page.get_by_role("listitem")).to_have_count(0)
        scan(page, "deleted with undo available", states)
        undo.click()
        expect(item).to_be_visible()
        expect(undo).to_have_count(0)
        scan(page, "deletion restored", states)
    finally:
        page.close()
    page = prepare(browser, url, viewport, blocked=True)
    try:
        expect(page.get_by_role("alert")).to_contain_text("Browser storage is unavailable.")
        scan(page, "storage warning", states)
    finally:
        page.close()
    return engine, {"viewport": {"width": viewport[0], "height": viewport[1]}, "states": states}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:5173")
    parser.add_argument("--label", default="local")
    parser.add_argument("--browser-executable")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    runs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.browser_executable)
        chromium_version = browser.version
        for viewport in VIEWPORTS:
            engine, result = examine(browser, args.url, viewport)
            runs.append(result)
        browser.close()
    states = [state for run in runs for state in run["states"]]
    evaluated_rules = sorted({rule for state in states for rule in state.pop("evaluatedRuleIds")})
    totals = {
        "scans": len(states),
        "violationRuleOccurrences": sum(len(s["violations"]) for s in states),
        "incompleteRuleOccurrences": sum(len(s["incomplete"]) for s in states),
    }
    if args.output:
        report = {
            "build": args.label, "executedUTC": datetime.now(timezone.utc).isoformat(),
            "browser": f"Chromium {chromium_version}", "platform": platform.system(),
            "playwright": version("playwright"), "axeCore": engine["version"], "tags": TAGS,
            "evaluatedRuleIds": evaluated_rules,
            "taggedRulesOutsideDefaultRun": sorted(set(engine["rules"]) - set(evaluated_rules)),
            "runs": runs, "totals": totals,
            "limits": "Automated checks of these UI states. Manual keyboard, screen-reader, physical-device and native input-method testing are separate."
        }
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(totals))
    return int(bool(totals["violationRuleOccurrences"] or totals["incompleteRuleOccurrences"]))


if __name__ == "__main__":
    raise SystemExit(main())
