"""Learning position and notes must survive a full Chromium process restart."""
import re
from tempfile import TemporaryDirectory

from playwright.sync_api import expect


def exercise_resume(chromium, url, out, sample):
    errors = []
    prompts = []

    def start(directory):
        context = chromium.launch_persistent_context(
            directory, viewport={"width": 360, "height": 800}, is_mobile=True, has_touch=True
        )
        page = context.pages[0]
        page.set_default_timeout(20000)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("dialog", lambda d: (prompts.append(d.message), d.dismiss()))
        page.goto(url)
        page.wait_for_function('u91Startup.includes("初始化完成")')
        return context, page

    def click(scope, name):
        scope.get_by_role("button", name=name, exact=True).click()

    def shot(page, name):
        page.screenshot(path=out / f"study-{name}.png", animations="disabled")

    def verify_board(page, index, text):
        frame = page.frame_locator("iframe.u77frame")
        expect(frame.locator("body")).to_contain_text(text)
        expect(page.locator("#ksv15-position")).to_contain_text(f"{index + 1} / 2")
        page.wait_for_function("i => wk13Active.boardId === u77Active.boards[i].id", arg=index)
        return frame

    def portable_content(page):
        # Compare the actual encoded file hashes. The creation timestamp will differ.
        return page.evaluate("async () => (await u89Encode(u77Active, state.resources)).manifest.files")

    with TemporaryDirectory() as profile:
        context, page = start(profile)
        try:
            click(page, "导入知识包")
            dialog = page.get_by_role("dialog")
            dialog.get_by_label("选择知识包文件").set_input_files(sample)
            dialog.get_by_role("checkbox").check()
            click(dialog, "导入独立副本")
            click(dialog, "开始学习")
            frame = verify_board(page, 0, "物体受到合力")
            package = page.evaluate("u77Active")
            contents = portable_content(page)
            click(page, "笔记")
            expect(dialog).to_contain_text("记录位置 1 / 2 · 认识力")
            dialog.get_by_label("现场记录").fill("实验前先判断合力方向")
            click(dialog, "保存记录")
            expect(dialog.locator(".m34note")).to_contain_text("当前页 1 / 2 · 认识力")
            expect(dialog).not_to_contain_text("null")
            shot(page, "01-note")
            click(dialog, "取消")
            expect(dialog).to_have_count(0)
            click(frame, "下一页 ›")
            verify_board(page, 1, "车辆动力学")
            shot(page, "02-application")
        finally:
            context.close()

        context, page = start(profile)
        try:
            resume = page.locator(".ksv14-home > .u77continue")
            expect(resume).to_contain_text("上次读到 2 / 2 · 实际应用")
            card = page.locator(".m34card[data-ksv34-key='p:" + package["id"] + "']")
            expect(card).to_contain_text("上次读到 2 / 2 · 实际应用")
            shot(page, "03-restarted")
            # Same-title copies include the package and copy label in the accessible name.
            resume.get_by_role("button", name=re.compile(r"^继续(?:\s|$)")).click()
            verify_board(page, 1, "车辆动力学")
            assert page.evaluate("u77Active") == package
            shot(page, "04-resume")
            click(page, "笔记")
            dialog = page.get_by_role("dialog")
            expect(dialog).to_contain_text("实验前先判断合力方向")
            expect(dialog).to_contain_text("记录位置 1 / 2 · 认识力")
            shot(page, "05-link")
            draft = dialog.get_by_label("现场记录")
            draft.fill("未保存的想法")
            click(dialog, "回到这页")
            expect(draft).to_have_value("未保存的想法")
            expect(page.locator("#toast")).to_contain_text("请先保存")
            expect(page.locator("#toast")).to_be_hidden()
            draft.fill("")
            click(dialog, "回到这页")
            verify_board(page, 0, "物体受到合力")
            shot(page, "06-return")
            assert portable_content(page) == contents
            assert page.evaluate("u77Active") == package
            assert page.evaluate("async () => (await r26Get('state')).packages.at(-1).id") == package["id"]

            # Test-only fixtures: legacy notes, a removed board and a locked board.
            # The active package stays intact. Synthetic data lives only in this profile.
            page.evaluate("""() => {
                const n = m34Data.notes[0];
                const other = structuredClone(u77Active);
                other.id = 'other';
                other.boards[0].requiresAnchor = 'locked';
                state.packages.push(other);
                m34Data.notes.push(
                    {...n, id:'old', note:'旧版记录', location:undefined},
                    {...n, id:'gone', location:{...n.location,boardId:'gone'}},
                    {...n, id:'locked', key:'p:other',
                      location:{...n.location,learningKey:wk13Key(other)}})
            }""")
            click(page, "‹ 知识馆")
            click(page, "工具")
            click(page, "现场记录")
            expect(dialog).to_contain_text("旧版记录")
            expect(dialog).to_contain_text("原画板已不存在")
            expect(dialog).to_contain_text("请按原学习路径解锁此页")
            expect(dialog.get_by_role("button", name="回到这页", exact=True)).to_have_count(1)
            click(dialog, "回到这页")
            frame = verify_board(page, 0, "物体受到合力")
            # Denying location writes must not report a durable bookmark or interrupt reading.
            page.evaluate("""() => {
                const put = Storage.prototype.setItem;
                Storage.prototype.setItem = function(k, v) {
                    if (k === 'studio.resume77') throw new DOMException('No space','QuotaExceededError');
                    return put.call(this, k, v);
                };
            }""")
            click(frame, "下一页 ›")
            verify_board(page, 1, "车辆动力学")
            expect(page.locator(".ks-position-warning")).to_contain_text("未能保存阅读位置")
            shot(page, "07-memory-only")
        finally:
            context.close()
    assert not errors, errors
    assert not prompts, prompts
    print("PASS mobile: restart on actual board, note deep link, legacy/locked/deleted guards and storage warning")
