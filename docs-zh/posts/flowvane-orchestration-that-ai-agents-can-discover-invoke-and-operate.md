---
title: 'FlowVane：AI 智能体能够发现、调用和操作的编排'
date: 2026-10-25
slug: apflow-orchestration-that-ai-agents-can-discover-invoke-and-operate
authors:
- apstack
categories:
- 接口与生态
tags:
- flowvane
- workflow
- ai-agents
- ai-workflow
- durable-execution
- cost-governance
- orchestration
- distributed-orchestration
cover: assets/images/covers/flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.jpg
description: '深入了解 FlowVane 的架构：持久化的 Run、显式恢复、共享 token 预算，以及贯穿 MCP、A2A、REST 与 CLI 的统一能力契约。'
---

# FlowVane：AI 智能体能够发现、调用和操作的编排 { #apflow-orchestration-that-ai-agents-can-discover-invoke-and-operate }

深入了解 FlowVane 的架构：持久化的 Run、显式恢复、共享 token 预算，以及贯穿 MCP、A2A、REST 与 CLI 的统一能力契约。

<!-- more -->


设想一条研究型工作流：它从两个服务收集信息、产出一份摘要，然后发出通知。让这些步骤跑一次并不难，真正的问题在「持续运营」时才浮现。

如果客户端在提交工作流之后断开连接会怎样？失败之后，哪些成功结果可以被复用？一个超时的外部请求究竟完成了没有？所有这些尝试总共消耗了多少？

FlowVane 把这些疑问纳入编排模型本身。

FlowVane 是一个开源的 Python 引擎，用于 **AI 可感知的分布式编排**。它协调各项任务，并通过结构化契约把编排能力暴露出来，供智能体、应用与人使用。

FlowVane 用持久化提交、不可变的 Run 历史、选择性恢复与调用级别的用量计量，把这套方法落到实处。

