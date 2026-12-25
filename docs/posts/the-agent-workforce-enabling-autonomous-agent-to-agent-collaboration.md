---
title: 'The Agent Workforce: Enabling Autonomous Agent-to-Agent Collaboration'
date: 2026-12-08
slug: the-agent-workforce-enabling-autonomous-agent-to-agent-collaboration
authors:
- apstack
categories:
- Surfaces & Ecosystem
tags:
- apcore-kit
- a2a
- ai-agent
cover: assets/images/covers/the-agent-workforce-enabling-autonomous-agent-to-agent-collaboration.jpg
description: Expose registered APCore 0.35 modules as discoverable A2A skills with APCore Kit 0.3.
---

# The Agent Workforce: Enabling Autonomous Agent-to-Agent Collaboration

A research agent can hand a document to a service that specializes in extracting structured data. To make that handoff, it needs to discover the skill, send the inputs, and track the result. The A2A integration in **APCore Kit** exposes registered APCore modules through the Agent-to-Agent protocol.

<!-- more -->

## Discover skills and track tasks

The integration builds an Agent Card from the registry and its module metadata. A client can read the card at `/.well-known/agent-card.json` to discover available skills. A skill's ID comes from its module ID, and `display.a2a` can supply a client-facing name and description.

The client can select a skill with `metadata.skillId` and send structured inputs in a data part. A2A tasks report states such as working, completed, and failed. Streaming lets a client receive status and artifact updates while execution is in progress.

## Serve an existing registry

Install the A2A extra in Python, then use Kit's `create_discovery_registry` (from `apcore_kit.toolkit.discovery`) with a directory of existing APCore modules and serve it with `apcore_kit.a2a.serve`:

```bash
pip install 'apcore-kit[a2a,toolkit]'
```

```python
from apcore_kit.a2a import serve
from apcore_kit.toolkit.discovery import create_discovery_registry

registry = create_discovery_registry("./extensions")
serve(registry, name="Document Processing", port=8000)
```

With the server running, inspect its advertised skills from a second terminal.

```bash
curl http://localhost:8000/.well-known/agent-card.json
```

Calls run through **APCore 0.35's fixed 11-step governed pipeline**, including two-phase authorization, approval verification, and fail-closed `AuditSink` settlement. Supply `authorizer`, `audit_sink`, and `approval_handler` (plus a trusted authenticator for remote binds) when you deploy the service. When a task awaits approval, it reports `TASK_STATE_INPUT_REQUIRED`; once the private resume credential is delivered through the host's authenticated review channel, the caller sends a new `SendMessage` with the original arguments and `_approval_token`. The public Agent Card advertises only skills an anonymous caller may invoke without approval. See [A2A authentication](https://apcore-kit.apstack.org/a2a/features/auth/).

## Move to APCore Kit

The former `apcore-a2a` package now ships as part of `apcore-kit` (`0.3.0`, targeting `apcore>=0.35.0,<0.36`). The executable is still named `apcore-a2a`. The integration imports are `apcore_kit.a2a` in Python, `apcore-kit/a2a` in TypeScript, and `apcore_kit::a2a` in Rust. In Rust, use the `a2a` feature for in-memory backends or `a2a-host` for Toolkit discovery and the standalone `apcore-a2a` binary (which requires `APCORE_JWT_SECRET`, `APCORE_A2A_ACL_FILE`, and `APCORE_A2A_AUDIT_FILE`). See the [APCore 0.35 & Kit 0.3 migration guide](https://apcore-kit.apstack.org/migration/core-0.35-kit-0.3/).

[APCore Kit repository](https://github.com/apstack/apcore-kit) · [A2A quickstart](https://apcore-kit.apstack.org/a2a/getting-started/)
