---
title: '智能体员工队伍：让智能体之间的自主协作成为可能'
date: 2026-12-08
slug: the-agent-workforce-enabling-autonomous-agent-to-agent-collaboration
authors:
- apstack
categories:
- 接口与生态
tags:
- apcore-kit
- a2a
- ai-agent
cover: assets/images/covers/the-agent-workforce-enabling-autonomous-agent-to-agent-collaboration.jpg
description: 用 APCore Kit 把已注册的 APCore 模块暴露为可被发现的 A2A 技能。
---

# 智能体员工队伍：让智能体之间的自主协作成为可能 { #the-agent-workforce-enabling-autonomous-agent-to-agent-collaboration }

一个研究型智能体可以把文档交给一个专门做结构化数据抽取的服务。要完成这次交接，它需要发现技能、发送输入，并跟踪结果。**APCore Kit** 中的 A2A 集成通过 Agent-to-Agent 协议暴露已注册的 APCore 模块。

<!-- more -->

## 发现技能并跟踪任务 { #discover-skills-and-track-tasks }

该集成会依据注册表及其模块元数据生成 Agent Card。客户端可以读取 `/.well-known/agent-card.json` 来发现可用的技能。技能的 ID 来自其模块 ID，`display.a2a` 可以提供面向客户端的名称与描述。

客户端可以用 `metadata.skillId` 选定技能，并在 data part 中发送结构化输入。A2A 任务会报告 working、completed、failed 等状态。流式传输让客户端在执行进行中就能收到状态与产物更新。

## 服务已有的注册表 { #serve-an-existing-registry }

在 Python 中安装 A2A 附加组件，然后把 Kit 的 A2A 集成指向一个存放现有 APCore 模块的目录。

```bash
pip install 'apcore-kit[a2a]'
```

```python
from apcore_kit.core import Registry
from apcore_kit.a2a import serve

registry = Registry(extensions_dir="./extensions")
registry.discover()
serve(registry, name="Document Processing", port=8000)
```

服务启动后，在另一个终端里查看它对外公布的技能。

```bash
curl http://localhost:8000/.well-known/agent-card.json
```

调用会走 APCore 执行流水线，包括已配置的访问检查与审批检查。公开的 Agent Card 只公布匿名调用方在无需审批的情况下可以调用的技能。部署该服务时，请配置好身份认证与访问规则。[A2A 身份认证](https://apcore-kit.apstack.org/a2a/features/auth/)。

## 迁移到 APCore Kit { #move-to-apcore-kit }

原先的 `apcore-a2a` 包现在作为 `apcore-kit` 的一部分发布，可执行文件仍叫 `apcore-a2a`。集成的导入路径在 Python 中是 `apcore_kit.a2a`，在 TypeScript 中是 `apcore-kit/a2a`，在 Rust 中是 `apcore_kit::a2a`；Cargo 请使用 `a2a` feature。[从独立包迁移](https://apcore-kit.apstack.org/migration/unified-sdk/)。

[APCore Kit 仓库](https://github.com/apstack/apcore-kit) · [A2A 快速上手](https://apcore-kit.apstack.org/a2a/getting-started/)
