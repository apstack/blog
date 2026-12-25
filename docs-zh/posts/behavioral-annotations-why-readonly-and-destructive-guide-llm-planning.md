---
title: '行为注解：为什么 readonly 与 destructive 能引导 LLM 的规划'
date: 2026-03-29
slug: behavioral-annotations-why-readonly-and-destructive-guide-llm-planning
authors:
- apstack
categories:
- 架构与运行时
tags:
- ai-agent
- ai-agent-development
- annotations
- code-calling
- semantics
- syntax
- open-world
- requires-approval
- approval
- agent-skills
- skills-development
cover: assets/images/covers/behavioral-annotations-why-readonly-and-destructive-guide-llm-planning.jpg
description: 用 APCore 的行为注解区分只读操作、破坏性操作，以及需要审批的调用。
---

# 行为注解：为什么 readonly 与 destructive 能引导 LLM 的规划 { #behavioral-annotations-why-readonly-and-destructive-guide-llm-planning }

在上一篇文章中，我们讨论了 **schema** 如何充当 apcore 生态里的「邮差」——确保数据以正确的格式送达。但知道*如何*投递消息，对自主智能体来说还不够。智能体还需要知道这次投递会带来什么**影响**。

<!-- more -->


设想一个被指派「修复数据不一致」的智能体。它找到两个模块：`common.user.sync` 与 `executor.user.reset`。如果没有行为上下文，智能体可能因为 `reset` 听起来更「彻底」而选中它，却不知道这会把整个用户资料删掉。

这就是**行为注解**成为 apcore 协议核心支柱的原因。本文讨论这些简单的布尔标志如何充当 AI 规划器的「认知停车标志」。

* * *

## 语法与语义 { #syntax-vs-semantics }

schema 处理的是**语法**（它是字符串吗？它是必填的吗？）；注解处理的是**语义**（它安全吗？它不可逆吗？）。

有了这层语义，我们就从「调用代码」走向「感知技能」。AI 智能体不再把你的模块当作黑箱，而是感知到了它们的性格。

* * *

## apcore 的核心注解 { #the-core-apcore-annotations }

apcore 协议定义了若干标准化注解，它们会直接映射为 LLM 可读的提示：

1.  `readonly` 声明该操作不修改状态。读操作仍然可能很昂贵、可能暴露敏感数据，也可能随时间返回不同结果，因此要配合授权与重试限制。

2.  `destructive` 标记具有破坏性效果的操作，例如删除。模块也可能修改状态但并不具有破坏性。

3.  `idempotent` 声明用相同输入重复调用与调用一次效果相同。是否重试仍然取决于该操作的契约以及失败的具体结果。

4.  `requires_approval` 标记该调用在 APCore 固定的 11 步受治理流水线中必须先获得审批（`gate_destructive` 默认值也为 `true`）。所配置的 `ApprovalHandler` 会针对校验后的调用快照验证并原子消耗一次性凭据。

5.  `open_world`：告知 AI 该模块会与你无法直接控制的系统交互（例如发送邮件、查询外部 API）。

* * *

## 引导智能体的大脑 { #guiding-the-agents-brain }

LLM 究竟如何使用这些标志？一切都发生在**规划阶段**。

当一个成熟的智能体（例如由 Claude 或 GPT-4 驱动的那些）拿到一份工具清单时，它会构造一份「行动计划」。

*   如果它看到某个模块被标记为 `destructive: true`，模型内部的安全对齐往往会触发「谨慎」状态。

*   它可能决定先检查是否存在「试运行」（Dry Run）标志。

*   或者，它可能先向用户回一句：*「我找到了修复办法，但这需要一次破坏性的数据库操作。要我开始吗？」*

没有这些注解，智能体就是「瞎的」：先执行计划，再发现后果——而那时通常已经太晚。

* * *

## CallPact 中的行为注解 { #real-world-case-apexe }

**CallPact** 封装已有的 CLI。当你运行 `callpact scan git` 时，它会提取参数，并可以依据模式与经过复核的规则对命令分类。生成的注解可以用于你的访问规则：

*   命令名模式可以把 `git status` 归为只读、把 `git reset` 归为破坏性。

*   启用交互式审批时，`git push` 上诸如 `--force` 这样的升级参数可以为该次调用触发审批。命令层面的风险标签与基于参数的审批决策是两件独立的事。[CallPact 用户手册](https://callpact.apstack.org/user-manual/)。

扫描产出的是元数据；真正决定智能体能做哪些调用的，是已配置的访问规则与审批检查。[CallPact 概览](callpact-run-your-tools-enforce-your-rules.md)。

* * *

## 结语：专业技能，而不只是函数 { #conclusion-professional-skills-not-just-functions }

为 AI 做工程，就是为**认知安全**做工程。通过使用 **apcore 行为注解**，你把原始函数变成了「专业技能」，把负责任规划所需的判断力交给 AI，从而减少 token 浪费，避免智能体灾难。

继续阅读[上下文对象参考](https://apcore.apstack.org/features/context-object/)。

* * *

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
