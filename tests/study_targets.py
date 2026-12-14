"""Mobile plans, due reviews and practice drafts in the personal learning center."""
import json
import re
from playwright.sync_api import expect


def tap(scope, name):
    scope.get_by_role("button", name=name, exact=True).tap()


def import_copy(page, dialog, sample):
    tap(page, "导入知识包")
    dialog.get_by_label("选择知识包文件").set_input_files(sample)
    dialog.get_by_role("checkbox").check()
    tap(dialog, "导入独立副本")
    expect(dialog).to_contain_text("已保存到本机")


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
            import_copy(page, dialog, sample)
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



def backup_summary(dialog, expected):
    summary = dialog.locator("#u78-practice-summary")
    expect(summary).to_be_visible()
    expect(summary).to_have_text(expected)
    export = dialog.get_by_role("button", name="导出个人成长档案 JSON", exact=True)
    expect(export).to_have_accessible_description(expected)


def exercise_practice(browser, url, out, sample):
    page = browser.new_page(viewport={"width": 360, "height": 800}, is_mobile=True, has_touch=True)
    page.set_default_timeout(15000)
    errors, prompts = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))

    def leave(prompt):
        prompts.append(prompt.message)
        if len(prompts) == 3 and "丢失" in prompt.message:
            prompt.accept()
        else:
            prompt.dismiss()

    def shot(name):
        page.screenshot(path=out / f"practice-{name}.png", animations="disabled")

    page.on("dialog", leave)
    dialog = page.get_by_role("dialog")
    package = dialog.locator("select")
    note = dialog.get_by_label("实践成果")
    first = "第一次：保持力不变，质量增加一倍。"
    second = "第二次：保持质量不变，改变力。"

    try:
        page.goto(url)
        page.wait_for_function('u91Startup.includes("初始化完成")')
        for _ in range(2):
            import_copy(page, dialog, sample)
            tap(dialog, "返回知识馆")
        keys = page.evaluate("state.packages.slice(-2).map(wk13Key)")
        assert len(set(keys)) == 2
        page.locator(".u78entry").tap()
        tap(dialog, "实践档案")
        package.select_option(keys[0])
        expect(dialog.locator("#u78-practice-summary")).to_be_hidden()
        note.fill(first)
        expect(dialog).to_contain_text("有 1 份实践草稿")
        shot("01-first")
        package.select_option(keys[1])
        expect(note).to_have_value("")
        note.fill(second)
        expect(dialog).to_contain_text("有 2 份实践草稿")
        backup_summary(dialog, "本次导出：实践成果 0 条。2 份草稿不导出。")
        shot("02-other-copy")
        tap(dialog, "学习计划")
        expect(dialog).to_contain_text("有 2 份实践草稿")
        tap(dialog, "实践档案")
        expect(note).to_have_value(second)
        package.select_option(keys[0])
        expect(note).to_have_value(first)
        expect(package.locator("option:checked")).to_contain_text("草稿 · 本机 #")
        shot("03-restored")
        assert page.evaluate("u78Data.practice.length") == 0
        tap(dialog, "保存实践成果")
        expect(note).to_have_value("")
        expect(dialog).to_contain_text("有 1 份实践草稿")
        expect(dialog.locator(".u78note")).to_have_text(first)
        backup_summary(dialog, "本次导出：实践成果 1 条。1 份草稿不导出。")
        with page.expect_download() as saved:
            tap(dialog, "导出个人成长档案 JSON")
        report = json.loads(saved.value.path().read_text(encoding="utf-8"))
        assert [(x["key"], x["text"]) for x in report["practice"]] == [(keys[0], first)]
        assert second not in json.dumps(report, ensure_ascii=False)
        assert second not in page.evaluate("localStorage.getItem(u78Key)")
        package.select_option(keys[1])
        expect(note).to_have_value(second)
        tap(dialog, "打开现场记录库")
        expect(note).to_have_value(second)
        tap(dialog, "取消")
        expect(note).to_have_value(second)
        assert len(prompts) == 2 and all("丢失" in message for message in prompts)
        shot("04-cancelled")
        tap(dialog, "取消")
        expect(dialog).not_to_be_visible()
        assert len(prompts) == 3
        page.locator(".u78entry").tap()
        tap(dialog, "实践档案")
        package.select_option(keys[1])
        expect(note).to_have_value("")
        expect(dialog.locator(".u78note")).to_have_text(first)
        shot("05-reopened")
    except Exception:
        shot("failure")
        raise
    finally:
        page.close()
    assert not errors, errors
    print("PASS mobile: practice drafts isolated by copy, survive tabs, saved-only export and guarded close")


