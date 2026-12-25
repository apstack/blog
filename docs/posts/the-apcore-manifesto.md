---
title: The apcore Manifesto
date: 2026-04-30
slug: the-apcore-manifesto
authors:
- apstack
categories:
- Manifesto & Vision
tags:
- cognitive
- cognitive-tax
- cognitive-interface
- perceivable
- ai-perceivable
cover: assets/images/covers/the-apcore-manifesto.jpg
description: A standard for software that AI agents can actually use.
---

# The apcore Manifesto

*A standard for software that AI agents can actually use.*


<!-- more -->

## The cognitive tax

Picture the agent you shipped last Friday. It has access to fifty tools — internal microservices, third-party APIs, a billing system, a CRM. The user asks it to "deactivate the trial customers from last week."

What happens next is not graceful.

The agent reads through tool descriptions written for humans. It hallucinates a parameter name because two endpoints have nearly identical descriptions. It calls `delete_customer` instead of `deactivate_customer`. It retries on a 500 error that was actually a malformed input. By the time you see the logs, it has burned tens of thousands of tokens and corrupted three records.

This is the **cognitive tax**: the share of an agent's reasoning spent guessing how to use software, instead of doing the work the user asked for.

We accept it because we have no choice. Today's interfaces were not designed for agents. They were designed for human developers who could read documentation, click through Swagger, paste examples into Stack Overflow. When agents inherit those interfaces, they pay the tax in tokens, in latency, in wrong actions.

apcore exists to remove the tax.

## What we believe

**Software interfaces should be perceivable, not interpretable.**

A perceivable interface tells an agent its shape, its behavior, and its risks — directly, in machine-readable form. Schemas, not prose. Annotations, not folklore. Constraints enforced at the boundary, not as advisory text in a docstring.

This is not a new protocol. REST, gRPC, MCP, A2A — these are *transports*. They define how systems talk. apcore defines what they talk about: a **module standard** that any of those transports can carry.

You don't pick apcore *instead of* MCP. You build modules in apcore, and apcore exposes them through MCP, A2A, REST, or CLI from a single definition. One schema, every surface.

## The third bridge

Software has had two bridges to the outside world:

*   The **UI** — built for human eyes.
    
*   The **API** — built for human developers.
    

Agents are neither. They are a third kind of caller — one that reads schemas instead of pixels, that needs intent and constraint alongside shape. apcore is the third bridge: an interface designed for machine intelligence, sitting alongside UI and API rather than replacing either.

## What apcore is

apcore is an **AI-Perceivable module standard**. Every apcore module declares:

1.  **A typed input schema and output schema.** No optional. No "you can also pass..." Schemas are mandatory and validated at the executor boundary.
    
2.  **A description.** A short plain-text summary used for discovery. The standard recommends 200 characters or fewer unless a deployment sets its own limit.
    
3.  **Behavioral annotations.** `readonly`, `destructive`, `idempotent`, `requires_approval`. The agent learns what a call does *to the world* before invoking it.
    
4.  **A canonical ID.** Directory-based discovery derives IDs from module paths. Programmatic registration can supply an ID explicitly.
    

Together, these turn opaque code into capabilities a model can read directly — which is the only thing that lets an agent stop guessing.

## Five things apcore will not compromise on

*   **Schema is enforced, not encouraged.** A module with a missing or invalid schema cannot register. Optional safety is no safety.
    
*   **Access policy is explicit.** APCore `0.35` enforces a two-phase `Authorizer` contract on every call inside the fixed 11-step pipeline. The official YAML ACL rule engine in `apcore-kit/config` denies unmatched calls by default unless the operator sets a different default. [ACL configuration](https://apcore.apstack.org/guides/acl-configuration/)
    
*   **Destructive actions can require approval.** The fixed governed pipeline checks the effective approval requirement after input validation and post-validation authorization. Under the default policy (`gate_destructive: true`), a call that requires approval is denied if no `ApprovalHandler` is available.
    
*   **The standard is language-agnostic.** Python, TypeScript, and Rust SDKs share one specification, one set of conformance fixtures, one normative document. A behavior that diverges between SDKs is a bug.
    
*   **The pipeline is observable end-to-end.** Every call carries W3C `TraceContext` and settles through a unified `AuditSink` and read-only `OutcomeObserver`s. Agents that act in the world need to be auditable. Without that, "autonomous" just means "unsupervised."
    

These are not features. They are the floor.

## Where apcore fits { #what-apcore-is-not }

*   **Module construction.** apcore defines how applications turn code into capabilities and govern their execution.
    
*   **MCP and other integrations.** APCore Kit exposes apcore modules through MCP, A2A, and CLI. Framework adapters can also expose them over REST. [APCore Kit](https://apcore-kit.apstack.org/)
    
*   **Workflow orchestration.** FlowVane runs distributed workflows built from tasks. [FlowVane overview](flowvane-orchestration-that-ai-agents-can-discover-invoke-and-operate.md)
    

We resist the temptation to expand. A standard that does too much stops being a standard.

## The horizon

We are entering an era where most software will be invoked by agents far more often than by humans. The thinking layer of that economy is becoming a commodity dominated by a few large model providers. The execution layer — the place where reasoning meets the real world, where money moves, data is deleted, emails are sent — is the layer that needs to remain open, governable, and rigorous.

apcore is one piece of the infrastructure for that layer. It is small on purpose. The protocol fits in a single specification document. The conformance suite is JSON. The governance is a public Apache-2.0 project. We'd rather it be slow, careful, and right than fast, expansive, and someone else's problem to clean up.

## Welcome to the AI-Perceivable era

The bet is simple: software interfaces written for human readers will not be the substrate of an agent economy. Something has to replace the brittle middle layer — the descriptions, the prose docs, the OpenAPI tags, the prompt-engineered tool lists.

apcore is our answer.

If it makes sense to you, the spec is open. The Python, TypeScript, Rust SDKs ship today. Everything is Apache-2.0 and open to contribution.

Build a module. See what an AI-perceivable interface feels like.

That's how the tax comes off.

* * *

*Open source · Apache-2.0* · [APStack on GitHub](https://github.com/apstack) · [APCore repository](https://github.com/apstack/apcore) · [Protocol specification](https://github.com/apstack/apcore/blob/main/docs/spec/protocol-spec.md)
