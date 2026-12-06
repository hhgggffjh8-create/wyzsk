# Knowledge Studio 1.0 Web RC1 验收候选版

本次交付包含新架构和完整 M72 兼容入口，不是通过全部门禁的正式发布版。

## 启动与备份
Windows 安装 Python 3，将运行包完整解压，双击 `start-next.bat`。旧版入口使用 `start-legacy.bat`。Linux/macOS 使用 `python3 serve-app.py --open` 或加 `--legacy`。默认地址 http://127.0.0.1:8765/next/ 。不要直接双击 HTML。
升级前用 M156 导出工作空间备份并关闭其他旧版页面。新存储采用同一独立数据库的 v2 schema，旧版新架构无法直接打开升级后的数据库；M72 兼容入口使用另一个数据库，不受影响。浏览器和地址、端口应与原使用环境一致。首次写入时迁移原记录，不自动清空。若检查点损坏，显式恢复或下载上一检查点。

## 本次实装
- 内容寻址的 IndexedDB 对象级持久化、资源去重、原子迁移、修订冲突保护、上一有效检查点和损坏检测。资源数据原样存为 JSON Blob，不声称原始二进制流式存储。
- 独立完整工作空间 ZIP 归档：保留 JSON 兼容扩展字段，分块 SHA-256 校验；与可能省略字段的便携 ZIP 区分。仍有限额：192 MiB 归档、80 MiB 单条目、4000 条目等。
- 多画板空间平移、缩放、拖动画板、撤销重做（坐标有界，不是真无限画布）；多属性关键帧、顺序条件动作链。
- 计算设计 JSON 导入导出，采样实验结果保存并关联画板，PCM16 WAV 真实片段裁剪。
- 减少事务重复复制，但仍有整份内存工作区复制及 20 步撤销历史；大规模数据压力尚未验收。

## 真实验收
本地 256 项通过（含历史回归、局部 DOM 浏览器测试、HTTP 资源读取和静态质量检查）；两项归档浏览器测试因 opaque origin 缺少 crypto.subtle 阻塞，整站生产 HTTP 导航因 ERR_BLOCKED_BY_ADMINISTRATOR 失败。远程 27 项独立真实浏览器检查通过：
- 存储 https://github.com/hhgggffjh8-create/wyzsk/actions/runs/47598978504
- Worker https://github.com/hhgggffjh8-create/wyzsk/actions/runs/47599562025
这些是准确模块哈希对应的专项测试，不是全应用端到端通过。远程仅更新测试分支，未修改主分支或上传全量工程。
216 个构建文件重复生成哈希一致；177 个旧版文件与 M72 保持一致。

## 发布门禁
`audit/RC1-acceptance.json` 为本次实际验收账本（release_allowed=false）。历史 67 条事项完整保留在 `audit/RC1-feature-ledger.json`，未逐项关闭。整站 IndexedDB/Worker/PWA 联合验收、专业工作台全功能对等、完整布局与轨道、GPU 释放和正式平台构建仍未完成。
源码重建：`python migration/build_rc1.py`（利用随包保留的 177 个已校验兼容构建文件）；质量检查 `python audit/rc1_gate.py`。`ci/rc1-production.yml` 为全应用真实 HTTP 验收模板，未部署运行。
