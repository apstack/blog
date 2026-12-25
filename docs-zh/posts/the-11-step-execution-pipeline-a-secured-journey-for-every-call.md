---
title: '11 步执行流水线：每次调用的安全之旅'
date: 2026-03-29
slug: the-11-step-execution-pipeline-a-secured-journey-for-every-call
authors:
- apstack
categories:
- 架构与运行时
tags:
- pipeline
- ai-pipeline
- ai-agent
- ai-agent-development
- execution-pipeline
- acl
- ai-acl
- safety
- ai-safety
cover: assets/images/covers/the-11-step-execution-pipeline-a-secured-journey-for-every-call.jpg
description: 跟随 APCore 0.35 固定的 11 步受治理执行流水线，从上下文创建与双阶段授权，走到原子审批、准入控制与审计结算。
---

# 11 步执行流水线：每次调用的安全之旅 { #the-11-step-execution-pipeline-a-secured-journey-for-every-call }

当 AI 智能体调用一个工具时，我们常把它想成一次简单的「请求—响应」事件。但在 **apcore** 的世界里，每次调用都是一段受治理的旅程。无论你调用的是 Python 模块、TypeScript 处理函数还是 Rust 微服务，这次调用都会经过一条单一、**固定的 11 步执行流水线**。

<!-- more -->

在 **APCore 0.35.0** 中，这条流水线不再是可编辑的中间件链，也不再提供可切换的策略。它是一条在 Python、TypeScript 和 Rust 三个 SDK 间完全一致的固定策略执行序列。运行时统一负责分发、输出校验、结算与清理，治理检查无法被绕过或重排。让我们掀开引擎盖，看看每一步如何运转。

* * *

## apcore 执行流水线 { #the-apcore-execution-pipeline }

