---
title: 'Directory-as-ID: Scaling Module Discovery Without Configuration'
date: 2026-03-29
slug: directory-as-id-scaling-module-discovery-without-configuration
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- ai-module
- directory-as-id
- canonical-id
- zero-config
- ai-rule
- ai-agent-development
cover: assets/images/covers/directory-as-id-scaling-module-discovery-without-configuration.jpg
description: Derive canonical module IDs from valid paths and see how CallPact names CLI capabilities.
---

# Directory-as-ID: Scaling Module Discovery Without Configuration

In a previous post, we explored the vision of an "AI-Perceivable" world. Now, it’s time to go under the hood. The first technical pillar of the **apcore** protocol is a deceptively simple idea: **Directory-as-ID**.

<!-- more -->


In a traditional microservices or modular architecture, you often have a central registry, a massive YAML configuration file, or a complex dependency injection container. As your system grows from 10 modules to 1,000, this central "phonebook" becomes a bottleneck. It’s the source of merge conflicts, naming collisions, and "Scaling Rot."

**apcore** solves this by making the file system the source of truth. Let’s look at the algorithm behind Directory-as-ID and why it’s essential for scaling AI-ready systems.

* * *

## The Algorithm: From Path to Canonical ID

The principle is straightforward: **The relative path of a module file is its unique identity.**

If you have a module root directory (e.g., `extensions/`), apcore scans the files and applies a deterministic mapping:

1.  **Remove the Root**: `extensions/executor/email/send.py` -> `executor/email/send.py`
    
2.  **Remove Extension**: `executor/email/send.py` -> `executor/email/send`
    
3.  **Normalize Separators**: `executor/email/send` -> `executor.email.send` (The Canonical ID)
    

### Why this matters for AI:

AI Agents are highly sensitive to names. By using a hierarchical, directory-based naming convention, you naturally create **Namespaces**. An Agent can quickly differentiate between `executor.user.delete` and `admin.user.delete` because the hierarchy provides the context.

* * *

<span id="apexe-ai-fying-the-cli-universe" tabindex="-1"></span>

## Module IDs in CallPact { #case-study-zero-config-in-apexe }

**CallPact** wraps existing CLIs as apcore modules. It applies a similar naming convention to the tool's command hierarchy. For example, `callpact scan git` writes binding files under `~/.callpact/bindings/` on a fresh installation. The binding's module IDs reflect the command path.

*   `git commit` becomes `cli.git.commit`
    
*   `git push` becomes `cli.git.push`
    

The command path gives callers a predictable ID to use when discovering a module or configuring an access rule. [CallPact overview](callpact-run-your-tools-enforce-your-rules.md).

* * *

## Technical Rigor: Handling Multi-Language Drift

A core challenge of a language-agnostic standard is that different languages have different naming conventions. Python likes `snake_case`, while TypeScript prefers `camelCase`.

Directory-based discovery requires each path segment to start with a lowercase ASCII letter and contain only lowercase ASCII letters, digits, or underscores. Name a file `send_email.ts` to derive the segment `send_email`. Programmatically registered modules can supply their canonical IDs explicitly. [Naming specification](https://github.com/apstack/apcore/blob/main/docs/spec/protocol-spec.md#21-directory-as-id-core-rule).

* * *

## Conclusion: Scale is a Design Constraint

Directory-as-ID is more than a convenience; it’s a design constraint for the Agentic Era. It enables **Zero-Config Discovery**, eliminates registry bottlenecks, and provides a natural namespace for AI perception.

**Next up:** [**The 11-Step Execution Pipeline: A Secured Journey for Every Call**](the-11-step-execution-pipeline-a-secured-journey-for-every-call.md)

* * *

**GitHub**: [apstack/apcore](https://github.com/apstack/apcore) | **Docs**: [apcore.apstack.org](https://apcore.apstack.org/)
