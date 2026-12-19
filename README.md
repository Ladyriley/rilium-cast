# RILIUM Cast v0.1.1

[![Cast checks](https://github.com/Ladyriley/rilium-cast/actions/workflows/cast-checks.yml/badge.svg?branch=main)](https://github.com/Ladyriley/rilium-cast/actions/workflows/cast-checks.yml) · [MIT License](LICENSE)

**[Try interactive Continuity Studio](https://ladyriley.github.io/riley-archive-of-becoming/experiences/rilium-cast/) · [Inspect live example](https://ladyriley.github.io/riley-archive-of-becoming/experiences/rilium-cast/casting-book.html) · [Download source ZIP](https://github.com/Ladyriley/rilium-cast/archive/refs/heads/main.zip) · [Report a bug](https://github.com/Ladyriley/rilium-cast/issues/new/choose) · [Contribute](CONTRIBUTING.md)**

**原创虚拟演员资产工作台 / Original fictional cast workspace**

从剧本到可复用的角色档案、镜头提示词和 Casting Book。免费离线，Python 标准库实现，无 API Key、无运行依赖、无付费调用。独立原创实现，不包含任何参考产品源码、素材或私有工作流。

From a script to structured character dossiers, shot prompts and a printable Casting Book. Runs offline with Python's standard library. No API key, runtime dependencies or paid calls. Independently implemented; no source code or assets from the referenced product are included.

**Verified 2026-12-18:** 12/12 Python tests passed, the simulated UI state test passed, and all four CLI demo outputs matched published files byte-for-byte. [Reproducibility record](docs/verification-2026-12-18.md) · [Demo artifacts](demo/) · [View the generated Casting Book in your browser](https://ladyriley.github.io/riley-archive-of-becoming/experiences/rilium-cast/casting-book.html)

## Try before installing / 无需安装在线体验

**[Open Continuity Studio](https://ladyriley.github.io/riley-archive-of-becoming/experiences/rilium-cast/)**. Choose one of the original fictional adult characters, edit a candidate profile, inspect which identity anchors changed, try changing the wardrobe separately, generate a shot prompt and export a comparison JSON. No account, model integration or backend is required. The preview compares text fields and reports changes; it does not reproduce the Python identity fingerprint, parse scripts, or verify images/videos. Edits are temporary until refresh. The complete MIT-licensed local tool remains available below.

## 立即运行 / Quick start

安装 Python 3.9 或更高版本（自动化检查使用 GitHub 的 Linux runner，其他环境尚未全面验证）。下载上面的 ZIP 并解压，或者执行以下命令获取源码：

```sh
git clone https://github.com/Ladyriley/rilium-cast.git
cd rilium-cast
```

在项目根目录打开终端：

```sh
python3 -m rilium_cast serve
```

Windows 可使用 `py -3 -m rilium_cast serve`。打开 [本地工作台](http://127.0.0.1:8765)，停止时按 Ctrl+C。端口冲突时加 `--port 8766`。无需先执行 pip install；首次运行也不需要联网。

Install Python 3.9+. Open a terminal in this folder, run the command above, then open the local workspace. On Windows use `py -3`. Stop with Ctrl+C; choose another port with `--port 8766`. Running from source requires no package installation or internet connection.

macOS 也可双击 `start.command`，Windows 可双击 `start.bat`。系统若要求信任下载的脚本，可使用上面的终端命令。

## v0.1.1 新增 / New

- 演员工作室：直接填写姓名、身份特征、服装与表演档案，保存到角色库，无需编辑 JSON。
- 自动保存：剧本、角色 JSON、镜头设置、比较基线以及未完成的表单写入本机浏览器存储；同一浏览器与端口刷新后恢复。
- 项目备份：一份 JSON 保存完整工作项目；导入前校验格式及演员数据，并保留原身份比较基线。
- 浏览器清理、隐私模式或更换浏览器可能导致本机草稿不可用，请定期下载备份。演员表单需点击保存才更新实际角色库；项目导出包含已保存角色，不包含未提交表单。

Form-based actor editing, browser-local autosave, and portable project backups are available. Save a form into the cast before exporting. Autosave is browser/origin-specific and is not a substitute for a downloaded backup.

## 三分钟演示 / Three-minute demo

1. 首次启动工作台，自动载入原创短片《最后一段频率》与两位虚构成年演员。
2. 点击“分析选角需求”：查看林舟、乔月的对白次数、场景与原文行号。
3. 在演员工作室修改头发并保存，点击“比较身份变化”：查看与基线的差异；确认造型后可更新基线。
4. 校验并更新选角，选择演员、服装和情绪，生成镜头提示词或六组参考图提示词。
5. 下载角色 JSON 与提示词；下载 Casting Book HTML，用浏览器打开或打印为 PDF。

Load the original example, inspect script evidence, edit a profile and compare continuity, generate prompts, then download the cast and HTML book. Drafts, including unfinished form edits, autosave to local browser storage. Download a complete project backup to preserve scripts, cast, identity baselines and shot settings outside this browser. Imported cast-only files establish a new baseline; full project backups preserve the original baseline.

查看已生成的 [示例选角手册](demo/casting-book.html)、[选角分析](demo/analysis.json)、[镜头提示词](demo/shot-prompts.json)。这些是文字产物；没有示例人物图像。

## 能力与边界 / Capabilities and limits

| 功能 / Feature | v0.1 状态 / Status |
|---|---|
| JSON Schema、严格角色字段校验 | 已实现；原创虚构成年角色，拒绝未知字段、重复 ID 与不完整数据 |
| 剧本选角分析 | 已实现规则解析；支持 `场景 N：` / `SCENE N:` / `INT.` / `EXT.` 与 `姓名：对白` |
| 角色数据库 | 演员表单、JSON 导入导出、浏览器本机自动保存、完整项目备份；没有后台数据库 |
| 身份一致性 | 比较文字档案与身份指纹；不验证实际图像，也不保证生成一致性 |
| 镜头与参考图提示词 | 已实现；正面、左右侧面、全身、微笑与担忧共六组参考提示词 |
| Casting Book | 独立 HTML，可浏览器打印为 PDF；没有直接 PDF 渲染器 |
| 图像生成 | **未连接**；默认 DisabledAdapter 返回空图像列表 |
| 视频生成 / LLM 语义分析 / 自动相似度评分 | **未实现** |
| 在线商店 / 支付 / 客户管理 | **未实现**；附有未发布试销文案 |

The parser is deterministic and narrow. It can miss action-only roles and mistake colon-labelled notes for dialogue; it does not infer demographics or psychological traits. Review all casting decisions. The identity hash fingerprints `id`, age and identity anchors; name and negative constraints are also compared as text. Wardrobe, performance and provenance are not identity-lock fields. This is not a visual identity system.

## 命令行 / CLI

```sh
python3 -m rilium_cast validate rilium_cast/examples/actors.json
python3 -m rilium_cast analyze rilium_cast/examples/script.txt
python3 -m rilium_cast prompt rilium_cast/examples/actors.json --actor lin-zhou --scene "雨夜修理店" --shot "close-up" --emotion "curious" --wardrobe 0
python3 -m rilium_cast book rilium_cast/examples/actors.json --script rilium_cast/examples/script.txt --out casting-book.html
python3 -m rilium_cast demo --out demo-output
python3 -m unittest discover -s tests -v
node tests/test_ui.cjs
```

比较单个角色对象：`python3 -m rilium_cast compare baseline-actor.json candidate-actor.json`。角色文件通常是数组；compare 的两个文件各包含一个角色对象。服装索引从 0 开始。

Optional install into an isolated environment (not required for source use):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-build-isolation --no-deps .
```

Windows 使用 `.venv\Scripts\python`。可选安装需要本机已有 setuptools ≥40.8 和 wheel；缺少构建工具时 pip 可能需要联网获取。零依赖离线承诺指上述源码运行方式。

## Continuous verification / 持续集成

The [Cast checks workflow](.github/workflows/cast-checks.yml) runs the Python tests, simulated UI state checks and a byte-for-byte comparison of the four regenerated demo outputs on a Linux runner for changes to `main` and pull requests targeting it. It uses read-only repository access and no image-generation backend or paid API.

Run the same verification locally from the project root (Python 3 and Node.js required for development tests):

```sh
python3 -m unittest discover -s tests -v
node tests/test_ui.cjs
python3 -m rilium_cast demo --out demo-verified
```

Compare the generated `demo-verified/` contents with `demo/`. CI checks deterministic output, not visual quality or cross-platform user experience.

## Feedback and contributions / 反馈与贡献

If you're a filmmaker, writer, prompt designer or developer, try the example before reporting a problem. Useful feedback includes a missing script format, a reproducible continuity mismatch or an accessibility issue. [Open an issue](https://github.com/Ladyriley/rilium-cast/issues/new/choose) or read the [contributor guide](CONTRIBUTING.md) for small tasks and local checks. Please use fictional non-sensitive scripts and characters in public reports. If the tool helps your work, starring it is a welcome but optional way to support it.

## 文件结构 / Project map

- `rilium_cast/core.py`：校验、剧本分析、身份比较、提示词与导出。
- `rilium_cast/schemas/actor.schema.json`：JSON Schema 2020-12；内置校验器实现本 schema 当前使用的子集，扩展 schema 时同步扩展校验器。
- `rilium_cast/web.py`、`ui.html`：仅绑定 127.0.0.1 的本地工作台。
- `rilium_cast/adapters.py`：[本地图像接口接入说明](docs/ADAPTERS.md)。
- `rilium_cast/examples/`：原创演员、剧本；`demo/`：实际生成的演示交付物。
- `skills/rilium-cast/SKILL.md`：可复用 Codex Skill；随项目提供，未写入你的全局技能目录。
- `tests/`：数据、选角、连续性、HTML 安全及 HTTP 集成测试。
- [试销页面文案](docs/PILOT-COPY.md)、[交付与验证记录](docs/DELIVERY.md)。

## 使用 Skill / Using the skill

直接让 Codex 阅读项目内 `skills/rilium-cast/SKILL.md` 即可。若安装到全局技能目录，需要保留本项目，并把 Skill 中的项目根目录说明改为实际项目绝对路径。它不是独立携带整个应用的安装包。

Ask Codex to read the bundled SKILL.md from this checkout. If copying the skill elsewhere, update its project-root instruction to the actual checkout path.

## 数据、授权与许可 / Data, rights and license

不上传数据、不含遥测、不自动启动图像后端。默认后端没有网络请求。工作台的会话令牌限制网页写入接口，服务仅供个人本机使用，不作为公开生产服务器。导出 HTML 会转义输入；不要在这个服务器上添加任意文件读取接口。

No uploads, telemetry or backend auto-start. The UI uses a per-session token and loopback binding, and is intended for personal local use. Review provenance and asset rights when attaching generated or supplied images. Commercial readiness requires actual visual samples, rights review, clear scope and buyer acceptance—not just prompts.

MIT License，见 [LICENSE](LICENSE)。本项目原创示例以同一许可提供；后续接入模型、字体、参考图的许可由其提供者决定。RILIUM 是本项目工作品牌，未进行商标可用性调查。试销价格是待验证假设，不代表成交、营收或效果保证。
