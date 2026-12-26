---
title: 'Why APCore 0.35 Replaced Generic Middleware with a Fixed Pipeline'
date: 2026-12-26
slug: why-apcore-035-removed-generic-middleware
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- apcore
- execution-pipeline
- middleware
- governance
- safety
- architecture
- ai-agent
cover: assets/images/covers/why-apcore-035-removed-generic-middleware.jpg
description: Generic middleware chains break down under autonomous agents. Here is why APCore 0.35 replaced them with a fixed 11-step governed pipeline and four typed hooks.
---

# Why APCore 0.35 Replaced Generic Middleware with a Fixed Pipeline

Most application frameworks treat an editable middleware chain as a badge of good design. Register a stack of wrappers, let each one inspect or mutate the request, call `next()`, and transform the response on the way out. APCore 0.34 had that model too, with `Middleware` and `StepMiddleware`.

In **APCore 0.35.0**, we removed both.

<!-- more -->

Every module call and stream now passes through a single, **fixed 11-step governed execution pipeline** shared across Python, TypeScript, and Rust. Hosts cannot reorder steps, insert arbitrary wrappers around dispatch, or switch to an ungoverned execution strategy. Extensibility still exists, but it now lives behind four narrow, step-scoped, typed extension points.

Removing a familiar abstraction is never a light decision. We did it because generic middleware solves the wrong problem once the caller is an autonomous AI agent.

---

## The hidden cost of "just add a middleware"

Middleware chains work well in web frameworks like Express, ASGI, or Tower because the failure model is straightforward: a human developer defines the routes, chooses the middleware order once, and lives with the coupling inside a single service.

In an agent runtime, the pipeline is not just a convenience layer for headers and compression. It is the **security and accountability boundary** between a non-deterministic caller and real-world side effects. Once governance lives inside a generic middleware stack, four failure modes appear almost immediately.

### 1. Ordering bugs become security vulnerabilities

In a flat middleware chain, safety depends on registration order:

- Put a logging middleware ahead of credential extraction, and single-use approval tokens leak into structured logs.
- Put a caching or retry middleware ahead of authorization, and a caller can replay a privileged response or re-enter a gated module without re-evaluating policy.
- Put input validation ahead of pre-execution authorization, and an unauthorized agent can probe your schemas and discover disabled modules through error messages.

None of these bugs look dramatic in a code review. They are one-line ordering mistakes—and in a generic chain, the runtime has no way to forbid them.

### 2. Arbitrary mutation breaks approval integrity

Human-in-the-loop approval only means something if the human approved the exact call that executes.

When any middleware can mutate the input dictionary on the way down the stack, you lose that guarantee. A normalizer or enrichment middleware running *after* an approval check—or a wrapper that rewrites arguments right before `module.execute()`—quietly invalidates what the reviewer signed off on. Even well-intentioned middleware creates a gap between *what was approved* and *what actually ran*.

### 3. Swallowed errors corrupt audit truth

In a generic wrapper, calling `next()` inside a `try/except` block is trivial. A middleware can catch an exception, retry the call silently, or synthesize a fallback dictionary and return success.

For an agent system, that convenience is toxic. If a middleware retries after a module already produced a partial side effect, the audit trail loses track of how many attempts happened and whether the failure was safe to repeat. If a post-processing middleware alters a failure into a success, downstream orchestrators make decisions on false state.

### 4. Polyglot drift multiplies every edge case

APCore is a protocol with parity across Python, TypeScript, and Rust. When a runtime exposes arbitrary before/after hooks, subtle differences in async cancellation, streaming teardown, and exception propagation leak into every language's middleware ecosystem. "Same protocol, three SDKs" quickly degrades into three slightly different execution models.

---

## Governance is not a plugin

The core shift in APCore 0.35 is simple: **governance is a structural invariant of the kernel, not a stack of optional plugins.**

Rather than asking every host to assemble authorization, validation, approval, admission, and auditing in the right order, Core owns the entire 11-step sequence from context creation to settlement. (For the full step-by-step walkthrough, see [The 11-Step Execution Pipeline](the-11-step-execution-pipeline-a-secured-journey-for-every-call.md).)

Four invariants in that fixed sequence are worth highlighting because they directly close the middleware failure modes above:

1. **Credentials are stripped at Step 1 before anything sees the inputs.** Any caller-supplied approval resume credential is extracted from business inputs during context creation so it cannot leak into normalizers, schema validation, or telemetry.
2. **Authorization runs in two explicit phases (Steps 3 and 6).** `pre_execute` runs *before* input validation so unauthorized callers cannot probe schemas or disabled state. `post_validation` runs *after* Step 5 produces a detached invocation snapshot and canonical argument digest, so policies evaluate the exact validated inputs.
3. **Approval is verified read-only at Step 7 and consumed atomically at Step 8.** Step 7 checks any supplied credential against the complete `ApprovalBinding`—bound to registry namespace, module and version, registration generation, caller, identity, canonical digest of validated arguments, and trusted scope—without consuming it. At Step 8, Core resolves mandatory audit intent with `AuditSink` *first*, and only then calls `consume_approval` atomically before dispatch. If mandatory audit reservation fails, the single-use credential remains unconsumed. (See [Human-in-the-Loop: The Runtime Enforcement of requires_approval](human-in-the-loop-the-runtime-enforcement-of-requiresapproval.md).)
4. **Core owns dispatch, transaction boundaries, and settlement (Steps 9–11).** Resource leases, unary commit or rollback, output validation and `x-sensitive` redaction, and fail-closed `AuditSink` settlement are executed deterministically by the runtime—including for streaming calls, where the execution lease stays held until the producer actually stops.

