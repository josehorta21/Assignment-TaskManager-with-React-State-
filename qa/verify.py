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
    for step in ("lint", "coverage", "build"):
        run(["npm", "run", step], output / f"{step}.txt")
    for name in ("lcov.info", "summary.txt"):
        shutil.copyfile(ROOT / "qa/evidence/coverage" / name, output / name)

    handler = partial(AssetHandler, directory=str(ROOT / "dist"))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        url = f"http://127.0.0.1:{server.server_port}"
        try:
            for browser in ("chromium", "firefox"):
                command = [sys.executable, "qa/black-box.py", "--browser", browser, "--url", url,
                           "--label", os.getenv("GITHUB_SHA", "local production build"),
                           "--output", str(output / f"{browser}.json")]
                if browser == "chromium" and args.chromium_executable:
                    command.extend(["--browser-executable", args.chromium_executable])
                run(command, output / f"{browser}.txt")
        finally:
            server.shutdown()
            worker.join()
    print(f"Checks passed. Reports: {output}")


if __name__ == "__main__":
    main()
