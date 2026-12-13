"""Browser startup and reload check for the built web candidate."""
from pathlib import Path
import functools
import http.server
import threading
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "web" / "dist"
OUT = ROOT / "test-output"

def main():
    OUT.mkdir(exist_ok=True)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DIST))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                for name, viewport in [("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 390, "height": 844})]:
                    context = browser.new_context(viewport=viewport, is_mobile=name=="mobile", has_touch=name=="mobile")
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    url = f"http://127.0.0.1:{server.server_port}/index.html"
                    page.goto(url, wait_until="domcontentloaded")
                    expect(page.locator("#main")).not_to_be_empty(timeout=20000)
                    assert page.locator("#main").inner_text().strip(), f"{name}: empty startup screen"
                    assert "Knowledge Studio" in page.title(), f"{name}: unexpected title"
                    page.screenshot(path=str(OUT / f"{name}.png"))
                    page.reload(wait_until="domcontentloaded")
                    expect(page.locator("#main")).not_to_be_empty(timeout=20000)
                    assert not errors, f"{name}: uncaught browser errors: {errors[:3]}"
                    print(f"PASS {name}: startup and reload")
                    context.close()
                browser.close()
        finally:
            server.shutdown()
    print("Browser smoke checks only; editing, storage recovery and device behavior need separate tests.")

if __name__ == "__main__":
    main()