该项目此前的名字是 APFlow。新的 CLI 命令与 Python 导入请使用 `flowvane`；升级 Python 代码时，请把 `apflow.app` 之类的子模块导入改为 `flowvane.app`。旧的 `apflow` 命令与顶层导入仍保留以保持兼容。[安装与升级说明](https://flowvane.apstack.org/getting-started/installation/)。

## 给智能体一份可操作的契约 { #give-agents-an-operational-contract }

智能体需要一份有用的描述：这项能力是什么、接受哪些输入、产出什么，以及调用它时要遵守哪些规则。

FlowVane 使用 Core 与 APCore Kit 中的各项集成来描述并暴露这些能力。已注册的模块可以通过 MCP 工具、A2A 技能、REST 端点与 CLI 命令呈现出来。发现与调用仍然受部署方的授权与审批策略约束。

这为不同的调用方提供了一套通用的操作词汇：智能体可以通过 MCP 提交工作，服务可以通过 HTTP 检查它，运维人员可以通过 CLI 排查一次 Run。

每个调用方仍使用自己的协议，而底层能力来自同一个注册表。

需要认证的服务边界使用经过验证的身份、任务归属与执行器能力检查。对外集成可以使用由服务端持有的连接配置与凭证引用，对外公布的结果与诊断信息会做脱敏。这些控制为团队提供了具体的落点，用来约束谁可以操作某个工作流，以及它如何触达外部系统。

FlowVane `0.28.0` 基于 **APCore `0.35.0`** 与 **`apcore-kit[a2a,cli,config,mcp,ops]>=0.3.0,<0.4`** 运行。执行器始终处于受治理模式（使用统一的 `ApprovalHandler` 替代 `GovernedApprovalHandler`），经过认证的 REST 调用与 SSE 流会绑定到专用的 `HostManaged` Core 入口，`PublicExecutor` 负责在传输边界完成输出与错误投影。统一服务、独立 REST、独立 A2A 与 MCP 入口都会共用同一个持久化审计接收器（来自 `apcore_kit.ops` 的 `GovernedAuditLog`），无论是否开启 `--auth` 或使用回环绑定。

HTTP 启动器默认绑定 `127.0.0.1`。`flowvane serve --all` 与 MCP HTTP/SSE 在所有绑定地址上都要求 `--auth`（并配置 JWT 校验密钥）；独立 REST 与 A2A 在非回环绑定上要求 `--auth`。在一个进程里同时暴露 REST、A2A 与 MCP 的统一服务器启动命令如下：

```bash
flowvane serve --all --auth
```

默认端口是 8000，REST 发现位于 `/modules`，HTTP 文档位于 `/docs`，A2A 位于 `/a2a`，MCP 位于 `/mcp`。

## 把组织结构与执行顺序分开建模 { #model-organization-and-execution-separately }

一条工作流往往既有业务结构，也有执行顺序。

这个研究项目可能包含收集、分析、交付三个阶段。在收集阶段内部，相互独立的请求可以并发执行；分析阶段则要等待它们的结果。

FlowVane 把这两类关系分开表示：

- `parent_id` 定义用于组织、工作流复用与进度汇总的结构树。
- `dependencies` 定义用于排序、并行调度与结果注入的执行 DAG。

这种分离让一个任务可以属于某个业务分组，同时依赖树中别处的产出。仅有父子关系并不构成执行顺序。

FlowVane 还支持五种创建与复用模式：Create、Link、Copy、Archive 与 Mixed。团队可以构建新的定义、引用已完成的工作、制作可编辑的副本、冻结已完成的工作流，或把复制与链接的部分组合起来。

## 让接受变得持久 { #make-acceptance-durable }

对于后台工作，提交需要一个明确的含义。

FlowVane 把定义创建、持久化接受与观测三者分开。调用方可以用幂等键创建一棵任务树，在响应丢失时取回创建回执，然后提交结构根节点以进行后台执行。

接受记录会在提交调用返回之前落盘。随后由调度器执行已被接受的工作。REST 与统一服务器会在应用生命周期内运行调度器；而单独部署的 MCP、A2A 与 CLI 则需要一个连接到同一数据库的调度器。

提交响应成功，只说明工作被接受了；工作流持久化的状态才会告诉调用方这项工作是完成还是未完成。

当浏览器关闭、或智能体丢失连接时，这种区分就很重要：观测可以重新连接到已存储的状态，而不必再启动一次执行。

## 用新的 Run 恢复，同时保留历史 { #recover-with-a-new-run-and-preserved-history }

一旦被接受，一次 Run 的图定义与已完成的结果快照就被冻结。处于终态的 Run 始终是「当时发生了什么」的记录。

恢复时，`run.retry` 会创建一个新的 Run，带有新的任务 ID 与指向来源的显式血缘关系。已确认完成的结果可以作为冻结的本地快照被复用。可选的恢复范围决定起点，FlowVane 会自动纳入受影响的下游任务、必需的依赖与结构上的祖先。

新的根节点随后需要被显式提交或执行。

对这条研究型工作流来说，这样做可以在重试失败的分析及其受影响工作时，保留已确认的收集结果。先前的失败也仍然可供检查。

远端副作用需要额外小心。响应丢失并不能说明邮件、支付或外部更新到底有没有发生。结果未知时，需要回执核验与显式的重放授权。执行器专属的检查点可以恢复它所支持的内部状态，但重放是否安全，仍然取决于那个外部操作自身的契约。

## 计量每次尝试，包括不确定性 { #account-for-attempts-including-uncertainty }

FlowVane 记录物理调用与不可变的用量事件。失败尝试已经报告的消耗，仍然计入账务历史。

共享 token 作用域为参与的任务增加准入控制。在一次调用开始之前，账本会综合考虑已消耗 token、已有的预留、未知负债以及本次请求的预留额度。每一次重试都需要自己的预留。

这套契约依赖受信任的执行器在其各次供应商调用之间声明并强制一个 token 上限。作用域必须绑定到自己的成员任务。只创建一个预算账户，并不等于治理了应用里的每一项操作。

当用量缺失时，FlowVane 会保留这笔未结负债，直到能够用证据核对为止。这样就保留了「确认的零」与「未知的金额」之间的区别。

应用可以带确认与去重地消费用量事件。定价、额度、退款与钱包仍然由应用自己负责。

## 让记录发挥作用 { #put-the-records-to-work }

对个人开发者来说，一个有用的第一个项目是个人研究摘要：收集来源、用你选择的模型集成生成分析，然后检查结果。先从小图开始，看看某个来源失败时会发生什么。

对技术团队来说，可以评估一条文档处理流水线：抽取、校验、分析，以及一个带复核的交付步骤。提交回执有助于定位失败的交接；Run 血缘保留了事故调查所需的证据；共享 token 作用域让参与的调用拥有共同的准入预算，而用量事件可以喂给内部报表。

以上是评估用的示例场景。它们的业务价值取决于团队实际落地的集成、策略与运营流程。

## 从小处开始，按需选择部署方式 { #start-small-choose-the-deployment-you-need }

FlowVane 支持用 SQLite 做本地运行，也支持用 PostgreSQL 跑分布式 worker，并带有领导者选举、任务租约与 worker 管理。调度器会为周期性执行创建全新的实例，把每次的产出彼此隔离。

执行器里可以放普通业务逻辑、HTTP 调用，或与已有智能体系统的集成。一个函数装饰器为自定义 Python 能力提供了轻量的入口。

该项目仍被归类为 Alpha。请用一条有代表性的工作流来评估它的契约，尤其是在涉及外部副作用与供应商用量的地方。

从一条你能端到端检查的工作流开始：创建它、提交它、观测它、故意制造一次失败，然后检查由此产生的 Run 与用量历史。

[FlowVane 仓库](https://github.com/apstack/flowvane) · [文档](https://flowvane.apstack.org/) · [提交与恢复指南](https://flowvane.apstack.org/features/rest-api/#durable-submission-and-recovery)