def exercise_practice_retry(browser, url, out, sample):
    page = browser.new_page(viewport={"width": 360, "height": 800}, is_mobile=True, has_touch=True)
    page.set_default_timeout(12000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    dialog = page.get_by_role("dialog")
    package = dialog.locator("select")
    note = dialog.get_by_label("实践成果")
    retry = dialog.get_by_role("button", name="重试保存到本机", exact=True)
    text = "第一次观察：质量增大，加速度减小。"
    other = "另一个副本，尚未提交。"

    def shot(label):
        page.screenshot(path=out / f"retry-{label}.png", animations="disabled")

    def stored():
        return page.evaluate("JSON.parse(localStorage.getItem(u78Key))?.practice ?? []")

    def exported():
        with page.expect_download() as event:
            tap(dialog, "导出个人成长档案 JSON")
        report = json.loads(event.value.path().read_text(encoding="utf-8"))
        return report["practice"]

    def open_practice(key):
        page.locator(".u78entry").tap()
        tap(dialog, "实践档案")
        package.select_option(key)

    try:
        page.goto(url)
        page.wait_for_function('u91Startup.includes("初始化完成")')
        for _ in range(2):
            import_copy(page, dialog, sample)
            tap(dialog, "返回知识馆")
        first, second = page.evaluate("state.packages.slice(-2).map(wk13Key)")
        assert first != second
        open_practice(first)
        # Deny only this browser profile's learning-record writes. Do not stub the
        # app's save method: both the error path and recovery use real Storage.
        deny_writes = """() => {
            const write = Storage.prototype.setItem;
            window.restorePracticeWrites = () => { Storage.prototype.setItem = write; };
            Storage.prototype.setItem = function(key, value) {
                if (this === localStorage && key === u78Key)
                    throw new DOMException('Profile writes denied', 'QuotaExceededError');
                return write.call(this, key, value);
            };
        }"""
        page.evaluate(deny_writes)
        note.fill(text)
        tap(dialog, "保存实践成果")
        records = page.evaluate("u78Data.practice")
        assert len(records) == 1 and records[0]["key"] == first and records[0]["text"] == text
        assert stored() == []
        expect(note).to_have_value(text)
        expect(dialog).to_contain_text("尚未写入本机")
        expect(retry).to_be_visible()
        shot("01-denied")
        retry.tap()
        expect(dialog).to_contain_text("重试后仍未写入本机")
        assert stored() == [] and exported() == records
        expect(note).to_have_value(text)
        package.select_option(second)
        expect(note).to_have_value("")
        expect(retry).to_have_count(0)
        note.fill(other)
        shot("02-other-copy")
        backup_summary(dialog, "本次导出：实践成果 1 条（其中 1 条仅本次会话）。1 份草稿不导出。")
        assert exported() == records
        expect(note).to_have_value(other)
        shot("02a-before-export")
        # Submit a second row from the other same-title copy while blocked.
        # It counts in the JSON, but is still absent from local storage.
        note.fill("第二份已提交的记录")
        tap(dialog, "保存实践成果")
        backup_summary(dialog, "本次导出：实践成果 2 条（其中 2 条仅本次会话）。")
        both = exported()
        assert [(r["key"], r["text"]) for r in both] == [(second, "第二份已提交的记录"), (first, text)]
        assert stored() == []
        shot("02b-two-pending")
        tap(dialog, "继续写下一条")
        note.fill(other)
        row = dialog.locator(".u78item").filter(has_text="第二份已提交的记录")
        page.once("dialog", lambda d: d.accept() if "删除该实践记录" in d.message else d.dismiss())
        tap(row, "删除")
        expect(row).to_have_count(0)
        expect(note).to_have_value(other)
        backup_summary(dialog, "本次导出：实践成果 1 条（其中 1 条仅本次会话）。1 份草稿不导出。")
        assert exported() == records and stored() == []
        shot("02c-after-delete")
        package.select_option(first)
        expect(note).to_have_value(text)
        tap(dialog, "学习计划")
        backup_summary(dialog, "本次导出：实践成果 1 条（其中 1 条仅本次会话）。1 份草稿不导出。")
        tap(dialog, "实践档案")
        expect(note).to_have_value(text)
        assert exported() == records
        page.evaluate("restorePracticeWrites()")
        retry.tap()
        expect(dialog).to_contain_text("实践成果已保存到本机")
        expect(note).to_have_value("")
        expect(retry).to_have_count(0)
        assert stored() == records and exported() == records
        backup_summary(dialog, "本次导出：实践成果 1 条。1 份草稿不导出。")
        shot("03-recovered")
        package.select_option(second)
        expect(note).to_have_value(other)
        page.reload()
        page.wait_for_function('u91Startup.includes("初始化完成")')
        open_practice(first)
        assert stored() == records and page.evaluate("u78Data.practice") == records
        expect(dialog.locator(".u78note")).to_have_text(text)
        expect(retry).to_have_count(0)
        backup_summary(dialog, "本次导出：实践成果 1 条。")
        shot("04-reopened")

        # The first submission can be retried without committing a newer draft.
        page.evaluate(deny_writes)
        note.fill("另一次观察，先提交这一条。")
        tap(dialog, "保存实践成果")
        expect(note).to_have_value("另一次观察，先提交这一条。")
        tap(dialog, "继续写下一条")
        expect(note).to_have_value("")
        note.fill("未提交的下一条。")
        page.evaluate("restorePracticeWrites()")
        retry.tap()
        expect(note).to_have_value("未提交的下一条。")
        expect(dialog).to_contain_text("当前草稿尚未提交")
        records = stored()
        assert len(records) == 2 and records[0]["text"] == "另一次观察，先提交这一条。"
        assert exported() == records
        note.fill("最后一次观察，保留本次输入。")
        page.evaluate(deny_writes)
        tap(dialog, "保存实践成果")
        # While blocked, another tab saved a newer profile. Restoring writes
        # must not allow retry to overwrite that profile.
        page.evaluate("""() => {
            restorePracticeWrites();
            const newer = JSON.parse(localStorage.getItem(u78Key));
            newer.goal = 9;
            localStorage.setItem(u78Key, JSON.stringify(newer));
        }""")
        retry.tap()
        expect(dialog).to_contain_text("本机档案已变化")
        expect(note).to_have_value("最后一次观察，保留本次输入。")
        expect(retry).to_have_count(0)
        backup_summary(dialog, "本次导出：实践成果 3 条（其中 1 条仅本次会话）。")
        shot("05-conflict")
        assert stored() == records and len(exported()) == 3
        assert page.evaluate("JSON.parse(localStorage.getItem(u78Key)).goal") == 9
    except Exception:
        shot("failure")
        raise
    finally:
        page.close()
    assert not errors, errors
    print("PASS mobile: denied writes, backup counts vs JSON, same-title deletion, retry, reload and conflict")
