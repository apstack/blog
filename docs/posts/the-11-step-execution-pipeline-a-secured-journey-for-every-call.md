---
title: 'The 11-Step Execution Pipeline: A Secured Journey for Every Call'
date: 2026-03-29
slug: the-11-step-execution-pipeline-a-secured-journey-for-every-call
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- pipeline
- ai-pipeline
- ai-agent
- ai-agent-development
- execution-pipeline
- acl
- ai-acl
- safety
- ai-safety
cover: assets/images/covers/the-11-step-execution-pipeline-a-secured-journey-for-every-call.jpg
description: Follow APCore 0.35's fixed 11-step governed execution pipeline from context creation and two-phase authorization to atomic approval, admission, and audit settlement.
---

# The 11-Step Execution Pipeline: A Secured Journey for Every Call

When an AI Agent calls a tool, we often think of it as a simple "request-response" event. But in **apcore**, every call is a governed journey. Whether you are invoking a Python module, a TypeScript handler, or a Rust microservice, that call passes through a single, **fixed 11-step Execution Pipeline**.

<!-- more -->

In **APCore 0.35.0**, the pipeline is no longer an editable middleware chain or a selectable strategy. It is a fixed policy enforcement sequence shared across the Python, TypeScript, and Rust SDKs. The runtime owns dispatch, output validation, settlement, and cleanup so governance checks cannot be bypassed or reordered. Let's open the hood and see how each step works.

* * *

## The apcore Execution Pipeline

Every call and stream runs through the same 11 steps defined in the [APCore 0.35 execution pipeline reference](https://apcore.apstack.org/features/execution-pipeline/):

1.  **Context Creation**: Establish the caller frame and call-chain limits (call depth, cycle detection, and repeated module guards). Extract any approval resume credential from business inputs so it never leaks into validation or logs.

2.  **Module Lookup**: Resolve the target module, version slot, registration generation, and effective governance annotations from the **Registry**.

3.  **Pre-Execution Authorization**: Evaluate the caller and target with the bound `Authorizer` *before* revealing input validation results or disabled state.

4.  **Input Normalization**: Run configured, pure normalizers on detached business inputs.

5.  **Input Validation**: Validate the normalized inputs against the module's `input_schema` (JSON Schema Draft 2020-12), then create the detached invocation snapshot and canonical argument digest.

6.  **Post-Validation Authorization**: Evaluate policies that depend on the final validated inputs. A denial ends the attempt before approval or dispatch.

7.  **Approval Verification**: Merge approval requirements from annotations, `ExecutionPolicy`, and both authorization decisions. Verify any supplied resume credential read-only against the complete `ApprovalBinding` without consuming it. A pending approval ends this attempt.

8.  **Dispatch Admission**: Acquire reversible in-memory permits via `AdmissionGuard`s, resolve audit intent with the `AuditSink`, verify admission conditions, atomically consume any required approval credential, and acquire the execution lease.

9.  **Execution**: Acquire scoped resources via `ResourceFactory` (and, for unary calls, optionally open one unit of work via `UnitOfWorkFactory`), then dispatch `module.execute()` once.

10. **Output Validation**: Validate and redact the output against `output_schema`. If a unit of work is active, Core owns its commit or rollback.

11. **Settlement**: Settle the audit record and public `InvocationOutcome` (covering execution, commit, audit, retryability, and recovery state). Notify read-only `OutcomeObserver`s and release attempt-owned resources after execution finishes.

You can inspect the active sequence and trace a call directly through the executor:

- `executor.describe_pipeline()` (`describePipeline()` in TypeScript) describes the fixed governed pipeline and its steps.
- `executor.call_with_trace(id, inputs)` / `call_async_with_trace` (`callWithTrace` in TypeScript) runs through the same governance gates as an ordinary call and returns a `PipelineTrace` alongside the output.

For streaming calls, admission completes before the producer runs, and the execution lease stays with the invocation until the producer actually stops—even if the caller stops consuming early.

* * *

## The execution pipeline in FlowVane { #why-11-steps-the-real-world-case-of-apflow }

**FlowVane 0.28.0** adopts APCore 0.35.0 and APCore Kit 0.3.0 with always-governed execution across its REST, MCP, A2A, and CLI surfaces. Authenticated REST calls and SSE streams bind to a dedicated `HostManaged` Core entry, recording the verified caller and entry in the approval scope.

### Traceability in distributed workflows { #traceability-at-scale }

FlowVane opens a single persistent audit sink across its unified server, standalone REST, standalone A2A, and MCP entry points regardless of `--auth` or loopback bind. Every attempt leaves correlated audit evidence alongside immutable Run history so operators can investigate retries and execution outcomes. [FlowVane overview](flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.md).

<span id="security-without-borders" tabindex="-1"></span>

### Policy checks for orchestration capabilities { #governance-in-autonomy }

Operations such as `task.execute` and `task.cancel` require a configured `ApprovalHandler`. FlowVane omits approval-required skills from the public A2A Agent Card and enforces the deployment's ACL (via `apcore_kit.config`) and approval policy on every call. [APCore bridge](https://flowvane.apstack.org/features/apcore-bridge/).

* * *

## Technical Rigor: Typed Hooks & Error Guidance { #technical-rigor-middleware-error-guidance }

Generic `Middleware` and `StepMiddleware` chains from APCore 0.34 are retired in `0.35.0`. In their place, hosts inject typed, step-scoped extensions whose boundaries Core enforces:

- **Normalizer (Step 4)**: Pure, credential-free transformation on detached business inputs before schema validation.
- **`AdmissionGuard` (Step 8)**: Rejects an attempt or reserves reversible in-memory capacity (for example, `CircuitBreakerGuard` in `apcore-kit/runtime`) without seeing raw business inputs or credentials.
- **`ResourceFactory` / `UnitOfWorkFactory` (Steps 9–10)**: Opens attempt-scoped leases and unary transactions that Core closes, commits, or rolls back deterministically.
- **`OutcomeObserver` (Step 11)**: Read-only telemetry (such as `MetricsObserver` and `LoggingObserver` in `apcore-kit/ops`) that receives a settled, redacted snapshot and cannot alter the invocation result.

Input validation errors at Step 5 include structured failure details and can carry `ai_guidance` so callers can correct their inputs and start a fresh attempt. Retries are handled outside the pipeline—for example with `OuterRetryDriver` in `apcore-kit/runtime`—only when the settled outcome is retryable and safe (`execution_state: "not_executed"`).

* * *

## Conclusion: The Backbone of Trust

Reliability in AI systems is not an accident; it is a structural property of the execution pipeline. By enforcing a single fixed 11-step journey across every language SDK, **apcore 0.35** ensures that every AI call is validated, authorized, admitted, and audited consistently.

Continue with the [schema definition guide](https://apcore.apstack.org/guides/schema-definition/) or the [APCore 0.35 & Kit 0.3 migration guide](https://apcore-kit.apstack.org/migration/core-0.35-kit-0.3/).

* * *

**GitHub**: [apstack/apcore](https://github.com/apstack/apcore) | **Docs**: [apcore.apstack.org](https://apcore.apstack.org/)
