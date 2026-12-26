---
title: '为什么 APCore 0.35 用固定流水线取代了通用中间件'
date: 2026-12-26
slug: why-apcore-035-removed-generic-middleware
authors:
- apstack
categories:
- 架构与运行时
tags:
- apcore
- execution-pipeline
- middleware
- governance
- safety
- architecture
- ai-agent
cover: assets/images/covers/why-apcore-035-removed-generic-middleware.jpg
description: 在自主智能体场景下，通用中间件链会暴露出结构性安全漏洞。本文拆解 APCore 0.35 为何将其替换为固定的 11 步受治理执行流水线与 4 类类型化钩子。
---

# 为什么 APCore 0.35 用固定流水线取代了通用中间件 { #why-apcore-035-replaced-generic-middleware-with-a-fixed-pipeline }

大多数应用框架都把可编辑的中间件链视作优秀架构的标志：注册一串包装函数，让每一层都能检查或改写请求，调用 `next()`，再在返回路径上处理响应。APCore 0.34 之前也采用过这种模型，提供了 `Middleware` 与 `StepMiddleware`。

在 **APCore 0.35.0** 中，我们把这两者都移除了。

<!-- more -->

现在，每一次模块调用与流式执行都会经过一条单一、**固定的 11 步受治理执行流水线**，在 Python、TypeScript 与 Rust 三个 SDK 间保持完全一致。宿主无法重排步骤、无法在分发前后插入任意包装器，也无法切换到不受治理的执行策略。扩展能力依然保留，但被收口为 4 类按步骤限定边界的类型化扩展点。

砍掉开发者最熟悉的抽象从来不是轻松的决定。我们这么做，是因为当调用方变成自主 AI 智能体后，通用中间件解决的已经不是正确的问题。

---

## 「加个中间件就行」的隐性代价 { #the-hidden-cost-of-just-add-a-middleware }

中间件链在 Express、ASGI 或 Tower 这类 Web 框架中行之有效，因为它们的失效模型很清晰：由人类开发者定义路由、一次性排好中间件顺序，并在单一服务内部消化这些耦合。

但在智能体运行时里，执行流水线不只是处理请求头或压缩的便利层，而是**非确定性调用方与真实世界副作用之间的安全与问责边界**。一旦把治理逻辑放进通用中间件栈，四类问题很快就会暴露出来。

### 1. 顺序失误直接变成安全漏洞 { #1-ordering-bugs-become-security-vulnerabilities }

在扁平的中间件链中，安全性高度依赖注册顺序：

- 把日志中间件排在凭据剥离之前，单次使用的审批令牌就会泄露进结构化日志
- 把缓存或重试中间件排在授权之前，调用方就可能重放高权限响应，或在未重新评估策略的情况下再次进入受控模块
- 把输入校验排在执行前授权之前，未授权智能体就能借由校验报错探测你的 schema 与禁用模块

这些缺陷在代码评审里往往毫不起眼，不过是一行注册顺序的偏差——而在通用中间件链中，运行时根本无力禁止它们。

### 2. 任意改写破坏审批完整性 { #2-arbitrary-mutation-breaks-approval-integrity }

人机协同（Human-in-the-Loop）审批成立的前提只有一个：人类批准的调用，和最终真正执行的是同一份内容。

只要任意中间件都能在调用链下行途中修改输入字典，这个保证就会瓦解。如果某个规范化器或数据补全中间件跑在审批检查*之后*，或者某个包装器在 `module.execute()` 前顺手改写了参数，审核人签字确认的对象就已经被悄悄偷换。哪怕出发点完全善意，通用中间件也会在「已批准的内容」和「实际运行的内容」之间撕开一道口子。

### 3. 吞掉异常会污染审计真相 { #3-swallowed-errors-corrupt-audit-truth }

在通用包装器里，用 `try/except` 包住 `next()` 轻而易举。中间件可以捕获异常、静默重试，或者拼出一个兜底字典直接返回成功。

对智能体系统而言，这种「便利」恰恰是隐患。如果中间件在模块已经产生部分副作用之后擅自重试，审计记录就无法还原到底发生了几次尝试、这次失败是否允许重复执行；如果后置中间件把失败改写成了成功，上游编排器就会基于虚假状态继续决策。

### 4. 多语言漂移放大每一个边界情况 { #4-polyglot-drift-multiplies-every-edge-case }