None of these invariants depend on a developer remembering to put middleware A before middleware B. They hold by construction.

---

## Four typed hooks instead of one blank check

Removing generic middleware does not mean removing extensibility. Most real middleware in production falls into four distinct jobs: cleaning inputs, gating capacity, managing resources or transactions, and observing outcomes.

APCore 0.35 replaces the single blank-check `Middleware` interface with four step-scoped, typed hooks—each granted **only the visibility and authority its job requires**:

| Former middleware job | APCore 0.35 hook | Step | Boundary enforced by Core |
| --- | --- | --- | --- |
| Input cleanup & coercion | **Normalizer** | Step 4 | Pure, credential-free transform on detached business inputs *before* schema validation and approval binding |
| Rate limits & circuit breakers | **`AdmissionGuard`** | Step 8 | Rejects an attempt or reserves reversible in-memory capacity (such as `CircuitBreakerGuard` in `apcore-kit/runtime`) without seeing raw business inputs or credentials |
| Connections, leases & transactions | **`ResourceFactory` / `UnitOfWorkFactory`** | Steps 9–10 | Opens attempt-scoped leases and unary transactions that Core closes, commits, or rolls back deterministically |
| Logging, metrics & alerting | **`OutcomeObserver`** | Step 11 | Read-only telemetry (`LoggingObserver`, `MetricsObserver` in `apcore-kit/ops`, plus Core's pure-memory `ErrorHistoryObserver` and `ThresholdAlertObserver`) receiving a settled, redacted snapshot; cannot mutate the result |

Notice what disappears under this split:

- An observability hook can never accidentally swallow an exception or rewrite a return value.
- A circuit breaker never touches sensitive business arguments or approval tokens.
- A normalizer always runs *before* validation and approval snapshot hashing, never after.
- A transaction cannot be left dangling because a downstream wrapper threw early.

In practice, wiring observability looks direct rather than layered through a middleware stack:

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

The observer plugs into Step 11. It receives the settled, redacted outcome after output validation and audit settlement have already completed, and it stays cleanly separated from authorization (`Authorizer`) and audit persistence (`AuditSink`).

---

## Why retries moved outside the pipeline

One of the sharpest consequences of retiring generic middleware is that **retry is no longer an inner middleware.**

Inside a middleware chain, retry looks deceptively easy: wrap `next()` in a loop with exponential backoff. Under governed agent execution, that loop creates ambiguity at every layer:

- Did the previous attempt fail during admission, before `module.execute()` ever ran, or after a side effect was already dispatched?
- Should a retried call re-check admission guards and produce its own audit record?
- What happens if an approval grant was consumed on attempt one and the downstream service timed out?

APCore 0.35 answers this by making every pipeline execution represent **one auditable attempt** that settles into a structured `InvocationOutcome` covering execution state, commit state, audit state, retryability, and recovery state.

Retries now live *outside* the pipeline—for example, through `OuterRetryDriver` in `apcore-kit/runtime`—and only re-dispatch when the settled outcome is explicitly retryable and safe (`execution_state: "not_executed"`). When a retry does run, it enters Step 1 as a fresh governed attempt with clean admission, fresh tracing, and an unambiguous audit trail.

---

## What this means for hosts and polyglot SDKs

Because the 11-step sequence is fixed and zero-I/O in Core, every surface built on top of APCore—CLI, MCP, A2A, [CallPact](callpact-run-your-tools-enforce-your-rules.md), and [FlowVane](flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.md)—inherits the same execution semantics without re-implementing governance glue.

- Across **Python, TypeScript, and Rust**, `executor.describe_pipeline()` (`describePipeline()` in TypeScript) exposes the same fixed sequence, and `executor.call_with_trace(...)` (`callWithTrace(...)` in TypeScript) traces an invocation through the exact same gates as a normal call.
- **Core stays zero-I/O**, keeping policy enforcement, trace propagation, redaction, and pure-memory observers in the kernel while `apcore-kit` owns YAML ACL loading (`apcore-kit/config`), runtime guards and outer retry (`apcore-kit/runtime`), and structured logging, Prometheus metrics, and usage export (`apcore-kit/ops`).

There is a real trade-off here, and it is worth stating plainly. If you are used to dropping an ad-hoc wrapper around a handler to patch a payload or short-circuit a response in five lines, a fixed pipeline will feel stricter than Express middleware.

That friction is intentional. When software is operated by autonomous agents, anything that can silently rewrite an approved input, skip an audit reservation, or disguise a failed attempt is not flexibility—it is an unguarded seam. Moving from generic middleware to a fixed governed pipeline with typed hooks is how we close those seams by default.

Continue with the [typed execution hooks reference](https://apcore.apstack.org/features/middleware-system/) or the [APCore 0.35 & Kit 0.3 migration guide](https://apcore-kit.apstack.org/migration/core-0.35-kit-0.3/).

---

**GitHub**: [apstack/apcore](https://github.com/apstack/apcore) | **Docs**: [apcore.apstack.org](https://apcore.apstack.org/)
