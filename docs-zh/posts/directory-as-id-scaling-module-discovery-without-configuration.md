---
title: '目录即 ID：无需配置即可扩展模块发现'
date: 2026-03-29
slug: directory-as-id-scaling-module-discovery-without-configuration
authors:
- apstack
categories:
- 架构与运行时
tags:
- ai-module
- directory-as-id
- canonical-id
- zero-config
- ai-rule
- ai-agent-development
cover: assets/images/covers/directory-as-id-scaling-module-discovery-without-configuration.jpg
description: 从合法路径推导规范模块 ID，并看 CallPact 如何为 CLI 能力命名。
---

# 目录即 ID：无需配置即可扩展模块发现 { #directory-as-id-scaling-module-discovery-without-configuration }

在上一篇文章中，我们探讨了「AI 可感知」世界的愿景。现在该掀开引擎盖了。**apcore** 协议的第一个技术支柱是一个看似简单的主张：**目录即 ID**（Directory-as-ID）。

<!-- more -->


在传统的微服务或模块化架构里，你通常会有一个中央注册表、一份庞大的 YAML 配置文件，或者一个复杂的依赖注入容器。当系统从 10 个模块长到 1000 个模块时，这本中央「电话簿」就成了瓶颈：它是合并冲突、命名撞车与「规模化腐烂」的源头。

**apcore** 通过把文件系统变成事实来源来解决这个问题。下面看看「目录即 ID」背后的算法，以及它为什么对扩展 AI 就绪的系统至关重要。

* * *

## 算法：从路径到规范 ID { #the-algorithm-from-path-to-canonical-id }

原理很直接：**模块文件的相对路径就是它唯一的身份。**

如果你有一个模块根目录（例如 `extensions/`），apcore 会扫描文件并应用一套确定性的映射：

1.  **去掉根目录**：`extensions/executor/email/send.py` -> `executor/email/send.py`

2.  **去掉扩展名**：`executor/email/send.py` -> `executor/email/send`

3.  **统一分隔符**：`executor/email/send` -> `executor.email.send`（这就是规范 ID）

### 为什么这对 AI 很重要 { #why-this-matters-for-ai }

AI 智能体对名字高度敏感。通过使用基于目录的层级命名约定，你会自然得到**命名空间**。智能体能迅速区分 `executor.user.delete` 与 `admin.user.delete`，因为层级本身提供了上下文。

* * *

<span id="apexe-ai-fying-the-cli-universe" tabindex="-1"></span>

## CallPact 中的模块 ID { #case-study-zero-config-in-apexe }

**CallPact** 把已有的 CLI 封装成 apcore 模块。它对工具的命令层级套用类似的命名约定。例如在全新安装时，`callpact scan git` 会把绑定文件写入 `~/.callpact/bindings/`。绑定里的模块 ID 反映命令路径。

*   `git commit` 变成 `cli.git.commit`

*   `git push` 变成 `cli.git.push`

命令路径为调用方提供了一个可预期的 ID，用于发现模块或配置访问规则。[CallPact 概览](callpact-run-your-tools-enforce-your-rules.md)。

* * *

## 技术严谨性：处理多语言漂移 { #technical-rigor-handling-multi-language-drift }

与语言无关的标准面临一个核心挑战：不同语言有不同的命名习惯。Python 喜欢 `snake_case`，TypeScript 偏爱 `camelCase`。

基于目录的发现要求每个路径片段以小写 ASCII 字母开头，并且只包含小写 ASCII 字母、数字或下划线。把文件命名为 `send_email.ts`，就能推导出片段 `send_email`。以编程方式注册的模块可以显式提供规范 ID。[命名规范](https://github.com/apstack/apcore/blob/main/docs/spec/protocol-spec.md#21-directory-as-id-core-rule)。

* * *

## 结语：规模是一种设计约束 { #conclusion-scale-is-a-design-constraint }

目录即 ID 不只是便利，它是智能体时代的一条设计约束。它实现了**零配置发现**，消除了注册表瓶颈，也为 AI 的感知提供了天然的命名空间。

**下一篇：** [**11 步执行流水线：每次调用的安全之旅**](the-11-step-execution-pipeline-a-secured-journey-for-every-call.md)

* * *

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