apcore 是跨 Python、TypeScript 与 Rust 对齐的协议。一旦运行时开放任意前置/后置钩子，各语言在异步取消、流式释放与异常传播上的细微差异就会迅速渗透到中间件生态里。「同一套协议、三个 SDK」很快就会演变成三种略有差异的执行模型。

---

## 治理不是插件 { #governance-is-not-a-plugin }

APCore 0.35 的核心转变很直接：**治理是内核的结构性不变量，而不是一叠可选插件。**

与其要求每个宿主自己按正确顺序拼装授权、校验、审批、准入控制与审计，不如由 Core 统一掌管从上下文创建到结算的完整 11 步序列（完整步骤拆解见 [11 步执行流水线：每次调用的安全之旅](the-11-step-execution-pipeline-a-secured-journey-for-every-call.md)）。

这条固定序列中有四条关键不变量，正好逐一封堵了上述中间件隐患：

1. **第 1 步先剥离凭据，再让后续环节接触输入。** 调用方传入的审批恢复凭据会在上下文创建阶段即从业务输入中分离，不会流入规范化器、schema 校验或遥测数据
2. **授权拆分为显式的两个阶段（第 3 步与第 6 步）。** `pre_execute` 运行在输入校验*之前*，避免未授权调用方探测 schema 或模块禁用状态；`post_validation` 运行在第 5 步生成分离调用快照与规范化参数摘要*之后*，确保策略评估针对的是最终校验后的输入
3. **审批在第 7 步只读校验，在第 8 步原子消耗。** 第 7 步会对照完整的 `ApprovalBinding`（绑定注册表命名空间、模块与版本、注册代际、调用方、身份、校验后参数的规范化摘要以及可信作用域）执行只读校验，此时不消耗凭据。到第 8 步时，Core 会*先*向 `AuditSink` 解析强制审计意图，再在分发前原子调用 `consume_approval`；若强制审计预留失败，单次凭据将保持未消耗状态（详见 [人机协同：requires_approval 的运行时强制执行](human-in-the-loop-the-runtime-enforcement-of-requiresapproval.md)）
4. **Core 统一掌控分发、事务边界与结算（第 9–11 步）。** 资源租约、一元事务的提交或回滚、输出校验与 `x-sensitive` 脱敏，以及默认 fail-closed 的 `AuditSink` 结算，全部由运行时确定性执行——包括流式调用，其执行租约会一直持有到生产者真正停止

这些不变量不再依赖开发者记得把中间件 A 排在中间件 B 前面，而是由结构本身保证。

---

## 用 4 类类型化钩子替代一张空白支票 { #four-typed-hooks-instead-of-one-blank-check }

移除通用中间件并不等于放弃扩展性。生产环境中绝大多数中间件其实只做四类事情：清理输入、控制容量、管理资源或事务，以及观测结果。

APCore 0.35 用 4 类按步骤限定边界的类型化钩子取代了「空白支票」式的 `Middleware` 接口——每一类钩子**只获得完成本职工作所需的可见性与权限**：

| 原中间件职责 | APCore 0.35 钩子 | 所在步骤 | Core 强制执行的边界 |
| --- | --- | --- | --- |
| 输入清理与规整 | **Normalizer** | 第 4 步 | 在 schema 校验与审批绑定*之前*，对分离的业务输入执行无凭据的纯转换 |
| 限流与熔断 | **`AdmissionGuard`** | 第 8 步 | 在不接触原始业务输入与凭据的前提下拒绝尝试，或预留可逆的内存容量（例如 `apcore-kit/runtime` 中的 `CircuitBreakerGuard`） |
| 连接、租约与事务 | **`ResourceFactory` / `UnitOfWorkFactory`** | 第 9–10 步 | 打开尝试级租约与一元事务，由 Core 确定性地关闭、提交或回滚 |
| 日志、指标与告警 | **`OutcomeObserver`** | 第 11 步 | 只读遥测（`apcore-kit/ops` 中的 `LoggingObserver`、`MetricsObserver`，以及 Core 内置的纯内存 `ErrorHistoryObserver` 与 `ThresholdAlertObserver`），仅接收已结算并脱敏的快照，无法篡改调用结果 |

拆分之后，原先的几类隐患自然消失了：

