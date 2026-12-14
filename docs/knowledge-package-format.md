# Knowledge package format / 知识包格式

This page documents the current schema 1 implementation, not a new specification. The browser encoder and decoder are in [89-portable89.js](../web/packages/knowledge/89-portable89.js). The version service performs an additional archive-integrity check in [server.py](../server/server.py).

A `.kspkg` is a ZIP archive containing editable project data and resources.

| Entry | Purpose |
| --- | --- |
| portable-manifest.json | Format, schema, origin, scope, omitted fields, external references and file checksums |
| package.json | Editable knowledge-package data, including boards and resource references |
| resources/index.json | Resource metadata and associated binary paths |
| resources/<id>.bin | Binary resource content |

The browser requires manifest format `knowledge-studio-package`, schema `1` and scope `core-editable`. Each listed file has a path, size in bytes and lowercase SHA-256 digest. Duplicate paths, unlisted entries, invalid resource IDs and integrity mismatches are rejected by the browser decoder. The encoder limits content to 128 MiB; the decoder checks its own file, entry and content limits. Server-side archive validation is not a substitute for the full browser schema validation.

External references and omitted package-level features are recorded rather than silently assumed to be portable. The format does not establish authenticity or grant permission to execute embedded code. A matching digest verifies integrity against the manifest, not trust.

## Desktop to mobile / 电脑制作，手机学习

1. 在电脑端编辑工程，打开 **发布 → 导出到手机**，核对资源、未包含的模块和外部依赖，确认后下载 `.kspkg`。原有 ZIP、单文件 HTML 和全馆备份仍分别可用。
2. 把文件传到手机，在知识馆首页或「工具」点 **导入知识包**。校验须使用支持 Web Crypto 的安全环境（例如 HTTPS）。文件校验只检查内容与清单是否相符，不能证明作者身份；只导入可信来源的内容。
3. 确认 **导入独立副本** 后才会创建新的 ID。保存成功再点 **开始学习**。若提示未保存，请保留原文件，恢复浏览器本机存储后重试保存，不必重复导入。
4. 旧版 ZIP 没有可移植清单，会单独提示导入范围。要保留旧版完整工程，请用电脑端「导入知识包 ZIP」。标为 `.kspkg` 却没有清单的文件会在学习入口被拒绝。

**同名提醒。** 导入确认页只对照本机作品的标题和声明版本。忽略首尾空白后按原文比较，未声明版本时不猜测。提示只说明有几份同名作品，不能代替内容核对；可以取消，也可以继续导入独立副本。

**找回同名作品。** 知识馆卡片和「继续上次体验」会标出同名作品的版本。版本重复、缺失或显示不全时，还会看到「本机 #…」。同名副本保存成功时，「本次导入」会显示这一份的标识。回到知识馆，切到「知识」，在搜索框输入标出的版本或短码。切换收藏、最近使用或搜索不会重新编号。短码由本机作品 ID 生成，仅供识别，不是文件校验码，也不表示新旧。续读、收藏和笔记仍归原来的作品。

**文件和资源大小。** 「实际文件」取自电脑生成的下载文件或手机选中的文件。「资源原始合计」只统计清单中解包后的资源文件，不含画板数据、索引及打包开销。展开可查看最大的三项（不足三项全部列出）。两种大小不能相加，也不代表手机最终占用空间。旧版 ZIP 没有可移植清单时只显示已知的文件大小。

**查看 HTML 组件名称和版本。** 确认页按包内组件资源逐项列出组件名、文件名及声明版本，同一组件放在多张画板上不会因此重复计数。此列表只显示文件提供的信息，不加载组件，也不能证明文件安全。没有版本信息时不代填默认版本。

**包外内容。** 如果文件声明了外部依赖，可在导出或导入确认页展开查看。前置知识是作者的学习建议，不是强制解锁条件。跨包关系只保留提示，显示的可能是关系说明或类型，并非目标知识包名。这里不检查本机是否已有这些内容，不打开链接或自动下载。没有声明也不代表作品一定能离线运行。

**学习导览。** 作者在「学习设置 → 目标」启用学习中心，填写学习目标、如何学习、如何应用中的任一项并保存。电脑导出和手机导入的确认页复用 `package.json` 里的 `learning.goals`、`learning.study`、`learning.application`，以可折叠的纯文字呈现。没有导览也可正常分享。导览来自文件作者，不代表知识馆审核或推荐。

The browser smoke suite transfers the actual downloaded bytes between separate desktop and mobile Chromium profiles. It covers a new two-board package, persistence and reopen, two interacting HTML components, cancellation, manifest removal, altered content with valid ZIP CRCs, and a failed storage write followed by a retry. This does not exercise a physical handset or native Android file handling.

