---
title: '多语言 AI：让 Python、TypeScript 与 Rust 的 SDK 保持一致'
date: 2026-04-02
slug: the-polyglot-ai-achieving-sdk-parity-across-python-typescript-and-rust
authors:
- apstack
categories:
- 架构与运行时
tags:
- ai-agent
- ai-module
- perceive
- ai-perceivable
cover: assets/images/covers/the-polyglot-ai-achieving-sdk-parity-across-python-typescript-and-rust.jpg
description: 对照同一份共享契约，比较 APCore 在 Python、TypeScript 与 Rust SDK 中的模块定义。
---

# 多语言 AI：让 Python、TypeScript 与 Rust 的 SDK 保持一致 { #the-polyglot-ai-achieving-sdk-parity-across-python-typescript-and-rust }

在快速演进的智能体 AI 领域，开发者常常要交一笔「语言税」。你可能用 **Python** 做 AI 工具原型，但生产环境的 Web 后端跑在 **TypeScript** 上，而高性能数据处理又需要 **Rust**。

<!-- more -->


通常这意味着校验逻辑、安全检查与文档要写三遍。更糟的是，由于元数据不一致，AI 智能体对 Python 版本的「感知」可能与 Rust 版本略有偏差。

本文介绍 **apcore** 如何通过**同步的 SDK 实现**解决这个问题。我们把 Python、TypeScript 与 Rust 三套 SDK 做成彼此的镜像，确保无论技术栈如何，你的 AI 可感知模块都保持一致。

* * *

## 一套心智模型，三个生态 { #one-mental-model-three-ecosystems }

apcore 的核心哲学是：**协议优先，语言其次。**

无论你是数据科学家、前端工程师还是系统程序员，工作流都是一样的：

1.  **定义**一个函数。

2.  用元数据（`id`、`description`、`tags`）给它加**注解**。

3.  自动**提取** schema。

4.  把它**注册**进可被发现的 Registry。

三套 SDK 共享同一份模块契约与一致性测试夹具。应用可以在不同语言中暴露相同的规范 ID 与等价的输入输出契约。schema 的生成方式遵循各 SDK 自己的约定。

* * *

## 深入 Python SDK：蓝图 { #deep-dive-the-python-sdk-as-the-blueprint }

Python SDK 用函数注解来推导 schema。它的源码与 TypeScript、Rust SDK 一起放在 APCore 仓库中。

### 1. 自动提取 schema { #1-automatic-schema-extraction }

我们借助 Python 的类型提示与 Pydantic 之类的库，让代码*本身*就是文档。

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

在这段代码里，apcore 会自动检查函数签名，为 `city` 与 `units` 参数生成符合标准的 **JSON Schema**。你不需要手写任何 JSON。

### 2. Registry 模式 { #2-the-registry-pattern }

`Registry` 保存模块定义并支持发现。执行器负责应用已配置的访问策略并调用模块。

* * *

## 镜像般的体验：TypeScript 与 Rust { #mirroring-the-experience-typescript-rust }

TypeScript 与 Rust 的示例用各自原生的 SDK API，暴露同一个 `weather.get_forecast` 模块 ID 与字段。

### 「镜像效应」 { #the-mirror-effect }

| 特性 | **Python** | **TypeScript** | **Rust** |
| --- | --- | --- | --- |
| **模块定义** | `@module(id="...")` | `module({ id: '...', ... })` | `#[apcore::module(id = "...")]` |
| **schema 来源** | 类型提示或 Pydantic 模型 | TypeBox 或显式 JSON Schema | 实现 `JsonSchema` 的 Rust 类型 |

TypeScript 示例使用 `apcore-js` 与 `@sinclair/typebox`。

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

Rust 示例使用 `apcore` crate 的 `macros` feature，外加 `schemars` 0.8 与启用了 `derive` feature 的 `serde`。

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

尽管每种语言的语法都力求「地道」，模块的**身份**在整个企业范围内始终保持不变。

* * *

## 工程严谨性：一致性测试套件 { #engineering-rigor-the-conformance-suite }

我们如何保证这些 SDK 始终同步？不靠祈祷，靠**一致性测试**（Conformance Testing）。

每个 apcore SDK 都必须通过一套共享的集成测试，以确保：

*   **schema 处理**满足共享的协议测试夹具，包括含可选字段的情形。

*   **执行流水线**在 Python、TypeScript 与 Rust（`apcore 0.35.0` / `apcore-kit 0.3.0`）中遵循同一条固定的 11 步受治理序列，包括双阶段授权、快照绑定审批与审计结算。

*   **错误码**在各语言之间保持一致。

* * *

## 结语：写一次，到处可感知 { #conclusion-write-once-perceive-everywhere }

通过同步 Python、TypeScript 与 Rust 的实现，apcore 消除了多语言开发的摩擦。你的工程团队可以用最合适的工具做事——Python 的敏捷、TypeScript 的普及度，或 Rust 的安全性——而你的 AI 智能体始终看到稳定、统一的世界。

**下一篇** · [CallPact：运行你的工具，执行你的规则。](callpact-run-your-tools-enforce-your-rules.md)

* * *

[Python SDK](https://github.com/apstack/apcore/tree/main/python) · [TypeScript SDK](https://github.com/apstack/apcore/tree/main/typescript) · [Rust SDK](https://github.com/apstack/apcore/tree/main/rust) · [APCore 文档](https://apcore.apstack.org/)