- 可观测性钩子永远不可能意外吞掉异常或改写返回值
- 熔断器不会接触到敏感业务参数或审批令牌
- 规范化器一定运行在校验与审批快照摘要*之前*，绝不会跑在后面
- 事务不会因为下游某个包装器提前抛错而被悬空遗漏

在实际代码里，接入可观测性不再需要套进一层中间件栈，而是直接挂载：

```python
from apcore import APCore, APCoreOptions, AllowAllAuthorizer, InMemoryAuditSink
from apcore_kit.ops import ContextLogger, LoggingObserver

client = APCore(
    options=APCoreOptions(
        authorizer=AllowAllAuthorizer(),
        audit_sink=InMemoryAuditSink(),
    )
)
client.add_outcome_observer(LoggingObserver(ContextLogger(name="ops-service")))


@client.module(id="ops.status", description="Return service status.")
def status() -> dict:
    return {"healthy": True}


client.call("ops.status", {})
```

观测器直接挂在第 11 步，在输出校验与审计结算完成之后接收脱敏快照，与授权（`Authorizer`）和审计持久化（`AuditSink`）保持清晰隔离。

---

## 为什么重试被移出了流水线 { #why-retries-moved-outside-the-pipeline }

废除通用中间件最鲜明的一个结果，是**重试不再作为内部中间件存在**。

在中间件链里写重试看似轻松：给 `next()` 套一层带指数退避的循环即可。但在受治理的智能体执行下，这个循环会在每一层制造歧义：

- 上一次尝试究竟是在准入阶段失败（`module.execute()` 从未执行），还是在副作用已经发出去之后才失败的？
- 重试调用是否应当重新经过准入守卫，并留下独立的审计记录？
- 如果第 1 次尝试已经消耗了审批凭据，而下游服务恰好超时，接下来该怎么办？

APCore 0.35 的解法是让每一次流水线执行都严格对应**一次可审计的尝试**，最终结算为结构化的 `InvocationOutcome`，明确记录执行状态、提交状态、审计状态、可重试性与恢复状态。

重试逻辑从此移至流水线*之外*——例如使用 `apcore-kit/runtime` 中的 `OuterRetryDriver`——并且只在结算结果明确可重试且安全（`execution_state: "not_executed"`）时才重新分发。每一次重试都会从第 1 步重新进入，作为一次全新的受治理尝试，拥有独立的准入检查、追踪记录与无歧义的审计轨迹。

---

## 这对宿主与多语言 SDK 意味着什么 { #what-this-means-for-hosts-and-polyglot-sdks }

由于这 11 步序列在 Core 中是固定且零 I/O 的，构建在 apcore 之上的每一个能力接口面——CLI、MCP、A2A、[CallPact](callpact-run-your-tools-enforce-your-rules.md) 与 [FlowVane](flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.md)——都能直接继承一致的执行语义，而不需要各自拼装治理胶水。

- 在 **Python、TypeScript 与 Rust** 之间，`executor.describe_pipeline()`（TypeScript 为 `describePipeline()`）返回的是同一条固定序列，`executor.call_with_trace(...)`（TypeScript 为 `callWithTrace(...)`）也会经过与普通调用完全相同的治理门禁
- **Core 保持零 I/O 微内核定位**，将策略执行、追踪上下文传播、脱敏与纯内存观测器留在内核中；而 YAML ACL 加载（`apcore-kit/config`）、运行时守卫与外部重试（`apcore-kit/runtime`），以及结构化日志、Prometheus 指标与用量导出（`apcore-kit/ops`）则归属 `apcore-kit`

这里确实存在取舍，值得坦诚说明：如果你习惯随手写一个五行的包装器去临时改写入参、短路响应，固定流水线一定会比 Express 中间件显得更克制、更严格。

这种摩擦是有意为之的。当软件开始由自主智能体来操作，任何能够静默改写已审批输入、绕过审计预留或掩盖失败尝试的口子，都不是灵活性，而是失守的边界。从通用中间件转向带类型化钩子的固定受治理流水线，正是为了在默认情况下封死这些缝隙。

继续阅读 [类型化执行钩子参考](https://apcore.apstack.org/features/middleware-system/) 或 [APCore 0.35 与 Kit 0.3 迁移指南](https://apcore-kit.apstack.org/migration/core-0.35-kit-0.3/)。

---

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
