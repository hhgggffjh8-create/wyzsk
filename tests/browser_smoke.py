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

def exercise_editor(page, name):
    # Use the application's existing route to isolate the authoring workflow;
    # all subsequent creation/cancel actions are actual browser button clicks.
    title = "CI knowledge package " + name
    page.evaluate("go('manager')")
    # Playwright 1.51 supports :visible selectors; use CSS for compatibility.
    create = page.locator("button:visible").filter(has_text="创建知识包").first
    expect(create).to_be_visible(timeout=10000)
    initial = page.evaluate("state.packages.length")
    create.click()
    dialog = page.get_by_role("dialog").filter(has_text="创建知识包")
    expect(dialog).to_be_visible()
    dialog.locator("input:visible").first.fill("CI cancelled package")
    confirmations = []
    def confirm_discard(prompt):
        confirmations.append((prompt.type, prompt.message))
        if prompt.type == "confirm" and any(word in prompt.message for word in ("关闭", "放弃", "丢失", "取消")):
            prompt.accept()
        else:
            prompt.dismiss()
    page.on("dialog", confirm_discard)
    try:
        dialog.get_by_role("button", name="取消", exact=True).click()
        expect(dialog).to_have_count(0)
    except Exception:
        page.screenshot(path=str(OUT / f"{name}-cancel-failure.png"))
        print("Cancel diagnostics:", page.evaluate("""() => ({
            overlays: document.querySelectorAll('#overlay .modalcover').length,
            title: document.querySelector('#overlay .modal h2')?.innerText,
            buttons: [...document.querySelectorAll('#overlay button')].map(b => ({
                text: b.innerText, disabled: b.disabled, inert: !!b.closest('[inert]'),
                ariaDisabled: b.getAttribute('aria-disabled')
            })),
            toast: document.querySelector('#toast')?.innerText
        })"""), "native confirmations:", confirmations, flush=True)
        raise
    finally:
        page.remove_listener("dialog", confirm_discard)
    assert all(kind == "confirm" and any(word in msg for word in ("关闭", "放弃", "丢失", "取消")) for kind, msg in confirmations), confirmations
    assert page.evaluate("state.packages.length") == initial, "cancel changed package count"
    create.click()
    expect(dialog).to_be_visible()
    dialog.locator("input:visible").first.fill(title)
    dialog.get_by_role("button", name="创建并进入", exact=True).click()
    expect(dialog).to_have_count(0)
    page.wait_for_function("title => state.packages.some(p => p.title === title)", arg=title)
    created = page.evaluate("title => state.packages.find(p => p.title === title)", title)
    assert len(created["boards"]) == 1, "new package should contain one initial board"
    assert page.evaluate("state.packages.length") == initial + 1, "unexpected package count"
    page.screenshot(path=str(OUT / f"{name}-editor.png"))
    # Wait for the authoritative IndexedDB record, not an arbitrary sleep.
    page.wait_for_function("""async title => {
        try {
            const saved = await readDB();
            return !!saved?.packages?.some(p => p.title === title);
        } catch (_) { return false; }
    }""", arg=title, timeout=20000)
    page.reload(wait_until="domcontentloaded")
    expect(page.locator("#main")).not_to_be_empty(timeout=20000)
    page.wait_for_function("title => state.packages.some(p => p.title === title)", arg=title)
    assert page.evaluate("title => state.packages.filter(p => p.title === title).length", title) == 1
    print(f"PASS {name}: create, cancel, IndexedDB persistence and reload")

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
                    exercise_editor(page, name)
                    assert not errors, f"{name}: uncaught browser errors: {errors[:3]}"
                    print(f"PASS {name}: startup and reload")
                    context.close()
                browser.close()
        finally:
            server.shutdown()
    print("Browser smoke, package codec and package creation persistence checks. Full editing, recovery and Android hardware tests remain separate.")

if __name__ == "__main__":
    main()
