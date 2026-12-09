---
title: '人在回路：requires_approval 的运行时强制执行'
date: 2026-03-29
slug: human-in-the-loop-the-runtime-enforcement-of-requiresapproval
authors:
- apstack
categories:
- 架构与运行时
tags:
- require
- approve
- approval
- gateway
- trusted-site-to-buy-verified-payoneer-accounts-in-this-time
- ai-agent
cover: assets/images/covers/human-in-the-loop-the-runtime-enforcement-of-requiresapproval.jpg
description: '随着 AI 智能体获得更多自主权，企业中弥漫着一种根本性的担忧：「如果智能体做了不该做的事怎么办？」'
---

# 人在回路：requires_approval 的运行时强制执行 { #human-in-the-loop-the-runtime-enforcement-of-requires_approval }

随着 AI 智能体获得更多自主权，企业中弥漫着一种根本性的担忧：*「如果智能体做了不该做的事怎么办？」*

<!-- more -->


我们都在系统提示词里见过这类告诫：*「删除数据时请小心。」* 但每一位老练的工程师都知道，**提示词不是安全策略。** 如果你想阻止 AI 误触发一次生产部署、或误清空数据库，你需要一个运行时的硬性「急停开关」。

在 **apcore** 协议中，我们把它叫做**审批门禁**（Approval Gate）。本文介绍 `requires_approval` 注解如何把「人在回路」（HITL）直接嵌入执行流水线的心脏。

---

## 为什么自治需要刹车踏板 { #why-autonomy-needs-a-brake-pedal }

自主智能体天生是循环的：规划、执行、观察、再来一遍。问题出在「执行」阶段。如果某个智能体认为「优化磁盘空间」的最好办法是删掉你的 `var/log` 目录，它会立刻动手。

传统系统试图用提示词工程或事后审计来解决。**这两种方式都太慢了。**

在 **apcore**，我们把 HITL 实现在 11 步流水线的**第 5 步**。在输入校验之前、在你的代码被执行很久之前，`Executor` 就会检查「审批」标志。

---

## `requires_approval` 注解 { #the-requires_approval-annotation }

在 apcore 中，把一个模块标记为「高风险」只需一行：

```python
from apcore import APCore, ApprovalDeniedError

client = APCore()


@client.module(
    id="ops.deploy",
    description="Simulate a deployment request.",
    annotations={"requires_approval": True, "destructive": True},
)
def deploy(env: str) -> dict:
    return {"environment": env, "status": "simulated"}


try:
    client.call("ops.deploy", {"env": "staging"})
except ApprovalDeniedError as error:
    print(f"Blocked without an approval handler: {error.code}")
```

标准策略会在调用 `deploy` 之前求出审批要求。在默认策略下，这个示例会抛出 `ApprovalDeniedError`，因为没有配置任何处理方。配置了处理方之后，调用就按其决策继续。[审批系统参考](https://apcore.apstack.org/features/approval-system/)。

---

## 可插拔的审批处理器 { #pluggable-approval-handlers }

apcore 的美妙之处在于，「人」不必出现在某个特定的 UI 里。因为 apcore 是协议，审批请求会被投射到调用方正在使用的那个**接口面**（Surface）上：

### 1. CLI 接口面 { #1-the-cli-surface }

APCore Kit 提供的 `apcore-cli` 命令会在交互式终端里请求确认：
`Module 'ops.deploy' requires approval. Proceed? [y/N]`

### 2. MCP 接口面 { #2-the-mcp-surface }

当服务器启用了交互式审批、且客户端支持时，APCore Kit 的 MCP 集成可以使用 **Elicitation**，由客户端请用户批准或拒绝这次工具调用。[MCP 审批处理器](https://apcore-kit.apstack.org/mcp/features/approval-handler/)。

### 3. Agent-to-Agent（A2A）接口面 { #3-the-agent-to-agent-a2a-surface }

在 Python 的 A2A 集成里，一个待定的 Core 审批会映射为 `TASK_STATE_INPUT_REQUIRED`。完成审批需要另外配置一条工作流。[APCore Kit 迁移与协议说明](https://apcore-kit.apstack.org/migration/unified-sdk/#protocol-sdk-versions)。

---

## 绕过审批：可信上下文 { #bypassing-approval-the-trusted-context }

有些场景下你确实*想*绕过这道门禁：例如自动化 CI/CD 运行，或者一位高度可信的系统管理员正在使用 CLI。

- CLI 支持用 `-y` 或 `--yes` 自动确认该命令的交互提示。
- 应用可以使用 `CallbackApprovalHandler`，依据可信且经过验证的身份信息做出审批决策，把它配置到执行器上即可。[审批处理器](https://apcore.apstack.org/features/approval-system/)。

---

## 结语：在恐惧与自治之间搭桥 { #conclusion-bridging-fear-and-autonomy }

通往生产可用 AI 的道路，不在于让模型「更聪明」，而在于让我们的基础设施**更安全**。通过在协议层面强制执行「人在回路」，**apcore** 让企业有信心部署自主智能体，因为它们知道「刹车踏板」始终握在人手里。

**下一篇：[可观测性 2.0：用 OpenTelemetry 追踪 AI 的「思维链」](observability-20-tracing-ai-thought-chains-with-opentelemetry.md)**

---

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
