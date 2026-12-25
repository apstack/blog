---
title: 'Behavioral Annotations: Why readonly and destructive guide LLM Planning'
date: 2026-03-29
slug: behavioral-annotations-why-readonly-and-destructive-guide-llm-planning
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- ai-agent
- ai-agent-development
- annotations
- code-calling
- semantics
- syntax
- open-world
- requires-approval
- approval
- agent-skills
- skills-development
cover: assets/images/covers/behavioral-annotations-why-readonly-and-destructive-guide-llm-planning.jpg
description: Use APCore behavior annotations to distinguish reads, destructive operations, and calls that require approval.
---

# Behavioral Annotations: Why readonly and destructive guide LLM Planning

In a previous post, we discussed how **Schemas** act as the "Postman" of the apcore ecosystem—ensuring that data is delivered in the correct format. But knowing *how* to deliver a message isn't enough for an autonomous Agent. The Agent also needs to know the **Impact** of the delivery.

<!-- more -->


Imagine an Agent tasked with "fixing a data inconsistency." It finds two modules: `common.user.sync` and `executor.user.reset`. Without behavioral context, the Agent might pick the `reset` module because it sounds more "thorough," not realizing it will delete the entire user profile.

This is why **Behavioral Annotations** are a core technical pillar of the apcore protocol. In this post, we explore how these simple boolean flags act as "Cognitive Stop Signs" for AI planners.

* * *

## Syntax vs. Semantics

A schema handles the **Syntax** (Is it a string? Is it required?). Annotations handle the **Semantics** (Is it safe? Is it permanent?).

By providing this semantic layer, we move from "Code-Calling" to "Skill-Perceiving." The AI Agent no longer treats your modules as black boxes; it perceives their personality.

* * *

## The Core apcore Annotations

The apcore protocol defines several standardized annotations that are mapped directly to LLM-readable hints:

1.  `readonly` declares that the operation does not modify state. A read can still be expensive, expose sensitive data, or return different results over time. Apply authorization and retry limits.
    
2.  `destructive` marks operations with destructive effects, such as deletion. A module can also modify state without being destructive.
    
3.  `idempotent` declares that repeating a call with the same inputs has the same effect as making it once. Retry decisions still depend on the operation's contract and the failure outcome.
    
4.  `requires_approval` marks a call for approval before execution inside APCore's fixed 11-step governed pipeline (where `gate_destructive` also defaults to `true`). The configured `ApprovalHandler` verifies and atomically consumes single-use credentials bound to the validated invocation.
    
5.  `open_world`: Informs the AI that this module interacts with systems outside your immediate control (e.g., sending an email or querying an external API).
    

* * *

## Guiding the Agent's Brain

How does an LLM actually use these flags? It’s all about the **Planning Phase**.

When a sophisticated Agent (like those powered by Claude or GPT-4) receives a list of tools, it builds a "Plan of Action."

*   If it sees a module marked as `destructive: true`, the model's internal safety alignment often triggers a "Caution" state.
    
*   It might decide to check for a "Dry Run" flag first.
    
*   Or, it might generate a response to the user: *"I have found a way to fix this, but it requires a destructive database operation. Do you want me to proceed?"*
    

Without these annotations, the Agent is "blind." It executes the plan first and discovers the consequences later—which is usually too late.

* * *

## Behavioral annotations in CallPact { #real-world-case-apexe }

**CallPact** wraps existing CLIs. When you run `callpact scan git`, it extracts parameters and can classify commands using patterns and reviewed rules. The resulting annotations can inform your access rules:

*   Command-name patterns can classify `git status` as read-only and `git reset` as destructive.
    
*   When interactive approval is enabled, an escalating argument such as `--force` on `git push` can trigger approval for that call. The command-level risk label and the flag-based approval decision are separate. [CallPact user manual](https://callpact.apstack.org/user-manual/).
    

Scanning produces metadata. The configured access rules and approval checks govern which calls an agent can make. [CallPact overview](callpact-run-your-tools-enforce-your-rules.md).

* * *

## Conclusion: Professional Skills, Not Just Functions

Engineering for AI means engineering for **Cognitive Safety**. By using **apcore Behavioral Annotations**, you turn your raw functions into "Professional Skills." You give the AI the wisdom it needs to plan responsibly, reducing token waste and preventing Agentic disasters.

Continue with the [Context Object reference](https://apcore.apstack.org/features/context-object/).

* * *

**GitHub**: [apstack/apcore](https://github.com/apstack/apcore) | **Docs**: [apcore.apstack.org](https://apcore.apstack.org/)
