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
description: 在 APCore 0.35 与 Kit 0.3 中，用 W3C TraceContext、第 11 步 OutcomeObserver、脱敏与宿主 OpenTelemetry 导出关联 AI 调用。
---

# 可观测性 2.0：用 OpenTelemetry 追踪 AI 的「思维链」 { #observability-20-tracing-ai-thought-chains-with-opentelemetry }

「智能体为什么这么做？」

如果你今天正在构建智能体系统，这就是那个让你深夜难眠的问题。AI 智能体天生是非确定性的。它们循环、推理，并以难以预测的顺序调用多个工具。当一个多步任务失败时，传统的堆栈追踪毫无用处：你不仅需要知道代码在*哪里*崩了，还需要知道 AI 当时在*想什么*。

<!-- more -->

在 **APCore 0.35.0** 与 **APCore Kit 0.3.0** 中，可观测性遵循严格的零 I/O 边界：Core 保留 W3C 追踪传播、`x-sensitive` 脱敏、双阶段 `AuditSink` 与纯内存感知观察者；`apcore-kit/ops` 提供结构化日志、指标、Prometheus 渲染与用量导出；而 Span 创建、采样与导出完全由宿主的 OpenTelemetry SDK 负责。

---

## 「思维 Span」的概念 { #the-concept-of-the-thought-span }

在传统分布式追踪中，「Span」代表单个工作单元——例如一次 HTTP 请求或数据库查询。在基于 apcore 的系统中，宿主适配器在传输边界创建 Span，而 Core 负责维持追踪连续性并结算结构化遥测数据。

Core 暴露两类相互独立的信号：

- **第 11 步 `OutcomeObserver`**：只读观察者（包括 Core 内置的纯内存 `ErrorHistoryObserver`、`ThresholdAlertObserver`，以及 `apcore-kit/ops` 中的 `LoggingObserver` 与 `MetricsObserver`）接收已结算、已脱敏的快照，覆盖模块 ID、追踪 ID、尝试 ID、耗时、结果与错误码，且无法修改调用结果。
- **双阶段 `AuditSink`**：在第 8 步记录审计意图、在第 11 步结算最终确认，与遥测导出相互分离。

详见 [可观测性参考](https://apcore.apstack.org/features/observability/) 与 [类型化执行钩子](https://apcore.apstack.org/features/middleware-system/)。

---

## 分布式追踪：从 LLM 到数据库 { #distributed-tracing-from-llm-to-db }

apcore 最强大的能力之一，是通过 **`TraceContext`** 跨网络边界传播 `trace_id`。

设想用户向你的 Web 前端发起请求：请求进入 `fastapi-apcore` 适配器，触发编排智能体，再调用某个工具模块，最后查询 PostgreSQL 数据库。

`TraceContext` 在 Python、TypeScript 与 Rust 中一致实现 W3C Trace Context（`traceparent` 与 `tracestate`）：

- `TraceContext.extract(headers)` 忽略大小写解析入站头，保留 `trace_flags` 与有序的 `tracestate` 条目。
- `Context.create(trace_parent=trace_parent)` 加入上游追踪。
- `TraceContext.inject(context, parent_id=...)` 使用宿主追踪 SDK 当前的 Span ID 注入出站头（Rust 建议使用 `inject_checked`，以 `INVALID_PARENT_ID` 拒绝非法覆盖值）。

当各服务把兼容的 Span 导出到 Jaeger 或 Grafana Tempo 等后端时，就能在一条追踪里看到完整调用链。

---

## 面向智能体时代的指标 { #metrics-for-the-agentic-era }

追踪告诉你*为什么*，指标告诉你*有多少*。在 **`apcore-kit/ops`** 中，`MetricsCollector`、`MetricsObserver` 与 `render_prometheus_metrics` 暴露面向 Prometheus 的指标，而不让 Core 耦合 HTTP 服务器：

1.  **执行次数**：哪些工具是 AI 的「最爱」？（适合优化高频路径。）
2.  **按模块统计的延迟**：AI 的推理是否被某个旧 API 拖慢了？
3.  **校验失败**：揭示调用方发送内容与模块接受契约之间的偏差，结合错误详情定位根因。

你也可以通过 `apcore-kit/ops` 中的 `UsageExporter` / `PeriodicUsageExporter` 导出用量事件，同时借助 `x-sensitive: true` 与 `RedactionConfig` 屏蔽敏感字段。

---

## 实现：接入脱敏的 LoggingObserver { #implementation-one-line-observability }

早期的 `TracingMiddleware` 与 `StdoutExporter` 已在 APCore 0.35.0 中移除。将 Kit 的 `LoggingObserver` 作为第 11 步 `OutcomeObserver` 直接注册到 Core 客户端即可：

```python
from apcore import APCore
from apcore_kit.ops import ContextLogger, LoggingObserver

client = APCore()
client.add_outcome_observer(LoggingObserver(ContextLogger(name="user-service")))


@client.module(id="demo.greet", description="Return a greeting.")
def greet(name: str) -> dict:
    return {"message": f"Hello, {name}"}


client.call("demo.greet", {"name": "Ada"})
```

如需导出到 OpenTelemetry，请在应用的 OpenTelemetry SDK 中配置采样与 OTLP 导出器，在宿主边界创建 Span 并通过 `TraceContext` 进行关联。详见 [可观测性实践手册](https://apcore.apstack.org/guides/cookbook-observability/)。

---

## 结语：让透明度成为工程能力 { #conclusion-engineering-transparency }

没有透明度，智能体时代的可靠性无从谈起。将 Core 的纯内存追踪传播、脱敏与审计结算，与 Kit 的 ops 观察者及宿主的 OpenTelemetry 流水线解耦，让 SRE 与开发者获得清晰、可预期的可观测性，而不给运行时增加负担。

---

### 第二卷小结：引擎 { #summary-of-volume-ii-the-engine }

至此，我们已经拆解了 apcore 的核心：
- **发现算法**（目录即 ID）。
- **固定的 11 步执行流水线**。
- **严格 schema** 与**行为注解**。
- **双阶段授权 / 基于模式的 ACL** 与**快照绑定的审批门禁**。
- 以及用 **TraceContext、OutcomeObserver 与 OpenTelemetry** 实现的全链路可见。

**下一篇** · [面向模块开发者的 APCore Kit Toolkit](apcore-kit-toolkit-for-module-developers.md)

---

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
