---
title: '基于模式的 ACL：守住智能体自治的边界'
date: 2026-03-29
slug: pattern-based-acl-securing-the-boundaries-of-agentic-autonomy
authors:
- apstack
categories:
- 架构与运行时
tags:
- acl
- security
- ai-agent
- ai-agent-development
cover: assets/images/covers/pattern-based-acl-securing-the-boundaries-of-agentic-autonomy.jpg
description: 用 APCore 0.35 的双阶段 Authorizer 契约与 APCore Kit 0.3 的 YAML ACL 规则引擎控制模块访问。
---

# 基于模式的 ACL：守住智能体自治的边界 { #pattern-based-acl-securing-the-boundaries-of-agentic-autonomy }

当我们走向自主 AI 智能体的世界时，「访问控制」问题发生了根本性转变。在传统 Web 里，我们担心的是某个用户访问了另一个用户的数据；而在智能体时代，我们有了新的噩梦：**智能体幻觉**。

<!-- more -->

设想一个智能体在解决复杂任务时，「幻觉」出一次对 `executor.database.wipe` 模块的调用，因为它觉得这听起来像是「清理状态」的好办法。如果没有健壮的安全层，这个智能体可能真的拥有执行它的权限。

在 **apcore**，我们认为安全必须是协议的一部分，而不是一条附加的提示词。在 **APCore 0.35.0** 与 **APCore Kit 0.3.0** 中，授权清晰地拆分为 Core 不可绕过的**双阶段 `Authorizer`** 契约与 Kit 的 **YAML ACL 规则引擎**。

---

## 基于端点的安全为什么失效 { #the-failure-of-endpoint-based-security }

传统的 API 安全往往依赖为特定 API Key 维护一份允许访问的端点平面列表。当你有成百上千个需要智能体动态发现并调用的「技能」（模块）时，这种做法就会崩溃。为每种可能的智能体角色维护一份静态列表会变成运维噩梦。

**apcore** 选择了另一条路：**双阶段授权与基于模式的 ACL。**

- **`apcore`（Core 0.35.0）**：在固定的 11 步流水线中强制执行双阶段 `Authorizer` 契约——**第 3 步**的 `pre_execute`（在暴露输入校验错误或禁用状态之前）与**第 6 步**的 `post_validation`（基于最终校验后的输入评估策略）。Core 内置最小化的纯内存实现（`DenyAllAuthorizer`、`StaticAllowlistAuthorizer`、`CallbackAuthorizer`、`AllowAllAuthorizer`）以及 `match_pattern()` 工具函数。
- **`apcore-kit/config`（Kit 0.3.0）**：承载官方 YAML `ACL` 规则引擎（`ACL`、`ACLRule`、`ACLAuthorizer`、`ACL.load()`、`ACL.discover()` 与热重载）。将规则文件包装为 `ACLAuthorizer` 并在装配时传入 Core；早期的 `set_acl` 兼容桥接已移除。

---

## 高性能模式匹配 { #high-performance-pattern-matching }

`apcore-kit/config` 中的官方 ACL 基于调用方与目标模式，采用「首条匹配生效（first-match-wins）」的评估逻辑。你可以定义宽泛而高层级的安全策略，随着新模块加入自动扩展。

### 命名空间的力量 { #the-power-of-namespaces }
因为 apcore 采用**目录即 ID（Directory-as-ID）**，模块天然按命名空间组织。你可以写这样的规则：
- `allow callers=["api.*"] targets=["orchestrator.*"]`：面向外部的 API 只能调用推理层。
- `allow callers=["orchestrator.*"] targets=["executor.*"]`：大脑可以触发执行层。
- `deny callers=["*"] targets=["admin.sensitive.*"]`：除非显式放行，谁都不能调用管理类工具。

---

## 特殊标识符：`@external` 与 `@system` { #special-identifiers-external-and-system }

为了简化安全管理，apcore 协议定义了两个「魔法调用方」：

1.  **`@external`**：代表任何来自注册表外部的调用（如 CLI 工具、Web 请求或 MCP 客户端）。
2.  **`@system`**：代表框架内部任务，例如周期性健康检查或后台清理。

把两者分开，就能实现一套**零信任 AI 策略**：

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

通过 `apcore_kit.config`（`ACL` + `ACLAuthorizer`）加载该文件，并传入受治理的执行器或 Kit 应用。默认效应会拒绝未匹配的调用。详见 [ACL 配置指南](https://apcore.apstack.org/guides/acl-configuration/) 与 [APCore 0.35 ACL 过渡说明](https://apcore.apstack.org/features/acl-system/)。

---

## 条件规则：身份与调用深度 { #conditional-rules-identity-depth }

有时，仅凭模块 ID 做「允许/拒绝」还不够。Kit ACL 支持针对当前 `Context` 与校验后输入进行评估的**条件规则**：

- **基于角色**：按调用方的 `identity.roles` 匹配（例如 `"finance_admin"`）。
- **身份类型**：区分 `user`、`agent` 与 `system` 调用方。
- **调用深度**：限制规则可匹配的深度范围。例如，带 `max_call_depth: 5` 的允许规则不会再匹配更深的调用；整体深度上限仍由执行器独立的调用链守卫决定。

如果要接入外部策略决策点（OPA、Cedar、OpenFGA 或自定义宿主规则），可以直接实现 Core 的 `Authorizer` 接口，或用 `CallbackAuthorizer` 封装策略检查。

---

## 审计追踪：为自治留证 { #audit-trails-prove-your-autonomy }

在 APCore 0.35.0 中，受治理的调用会通过 Core 统一的双阶段 **`AuditSink`** 结算：第 8 步分发前记录审计意图，第 11 步结算最终结果（默认 fail-closed）。ACL 决策会与该审计记录关联，包含：

- **`timestamp`**：检查发生的精确时间。
- **`decision`**：允许或拒绝。
- **`matched_rule_index`**（以及规则描述，若有）：指明按评估顺序生效的那条规则。
- **`trace_id`**：将该决策与同一次调用的其他记录关联起来。

这样，一旦某个智能体被拒绝访问某个工具，安全团队就能准确看到*为什么*被拒，以及*是谁*在发起调用。

---

## 结语：模块调用的访问控制 { #conclusion-a-secure-sandbox-for-agents }

双阶段 `Authorizer` 与基于模式的 ACL 控制哪些调用方可以携哪些校验后的参数调用已注册模块。针对模块代码本身，应用仍需配套适当的进程与资源隔离。

**下一篇：[人在回路：requires_approval 的运行时强制执行](human-in-the-loop-the-runtime-enforcement-of-requiresapproval.md)**

---

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
