---
title: 'The Polyglot AI: Achieving SDK Parity across Python, TypeScript, and Rust'
date: 2026-04-02
slug: the-polyglot-ai-achieving-sdk-parity-across-python-typescript-and-rust
authors:
- apstack
categories:
- Architecture & Runtime
tags:
- ai-agent
- ai-module
- perceive
- ai-perceivable
cover: assets/images/covers/the-polyglot-ai-achieving-sdk-parity-across-python-typescript-and-rust.jpg
description: Compare module definitions in APCore's Python, TypeScript, and Rust SDKs against a shared contract.
---

# The Polyglot AI: Achieving SDK Parity across Python, TypeScript, and Rust

In the rapidly evolving landscape of Agentic AI, developers often face a "Language Tax." You might prototype an AI tool in **Python**, but your production web backend runs on **TypeScript**, and your high-performance data processing requires **Rust**.

<!-- more -->


Typically, this means rewriting validation logic, security checks, and documentation three different times. Worse, your AI Agent might "perceive" the Python version slightly differently than the Rust version due to inconsistent metadata.

In this article, we explore how **apcore** solves this through **Synchronized SDK Implementation**. We’ve built the Python, TypeScript, and Rust SDKs to be mirrors of each other, ensuring that your AI-Perceivable modules remain consistent, no matter the tech stack.

* * *

## One Mental Model, Three Ecosystems

The core philosophy of apcore is that the **Protocol comes first, the Language comes second.**

Whether you are a data scientist, a frontend engineer, or a systems programmer, the workflow is identical:

1.  **Define** a function.
    
2.  **Annotate** it with metadata (`id`, `description`, `tags`).
    
3.  **Extract** the schema automatically.
    
4.  **Register** it into a discovery-ready Registry.
    

The SDKs share a module contract and conformance fixtures. Applications can expose the same canonical ID and equivalent input and output contracts from different languages. Schema generation follows the conventions of each SDK.

* * *

## Deep Dive: The Python SDK as the Blueprint

The Python SDK uses function annotations to derive schemas. The SDK source lives alongside the TypeScript and Rust SDKs in the APCore repository.

### 1\. Automatic Schema Extraction

We leverage Python’s type hinting and libraries like Pydantic to ensure that your code *is* the documentation.

```python
from apcore import module

@module(
    id="weather.get_forecast",
    description="Return a sample weather forecast."
)
def get_weather(city: str, units: str = "metric") -> dict:
    """Business logic goes here..."""
    return {"city": city, "units": units, "forecast": "sunny"}
```

In this snippet, apcore automatically inspects the function signature to generate a standards-compliant **JSON Schema** for the `city` and `units` parameters. There is no manual JSON writing.

### 2\. The Registry Pattern

The `Registry` holds module definitions and supports discovery. The executor applies the configured access policy and invokes modules.

* * *

## Mirroring the Experience: TypeScript & Rust

The TypeScript and Rust examples expose the same `weather.get_forecast` module ID and fields using their native SDK APIs.

### The "Mirror Effect"

| Feature | **Python** | **TypeScript** | **Rust** |
| --- | --- | --- | --- |
| **Module definition** | `@module(id="...")` | `module({ id: '...', ... })` | `#[apcore::module(id = "...")]` |
| **Schema source** | Type hints or Pydantic models | TypeBox or explicit JSON Schema | Rust types implementing `JsonSchema` |

The TypeScript example uses `apcore-js` and `@sinclair/typebox`.

```typescript
import { Type } from '@sinclair/typebox';
import { APCore } from 'apcore-js';

const client = new APCore();
const forecast = client.module({
  id: 'weather.get_forecast',
  description: 'Return a sample weather forecast.',
  inputSchema: Type.Object({ city: Type.String(), units: Type.Optional(Type.String()) }),
  outputSchema: Type.Object({ city: Type.String(), units: Type.String(), forecast: Type.String() }),
  execute: ({ city, units }) => ({
    city: city as string,
    units: (units as string | undefined) ?? 'metric',
    forecast: 'sunny',
  }),
});
await forecast.registration;
```

The Rust example uses the `apcore` crate with its `macros` feature, plus `schemars` 0.8 and `serde` with the `derive` feature.

```rust
use apcore::ModuleError;
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

#[derive(Deserialize, JsonSchema, Serialize)]
struct WeatherRequest {
    city: String,
    units: Option<String>,
}

#[derive(Deserialize, JsonSchema, Serialize)]
struct WeatherResponse {
    city: String,
    units: String,
    forecast: String,
}

/// Return a sample weather forecast.
#[apcore::module(id = "weather.get_forecast")]
async fn get_weather(input: self::WeatherRequest) -> Result<self::WeatherResponse, ModuleError> {
    Ok(WeatherResponse {
        city: input.city,
        units: input.units.unwrap_or_else(|| "metric".into()),
        forecast: "sunny".into(),
    })
}
```

Even though the syntax changes to feel "idiomatic" to each language, the **Identity** of the module remains constant across the entire enterprise.

* * *

## Engineering Rigor: The Conformance Suite

How do we ensure these SDKs stay in sync? We don't rely on hope; we rely on **Conformance Testing**.

Every apcore SDK must pass a shared suite of integration tests. This ensures that:

*   **Schema handling** satisfies the shared protocol fixtures, including cases with optional fields.
    
*   **Execution Pipelines** follow the same fixed 11-step governed sequence across Python, TypeScript, and Rust (`apcore 0.35.0` / `apcore-kit 0.3.0`), including two-phase authorization, snapshot-bound approval, and audit settlement.
    
*   **Error Codes** are standardized across languages.
    

* * *

## Conclusion: Write Once, Perceive Everywhere

By synchronizing the implementation of Python, TypeScript, and Rust, apcore removes the friction of polyglot development. Your engineering teams can use the best tool for the job—be it the agility of Python, the ubiquity of TypeScript, or the safety of Rust—while your AI Agents enjoy a stable, unified view of the world.

**Next up** · [CallPact: Run Your Tools. Enforce Your Rules.](callpact-run-your-tools-enforce-your-rules.md)

* * *

[Python SDK](https://github.com/apstack/apcore/tree/main/python) · [TypeScript SDK](https://github.com/apstack/apcore/tree/main/typescript) · [Rust SDK](https://github.com/apstack/apcore/tree/main/rust) · [APCore documentation](https://apcore.apstack.org/)
