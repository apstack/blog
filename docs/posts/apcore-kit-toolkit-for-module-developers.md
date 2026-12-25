---
title: 'APCore Kit Toolkit for Module Developers'
date: 2026-04-01
slug: apcore-toolkit-the-utility-backbone-for-module-developers
authors:
- apstack
categories:
- Surfaces & Ecosystem
tags:
- apcore-kit
- ai-tool
- toolkit
- utility
- ai-utility
- scanner
- scanner-class
- scanner-function
- discovery
cover: assets/images/covers/apcore-kit-toolkit-for-module-developers.jpg
description: Scan and normalize module metadata with the Toolkit bundled in apcore-kit.
---

# APCore Kit Toolkit for Module Developers { #apcore-toolkit-the-utility-backbone-for-module-developers }

In our previous articles, we've looked at the ecosystem of adapters (MCP, A2A, CLI) and the fixed 11-step governed execution pipeline in APCore `0.35`. But as an ecosystem grows, a new problem emerges: **Maintenance.**

<!-- more -->


Every web framework—Django, Flask, FastAPI, NestJS—needs its own apcore adapter. If each of these adapters were built from scratch, the ecosystem would quickly become a fragmented mess of duplicated logic and inconsistent behavior.

In **APCore Kit `0.3.0`** (paired with `apcore>=0.35.0,<0.36`), the package provides modular host layers (`config`, `runtime`, `ops`, `toolkit`, `packs`), an explicit `app` composition entry point (`create_app` / `createApp` / `AppBuilder`), the Core re-export (`apcore_kit.core`, `apcore-kit/core`, `apcore_kit::core`), and the callable surfaces (`mcp`, `a2a`, `cli`). Within Kit, **Toolkit** focuses on authoring, scanning, and file loading: shared `openai_strict` validation, `SchemaLoader` / `FileRefResolver`, bounded directory discovery, deduplicated `BindingLoader`, scanners, and writers. In Python, `pip install apcore-kit` includes Toolkit (`apcore_kit.toolkit`), matching `apcore-kit/toolkit` in TypeScript and `apcore_kit::toolkit` in Rust. [APCore 0.35 & Kit 0.3 migration guide](https://apcore-kit.apstack.org/migration/core-0.35-kit-0.3/).

---

## Don't Reinvent the Scanner

The core challenge of an apcore adapter is "Perception"—how do you scan an existing codebase and extract its metadata?

Toolkit provides a framework-agnostic **BaseScanner** with shared utilities for filtering and deduplicating modules. Individual scanners add source-specific behavior. `ConventionScanner` derives canonical IDs from Python file paths and function names. `OpenAPIScanner` combines path, query, and request-body input into a JSON Schema.

Adapter authors can reuse those shared utilities while implementing discovery for their framework.

---

## Convention Module Discovery (§5.14)

The Python Toolkit's **ConventionScanner** supports writing modules as plain functions. Import it with `from apcore_kit.toolkit.convention_scanner import ConventionScanner`.

It scans a directory of plain Python files and uses **PEP 484 Type Hints** to infer the AI-Perceivable contract.
- A function `def deploy(env: str)` automatically generates a schema with an `env` string property.
- The function's docstring is extracted as the module's `description`.
- Module-level constants like `CLI_GROUP` or `TAGS` are used to populate surface-specific metadata.

This ensures that developers can focus on business logic while the toolkit handles the "Perceptibility" layer.

---

## The Display Overlay System (§5.13)

How do you change the "Alias" of a module for the MCP surface without changing your source code? You use the **DisplayResolver** provided by the toolkit.

The toolkit implements a sparse "Display Overlay" logic. It can read a `.binding.yaml` file and merge its display fields into your scanned modules.
- It handles the **Sanitization** of names (e.g., ensuring MCP tool names are valid).
- It follows a strict **Resolution Chain**: Surface-specific override > Display default > Binding default > Scanner value.

---

## AIEnhancer: The Lazy Developer’s Best Friend

Legacy code often has missing descriptions and parameter names like `data` or `arg1`. The Toolkit's opt-in **AIEnhancer** can use a model to propose descriptions and input examples after static scanning. [AI enhancement documentation](https://apcore-kit.apstack.org/toolkit/ai-enhancement/).

---

## Conclusion: Velocity Through Standardization

Toolkit gives APCore Kit's CLI, MCP, and A2A integrations a shared way to describe discovered capabilities. Framework adapters can reuse the same scanning, binding, and display metadata conventions.

**Next up: [The Polyglot AI: Achieving SDK Parity across Python, TypeScript, and Rust](the-polyglot-ai-achieving-sdk-parity-across-python-typescript-and-rust.md)**

---

[APCore Kit repository](https://github.com/apstack/apcore-kit) · [Toolkit documentation](https://apcore-kit.apstack.org/toolkit/)
