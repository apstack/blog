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
description: 用 APCore Kit 0.3 把已注册的 APCore 0.35 模块暴露为可被发现的 A2A 技能。
---

# 智能体员工队伍：让智能体之间的自主协作成为可能 { #the-agent-workforce-enabling-autonomous-agent-to-agent-collaboration }

一个研究型智能体可以把文档交给一个专门做结构化数据抽取的服务。要完成这次交接，它需要发现技能、发送输入，并跟踪结果。**APCore Kit** 中的 A2A 集成通过 Agent-to-Agent 协议暴露已注册的 APCore 模块。

<!-- more -->

## 发现技能并跟踪任务 { #discover-skills-and-track-tasks }

该集成会依据注册表及其模块元数据生成 Agent Card。客户端可以读取 `/.well-known/agent-card.json` 来发现可用的技能。技能的 ID 来自其模块 ID，`display.a2a` 可以提供面向客户端的名称与描述。

客户端可以用 `metadata.skillId` 选定技能，并在 data part 中发送结构化输入。A2A 任务会报告 working、completed、failed 等状态。流式传输让客户端在执行进行中就能收到状态与产物更新。

## 服务已有的注册表 { #serve-an-existing-registry }

在 Python 中安装 A2A 与 Toolkit extra，然后通过 `apcore_kit.toolkit.discovery` 中的 `create_discovery_registry` 扫描模块目录，并交给 `apcore_kit.a2a.serve` 提供服务：

```bash
pip install 'apcore-kit[a2a,toolkit]'
```

```python
from apcore_kit.a2a import serve
from apcore_kit.toolkit.discovery import create_discovery_registry

registry = create_discovery_registry("./extensions")
serve(registry, name="Document Processing", port=8000)
```

服务启动后，可以在另一个终端里检视它公布的技能。

```bash
curl http://localhost:8000/.well-known/agent-card.json
```

调用会经过 **APCore 0.35 固定的 11 步受治理流水线**，包含双阶段授权、审批校验以及 fail-closed 的 `AuditSink` 结算。部署服务时请传入 `authorizer`、`audit_sink` 与 `approval_handler`（远程绑定还需配置受信任的认证器）。当任务等待审批时会报告 `TASK_STATE_INPUT_REQUIRED`；宿主通过受认证的审核通道下发私有恢复凭据后，调用方需携带原始参数与 `_approval_token` 发送新的 `SendMessage` 请求。公开的 Agent Card 仅展示匿名调用方无需审批即可调用的技能。详见 [A2A 认证](https://apcore-kit.apstack.org/a2a/features/auth/)。

## 迁移到 APCore Kit { #move-to-apcore-kit }

早期的 `apcore-a2a` 包现已并入 `apcore-kit`（`0.3.0`，对应 `apcore>=0.35.0,<0.36`）。可执行文件仍叫 `apcore-a2a`。Python、TypeScript、Rust 中的导入路径分别为 `apcore_kit.a2a`、`apcore-kit/a2a` 和 `apcore_kit::a2a`。Rust 中，内存后端使用 `a2a` feature；Toolkit 发现与独立的 `apcore-a2a` 二进制（要求设置 `APCORE_JWT_SECRET`、`APCORE_A2A_ACL_FILE` 与 `APCORE_A2A_AUDIT_FILE`）使用 `a2a-host` feature。详见 [APCore 0.35 与 Kit 0.3 迁移指南](https://apcore-kit.apstack.org/migration/core-0.35-kit-0.3/)。

[APCore Kit 仓库](https://github.com/apstack/apcore-kit) · [A2A 快速开始](https://apcore-kit.apstack.org/a2a/getting-started/)
