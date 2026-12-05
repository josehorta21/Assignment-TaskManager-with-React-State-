"""Check rendered task-list text contrast in three UI states using axe-core and Chromium."""
import argparse
import base64
from datetime import datetime, timezone
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
VIEWPORT = {"width": 1280, "height": 800}

AXE_RUN = """async () => {
  const result = await axe.run(document, {runOnly: ['color-contrast']});
  const outcomes = {};
  for (const key of ['violations', 'passes', 'incomplete', 'inapplicable']) {
    outcomes[key] = result[key].flatMap(rule => rule.nodes.map(n => {
      const check = n.any[0];
      const el = n.target.length === 1 && typeof n.target[0] === 'string'
        ? document.querySelector(n.target[0]) : null;
      const tmClass = el && [...el.classList].find(c => c.startsWith('tm-'));
      return {selector: tmClass ? '.' + tmClass : null, target: n.target,
        html: n.html, data: check?.data, message: check?.message};
    }));
  }
  return outcomes;
}"""

# Axe cannot determine a background gradient. Compare screenshots while changing
# only glyph color, leaving the actual gradients at their real screen coordinates.
SAMPLES = """async ({images, selectors}) => {
  const pixels = await Promise.all(images.map(async image => {
    const img = new Image();
    img.src = 'data:image/png;base64,' + image;
    await img.decode();
    const canvas = document.createElement('canvas');
    canvas.width = img.width;
    canvas.height = img.height;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    return ctx.getImageData(0, 0, img.width, img.height);
  }));
  const [clear, black, white] = pixels;
  function luminance(rgb) {
    const lin = rgb.map(raw => {
      const c = raw / 255;
      return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
    });
    return lin[0] * 0.2126 + lin[1] * 0.7152 + lin[2] * 0.0722;
  }
  return selectors.map(selector => {
    const el = document.querySelector(selector);
    if (!el) throw Error('Missing gradient text: ' + selector);
    for (let node = el; node; node = node.parentElement) {
      if (getComputedStyle(node).opacity !== '1') throw Error('Translucent element: ' + selector);
    }
    if (!getComputedStyle(el).color.startsWith('rgb(')) throw Error('Expected opaque sRGB text: ' + selector);
    const rgb = getComputedStyle(el).color.match(/\\d+/g).map(Number);
    const fg = luminance(rgb);
    const rect = el.getBoundingClientRect();
    let minimum = Infinity, maximum = 0, count = 0, below = 0, worstBackground = null;
    for (let y = Math.ceil(rect.top); y < Math.floor(rect.bottom); y++) {
      for (let x = Math.ceil(rect.left); x < Math.floor(rect.right); x++) {
        const i = 4 * (y * clear.width + x);
        if (white.data[i] - black.data[i] < 20) continue;
        const bg = [...clear.data.slice(i, i + 3)];
        const lum = luminance(bg);
        const ratio = (Math.max(fg, lum) + 0.05) / (Math.min(fg, lum) + 0.05);
        if (ratio < minimum) {minimum = ratio; worstBackground = bg;}
        maximum = Math.max(maximum, ratio);
        count++;
        if (ratio < 4.5) below++;
      }
    }
    if (!count) throw Error('No glyph footprint found: ' + selector);
    return {selector, text: el.textContent.trim(), foregroundRGB: rgb,
      worstBackgroundRGB: worstBackground, minimum: Number(minimum.toFixed(3)),
      maximum: Number(maximum.toFixed(3)), sampledPixels: count, belowThreshold: below,
      result: below ? 'FAIL' : 'PASS'};
  });
}"""


def gradient_samples(page, selectors):
    # These standalone labels have opaque foregrounds and no translucent ancestor.
    images = []
    for color in ['transparent', 'black', 'white']:
        css = ', '.join(selectors) + ' { color: ' + color + ' !important; transition: none !important; }'
        shot = page.screenshot(style=css, animations='disabled', caret='hide')
        images.append(base64.b64encode(shot).decode('ascii'))
    return page.evaluate(SAMPLES, {'images': images, 'selectors': selectors})


def coverage_errors(state, run):
    gradient_targets = {'.tm-add-button', '.tm-empty' if state == 'empty' else '.tm-summary'}
    allowed_gradients = gradient_targets | {'.tm-title'}
    required = {'.tm-input'}
    if state != 'empty':
        required.update({'.tm-item-title', '.tm-status', '.tm-toggle-button'})

    errors = []
    samples = {s['selector']: s for s in run['gradientTextSamples']}
    for target in sorted(gradient_targets):
        sample = samples.get(target)
        if not sample or sample['sampledPixels'] <= 0 or sample['result'] != 'PASS':
            errors.append(f'No passing background sample for {target}')

    modes = ['axe'] if state == 'empty' else ['axe', 'toggleHoverAxe']
    for mode in modes:
        outcomes = run.get(mode, {})
        passed = {n['selector'] for n in outcomes.get('passes', [])}
        gradients = set()
        for node in outcomes.get('incomplete', []):
            if (node['selector'] in allowed_gradients
                    and (node['data'] or {}).get('messageKey') == 'bgGradient'):
                gradients.add(node['selector'])
            else:
                errors.append(f"{mode}: unexpected incomplete result for {node['target']}")
        for node in outcomes.get('violations', []):
            errors.append(f"{mode}: insufficient contrast at {node['target']}")
        for target in sorted(required - passed):
            errors.append(f'{mode}: missing affirmative axe result for {target}')
        for target in sorted(allowed_gradients - passed - gradients):
            errors.append(f'{mode}: missing outcome for {target}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:5173')
    parser.add_argument('--browser-executable')
    parser.add_argument('--label', default='local')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    runs = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.browser_executable)
        page = browser.new_page(viewport=VIEWPORT, device_scale_factor=1, reduced_motion='reduce')
        page.goto(args.url)
        page.get_by_role('textbox').wait_for()
        page.add_script_tag(path=ROOT / 'node_modules/axe-core/axe.min.js')
        for state in ['empty', 'pending', 'completed']:
            if state == 'pending':
                page.get_by_role('textbox').fill('Read testing notes')
                page.get_by_role('button', name='Add Task', exact=True).click()
            if state == 'completed':
                page.get_by_role('button', name='Complete', exact=True).click()
            page.mouse.move(0, 0)
            page.evaluate('() => Promise.all(document.getAnimations().map(a => a.finished))')
            axe = page.evaluate(AXE_RUN)
            selectors = ['.tm-empty' if state == 'empty' else '.tm-summary', '.tm-add-button']
            samples = gradient_samples(page, selectors)
            run = {'axe': axe, 'gradientTextSamples': samples}
            if state != 'empty':
                toggle = page.get_by_role('button', name='Complete' if state == 'pending' else 'Undo', exact=True)
                toggle.hover()
                page.evaluate('() => Promise.all(document.getAnimations().map(a => a.finished))')
                run['toggleHoverAxe'] = page.evaluate(AXE_RUN)
            runs[state] = run
        report = {'build': args.label, 'executedUTC': datetime.now(timezone.utc).isoformat(),
                  'platform': page.evaluate('navigator.platform'), 'browser': browser.version,
                  'viewport': VIEWPORT, 'deviceScaleFactor': 1, 'axeCore': page.evaluate('axe.version'),
                  'rule': 'color-contrast', 'states': runs}
        browser.close()
    if args.output:
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    failed = False
    for state, run in runs.items():
        errors = coverage_errors(state, run)
        failed |= bool(errors)
        print(f"{state}: {'FAIL' if errors else 'PASS'}")
        for error in errors:
            print(f'  {error}')
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
