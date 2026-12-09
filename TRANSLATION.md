# 翻译规范（中文版）

本文件是 apstack 博客中文版的翻译与排版约定。英文站是原文，中文站位于 `/zh/`，两者按
`slug` 一一对应（`/the-apcore-manifesto/` ↔ `/zh/the-apcore-manifesto/`）。

- 目录：英文 `docs/`、中文 `docs-zh/`，以后的语言用 `docs-<locale>/`。
- 配置：英文 `mkdocs.yml`、中文 `mkdocs.zh.yml`（`INHERIT: mkdocs.yml`）。
- 每篇译文放在 `docs-zh/posts/<与英文同名>.md`。文件一旦出现，构建时就会替换掉英文补位版本。

## 1. 术语表

术语一经确定，全篇、全站统一。表中「保留英文」的术语在任何位置都不翻译，包括正文、标题、
UI 文案与注释。

| 英文 | 中文 | 说明 |
| --- | --- | --- |
| capability contract | 能力契约 | 首次出现可保留英文括注。 |
| capability | 能力 | 指模块对外提供的能力；不要译成「功能」。 |
| capability surface | 能力接口面 | 泛指 MCP / A2A / REST / CLI 等对外暴露面；「surface」不要译成「表面」。 |
| governance | 治理 | `governance check` → 治理检查。 |
| governed execution | 受治理的执行 | |
| zero-I/O microkernel | 零 I/O 微内核 | I/O 保留英文，前后加空格。 |
| host toolkit | 宿主工具包 | |
| pack | pack | 保留英文（如 `apcore-kit` 内的 pack 概念）。 |
| manifest | manifest | 保留英文；首次出现可写「manifest（清单）」。 |
| ACL | ACL | 保留英文；`ACL check` → ACL 检查。 |
| approval | 审批 | `requires_approval` 作为代码标识符保留原样。 |
| agent | 智能体 | 泛指时用「智能体」；与具体产品/协议名连用时保留 Agent，例如 `A2A Agent Card`、`AI Agent` 生态。同一篇文章内不要混用「代理」。 |
| agent harness | 智能体外壳 | 或「agent harness（智能体外壳）」，首次出现括注。 |
| tool calling | 工具调用 | |
| schema | schema | 保留英文（不译作「模式」）。 |
| module standard | 模块标准 | |
| canonical ID | 规范 ID | 首次出现括注 `Canonical ID`。 |
| execution pipeline | 执行流水线 | |
| middleware | 中间件 | |
| trace context | 追踪上下文 | |
| durable execution | 持久化执行 | |
| observability | 可观测性 | |
| annotation | 注解 | `readonly`、`destructive` 等作为代码保留原样。 |
| AI-perceivable | AI 可感知 | 品牌化表述，全站统一（站点头部、页脚、首页标题）。 |
| AI-Perceivable Stack | AI 可感知技术栈 | |
| harness | 外壳 | 单独出现时用「外壳」；`Agent Harness` → 智能体外壳。 |
| kernel | 内核 | `protocol kernel` → 协议内核。 |
| surface | 接口面 | 与 capability surface 一致，不译作「表面」。 |
| approval gate | 审批门禁 | |
| silent infrastructure | 沉默的基础设施 | 指无法被 AI 感知的定制外壳。 |
| scaling rot | 规模化腐烂 | |
| display overlay | 显示覆盖 | Material/`DisplayResolver` 语境。 |
| conventional scanner | 约定式扫描器 | `ConventionScanner` 作为类名保留英文。 |
| thought span | 思维 Span | Span 保留英文。 |
| Run | Run | FlowVane 的持久化执行实例，保留英文与大小写。 |
| durable submission | 持久化提交 | |
| idempotency key | 幂等键 | |
| dispatcher | 调度器 | |
| admission control | 准入控制 | |
| ledger / reservation | 账本 / 预留 | token 预算语境。 |
| binding / shim | 绑定 / shim | `callpact` 语境；shim 不译。 |
| execution tier | 执行层级 | `tier: scanned` 等标识符保留原样。 |

产品名、仓库名、协议名一律不译，保持英文原样：`apcore`、`APCore Kit`、`apcore-kit`、
`CallPact`、`FlowVane`、`MCP`、`A2A`、`REST`、`CLI`、`SDK`、`OpenTelemetry`、`Swagger`、
`Apache-2.0`、`GitHub`。注意大小写：正文中的品牌写作 `apcore`（小写），标题或 API 文档语境
中出现 `APCore` 时也保持原样，不要改写原文用词。

