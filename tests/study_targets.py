"""Mobile plan and due-review targets: exact board, same-title copies and guardrails."""
import re
from playwright.sync_api import expect


def exercise_targets(browser, url, out, sample):
    page = browser.new_page(viewport={"width": 360, "height": 800}, is_mobile=True, has_touch=True)
    page.set_default_timeout(15000)
    errors, prompts = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    def confirm_discard(prompt):
        prompts.append(prompt.message)
        if len(prompts) == 2 and "丢失" in prompt.message:
            prompt.accept()
        else:
            prompt.dismiss()
    page.on("dialog", confirm_discard)
    page.goto(url)
    page.wait_for_function('u91Startup.includes("初始化完成")')
    dialog = page.get_by_role("dialog")
    direct = dialog.get_by_role("button", name=re.compile("^打开这页："))

    def tap(scope, name):
        scope.get_by_role("button", name=name, exact=True).tap()

    def shot(name):
        page.screenshot(path=out / f"target-{name}.png", animations="disabled")

    def at_board(index):
        page.wait_for_function("""([id, i]) => screen === 'reader' && wk13Active?.id === id &&
            wk13Active.boardId === u77Active.boards[i].id""", arg=[package_id, index])
        expect(page.locator("#ksv15-position")).to_contain_text(f"{index + 1} / 2")

    def library():
        tap(page, "‹ 知识馆")
        page.locator(".u78entry").tap()
        expect(dialog).to_be_visible()

    try:
        for action in ("返回知识馆", "开始学习"):
            tap(page, "导入知识包")
            dialog.get_by_label("选择知识包文件").set_input_files(sample)
            dialog.get_by_role("checkbox").check()
            tap(dialog, "导入独立副本")
            expect(dialog).to_contain_text("已保存到本机")
            if action == "开始学习":
                expect(dialog).to_contain_text("本次导入：本机 #")
                shot("01-copy")
            tap(dialog, action)
        package_id = page.evaluate("state.packages.at(-1).id")
        at_board(0)
        tap(page, "学习计划")
        tap(dialog, "加入学习计划")
        expect(dialog).to_contain_text("1 / 2 · 认识力")
        expect(direct).to_have_count(0)  # Don't interrupt an active experiment.
        shot("02-reader-plan")
        tap(dialog, "取消")
        frame = page.frame_locator("iframe.u77frame")
        tap(frame, "下一页 ›")
        at_board(1)
        library()
        expect(direct).to_have_count(1)
        expect(direct).to_have_accessible_name(re.compile("本机 #.+1 / 2 · 认识力"))
        shot("03-plan")
        date = dialog.locator("input[type=date]")
        date.fill("2030-01-02")
        direct.tap()
        expect(date).to_have_value("2030-01-02")
        assert len(prompts) == 1 and "丢失" in prompts[0]
        assert page.evaluate("screen === 'home'")
        shot("04-kept-draft")
        # Confirm only the next discard, after checking that cancellation kept the form.
        direct.tap()
        at_board(0)
        assert page.evaluate("!u78Data.plans[0].done")
        shot("05-exact-page")

        # Fixtures stay in this isolated profile. Use the normal rating function with
        # an earlier timestamp instead of waiting ten minutes for the first review.
        page.evaluate("""() => {
            const p = u77Active;
            u78Rating(p, p.boards[0].id, 1, Date.now() - 20 * 60000);
            const locked = structuredClone(p);
            locked.id = 'locked-copy';
            locked.boards[0].requiresAnchor = 'lock';
            state.packages.push(locked);
            u78Plan(locked, locked.boards[0].id);
            u78Rating(locked, locked.boards[0].id, 1, Date.now() - 20 * 60000);
            u78Data.plans.push({...u78Data.plans[0], id:'removed'},
                               {...u78Data.plans[0], key:'old-learning-key'});
        }""")
        tap(frame, "下一页 ›")
        at_board(1)
        library()
        expect(dialog).to_contain_text("请按原学习路径解锁此页")
        expect(dialog).to_contain_text("原画板已移除或标识不唯一")
        expect(dialog).to_contain_text("知识包已移除或学习设置已变化")
        expect(direct).to_have_count(1)
        shot("06-guarded-plans")
        tap(dialog, "掌握与复习")
        expect(dialog).to_contain_text("续读位置是第 2 页")
        expect(dialog).to_contain_text("请按原学习路径解锁此页")
        expect(direct).to_have_count(1)
        expect(direct).to_have_accessible_name(re.compile("本机 #.+复习目标 1 / 2 · 认识力"))
        direct.scroll_into_view_if_needed()
        shot("07-review")
        # Opening this due page is not a new rating or completion of a plan.
        records = page.evaluate("JSON.stringify(u78Data)")
        direct.tap()
        at_board(0)
        assert page.evaluate("JSON.stringify(u78Data)") == records
        shot("08-review-board")

        tap(page, "学习计划")
        tap(dialog, "掌握与复习")
        expect(dialog).to_contain_text("续读位置就是这页")
        expect(direct).to_have_count(0)
        tap(dialog, "取消")
        at_board(0)

        # Reschedule after rendering without redrawing: a stale card cannot open.
        library()
        tap(dialog, "掌握与复习")
        expect(direct).to_have_count(1)
        page.evaluate("u78Data.reviews[0].due = Date.now() + 600000")
        records = page.evaluate("JSON.stringify(u78Data)")
        direct.tap()
        expect(dialog).to_be_visible()
        expect(page.get_by_text("记录或画板已变化，请重新打开「掌握与复习」")).to_be_visible()
        assert page.evaluate("screen === 'home'")
        assert page.evaluate("JSON.stringify(u78Data)") == records
        assert len(prompts) == 2
        shot("09-rescheduled")
    except Exception:
        shot("failure")
        raise
    finally:
        page.close()
    assert not errors, errors
    print("PASS mobile: plan and due review targets, unchanged ratings, reschedule, locks, copies and draft cancellation")

