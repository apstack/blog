---
title: apcore 宣言
date: 2026-04-30
slug: the-apcore-manifesto
authors:
- apstack
categories:
- 宣言与愿景
tags:
- cognitive
- cognitive-tax
- cognitive-interface
- perceivable
- ai-perceivable
cover: assets/images/covers/the-apcore-manifesto.jpg
description: 一套让 AI 智能体真正用得上的软件标准。
---

# apcore 宣言 { #the-apcore-manifesto }

*一套让 AI 智能体真正用得上的软件标准。*


<!-- more -->

## 认知税 { #the-cognitive-tax }

回想一下你上周五上线的那个智能体。它可以访问五十个工具：内部微服务、第三方 API、计费系统、CRM。用户让它「停用上周的试用客户」。

接下来发生的事一点也不优雅。

智能体逐条阅读那些为人类编写的工具描述。因为两个端点的描述几乎一样，它凭空编出了一个参数名。它调用了 `delete_customer`，而不是 `deactivate_customer`。它在一个 500 错误上反复重试，而那个错误其实来自格式错误的输入。等你看到日志时，它已经消耗了几万 token，并损坏了三条记录。

这就是**认知税**（cognitive tax）：智能体把推理能力的一部分花在猜测软件该怎么用上，而不是花在用户真正要它做的事情上。

我们接受它，因为别无选择。今天的接口并不是为智能体设计的，而是为人类开发者设计的：他们能读文档、能在 Swagger 里点来点去、能把示例代码贴进 Stack Overflow。当智能体继承这些接口时，它就在用 token、用延迟、用错误的操作来缴税。

apcore 的存在，就是为了取消这笔税。

## 我们相信什么 { #what-we-believe }

**软件接口应当是可感知的，而不是需要被解释的。**

可感知的接口会直接以机器可读的形式告诉智能体：它的形状、它的行为、它的风险。是 schema，不是散文；是注解，不是口口相传的习俗；是发生在边界上的强制约束，不是 docstring 里的一句提醒。

这不是一个新协议。REST、gRPC、MCP、A2A 都是*传输层*（transport），它们定义系统之间如何说话。apcore 定义的是它们在说什么：一套任何传输层都能承载的**模块标准**。

你不需要用 apcore *取代* MCP。你用 apcore 构建模块，apcore 再从同一份定义出发，通过 MCP、A2A、REST 或 CLI 把它们暴露出去。一份 schema，覆盖所有接口面。

## 第三座桥 { #the-third-bridge }

软件通往外部世界，一直有两座桥：

*   **UI**：为人类的双眼而建。

*   **API**：为人类开发者而建。

智能体两者都不是。它们是第三类调用者：读 schema 而不是读像素，除了形状之外还需要意图与约束。apcore 就是第三座桥：一个为机器智能设计的接口，与 UI、API 并列，而不是取代其中任何一个。

## apcore 是什么 { #what-apcore-is }

apcore 是一套 **AI 可感知的模块标准**。每个 apcore 模块都要声明：

1.  **带类型的输入 schema 与输出 schema。** 没有可选项，也没有「你也可以传……」这种说法。schema 是强制的，并在执行器边界上校验。

2.  **一段描述。** 用于发现模块的简短纯文本摘要。标准建议不超过 200 个字符，除非部署方设定了自己的上限。

3.  **行为注解。** `readonly`、`destructive`、`idempotent`、`requires_approval`。智能体在调用之前就知道这次调用会*对世界*做什么。

4.  **一个规范 ID。** 基于目录的发现会从模块路径推导出 ID；以编程方式注册时也可以显式提供 ID。

这些合在一起，把不透明的代码变成模型可以直接读取的能力——而这正是让智能体不再靠猜的唯一前提。

## apcore 不会妥协的五件事 { #five-things-apcore-will-not-compromise-on }

*   **schema 是强制的，不是鼓励的。** 缺少 schema 或 schema 无效的模块无法注册。可选的安全等于没有安全。

*   **访问策略是显式的。** APCore `0.35` 在固定的 11 步流水线中对每次调用强制执行双阶段 `Authorizer` 契约。除非运维人员另行设定，`apcore-kit/config` 中的官方 YAML ACL 规则引擎默认拒绝不匹配的调用。[ACL 配置](https://apcore.apstack.org/guides/acl-configuration/)

*   **破坏性操作可以要求审批。** 固定的受治理流水线在输入校验与校验后授权完成之后检查实际生效的审批要求。在默认策略（`gate_destructive: true`）下，需要审批的调用如果没有可用的 `ApprovalHandler`，就会被拒绝。

*   **标准与语言无关。** Python、TypeScript 和 Rust SDK 共享同一份规范、同一套一致性测试夹具（conformance fixtures）与同一份规范性文档。SDK 之间行为不一致，就是 bug。

*   **整条流水线端到端可观测。** 每次调用都携带 W3C `TraceContext`，并通过统一的 `AuditSink` 与只读 `OutcomeObserver` 结算。在世界中行动的智能体必须可审计。否则，「自主」只是「无人看管」的另一种说法。

这些不是特性，而是底线。

## apcore 的位置 { #what-apcore-is-not }

*   **模块构建。** apcore 定义应用如何把代码变成能力，并治理它们的执行。

*   **MCP 与其他集成。** APCore Kit 通过 MCP、A2A 与 CLI 暴露 apcore 模块；框架适配器还可以通过 REST 暴露它们。[APCore Kit](https://apcore-kit.apstack.org/)

*   **工作流编排。** FlowVane 运行由任务构建的分布式工作流。[FlowVane 概览](flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.md)

我们抵制不断扩张的诱惑。做得太多的标准，就不再是标准。

## 地平线 { #the-horizon }

我们正在进入一个时代：大多数软件被智能体调用的次数，将远远超过被人类调用的次数。这一经济体的思考层正在变成由少数几家大模型厂商主导的商品；而执行层——推理与现实世界相遇的地方，资金流动、数据被删除、邮件被发出的地方——才是需要保持开放、可治理与严谨的那一层。

apcore 是这一层基础设施中的一块。它刻意保持得小：协议可以装进一份规范文档，一致性测试套件是 JSON，治理方式是一个公开的 Apache-2.0 项目。我们宁可它慢一点、谨慎一点、正确一点，也不愿它跑得快、摊子大，最后留给别人收拾。

## 欢迎来到 AI 可感知时代 { #welcome-to-the-ai-perceivable-era }

我们的判断很简单：为人类读者编写的软件接口，不会成为智能体经济的底座。那层脆弱的中介必须被替换掉——那些描述、散文式文档、OpenAPI 标签，以及靠提示词工程堆出来的工具清单。

apcore 就是我们的答案。

如果你认同这个判断，规范是开放的。Python、TypeScript、Rust SDK 今天已经可用。一切都在 Apache-2.0 之下，欢迎贡献。

构建一个模块，亲自感受 AI 可感知接口是什么样子。

税就是这样被取消的。

* * *

*开源 · Apache-2.0* · [GitHub 上的 APStack](https://github.com/apstack) · [APCore 仓库](https://github.com/apstack/apcore) · [协议规范](https://github.com/apstack/apcore/blob/main/docs/spec/protocol-spec.md)
