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
description: Expose registered APCore modules as discoverable A2A skills with APCore Kit.
---

# The Agent Workforce: Enabling Autonomous Agent-to-Agent Collaboration

A research agent can hand a document to a service that specializes in extracting structured data. To make that handoff, it needs to discover the skill, send the inputs, and track the result. The A2A integration in **APCore Kit** exposes registered APCore modules through the Agent-to-Agent protocol.

<!-- more -->

## Discover skills and track tasks

The integration builds an Agent Card from the registry and its module metadata. A client can read the card at `/.well-known/agent-card.json` to discover available skills. A skill's ID comes from its module ID, and `display.a2a` can supply a client-facing name and description.

The client can select a skill with `metadata.skillId` and send structured inputs in a data part. A2A tasks report states such as working, completed, and failed. Streaming lets a client receive status and artifact updates while execution is in progress.

## Serve an existing registry

Install the A2A extra in Python, then use the Kit's A2A integration with a directory of existing APCore modules.

```bash
pip install 'apcore-kit[a2a]'
```

```python
from apcore_kit.core import Registry
from apcore_kit.a2a import serve

registry = Registry(extensions_dir="./extensions")
registry.discover()
serve(registry, name="Document Processing", port=8000)
```

With the server running, inspect its advertised skills from a second terminal.

```bash
curl http://localhost:8000/.well-known/agent-card.json
```

Calls use the APCore execution pipeline, including configured access and approval checks. The public Agent Card advertises the skills an anonymous caller may invoke without approval. Configure authentication and access rules when you deploy the service. [A2A authentication](https://apcore-kit.apstack.org/a2a/features/auth/).

## Move to APCore Kit

The former `apcore-a2a` package now ships as part of `apcore-kit`. The executable is still named `apcore-a2a`. The integration imports are `apcore_kit.a2a` in Python, `apcore-kit/a2a` in TypeScript, and `apcore_kit::a2a` in Rust. Use the `a2a` feature for Cargo. [Migrate from the standalone package](https://apcore-kit.apstack.org/migration/unified-sdk/).

[APCore Kit repository](https://github.com/apstack/apcore-kit) · [A2A quickstart](https://apcore-kit.apstack.org/a2a/getting-started/)
