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
- ai-agent
cover: assets/images/covers/human-in-the-loop-the-runtime-enforcement-of-requiresapproval.jpg
description: 在 APCore 0.35 中通过只读校验、快照绑定的 ApprovalBinding 与原子单次消耗强制执行人在回路审批。
---

# 人在回路：requires_approval 的运行时强制执行 { #human-in-the-loop-the-runtime-enforcement-of-requires_approval }

随着 AI 智能体获得更多自主权，企业中弥漫着一种根本性的担忧：*「如果智能体做了不该做的事怎么办？」*

<!-- more -->

我们都在系统提示词里见过这类告诫：*「删除数据时请小心。」* 但每一位老练的工程师都知道，**提示词不是安全策略。** 如果你想阻止 AI 误触发一次生产部署、或误清空数据库，你需要一个运行时的硬性「急停开关」。

在 **apcore** 协议中，我们把它叫做**审批门禁**（Approval Gate）。在 **APCore 0.35.0** 中，审批直接内建在固定的 11 步受治理流水线内，通过只读校验、与最终输入快照绑定的一次性凭据以及分发前的原子消耗来保证安全。

---

## 为什么自治需要刹车踏板 { #why-autonomy-needs-a-brake-pedal }

自主智能体天生处于循环之中：规划、执行、观察，再重复。问题出在「执行」阶段。如果某个智能体觉得「优化磁盘空间」最好的办法是删掉 `var/log` 目录，它会立刻尝试这么做。

传统系统试图靠提示词工程或事后审计来解决。**两者都太慢了。**

在 **apcore 0.35.0** 中，审批门禁贯穿固定 11 步流水线的三个协作阶段——位于输入规范化、校验与校验后授权*之后*，因此人类审批的始终是即将执行的确切参数：

1.  **第 1 步**：在校验与日志之前，先从业务输入中剥离调用方提供的审批恢复凭据。
2.  **第 7 步**：合并来自生效注解、`ExecutionPolicy` 以及双阶段授权的审批要求。对新请求调用 `request_approval`；对恢复调用则针对完整 `ApprovalBinding` 执行只读的 `verify_approval`。
3.  **第 8 步**：先解析强制审计意图，再在 Core 分发模块之前调用 `consume_approval` 原子校验并消耗一次性凭据。若强制审计预留失败，凭据不会被消耗。

---

## `requires_approval` 注解 { #the-requires_approval-annotation }

在 apcore 中，把模块标记为高风险只需一个注解标志。在 `0.35.0` 中，`gate_destructive` 默认值也为 `true`，因此生效的 `destructive` 注解默认需要审批，除非在 `ExecutionPolicy` 中显式关闭：

```python
from apcore import APCore, APCoreOptions, AllowAllAuthorizer, ApprovalDeniedError, InMemoryAuditSink

client = APCore(
    options=APCoreOptions(
        authorizer=AllowAllAuthorizer(),
        audit_sink=InMemoryAuditSink(),
    )
)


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

没有配置处理器时，受治理的执行器会以 `APPROVAL_DENIED` 默认拒绝（fail-closed）。提供 `ApprovalHandler` 后，每次调用都会遵循其 `approved`、`rejected`、`timeout` 或 `pending` 决策。详见 [审批系统参考](https://apcore.apstack.org/features/approval-system/)。

---

## 可插拔的审批处理器 { #pluggable-approval-handlers }

在 APCore 0.35.0 中，统一的异步 `ApprovalHandler` 协议取代了早期的 `CallbackApprovalHandler` 与 `GovernedApprovalHandler`，包含三个方法：

- **`request_approval`**（TypeScript 为 `requestApproval`）：为校验后的调用请求新的审批决策。
- **`verify_approval`**（TypeScript 为 `verifyApproval`）：针对完整 `ApprovalBinding` 与当前时间只读校验已签发凭据。
- **`consume_approval`**（TypeScript 为 `consumeApproval`）：原子检查作用域、过期、吊销与消耗状态，并将一次性凭据标记为已消耗。

`ApprovalBinding` 将每份凭据绑定到注册表命名空间、模块与版本、注册代际、调用方、身份、校验后参数的规范摘要以及受信任作用域（入口、分区、权限主体、审批要求与吊销纪元）。当需要审计确认时，`ApprovalAuditCoordinator` 会先确认审计门禁，再允许兑换挂起的凭据。

因为 apcore 是协议，审批请求会投影到调用方所使用的任意**接口面**上：

### 1. CLI 接口面 { #1-the-cli-surface }
APCore Kit 中的 `apcore-cli` 会在交互式终端中弹出确认提示：
`Module 'ops.deploy' requires approval. Proceed? [y/N]`

### 2. MCP 接口面 { #2-the-mcp-surface }
当服务端启用交互式审批且客户端支持时，APCore Kit 的 MCP 集成可以使用 **Elicitation**。对于异步恢复流程，调用方需携带原始参数，并在 `params._meta.approvalId` 中传入私有凭据重试。[MCP 审批处理器](https://apcore-kit.apstack.org/mcp/features/approval-handler/)。

### 3. 智能体到智能体（A2A）接口面 { #3-the-agent-to-agent-a2a-surface }
在 A2A 集成中，挂起的 Core 审批会映射为 `TASK_STATE_INPUT_REQUIRED`。当宿主通过受认证的审核通道下发私有凭据后，调用方携原始参数与 `_approval_token` 发送新的 `SendMessage` 请求；Core 会在校验前剥离该凭据，验证绑定关系并在第 8 步原子消耗。

---

## 策略规则与测试处理器 { #bypassing-approval-the-trusted-context }

相比绕过治理，应当通过 `ExecutionPolicy` 与 `PolicyRule` 显式配置审批要求，或在本地开发中使用测试处理器：

- **本地测试**：`InMemoryApprovalHandler(default_decision="approved")` 在内存中实现了全部三个方法（默认决策为拒绝）。跨进程或需要重启恢复的生产服务应使用带有权威时钟的持久化存储来实现 `ApprovalHandler`。
- **CLI 自动化**：`apcore-cli` 支持 `-y` 或 `--yes` 自动确认交互式终端提示。
- **策略范围**：`PolicyRule("orders.delete_*", requires_approval=True)` 可按模块模式要求人工审批；将 `gate_destructive` 设为 `False` 只会移除 `destructive` 注解的默认门禁，不会禁用显式的审批规则。

---

## 结语：弥合恐惧与自主 { #conclusion-bridging-fear-and-autonomy }

通往生产级 AI 的道路，不在于把模型做得「更聪明」，而在于把基础设施做得**更安全**。通过在固定的受治理流水线中强制执行快照绑定、一次性消耗的「人在回路」门禁，**apcore 0.35** 让企业有底气部署自主智能体——因为「刹车踏板」始终在运行时得到校验。

**下一篇：[可观测性 2.0：用 OpenTelemetry 追踪 AI 的「思维链」](observability-20-tracing-ai-thought-chains-with-opentelemetry.md)**

---

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
