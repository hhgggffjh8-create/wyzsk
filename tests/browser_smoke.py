"""Browser startup and reload check for the built web candidate."""
from pathlib import Path
import base64
import functools
import http.server
import threading
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "web" / "dist"
OUT = ROOT / "test-output"
SAMPLE = ROOT / "web" / "examples" / "sample.kspkg"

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
                    page.wait_for_function("typeof u89Decode === 'function' && typeof u89Encode === 'function'")
                    result = page.evaluate("""async encoded => {
                        const raw = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
                        const sample = new File([raw], 'sample.kspkg');
                        const original = await u89Decode(sample);
                        const encodedAgain = await u89Encode(original.p, original.rs, original.manifest);
                        const restored = await u89Decode(new File([encodedAgain.blob], 'roundtrip.kspkg'));
                        let rejected = false;
                        try { await u89Decode(new File([new Uint8Array([1,2,3])], 'invalid.kspkg')); }
                        catch (_) { rejected = true; }
                        return {
                            sameId: original.p.id === restored.p.id,
                            sameTitle: original.p.title === restored.p.title,
                            sameBoards: original.p.boards.length === restored.p.boards.length,
                            sameResources: original.rs.length === restored.rs.length,
                            rejected
                        };
                    }""", base64.b64encode(SAMPLE.read_bytes()).decode("ascii"))
                    assert all(result.values()), f"{name}: package roundtrip failed: {result}"
                    print(f"PASS {name}: knowledge package codec roundtrip and invalid file rejection")
                    page.reload(wait_until="domcontentloaded")
                    expect(page.locator("#main")).not_to_be_empty(timeout=20000)
                    assert not errors, f"{name}: uncaught browser errors: {errors[:3]}"
                    print(f"PASS {name}: startup and reload")
                    context.close()
                browser.close()
        finally:
            server.shutdown()
    print("Browser smoke and package codec checks only; editor interaction, storage recovery and device behavior need separate tests.")

if __name__ == "__main__":
    main()
