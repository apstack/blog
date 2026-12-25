---
title: 'Pattern-Based ACL: Securing the Boundaries of Agentic Autonomy'
date: 2026-03-29
slug: pattern-based-acl-securing-the-boundaries-of-agentic-autonomy
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- acl
- security
- ai-agent
- ai-agent-development
cover: assets/images/covers/pattern-based-acl-securing-the-boundaries-of-agentic-autonomy.jpg
description: Control module access with APCore 0.35's two-phase Authorizer contract and APCore Kit 0.3's YAML ACL rule engine.
---

# Pattern-Based ACL: Securing the Boundaries of Agentic Autonomy

As we move toward a world of autonomous AI Agents, the "Access Control" problem undergoes a fundamental shift. In the traditional web, we worry about a human user accessing another user's data. In the Agentic era, we have a new nightmare: **Agent Hallucinations.**

<!-- more -->

Imagine an Agent that, while trying to solve a complex task, "hallucinates" a call to your `executor.database.wipe` module because it sounded like a good way to "clear the state." Without a robust security layer, the Agent might actually have the permission to do it.

At **apcore**, we believe that security must be part of the protocol, not a secondary prompt. In **APCore 0.35.0** and **APCore Kit 0.3.0**, authorization is cleanly split between Core's unbypassable **two-phase `Authorizer`** contract and Kit's **YAML ACL rule engine**.

---

## The Failure of Endpoint-Based Security

Traditional API security often relies on a flat list of allowed endpoints for a specific API key. This approach breaks down when you have hundreds of "Skills" (modules) that Agents need to discover and invoke dynamically. Managing a static list for every possible Agent role becomes an administrative nightmare.

**apcore** takes a different path: **Two-Phase Authorization with Pattern-Based ACLs.**

- **`apcore` (Core 0.35.0)** enforces the two-phase `Authorizer` contract inside the fixed 11-step pipeline—`pre_execute` at **Step 3** (before disclosing input validation errors or disabled state) and `post_validation` at **Step 6** (evaluating policies against the final validated inputs). Core ships minimal pure-memory implementations (`DenyAllAuthorizer`, `StaticAllowlistAuthorizer`, `CallbackAuthorizer`, `AllowAllAuthorizer`) plus the `match_pattern()` utility.
- **`apcore-kit/config` (Kit 0.3.0)** owns the official YAML `ACL` rule engine (`ACL`, `ACLRule`, `ACLAuthorizer`, `ACL.load()`, `ACL.discover()`, and hot-reload). Wrap your rule file in `ACLAuthorizer` and pass it into Core at assembly; the earlier `set_acl` bridge is retired.

---

## High-Performance Pattern Matching

The official ACL in `apcore-kit/config` uses a first-match-wins evaluation logic based on caller and target patterns. This allows you to define broad, high-level security policies that scale automatically as you add new modules.

### The Power of Namespaces
Because apcore uses **Directory-as-ID**, your modules are naturally organized into namespaces. You can write rules like:
- `allow callers=["api.*"] targets=["orchestrator.*"]`: Front-facing APIs can only talk to the reasoning layer.
- `allow callers=["orchestrator.*"] targets=["executor.*"]`: The brain can trigger execution.
- `deny callers=["*"] targets=["admin.sensitive.*"]`: Nobody calls admin tools unless explicitly allowed.

---

## Special Identifiers: @external and @system

To make security management easier, the apcore protocol defines two "Magic Callers":

1.  **`@external`**: Represents any call coming from outside the registry (e.g., a CLI tool, a Web request, or an MCP client).
2.  **`@system`**: Represents internal framework tasks, such as periodic health checks or background cleanup.

By separating these, you can implement a **Zero-Trust AI Policy**:

```yaml
# acl/global_acl.yaml
default_effect: deny
rules:
  - callers: ["@external"]
    targets: ["common.*"]
    effect: allow
  - callers: ["orchestrator.*"]
    targets: ["executor.*"]
    effect: allow
```

Load this file with `apcore_kit.config` (`ACL` + `ACLAuthorizer`) and supply it to your governed executor or Kit app. The default effect denies unmatched calls. See [ACL configuration](https://apcore.apstack.org/guides/acl-configuration/) and [APCore 0.35 ACL transition](https://apcore.apstack.org/features/acl-system/).

---

## Conditional Rules: Identity & Depth

Sometimes, a simple "Allow/Deny" based on the module ID isn't enough. The Kit ACL supports **Conditional Rules** evaluated against the current `Context` and validated inputs:

- **Role-Based**: Match based on the caller's `identity.roles` (e.g., `"finance_admin"`).
- **Identity Type**: Differentiate between a `user`, an `agent`, and a `system` caller.
- **Call depth**: Limits when a rule can match. For example, an allow rule with `max_call_depth: 5` stops matching deeper calls, while the executor's separate call-chain guard sets the overall depth limit.

For external Policy Decision Points (OPA, Cedar, OpenFGA, or custom host rules), implement Core's `Authorizer` interface directly or wrap your policy check in `CallbackAuthorizer`.

---

## Audit Trails: Prove Your Autonomy

In APCore 0.35.0, governed calls settle through Core's unified two-phase **`AuditSink`**. Intent is recorded before dispatch at Step 8, and the terminal outcome is settled at Step 11 (fail-closed by default). ACL decisions integrate into this trail with:

- **`timestamp`**: Exactly when the check happened.
- **`decision`**: Allow or Deny.
- **`matched_rule_index`** (and description when present): Identifies the deciding rule in evaluation order.
- **`trace_id`**: Correlates the decision with every other record from the invocation.

This ensures that if an Agent is denied access to a tool, your security team can see exactly *why* and *who* was calling.

---

## Conclusion: Access control for module calls { #conclusion-a-secure-sandbox-for-agents }

Two-phase `Authorizer` enforcement and pattern-based ACLs control which callers may invoke registered modules and with which validated inputs. The application still needs appropriate process and resource isolation for the code those modules execute.

**Next up: [Human-in-the-Loop: The Runtime Enforcement of requires_approval](human-in-the-loop-the-runtime-enforcement-of-requiresapproval.md)**

---

**GitHub**: [apstack/apcore](https://github.com/apstack/apcore) | **Docs**: [apcore.apstack.org](https://apcore.apstack.org/)