每次调用与流式执行都会经过 [APCore 0.35 执行流水线参考](https://apcore.apstack.org/features/execution-pipeline/) 中定义的同一套 11 个步骤：

1.  **上下文创建（Context Creation）**：建立调用方帧与调用链限制（调用深度、循环检测与重复模块守卫），并从业务输入中剥离审批恢复凭据，避免其进入校验或日志。

2.  **模块查找（Module Lookup）**：在 **Registry** 中解析目标模块、版本槽位、注册代际（generation）以及生效的治理注解。

3.  **执行前授权（Pre-Execution Authorization）**：在暴露输入校验结果或禁用状态*之前*，通过绑定的 `Authorizer` 评估调用方与目标。

4.  **输入规范化（Input Normalization）**：在分离的业务输入副本上运行已配置的纯函数规范化器（normalizer）。

5.  **输入校验（Input Validation）**：按模块的 `input_schema`（JSON Schema Draft 2020-12）校验规范化后的输入，并生成分离的调用快照与规范化参数摘要。

6.  **校验后授权（Post-Validation Authorization）**：评估依赖最终校验后输入的策略。一旦拒绝，本次尝试在审批与分发之前即告终止。

7.  **审批校验（Approval Verification）**：合并来自注解、`ExecutionPolicy` 以及两个授权阶段的审批要求。对传入的恢复凭据针对完整 `ApprovalBinding` 执行只读校验，此时不消耗凭据。若审批处于挂起状态，本次尝试随之结束。

8.  **分发准入（Dispatch Admission）**：通过 `AdmissionGuard` 获取可逆的内存许可，向 `AuditSink` 解析审计意图，再次校验准入条件，原子消耗所需审批凭据，并获取执行租约。

9.  **模块执行（Execution）**：通过 `ResourceFactory` 获取作用域资源（一元调用还可通过 `UnitOfWorkFactory` 开启单个工作单元），然后分发执行一次 `module.execute()`。

10. **输出校验（Output Validation）**：按 `output_schema` 校验并脱敏输出。若存在活跃的工作单元，由 Core 统一负责提交或回滚。

11. **结算（Settlement）**：结算审计记录与公开的 `InvocationOutcome`（覆盖执行、提交、审计、可重试性与恢复状态），通知只读 `OutcomeObserver`，并在执行结束后释放本次尝试持有的资源。

你可以直接通过执行器检视流水线并追踪调用：

- `executor.describe_pipeline()`（TypeScript 为 `describePipeline()`）返回固定的受治理流水线及其步骤说明。
- `executor.call_with_trace(id, inputs)` / `call_async_with_trace`（TypeScript 为 `callWithTrace`）经过与普通调用完全相同的治理门禁，并在输出之外返回 `PipelineTrace`。

对于流式调用，准入控制在生产者启动前完成，执行租约会一直持有到生产者真正停止——即使调用方提前停止消费也是如此。

* * *

## FlowVane 中的执行流水线 { #why-11-steps-the-real-world-case-of-apflow }

**FlowVane 0.28.0** 全面采用 APCore 0.35.0 与 APCore Kit 0.3.0，在 REST、MCP、A2A 与 CLI 接口面上统一启用受治理的执行。经过认证的 REST 调用与 SSE 流会绑定到专用的 `HostManaged` Core 入口，将已验证的调用方与入口记录进审批作用域。

### 分布式工作流中的可追踪性 { #traceability-at-scale }

无论是否开启 `--auth` 或使用回环绑定，FlowVane 都会在统一服务、独立 REST、独立 A2A 与 MCP 入口间打开同一个持久化审计接收器（audit sink）。每次尝试都会与不可变的 Run 历史一起留下可关联的审计证据，方便运维排查重试与执行结果。[FlowVane 概览](flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.md)。

<span id="security-without-borders" tabindex="-1"></span>

### 编排能力的策略检查 { #governance-in-autonomy }

`task.execute` 与 `task.cancel` 等操作要求配置 `ApprovalHandler`。FlowVane 会在公开的 A2A Agent Card 中省略需要审批的技能，并在每次调用时强制执行部署的 ACL（来自 `apcore_kit.config`）与审批策略。[APCore 桥接](https://flowvane.apstack.org/features/apcore-bridge/)。

* * *

## 工程严谨性：类型化钩子与错误指引 { #technical-rigor-middleware-error-guidance }

APCore 0.34 中的通用 `Middleware` 与 `StepMiddleware` 链已在 `0.35.0` 中移除。取而代之的是由宿主注入、按步骤限定边界的类型化扩展：

- **Normalizer（第 4 步）**：在 schema 校验之前，对分离的业务输入执行无凭据的纯转换。
- **`AdmissionGuard`（第 8 步）**：在不接触原始业务输入与凭据的前提下拒绝尝试或预留可逆的内存容量（例如 `apcore-kit/runtime` 中的 `CircuitBreakerGuard`）。
- **`ResourceFactory` / `UnitOfWorkFactory`（第 9–10 步）**：打开尝试级租约与一元事务，由 Core 确定性地关闭、提交或回滚。
- **`OutcomeObserver`（第 11 步）**：只读遥测接口（例如 `apcore-kit/ops` 中的 `MetricsObserver` 与 `LoggingObserver`），仅接收已结算并脱敏的快照，无法篡改调用结果。

第 5 步的输入校验错误会包含结构化失败详情，并可携带 `ai_guidance`，帮助调用方修正输入后发起新的尝试。重试逻辑位于流水线之外——例如使用 `apcore-kit/runtime` 中的 `OuterRetryDriver`——仅在结算结果明确可重试且安全（`execution_state: "not_executed"`）时重新分发。

* * *

## 结语：信任的脊梁 { #conclusion-the-backbone-of-trust }

AI 系统的可靠性并非偶然，而是执行流水线的结构属性。通过在所有语言 SDK 中强制执行同一条固定的 11 步旅程，**apcore 0.35** 确保每次 AI 调用都得到一致的校验、授权、准入与审计。

继续阅读 [schema 定义指南](https://apcore.apstack.org/guides/schema-definition/) 或 [APCore 0.35 与 Kit 0.3 迁移指南](https://apcore-kit.apstack.org/migration/core-0.35-kit-0.3/)。

* * *

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
