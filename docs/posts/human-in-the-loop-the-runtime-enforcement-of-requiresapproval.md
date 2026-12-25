---
title: 'Human-in-the-Loop: The Runtime Enforcement of requires_approval'
date: 2026-03-29
slug: human-in-the-loop-the-runtime-enforcement-of-requiresapproval
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- require
- approve
- approval
- gateway
- ai-agent
cover: assets/images/covers/human-in-the-loop-the-runtime-enforcement-of-requiresapproval.jpg
description: Enforce human-in-the-loop approval in APCore 0.35 with read-only verification, snapshot-bound ApprovalBinding, and atomic single-use consumption.
---

# Human-in-the-Loop: The Runtime Enforcement of requires_approval

As AI Agents gain more autonomy, a fundamental fear has taken hold in the enterprise: *"What if the Agent does something it shouldn't?"*

<!-- more -->

We've all seen the warnings in system prompts: *"Please be careful when deleting data."* But as every seasoned engineer knows, **a prompt is not a security policy.** If you want to prevent an AI from accidentally triggering a production deployment or wiping a database, you need a hard, runtime "Kill Switch."

In the **apcore** protocol, we call this the **Approval Gate**. In **APCore 0.35.0**, approval is enforced directly inside the fixed 11-step governed pipeline with read-only verification, snapshot-bound single-use credentials, and atomic consumption before dispatch.

---

## Why Autonomy Needs a Brake Pedal

Autonomous Agents are designed to loop: they plan, execute, observe, and repeat. The problem arises during the "Execute" phase. If an Agent decides that the best way to "optimize disk space" is to delete your `var/log` directory, it will try to do so instantly.

Traditional systems try to solve this with prompt engineering or post-execution auditing. **Both are too slow.**

In **apcore 0.35.0**, the Approval Gate runs across three coordinated points of the fixed 11-step pipeline—*after* input normalization, validation, and post-validation authorization, so a human always approves the exact validated arguments that will run:

1.  **Step 1**: Extract any caller-supplied approval resume credential from business inputs before validation or logging.
2.  **Step 7**: Merge approval requirements from effective annotations, `ExecutionPolicy`, and both authorization decisions. Request a new decision via `request_approval`, or run read-only `verify_approval` against any supplied credential and complete `ApprovalBinding`.
3.  **Step 8**: Resolve mandatory audit intent first, then call `consume_approval` to atomically verify and consume the single-use credential before Core dispatches the module. If mandatory audit reservation fails, the credential stays unconsumed.

---

## The `requires_approval` Annotation

Marking a module as high stakes is a single annotation flag in apcore. In `0.35.0`, `gate_destructive` also defaults to `true`, so effective `destructive` annotations require approval unless explicitly opted out in `ExecutionPolicy`:

```python
from apcore import APCore, APCoreOptions, AllowAllAuthorizer, ApprovalDeniedError, InMemoryAuditSink

client = APCore(
    options=APCoreOptions(
        authorizer=AllowAllAuthorizer(),
        audit_sink=InMemoryAuditSink(),
    )
)


@client.module(
    id="ops.deploy",
    description="Simulate a deployment request.",
    annotations={"requires_approval": True, "destructive": True},
)
def deploy(env: str) -> dict:
    return {"environment": env, "status": "simulated"}


try:
    client.call("ops.deploy", {"env": "staging"})
except ApprovalDeniedError as error:
    print(f"Blocked without an approval handler: {error.code}")
```

Without a configured handler, the governed executor fails closed with `APPROVAL_DENIED`. When an `ApprovalHandler` is supplied, every call follows its `approved`, `rejected`, `timeout`, or `pending` decision. See the [approval system reference](https://apcore.apstack.org/features/approval-system/).

---

## Pluggable Approval Handlers

In APCore 0.35.0, the unified asynchronous `ApprovalHandler` protocol replaces the earlier `CallbackApprovalHandler` and `GovernedApprovalHandler` APIs with three methods:

- **`request_approval`** (`requestApproval` in TypeScript): Request a new decision for a validated invocation.
- **`verify_approval`** (`verifyApproval` in TypeScript): Read-only check of an issued grant against the complete `ApprovalBinding` and current time.
- **`consume_approval`** (`consumeApproval` in TypeScript): Atomically verify scope, expiry, revocation, and consumption state and mark the single-use grant consumed.

The `ApprovalBinding` binds each grant to the registry namespace, module and version, registration generation, caller, identity, canonical digest of validated arguments, and trusted scope (entry, partition, authority, approval requirement, and revocation epoch). When audit acknowledgement is required, `ApprovalAuditCoordinator` confirms the audit gate before a pending grant can be redeemed.

Because apcore is a protocol, approval requests project onto whichever **Surface** the caller is using:

### 1. The CLI Surface
The `apcore-cli` command from APCore Kit prompts for confirmation in an interactive terminal:
`Module 'ops.deploy' requires approval. Proceed? [y/N]`

### 2. The MCP Surface
APCore Kit's MCP integration can use **Elicitation** when the server enables interactive approval and the client supports it. For async resume flows, callers retry the original arguments with the private credential supplied through `params._meta.approvalId`. [MCP approval handler](https://apcore-kit.apstack.org/mcp/features/approval-handler/).

### 3. The Agent-to-Agent (A2A) Surface
In the A2A integration, a pending Core approval maps to `TASK_STATE_INPUT_REQUIRED`. When the host delivers the private credential through its authenticated review channel, the caller sends a new `SendMessage` request for the same skill and original arguments with `_approval_token` alongside them. Core strips it before validation, verifies the bound invocation, and consumes it atomically at Step 8.

---

## Policy Rules and Test Handlers { #bypassing-approval-the-trusted-context }

Rather than bypassing governance, configure approval requirements explicitly with `ExecutionPolicy` and `PolicyRule`, or supply a test handler for local development:

- **Local tests**: `InMemoryApprovalHandler(default_decision="approved")` implements all three methods in memory (its default decision is rejection). Production services that span processes or restarts should back `ApprovalHandler` with a durable store using an authoritative clock.
- **CLI automation**: `apcore-cli` supports `-y` or `--yes` to auto-approve its interactive terminal prompt.
- **Policy scoping**: `PolicyRule("orders.delete_*", requires_approval=True)` can require sign-off by module pattern, while setting `gate_destructive=False` removes only the default gate for `destructive` annotations without disabling explicit approval rules.

---

## Conclusion: Bridging Fear and Autonomy

The path to production AI is not about making models "smarter"—it's about making our infrastructure **safer**. By enforcing snapshot-bound, single-use "Human-in-the-Loop" gates inside the fixed governed pipeline, **apcore 0.35** gives enterprises the confidence to deploy autonomous Agents, knowing that the "Brake Pedal" is always verified at runtime.

**Next up: [Observability 2.0: Tracing AI "Thought Chains" with OpenTelemetry](observability-20-tracing-ai-thought-chains-with-opentelemetry.md)**

---

**GitHub**: [apstack/apcore](https://github.com/apstack/apcore) | **Docs**: [apcore.apstack.org](https://apcore.apstack.org/)
