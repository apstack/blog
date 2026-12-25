---
title: 'Observability 2.0: Tracing AI "Thought Chains" with OpenTelemetry'
date: 2026-04-01
slug: observability-20-tracing-ai-thought-chains-with-opentelemetry
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- ai-agent
- observability
- opentelemetry
- discovery
cover: assets/images/covers/observability-20-tracing-ai-thought-chains-with-opentelemetry.jpg
description: Correlate AI calls with W3C TraceContext, Step 11 OutcomeObservers, redaction, and host OpenTelemetry export in APCore 0.35 and Kit 0.3.
---

# Observability 2.0: Tracing AI "Thought Chains" with OpenTelemetry

"Why did the Agent do that?"

If you are building Agentic systems today, this is the question that keeps you up at night. AI Agents are inherently non-deterministic. They loop, they reason, and they call multiple tools in sequences that are hard to predict. When a multi-step task fails, a traditional stack trace is useless. You don't just need to know *where* the code crashed; you need to know *what* the AI was thinking.

<!-- more -->

In **APCore 0.35.0** and **APCore Kit 0.3.0**, observability follows a strict zero-I/O boundary: Core keeps W3C trace propagation, `x-sensitive` redaction, two-phase `AuditSink`, and pure-memory perception observers, while `apcore-kit/ops` supplies structured logging, metrics, Prometheus rendering, and usage export—and your host's OpenTelemetry SDK owns spans, sampling, and export.

---

## The Concept of the "Thought Span"

In traditional distributed tracing, a "Span" represents a single unit of work—like an HTTP request or a database query. In an apcore-based system, the host adapter creates spans at its transport boundary while Core maintains trace continuity and settles structured telemetry.

Core exposes two distinct signals:

- **Step 11 `OutcomeObserver`s**: Read-only observers (including built-in pure-memory `ErrorHistoryObserver` and `ThresholdAlertObserver` in Core, plus `LoggingObserver` and `MetricsObserver` in `apcore-kit/ops`) receive a settled, redacted snapshot covering module ID, trace ID, attempt ID, duration, outcome, and error code. They cannot modify the invocation result.
- **Two-phase `AuditSink`**: Records audit intent at Step 8 and terminal acknowledgement at Step 11, separate from telemetry export.

See the [observability reference](https://apcore.apstack.org/features/observability/) and [typed execution hooks](https://apcore.apstack.org/features/middleware-system/).

---

## Distributed Tracing: From LLM to DB

One of the most powerful features of apcore is its ability to propagate the `trace_id` across network boundaries with **`TraceContext`**.

Imagine a user makes a request to your web frontend. That request enters a `fastapi-apcore` adapter, triggers an Orchestrator Agent, which then calls a tool module, which finally queries a PostgreSQL database.

`TraceContext` implements W3C Trace Context (`traceparent` and `tracestate`) consistently across Python, TypeScript, and Rust:

- `TraceContext.extract(headers)` parses inbound headers case-insensitively and preserves `trace_flags` and ordered `tracestate` entries.
- `Context.create(trace_parent=trace_parent)` joins the upstream trace.
- `TraceContext.inject(context, parent_id=...)` injects outbound headers using your host tracing SDK's current span ID (use `inject_checked` in Rust to reject malformed overrides with `INVALID_PARENT_ID`).

When each service exports compatible spans to a backend such as Jaeger or Grafana Tempo, you see the entire call chain in a single trace.

---

## Metrics for the Agentic Era

Tracing tells you the *Why*; Metrics tell you the *How Much*. In **`apcore-kit/ops`**, `MetricsCollector`, `MetricsObserver`, and `render_prometheus_metrics` expose Prometheus-ready metrics without coupling Core to an HTTP server:

1.  **Execution Count**: Which tools are the AI's "favorites"? (Useful for optimizing frequently used paths).
2.  **Latency by Module**: Is the AI's reasoning being slowed down by a specific legacy API?
3.  **Validation failures**: Reveals mismatches between what callers send and what the module accepts. Use the error details to investigate the cause.

You can also export usage events through `UsageExporter` / `PeriodicUsageExporter` in `apcore-kit/ops` while keeping sensitive fields masked with `x-sensitive: true` and `RedactionConfig`.

---

## Implementation: Wire a Redacted LoggingObserver { #implementation-one-line-observability }

The earlier `TracingMiddleware` and `StdoutExporter` APIs are retired in APCore 0.35.0. Attach Kit's `LoggingObserver` directly to the Core client as a Step 11 `OutcomeObserver`:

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

For OpenTelemetry export, configure sampling and the OTLP exporter in your application's OpenTelemetry SDK, create spans at the host boundary, and correlate them with `TraceContext`. See the [observability cookbook](https://apcore.apstack.org/guides/cookbook-observability/).

---

## Conclusion: Engineering Transparency

Reliability in the Agentic Era is impossible without transparency. Separating Core's pure-memory trace propagation, redaction, and audit settlement from Kit's ops observers and your host's OpenTelemetry pipeline gives SREs and developers clean, predictable observability without bloat in the runtime.

---

### Summary of Volume II: The Engine

We have now deconstructed the core of apcore:
- We looked at the **Discovery Algorithm** (Directory-as-ID).
- We traced the **Fixed 11-step Execution Pipeline**.
- We explored **Strict Schemas** and **Behavioral Annotations**.
- We secured the system with **Two-Phase Authorization / Pattern-Based ACL** and **Snapshot-Bound Approval Gates**.
- And finally, we made it all visible with **TraceContext, OutcomeObservers, and OpenTelemetry**.

**Next up** · [APCore Kit Toolkit for Module Developers](apcore-kit-toolkit-for-module-developers.md)

---

**GitHub**: [apstack/apcore](https://github.com/apstack/apcore) | **Docs**: [apcore.apstack.org](https://apcore.apstack.org/)
