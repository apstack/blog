---
title: '为未来十年而构建：apcore 的设计原则'
date: 2026-03-29
slug: building-for-the-next-10-years-the-design-principles-of-apcore
authors:
- apstack
categories:
- 宣言与愿景
tags:
- schema
- metadata
- directory
- directory-as-id
- specification
- ai-standardization
cover: assets/images/covers/building-for-the-next-10-years-the-design-principles-of-apcore.jpg
description: 我们讨论过「凭感觉」（Vibe-based）工程的问题、认知接口的兴起，以及 apcore
  适配器生态当下的能力。
---

# 为未来十年而构建：apcore 的设计原则 { #building-for-the-next-10-years-the-design-principles-of-apcore }

我们讨论过「凭感觉」（Vibe-based）工程的问题、认知接口的兴起，以及 apcore 适配器生态当下的能力。

<!-- more -->


但任何有经验的工程师都知道，一套标准的好坏取决于它的基础原则。在框架每半年就消失一批的 AI 世界里，我们如何构建出到 2030 年依然成立的东西？

本文列出指导 apcore 标准的五条设计原则。

* * *

## 原则一：一切都有 schema 强制约束 { #principle-1-schema-enforced-everything }

在 Web 的早期，「Postel 定律」（发送时保守，接收时宽容）是通行规则。而对 AI 智能体，我们认为恰恰相反：**在一切事情上都要严格。**

没有严格契约，智能体系统的可靠性无从谈起。在 apcore 中，没有 schema 的模块不是一个模块，而是一个 bug。通过在协议层面强制 **JSON Schema**，我们确保 AI 智能体与代码始终在使用一门确定、经过校验的语言交流。

## 原则二：目录即 ID（零配置的开发体验） { #principle-2-directory-as-id-zero-config-dx }

开发体验（DX）不是奢侈品，而是一项安全特性。当开发者必须在中央配置文件里手工注册每一个工具时，「规模化腐烂」就开始了：有人忘了更新配置，ID 互相冲突，系统变成一团乱麻。

apcore 把文件系统当作事实来源。路径 `extensions/executor/email/send.py` 会自动成为规范 ID `executor.email.send`。这让模块发现变得自然、可扩展，而且不可能被「忘记」。

## 原则三：元数据的渐进式披露 { #principle-3-progressive-disclosure-of-metadata }

AI 智能体的上下文窗口有限，token 也很贵。你不可能把五千页的 API 手册塞进每一个提示词里。

apcore 为**渐进式披露**而设计。智能体先扫描简短的 `descriptions` 完成发现，再查看 `annotations` 进行规划，只有在准备执行时才读取完整的 `documentation`。这种「按需加载」的元数据交付方式，是构建大规模智能体系统的关键。

## 原则四：与语言无关，协议优先 { #principle-4-language-agnostic-protocol-first }

一个 AI 可感知的模块不应该只是「Python 的特性」，它应该是软件的结构属性。无论你的后端用 Rust、TypeScript 还是 Go，它都必须投射出同一套「认知接口」。

通过把**协议规范**置于任何单个 SDK 之上，我们确保企业能够构建一支异构的、多语言的「智能体员工队伍」，而它们说的是同一种语义语言。

## 原则五：治理是一等公民 { #principle-5-governance-as-a-first-class-citizen }

安全不是最后用提示词工程「加上去」的东西，它必须被烘焙进整个生命周期。**访问控制列表（ACL）**、**人在回路（审批门禁）**与**结构化错误指引**都是 apcore 协议的核心原语。

我们不「请求」AI 注意安全，而是在运行时层面强制执行安全。

* * *

## 第一卷总结：宣言 { #summary-of-volume-i-the-manifesto }

我们从一个目标出发：从「给工具写提示词」走向「工程化模块」。在这九篇文章里，我们描绘了一个 **AI 可感知世界**的愿景。

我们已经说明：

*   可靠性来自**强制执行**，而不是更好的提示词。

*   **认知接口**是技术栈的下一层。

*   **适配器模式**让同一个模块同时服务 MCP、A2A、CLI 与 Web。

* * *

## 下一步：第二卷——核心协议深入解析 { #whats-next-volume-ii-the-core-protocol-deep-dive }

**下一篇：** [**目录即 ID：无需配置即可扩展模块发现**](directory-as-id-scaling-module-discovery-without-configuration.md)

* * *

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