## 2. 标点与空格

- 中文用全角标点：`，。；：？！（）「」`；不要用半角 `,` `.` `;` `:` `?` `!`。
- 英文与数字、代码、链接之间加一个半角空格：`apcore 的模块标准`、`共 11 个步骤`、
  `使用 `pip install` 安装`。
- 全角标点之后不再加空格；半角括号内不补空格。
- 引号统一用「」，不用直角引号 `『』`，也不用英文直角引号；原文的英文双引号在翻译时改为「」。
- 破折号用 `——`（两个全角破折号）；连接号用 `-`。
- 省略号用 `……`。
- 列表项、表格与标题末尾不加句号（句子型标题除外）。

## 3. 不译内容

以下内容一律保持与英文原文完全一致，不翻译、不重排、不增删：

- 代码块、行内代码、命令、参数、环境变量、标识符（如 `readonly`、`requires_approval`）。
- URL、链接地址、图片路径、锚点 ID（`{#what-apcore-is-not}`）、`<span id="...">`。
- front matter 中的 `slug`、`date`、`cover`、`authors`、`tags`（标签保留英文）。
- `<!-- more -->` 的位置（摘要截断点）。
- 标题层级（`#`/`##`/`###` 的数量与顺序）、列表与表格结构。
- 图片 `alt` 文本可以翻译，但图片路径不能动。

### 标题锚点（硬规则，构建期强制）

**每个中文标题都必须带与英文页完全相同的显式锚点**，写法为 `{ #<英文页同名锚点> }`：

```markdown
## 认知税 { #the-cognitive-tax }
## 我们相信什么 { #what-we-believe }
```

- 锚点集合**与顺序**必须与 `docs/posts/<同名>.md` 逐个对应；新增或删减小节时两边要一起改。
- 中文构建会在 `hooks/i18n.py` 中逐篇比对中英标题锚点，不一致时直接让构建失败，报错
  `Chinese heading anchors must match the English post exactly ...`，并列出期望与实际序列。
- `mkdocs.zh.yml` 的 `toc.slugify` 保留 Unicode，未标注点的中文标题会得到 `#认知税` 这类可读锚点，
  但这只适用于临时草稿；正式译文一律显式声明，保证跨语言深链（`/slug/#anchor` ↔ `/zh/slug/#anchor`）
  与英文页一致。

## 4. front matter 规则

```yaml
---
title: 中文标题            # 必译，避免逐字直译
date: 2026-04-30           # 与英文一致
slug: the-apcore-manifesto # 与英文一致，决定 /zh/<slug>/ 与语言切换配对
authors:
  - apstack                # 与英文一致
categories:
  - 宣言与愿景             # 必须使用 mkdocs.zh.yml 的三个中文分类之一
tags:                      # 保留英文，与英文一致
  - cognitive
cover: assets/images/covers/the-apcore-manifesto.jpg   # 与英文一致
description: 一句话中文摘要。  # 必译，会用于卡片、搜索结果与社交媒体预览
---
```

三个分类的中英文对应（slug 在两站相同）：

| 英文 | 中文 | URL slug |
| --- | --- | --- |
| Manifesto & Vision | 宣言与愿景 | `manifesto--vision` |
| Architecture & Runtime | 架构与运行时 | `architecture--runtime` |
| Surfaces & Ecosystem | 接口与生态 | `surfaces--ecosystem` |

## 5. 文内链接

- 指向其他博客文章的链接保留英文文件名，例如
  `[FlowVane 概览](flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.md)`。
  中文构建会自动解析到 `/zh/...`（已翻译页或英文补位页）。
- 指向外部文档（apcore.apstack.org、GitHub 等）的链接保持原样，链接文字可翻译。
- 不要新增原文没有的链接，也不要删除原文的链接。

## 6. 风格

- 面向中文技术读者写作，不保留英文语序；避免「的的不休」和长定语从句。
- 原文的强调（粗体、斜体）保留在对应语义位置。
- 品牌语气：克制、直接、不营销。避免「赋能」「一站式」「颠覆」这类词。
- 首次出现的专有概念可加英文括注，之后只用中文。
