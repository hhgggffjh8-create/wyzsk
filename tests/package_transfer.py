"""Exercise the real file exchange between two isolated browser profiles."""
import io
import re
import zipfile
from tempfile import TemporaryDirectory

from playwright.sync_api import expect


def transfer_archive(data, *, strip_manifest=False):
    """Rebuild the ZIP with valid CRCs so the portable integrity checks are exercised."""
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as src, zipfile.ZipFile(buf, "w") as dest:
        for name in src.namelist():
            if strip_manifest and name == "portable-manifest.json":
                continue
            raw = src.read(name)
            if not strip_manifest and name == "package.json":
                raw = raw.replace(b"Momentum", b"Tampered")
                assert raw != src.read(name)
            dest.writestr(name, raw)
    return buf.getvalue()


def exercise_transfer(browser, url, out):
    title = "Momentum · 动量实验"
    subtitle = "保持质量不变，速度加倍时动量如何变化？"
    errors = []

    def start(width, height, mobile=False):
        page = browser.new_page(viewport={"width": width, "height": height},
                                is_mobile=mobile, has_touch=mobile)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(url)
        page.wait_for_function('u91Startup.includes("初始化完成")')
        return page

    def button(scope, name):
        return scope.get_by_role("button", name=name, exact=True)

    def shot(page, name):
        page.screenshot(path=out / f"transfer-{name}.png", animations="disabled")

    desktop = start(1440, 900)
    button(desktop, "＋ 新建知识包").click()
    dialog = desktop.get_by_role("dialog")
    dialog.locator("input:visible").first.fill(title)
    shot(desktop, "01-create")
    button(dialog, "创建并进入").click()
    button(desktop, "封面模板").click()
    button(dialog, "科学图示").click()
    desktop.get_by_label("封面副标题").fill(subtitle)
    shot(desktop, "02-template")
    button(dialog, "添加封面").click()
    desktop.wait_for_function("pack().boards.length === 2")
    original = desktop.evaluate("({id: pack().id, boards: pack().boards.map(b => b.id)})")
    shot(desktop, "03-edited")
    button(desktop, "发布检查及导出").click()
    shot(desktop, "04-publish")
    for label in ["导出 ZIP", "导出独立 HTML", "导出全馆备份"]:
        expect(button(dialog, label)).to_be_visible()
    button(dialog, "导出到手机").click()
    download = button(dialog, "下载 .kspkg")
    expect(download).to_be_disabled()
    dialog.get_by_role("checkbox").check()
    shot(desktop, "05-export")
    with desktop.expect_download() as event:
        download.click()
    assert event.value.suggested_filename.endswith(".kspkg")
    data = event.value.path().read_bytes()
    desktop.close()

    # A second real export includes two HTML resources joined by a data link.
    demo = start(1440, 900)
    button(demo, "内置案例").click()
    card = demo.locator("article").filter(has_text="HTML 组件通信")
    button(card, "创建独立案例").click()
    button(demo, "发布检查及导出").click()
    demo_dialog = demo.get_by_role("dialog")
    button(demo_dialog, "导出到手机").click()
    expect(demo_dialog).to_contain_text("2 个 HTML 组件")
    demo_dialog.get_by_role("checkbox").check()
    shot(demo, "12-html-export")
    with demo.expect_download() as event:
        button(demo_dialog, "下载 .kspkg").click()
    interactive = event.value.path().read_bytes()
    demo.close()

    phone = start(360, 800, True)
    before = phone.evaluate("state.packages.map(p => p.id)")
    shot(phone, "06-library")
    dialog = phone.get_by_role("dialog")
    button(phone, "导入知识包").click()
    file = dialog.get_by_label("选择知识包文件")
    submit = button(dialog, "导入独立副本")

    def select(raw, filename="experiment.kspkg"):
        file.set_input_files({"name": filename, "mimeType": "application/zip", "buffer": raw})

    select(transfer_archive(data))
    expect(dialog).to_contain_text("完整性校验失败")
    expect(submit).to_have_count(0)
    shot(phone, "07-reject")
    legacy = transfer_archive(data, strip_manifest=True)
    select(legacy)
    expect(dialog).to_contain_text("缺少 .kspkg 完整性清单")
    select(legacy, "old.zip")
    expect(dialog).to_contain_text("旧版 ZIP 无 SHA-256 清单")
    expect(submit).to_be_disabled()
    select(data)
    expect(dialog).to_contain_text("SHA-256 校验通过")
    expect(submit).to_be_disabled()
    expect(dialog).to_contain_text(title)
    shot(phone, "08-review")
    assert phone.evaluate("state.packages.map(p => p.id)") == before
    dialog.get_by_role("checkbox").check()
    submit.click()
    expect(dialog).to_contain_text("已保存到本机")
    shot(phone, "09-saved")
    stored = phone.evaluate("async () => (await r26Get('state')).packages")
    assert [p["id"] for p in stored[:-1]] == before
    copy = stored[-1]
    assert copy["id"] != original["id"] and copy["title"] == title
    assert len(copy["boards"]) == 2
    assert not set(original["boards"]).intersection(b["id"] for b in copy["boards"])
    button(dialog, "开始学习").click()
    frame = phone.frame_locator("iframe.u77frame")
    expect(frame.locator("body")).to_contain_text(subtitle)
    expect(button(frame, "放大组件")).to_have_count(0)
    assert phone.evaluate("id => screen === 'reader' && wk13Active.id === id", copy["id"])
    shot(phone, "10-learner")
    phone.reload()
    phone.wait_for_function('u91Startup.includes("初始化完成")')
    button(phone, "打开 " + title).click()
    expect(frame.locator("body")).to_contain_text(subtitle)
    shot(phone, "11-reopen")
    phone.close()

    phone = start(390, 844, True)
    button(phone, "工具").click()
    button(phone, "导入知识包").click()
    dialog = phone.get_by_role("dialog")
    file = dialog.get_by_label("选择知识包文件")
    select(interactive, "components.kspkg")
    expect(dialog).to_contain_text("2 个 HTML 组件")
    button(dialog, "取消").click()
    expect(dialog).to_have_count(0)
    initial = phone.evaluate("state.packages.length")
    assert initial == len(before)
    button(phone, "导入知识包").click()
    select(interactive, "components.kspkg")
    dialog.get_by_role("checkbox").check()
    button(dialog, "导入独立副本").click()
    button(dialog, "开始学习").click()
    components = phone.frame_locator("iframe.u77frame").locator("iframe")
    expect(components).to_have_count(2)
    counter = components.first.content_frame
    calculator = components.last.content_frame
    expect(calculator.locator("#result")).to_have_text("0.00 m/s²")
    shot(phone, "13-interactive")
    counter.locator("#add").click()
    expect(counter.locator("#value")).to_have_text("1")
    expect(calculator.locator("#result")).to_have_text("0.50 m/s²")
    shot(phone, "14-calculated")
    phone.close()

    phone = start(390, 844, True)
    button(phone, "导入知识包").click()
    dialog = phone.get_by_role("dialog")
    file = dialog.get_by_label("选择知识包文件")
    select(data)
    dialog.get_by_role("checkbox").check()
    phone.evaluate("db.close()")
    button(dialog, "导入独立副本").click()
    expect(dialog).to_contain_text("尚未保存到本机")
    expect(button(dialog, "开始学习")).to_have_count(0)
    pending = phone.evaluate("state.packages.map(p => p.id)")
    assert len(pending) == initial + 1
    shot(phone, "15-save-failed")
    phone.evaluate("async () => { db = await openDB(); }")
    button(dialog, "重试保存").click()
    expect(dialog).to_contain_text("已保存到本机")
    assert phone.evaluate("async () => (await r26Get('state')).packages.map(p => p.id)") == pending
    button(dialog, "返回知识馆").click()
    expect(button(phone, "打开 " + title)).to_be_visible()
    shot(phone, "16-retry")
    phone.close()
    exercise_offline_components(browser.browser_type, url, out, interactive)
    assert not errors, errors
    print("PASS desktop → mobile: create, edit, export, verify, import independent copy, read and reopen")


