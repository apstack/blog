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
description: 用有序的 APCore ACL 规则、调用方模式与身份条件控制模块访问。
---

# 基于模式的 ACL：守住智能体自治的边界 { #pattern-based-acl-securing-the-boundaries-of-agentic-autonomy }

当我们走向自主 AI 智能体的世界时，「访问控制」问题发生了根本性转变。在传统 Web 里，我们担心的是某个用户访问了另一个用户的数据；而在智能体时代，我们有了新的噩梦：**智能体幻觉**。

<!-- more -->


设想一个智能体在解决复杂任务时，「幻觉」出一次对 `executor.database.wipe` 模块的调用，因为它觉得这听起来像是「清理状态」的好办法。如果没有健壮的安全层，这个智能体可能真的拥有执行它的权限。

在 **apcore**，我们认为安全必须是协议的一部分，而不是一条附加的提示词。本文介绍用于守住 AI 自治边界的**基于模式的 ACL** 系统。

---

## 基于端点的安全为什么失效 { #the-failure-of-endpoint-based-security }

传统 API 安全往往依赖一份「某个 API key 可以访问哪些端点」的扁平清单。当你有几百个「技能」（模块）需要被智能体动态发现和调用时，这种做法就崩了：为每一种可能的智能体角色管理静态清单，会变成管理上的噩梦。

**apcore** 走的是另一条路：**基于模式的访问控制**。

---

## 高性能模式匹配 { #high-performance-pattern-matching }

apcore 的 ACL（访问控制列表）采用「首个匹配即生效」的求值逻辑，依据调用方模式与目标模式进行匹配。这样一来，你可以定义粗粒度的高层安全策略，并且随着新模块的加入自动扩展。

### 命名空间的力量 { #the-power-of-namespaces }

因为 apcore 使用**目录即 ID**，你的模块天然按命名空间组织。你可以写出这样的规则：

- `allow callers=["api.*"] targets=["orchestrator.*"]`：面向前端的 API 只能与推理层对话。
- `allow callers=["orchestrator.*"] targets=["executor.*"]`：大脑可以触发执行。
- `deny callers=["*"] targets=["admin.sensitive.*"]`：除非显式允许，任何人都不能调用管理工具。

---

## 特殊标识符：@external 与 @system { #special-identifiers-external-and-system }

为了让安全管理更简单，apcore 协议定义了两个「魔法调用方」：

1.  **`@external`**：代表来自注册表之外的一切调用（例如 CLI 工具、Web 请求或 MCP 客户端）。
2.  **`@system`**：代表框架内部的系统任务，例如周期性健康检查或后台清理。

把两者区分开，你就能实现一套**零信任 AI 策略**：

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

把这个文件加载为执行器的 ACL，规则就会生效。默认效果会拒绝未匹配的调用。[ACL 配置](https://apcore.apstack.org/guides/acl-configuration/)。

---

## 条件规则：身份与深度 { #conditional-rules-identity-depth }

有时，仅凭模块 ID 做「允许/拒绝」还不够。apcore 支持**条件 ACL 规则**，它们会读取当前的 `Context`：

- **基于角色**：根据调用方的 `identity.roles` 匹配（例如 `"finance_admin"`）。
- **身份类型**：区分 `user`、`agent` 与 `system` 调用方。
- **调用深度**：限制规则能匹配的深度。例如一条带 `max_call_depth: 5` 的允许规则，在更深的调用上不再匹配；执行器另有调用链防护来设定整体深度上限。

---

## 审计轨迹：让你的自治可被证明 { #audit-trails-prove-your-autonomy }

启用 ACL 审计投递后，ACL 决策会被记录为结构化的 **AuditEntry** 值。

该条目包含：

- **`timestamp`**：检查发生的准确时间。
- **`decision`**：允许或拒绝。
- **`matched_rule_index`**：按求值顺序标识做出决定的规则；`matched_rule` 在有描述时记录其描述。
- **`trace_id`**：可把这次决策与本次调用的其他记录关联起来。

这样，如果某个智能体被拒绝访问某个工具，安全团队可以准确看到*为什么*被拒，以及*是谁*在调用。

---

## 结语：模块调用的访问控制 { #conclusion-a-secure-sandbox-for-agents }

基于模式的 ACL 控制哪些调用方可以调用已注册的模块。对于这些模块所执行的代码，应用仍然需要提供相应的进程与资源隔离。

**下一篇：[人在回路：requires_approval 的运行时强制执行](human-in-the-loop-the-runtime-enforcement-of-requiresapproval.md)**

---

**GitHub**：[apstack/apcore](https://github.com/apstack/apcore) | **文档**：[apcore.apstack.org](https://apcore.apstack.org/)
