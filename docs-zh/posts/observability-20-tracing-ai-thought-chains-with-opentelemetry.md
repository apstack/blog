---
title: '可观测性 2.0：用 OpenTelemetry 追踪 AI 的「思维链」'
date: 2026-04-01
slug: observability-20-tracing-ai-thought-chains-with-opentelemetry
authors:
- apstack
categories:
- 架构与运行时
tags:
- ai-agent
- observability
- opentelemetry
- discovery
cover: assets/images/covers/observability-20-tracing-ai-thought-chains-with-opentelemetry.jpg
description: '「智能体为什么这么做？」'
---

# 可观测性 2.0：用 OpenTelemetry 追踪 AI 的「思维链」 { #observability-20-tracing-ai-thought-chains-with-opentelemetry }

「智能体为什么这么做？」

如果你今天正在构建智能体系统，这就是那个让你深夜难眠的问题。AI 智能体天生是非确定性的。它们循环、推理，并以难以预测的顺序调用多个工具。当一个多步任务失败时，传统的堆栈追踪毫无用处：你不仅需要知道代码在*哪里*崩了，还需要知道 AI 当时在*想什么*。

<!-- more -->


本文是「引擎」一卷的收尾，我们将讨论 **apcore** 如何集成 **OpenTelemetry（OTel）**，把 AI 推理的「黑箱」变成透明、可追踪的「玻璃箱」。

---

## 「思维 Span」的概念 { #the-concept-of-the-thought-span }

在传统的分布式追踪中，「Span」代表一个工作单元，例如一次 HTTP 请求或一次数据库查询。在 apcore 中，我们引入**思维 Span**（Thought Span）。

当启用追踪、且调用进入追踪中间件时，APCore 会为模块执行创建一个 span。这个 span 记录模块 ID、调用方 ID、耗时、执行结果，以及失败时的错误码。是否导出取决于所配置的采样器与导出器。ACL 审计记录、审批事件与应用负载日志是彼此独立的信号；对于你选择采集的任何应用数据，都要配置脱敏。[可观测性参考](https://apcore.apstack.org/features/observability/)。

---

## 分布式追踪：从 LLM 到数据库 { #distributed-tracing-from-llm-to-db }

apcore 最强大的能力之一，是让 `trace_id` 跨越网络边界传播。

设想用户向你的 Web 前端发起一次请求。请求进入 `fastapi-apcore` 适配器，触发一个编排器智能体，它再调用某个工具模块，最后由这个模块查询 PostgreSQL 数据库。

APCore 支持 W3C Trace Context。当每个网络边界都传播 `traceparent`，且参与的服务导出了兼容的 span 时，Jaeger 或 Grafana Tempo 之类的后端就能把这一串调用呈现在同一条追踪里。这条追踪记录的是被观测到的调用与耗时。

---

## 智能体时代的指标 { #metrics-for-the-agentic-era }

追踪告诉你*为什么*，指标告诉你*有多少*。apcore 暴露了 Prometheus 就绪的指标，让你对智能体队伍有一张鸟瞰图：

1.  **执行次数**：哪些工具是 AI 的「最爱」？（用于优化高频路径）。

2.  **按模块的延迟**：AI 的推理是否被某个老旧的 API 拖慢了？

3.  **校验失败**可以揭示调用方发送的内容与模块接受的内容之间的不匹配。用错误详情去排查原因。

---

## 落地：一行代码接入可观测性 { #implementation-one-line-observability }

在 Python 执行器上注册带导出器的 `TracingMiddleware`。下面这个例子把 span 写到标准输出。

```python
from apcore import APCore
from apcore.observability.tracing import StdoutExporter, TracingMiddleware

client = APCore()
client.executor.use(TracingMiddleware(exporter=StdoutExporter()))


@client.module(id="demo.greet", description="Return a greeting.")
def greet(name: str) -> dict:
    return {"message": f"Hello, {name}"}


client.call("demo.greet", {"name": "Ada"})
```

若要导出到 OpenTelemetry，请为你的 SDK 启用追踪，并配置 OTLP 导出器与 collector 端点。[可观测性手册](https://apcore.apstack.org/guides/cookbook-observability/)。

---

## 结语：把透明度工程化 { #conclusion-engineering-transparency }

没有透明度，智能体时代的可靠性无从谈起。**apcore 可观测性 2.0** 弥合了软件工程与 AI 推理之间的鸿沟，让 SRE 与开发者能够以专业的精度监控、调试和优化自主系统。

---

### 第二卷总结：引擎 { #summary-of-volume-ii-the-engine }

到这里，我们已经拆解了 apcore 的核心：
- 我们看了**发现算法**（目录即 ID）。
- 追踪了**11 步执行流水线**。
- 探究了**严格的 schema** 与**行为注解**。
- 用**基于模式的 ACL** 与**审批门禁**加固了系统。
- 最后，用 **OpenTelemetry** 让这一切可见。

**下一篇** · [APCore Kit 工具包：给模块开发者的实用工具](apcore-kit-toolkit-for-module-developers.md)

---

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