def exercise_offline_components(chromium, url, out, data):
    """Reopen the downloaded interactive example without the server or a warm page."""
    errors = []

    def start(directory, offline=False):
        ctx = chromium.launch_persistent_context(
            directory, viewport={"width": 360, "height": 800}, is_mobile=True, has_touch=True
        )
        ctx.set_offline(offline)
        page = ctx.pages[0]
        page.on("pageerror", lambda e: errors.append(str(e)))
        response = page.goto(url)
        if offline:
            assert response.from_service_worker and not page.evaluate("navigator.onLine")
        page.wait_for_function('u91Startup.includes("初始化完成")')
        return ctx, page

    def tap(scope, name):
        scope.get_by_role("button", name=name, exact=True).tap()

    def shot(page, name):
        page.screenshot(path=out / f"components-{name}.png", animations="disabled")

    with TemporaryDirectory() as profile:
        context, page = start(profile)
        try:
            page.evaluate("async () => { await navigator.serviceWorker.ready; }")
            tap(page, "导入知识包")
            dialog = page.get_by_role("dialog")
            dialog.get_by_label("选择知识包文件").set_input_files({
                "name": "lab.kspkg", "mimeType": "application/zip", "buffer": data
            })
            dialog.get_by_role("checkbox").check()
            tap(dialog, "导入独立副本")
            tap(dialog, "开始学习")
            page.wait_for_function("wk13Active?.boardId && u77Active")
            original = page.evaluate("u77Active")
        finally:
            context.close()

        context, page = start(profile, offline=True)
        try:
            resume = page.locator(".ksv14-home > .u77continue")
            resume.get_by_role("button", name=re.compile(r"^继续(?:\s|$)")).tap()
            frame = page.frame_locator("iframe.u77frame")
            components = frame.locator("iframe.componentRuntimeFrame")
            expect(components).to_have_count(2)
            for i in range(2):
                expect(components.nth(i)).to_have_attribute("sandbox", "allow-scripts")
            plus = components.first.content_frame.locator("#add")
            result = components.last.content_frame.locator("#result")
            expect(result).to_have_text("0.00 m/s²")
            before = plus.bounding_box()
            plus.tap()
            expect(result).to_have_text("0.50 m/s²")
            shot(page, "01-before")
            tap(frame, "放大组件")
            expect(result).to_have_text("0.50 m/s²")
            large = plus.bounding_box()
            # System fonts change the example's unscaled button height. Check
            # both axes against this browser's baseline and keep the target on screen.
            assert all(large[axis] >= 2.6 * before[axis] for axis in ("height", "width")), large
            expect(plus).to_be_in_viewport(ratio=0.999)
            expect(result).to_be_in_viewport(ratio=0.999)
            assert result.bounding_box()["y"] > large["y"] + large["height"]
            plus.tap()
            expect(result).to_have_text("1.00 m/s²")
            shot(page, "02-expanded")
            page.set_viewport_size({"width": 800, "height": 360})
            tap(page, "沉浸")
            expect(result).to_be_in_viewport()
            assert result.bounding_box()["x"] > plus.bounding_box()["x"] + plus.bounding_box()["width"]
            plus.tap()
            expect(result).to_have_text("1.50 m/s²")
            shot(page, "03-landscape")
            page.set_viewport_size({"width": 360, "height": 800})
            tap(page, "退出沉浸")
            tap(frame, "还原画板")
            expect(result).to_have_text("1.50 m/s²")
            expect(frame.get_by_text("点击左侧计数器", exact=False)).to_be_visible()
            assert abs(plus.bounding_box()["height"] - before["height"]) < 1
            assert page.evaluate("u77Active") == original
            shot(page, "04-restored")
        finally:
            context.close()
    assert not errors, errors
    print(f"PASS offline interactive restart: tap target {before['height']:.1f} → {large['height']:.1f}px, "
          "live linked state preserved through rotation and restore")