## Interactive view / 手机实验

画板加载后点 **笔记**，输入区上方会标出所在页。若作者填写并启用了导览，可在标题上方展开 **作者的学习导览**，边对照任务边记录观察。导览不会自动复制到个人笔记，笔记也不会随学习包导出。

**个人学习中心。** 选择同名知识包时，选项开头会显示版本或本机短码，方便在窄屏上核对。计划、复习、错题和实践档案中的作品也沿用这个标识。计划等记录仍按原有学习设置匹配，找不到时不会转给同名作品。

**打开计划画板。** 从学习首页进入「个人学习中心 → 学习计划」，可按页码和名称核对目标。「打开这页」进入计划指定的画板，「打开知识包」仍按原有方式续读。打开不等于完成计划。需要解锁的画板请按原路径进入；原作品、学习设置或画板无法匹配时，不按同名猜测。已在画板内做实验时，计划里不提供新的直达按钮，以免重新加载实验。

**核对到期复习。** 在「个人学习中心 → 掌握与复习」查看目标页码和画板名。例如目标是第 2 页，但续读位置是第 5 页，点「打开知识包」仍会从第 5 页继续。从学习首页点「打开这页」可以直接复习第 2 页，不影响自评和下次复习日期。阅读或编辑中不提供直达；需要解锁时按原学习路径进入。「选择复习」只切换自评对象，不会打开画板或自动打分。

**实践草稿。** 在「个人学习中心 → 实践档案」中填写成果时，可切换到其他同名作品或查看学习计划。返回标有「草稿」的原副本即可继续填写。「保存实践成果」只提交当前副本。草稿仅在本次窗口有效，不会进入导出的个人成长档案或知识包。关闭前请逐份保存。

**导出前核对数量。** 有实践成果或草稿时，「导出个人成长档案 JSON」上方会显示所有副本合计的实践成果数。例如「实践成果 2 条（其中 1 条仅本次会话）。1 份草稿不导出。」表示 JSON 中有 2 条实践成果，其中包括尚未写入本机的那条。草稿不计入这 2 条；如要备份，先在相应副本里提交。这个数字只统计实践成果，不是整份档案的总记录数。

**实践成果未写入本机时。** 刚提交的内容会留在原输入框内供核对，列表中的记录标为「仅本次会话」。恢复浏览器存储权限或腾出空间后，点「重试保存到本机」即可写回现有个人档案，无需重新提交。点「继续写下一条」可另写草稿，重试不会提交这份新草稿。若提示本机档案已变化，先导出当前档案再重新打开核对；不自动合并不同窗口的改动。刷新或关闭页面前，仍未写入的记录请用「导出个人成长档案 JSON」备份。

**笔记与同名作品。** 记录前可在输入区上方核对当前作品的标识。在「现场记录」汇总中，「本机当前标识」指现在对应的同名作品，不代表记录当时的版本。没有对应作品、记录键不匹配或已有的画板记录与学习设置不匹配时，不补标识。记录正文、标题和导出数据不变。

再次记录时，展开 **本页上次观察** 可对照同一知识包、同一学习配置、同一画板的最近一条记录。它只显示本机笔记原文，不会填入或覆盖草稿。保存或删除笔记后对照内容会更新。没有匹配记录时不显示；旧笔记仍在下面的列表中。

在含有可用 HTML 组件的画板上点 **放大组件**，可单独操作本页的互动区域。竖屏按顺序排列，宽屏可并排显示，内容较多时可滚动。点 **还原画板** 看回原来的说明和布局。切换视图不会重建组件或修改作品。翻页、关掉作品和重新加载不保证保留临时实验值。

Where service workers and browser storage are available, load the web app online first and let the offline cache finish installing. The browser regression restarts Chromium offline, reopens a local two-component package and verifies live counter-to-calculator updates, the touch area of that example and unchanged sandbox attributes. This is not a guarantee that external resources, arbitrary third-party components or native file imports work offline.

## Example

Download [sample.kspkg](../web/examples/sample.kspkg) and import it using the application's portable package interface with test data. The browser regression test decodes the sample, re-encodes it, checks the restored package identity, title and counts, and rejects an invalid file. It does not cover every possible package, nor verify every user interface action.

The existing migration utility is [web/migrations/convert.py](../web/migrations/convert.py). It requires a built web app, Playwright and Chromium; specify `--chromium` if the browser executable differs from the default.

## Compatibility

Schema changes should be explicit, preserve existing samples, and include migration and validation tests. Do not overwrite original user files during migrations.
