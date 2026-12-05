"""Build the app, serve the built assets on loopback, and retain fresh QA reports."""

import argparse
import os
import shutil
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]


class AssetHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def run(command, log):
    print("Running", " ".join(map(str, command)), flush=True)
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, check=False)
    if result.returncode:
        print(log.read_text(encoding="utf-8", errors="replace"), file=sys.stderr)
        raise SystemExit(result.returncode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Directory for reports from this run")
    parser.add_argument("--chromium-executable", help="Override Playwright's bundled Chromium")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    run(["npm", "run", "lint"], output / "lint.txt")
    run(["npm", "run", "coverage", "--", f"--coverage.reportsDirectory={output / 'coverage'}"],
        output / "components.txt")
    run(["npm", "run", "build"], output / "build.txt")
    run(["npm", "run", "build:demo"], output / "portable-build.txt")
    portable_args = ["--chromium-executable", args.chromium_executable] if args.chromium_executable else []
    run([sys.executable, "qa/portable-demo.py", *portable_args], output / "portable-demo.txt")
    shutil.copy2(ROOT / "dist/task-manager-demo.html", output / "task-manager-demo.html")
    run(["node", "qa/mutation.mjs", str(output / "mutations.json")], output / "mutations.txt")

    handler = partial(AssetHandler, directory=str(ROOT / "dist"))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        url = f"http://127.0.0.1:{server.server_port}"
        try:
            label = os.getenv("GITHUB_SHA", "local production build")
            chromium_args = ["--browser-executable", args.chromium_executable] if args.chromium_executable else []
            for browser in ("chromium", "firefox"):
                command = [sys.executable, "qa/black-box.py", "--browser", browser, "--url", url,
                           "--label", label,
                           "--output", str(output / f"{browser}.json")]
                if browser == "chromium":
                    command.extend(chromium_args)
                run(command, output / f"{browser}.txt")
                journeys = [sys.executable, "qa/workspace-journeys.py", "--browser", browser,
                            "--url", url, "--label", label,
                            "--output", str(output / f"workspace-{browser}.json")]
                if browser == "chromium":
                    journeys.extend(chromium_args)
                run(journeys, output / f"workspace-{browser}.txt")
            for script in ("reflow", "contrast", "state-model", "workspace-accessibility"):
                command = [sys.executable, f"qa/{script}.py", "--url", url, "--label", label,
                           "--output", str(output / f"{script}.json"), *chromium_args]
                run(command, output / f"{script}.txt")
        finally:
            server.shutdown()
            worker.join()
    print(f"Checks passed. Reports: {output}")


if __name__ == "__main__":
    main()
