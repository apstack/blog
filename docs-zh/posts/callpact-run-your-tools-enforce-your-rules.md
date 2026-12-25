---
title: 'CallPact：运行你的工具，执行你的规则。'
date: 2026-10-16
slug: apexe-run-your-tools-enforce-your-rules
authors:
- apstack
categories:
- 接口与生态
tags:
- callpact
- ai-agents
- mcp
- cli
- developer-tools
- a2a
- openapi
cover: assets/images/covers/callpact-run-your-tools-enforce-your-rules.jpg
description: 用 CallPact 为已有的 CLI 工具与 HTTP API 加上带类型的输入、访问规则、审批检查与审计。
---

# CallPact：运行你的工具，执行你的规则。 { #apexe-run-your-tools-enforce-your-rules }

你的团队已经有一批好用的工具：命令行小工具、内部 CLI、运维脚本、HTTP API。它们承载着多年来关于「系统应该如何表现」的决策。

<!-- more -->


当 AI 智能体开始使用这些工具时，一系列新问题就变得具体起来：智能体可以调用哪些操作？哪些参数会改变风险？当一条命令碰到敏感路径时会发生什么？哪条记录能解释一次调用为什么被允许或被拒绝？

我们构建 **CallPact**，就是为了把这些疑问放到执行路径上。

CallPact 为已有的 CLI 工具与 HTTP API 提供受治理的执行。人可以在本地运行 CLI 命令，而协议客户端可以通过 MCP 或 A2A 访问 CLI 模块与导入的 OpenAPI 操作。这个共享层把带类型的输入、已配置的访问规则、审批检查与审计记录汇到一起。

**运行你的工具，执行你的规则。**

## 从你已经在运营的工具开始 { #start-with-the-tools-you-already-operate }

CallPact 此前的名字是 `apexe`。新安装使用 `callpact` 命令、`~/.callpact` 状态目录与 `CALLPACT_*` 配置项；已有的 `~/.apexe` 状态与旧的 shell 辅助命令名仍然可用。当对应的 `CALLPACT_*` 未设置时，仍会读取旧的 `APEXE_*` 配置项。下面的示例使用全新安装的路径。[CallPact 用户手册](https://callpact.apstack.org/user-manual/)。

采用 CallPact 的起点在工具的源码之外。

它的确定性扫描器会读取 CLI 帮助、man page 与 shell 补全，把发现的参数与选项变成 JSON Schema 与可复用的 YAML 绑定。扫描既不需要 LLM，也不需要改动 CLI 的源码。

这样就使一条已有的命令成为结构化接口的候选：调用方可以查看它声明的输入，运维人员可以审阅它的注解与策略，执行器可以在启动子进程之前校验请求。

发现还必须尊重它所运行的那台机器。一个叫 `ls` 的命令可能是 BSD 版本、GNU 版本或其他实现。CallPact 会识别这些变体，并套用经过复核的覆盖文件，补上自动发现可能漏掉的命令事实。[cli-permissions 规则库](https://github.com/apstack/cli-permissions)。

最终得到一份绑定到已安装工具与适用规则的契约。覆盖范围仍然取决于工具暴露了什么，以及哪些内容经过了复核。

## 覆盖率有三种速度，其中一种是显式的 { #coverage-has-three-speeds-and-one-of-them-is-explicit }

本地执行是一等入口。开发者或具备终端能力的智能体可以直接使用显式的 `exec`，无需启动 MCP 服务器，也无需启用 shell 集成。

先准备命令覆盖：

```bash
callpact init
callpact list --verbose
```

初始化会获取已配置的规则、检查匹配的已安装工具，并准备绑定与一份起步 ACL。在执行之前请先审阅这份策略。对于新生成的策略，本地只读操作会获得允许规则，而破坏性、触网与未知模块默认拒绝；已有的手工规则与策略默认值会被保留。

随后绑定能做什么，取决于它的语法被了解的程度。这种信任是按路由、而非按工具记录的：

| 路由状态 | 含义 | 运行方式 |
| --- | --- | --- |
| **已复核（Reviewed）** | 该路由能发出的每个选项（包括工具级全局选项）都来自经过整理的覆盖文件 | 原生 argv，或 PATH shim |
| **已扫描（Scanned）** | 该路由有绑定，但语法是推断出来的 | 仅在显式开启时可用：`callpact env --enable --scanned readonly\|all` |
| **Module JSON** | 没有原生语法，但公布了模块接口面 | 在常规检查允许时，通过 `callpact exec` 传入显式 JSON 输入 |

对于已复核的路由，原生执行是默认方式。先做一次预检：

```bash
callpact exec --dry-run -- ls -la
```

读懂结果。如果这次调用在预期策略下被允许，再单独提交执行：

```bash
callpact exec -- ls -la
```

原生执行会保留子进程的 stdout、stderr 与退出状态。当前已复核的试点只覆盖 **BSD 的 `cat`、`head` 与 `ls`**——范围刻意做得很小。仅有 GNU 扫描支持并不等于具备原生执行资格，而 `callpact exec` 只接受已复核的路由。

扫描层级正是为了填补这两者之间的空白而存在。扫描路由会先按扫描出的 schema 解析并校验调用方的 argv，然后执行**原始 argv**；它从不重建或重排命令行。语法推断不是经过复核的契约，因此对于扫描器未能标注类型的参数，路径防护的覆盖可能不完整——`readonly` 只放行只读、非破坏性、封闭世界的模块，而 `all` 适用于你确实复核过的绑定。每次扫描执行都会以 `tier: scanned` 记录审计。

按路由记录信任，也意味着一个只部分复核过的工具仍然可用。一个 `mode: merge` 覆盖文件如果完整覆盖了某条路由，这条路由就成为已复核，而它的兄弟路由仍然只能走扫描——`callpact sh --check` 会在被排除的绑定中列出它们并给出原因，`callpact list --diagnostics` 则会显示任何被覆盖文件直接丢弃的路由。

编写覆盖文件时有一点要当心：带子命令的工具可以在 `schema_version: "2.0"` 下用 `commands[]` 与 `global_flags` 声明它开放的路由。这种写法是预览特性，本版本在正式发布的 schema 之前就已接受，而后者仍固定在 `1.0`/`1.1` 并拒绝这两个字段。2.0 文件用于本地实验，不要当作可移植格式。覆盖文件未声明的路由会被丢弃，并作为扫描清单上报：声明即许可，而不是描述。

## 在你的智能体宿主里让这条路由成为必经之路 { #make-the-route-compulsory-in-your-agent-host }

Skill 只是一份文档。它告诉智能体把命令经由 `callpact exec` 转发，效果不错——但它是建议，而建议不是边界。真正决定命令能否到达 CallPact 的，是智能体宿主的执行接口。

CallPact 直接支持这个接口，而不是把它留给读者自己练习。

一步安装 shim、激活脚本与稳定的启动器：

```bash
callpact env --enable
source ~/.callpact/bin/callpact-activate.sh
callpact sh --check
```

`callpact-sh` 会随 shim 一起安装。它准备好 `PATH` 与 CallPact 环境，然后通过 `exec` 用你的真实 shell 替换自身。它不解析命令字符串、不代理输出、也不会留在进程树里，因此内建命令、管道与重定向都保持原本的语义。

在信任这一切之前，`callpact sh --check` 是你需要的就绪报告。它覆盖真实 shell、入口点、shim 清单、ACL 状态、本地环境策略、加载器变量黑名单、已复核与已扫描的路由、被排除在 shim 之外的绑定及其原因，以及 OpenCode、pi、Codex 与 Claude Code 的宿主片段。加上 `--format json` 就能在 CI 里做差异比较。

然后接入你实际使用的宿主：

```bash
callpact agent opencode          # print the configuration and the callpact-sh path
callpact agent --check opencode  # verify launcher and host readiness, no writes
callpact agent opencode --write  # merge into opencode.json atomically
```

同一条命令也支持 `pi`、`codex` 与 `claude`。`--scope project|user` 选择要写入的文件，`--mcp-only` 则生成完全不启动 shell 的部署。在依赖 `--write` 之前，有两点值得了解：它会合并进已有的 JSON，并拒绝不是合法 JSON 的文件；对 OpenCode 与 pi，当 `callpact-sh` 未安装时它会拒绝写入——这两个宿主的所有命令都经由该路径启动，因此启动器缺失时不会回退到系统 shell，而是让宿主什么都跑不起来。

这四个宿主并不是同一种集成：

| 宿主 | 集成方式 | 说明 |
| --- | --- | --- |
| OpenCode | `shell` → `callpact-sh` 的绝对路径 | 它的 shell 工具会调用 `callpact-sh -c "<command>"` |
| pi | `shellPath` → `callpact-sh` | 为嵌套 shell 导出 `CALLPACT_SHELL_DEPTH=1` |
| Codex | 登录 shell 的 `PATH` 激活 | 不接受把 `callpact-sh` 作为它的 shell；zsh 激活现在覆盖 `.zprofile`，因此非交互式登录 shell 也能解析 shim |
| Claude Code | `PreToolUse` 钩子，或启动时的 `PATH` | 拒绝把 `callpact-sh` 作为 `SHELL`/`CLAUDE_CODE_SHELL`；简单的外部命令会被重写为 `callpact sh -c '<command>'` |

对 Claude Code，钩子只需一条命令：

```bash
callpact hook claude
```

它会通过 `updatedInput` 重写简单的外部命令，而放过内建命令、管道、重定向与复合命令——一次性的 `callpact sh -c` 无法保留它们的语义，所以这些仍然依赖已安装的 PATH shim。`--persistent` 模式会把每次 Bash 调用都路由到一个分离的受治理会话，使 `cd`、变量、函数与别名在多次调用之间保持；该模式是实验性的，带有空闲超时与显式停止。

请优先使用钩子或 shell 路径，而不是 Skill。对于两种方式都无法配置的宿主，保留[共享的 Agent Skill](https://github.com/apstack/callpact/blob/main/docs/agent-skill.md)——它是兜底方案，而不是强制执行机制。

## 选择适合消费方的接口 { #choose-the-interface-that-fits-the-consumer }

同一个项目可以支持多种使用其工具的方式：

| 消费方 | CallPact 入口 |
| --- | --- |
| 开发者或具备终端能力的智能体 | 本地 `exec`，使用原生 argv 或模块 JSON |
| 会选择 shell 的智能体宿主 | `callpact-sh`，由 `callpact agent` 配置 |
| 带 pre-tool 钩子的智能体宿主 | `callpact hook claude` |
| 已有的 shell 工作流 | 可选的 `env` PATH shim，用于合格的外部命令 |
| 无法配置的宿主 | Agent Skill 加显式 `callpact exec` |
| MCP 客户端 | `serve`，带 CLI 模块与可选的 OpenAPI 导入 |
| A2A 客户端 | `a2a`，使用同样的模块来源 |

对 shell 工作流，在审阅绑定与策略之后再安装并激活合格的 PATH shim：

```bash
callpact env --enable
callpact env --check
```

shim 让受支持的外部命令保留熟悉的名称，同时进入本地治理路径。合格性始终是显式的：内建命令、别名、绝对路径与未被覆盖的命令都可能绕过 PATH shim。

对 MCP 客户端，从你复核过的 ACL 开始：

```bash
callpact serve --acl ~/.callpact/acl.yaml
```

对 A2A：

```bash
callpact a2a --acl ~/.callpact/acl.yaml
```

服务器要求身份认证（拒绝 `--auth none`）、显式 `--acl` 与持久化 fail-closed 审计接收器。在 CallPact `0.19.0`（基于 APCore `0.35.0` 与 APCore Kit `0.3.0`）中，MCP Explorer 路由要求与 `/mcp` 相同的凭据。本地执行使用调用方 `local`，并在存在时加载默认 ACL；若没有加载 ACL，访问控制就不生效。传输层身份认证与操作授权仍然是彼此独立的配置事项。

## 纳入已有的 HTTP API { #include-existing-http-apis }

CallPact 还可以在 MCP 或 A2A 服务器启动时，从 OpenAPI 3.0 或 3.1 的 JSON/YAML 文档中导入操作。这些操作与 CLI 模块并列，共享 schema 校验、已配置的 ACL、过滤器与审计。

对你自己的规范、API 源与复核过的策略：

```bash
callpact serve --openapi ./openapi.yaml \
  --openapi-base-url https://api.example.com \
  --acl ./acl.yaml
```

初始的代理接口面支持路径参数、GET/DELETE/HEAD/OPTIONS/TRACE 的查询参数、POST/PUT/PATCH 的 JSON 请求体，以及 JSON 响应。多部分上传、按输入区分的 header/cookie 参数与非 JSON 响应不在该接口面内。拉取规范所用凭证、上游 API 凭证与入站客户端凭证三者保持分离。

这是服务器端功能。本地 `exec`、PATH shim 与 `callpact-sh` 执行的是 CLI 命令。远端 API 仍然为自己的数据授权负责。[OpenAPI 指南](https://github.com/apstack/callpact/blob/main/docs/openapi.md) 里有一个使用临时本地 API 的可运行示例。

## 让执行决策有具体的依据 { #give-execution-decisions-a-concrete-basis }

受治理的 CLI 调用上有多项控制协同工作：

- **schema 校验**检查已声明的输入类型与约束。
- **已配置的 ACL**决定哪些调用方可以调用哪些模块。
- **审批检查**在要求来自升级型参数时，会按实际发送的参数计算。原生本地执行、PATH shim 与 `callpact sh` 会在控制终端上提示，并对非交互调用给出补救提示后拒绝，而不是挂起。MCP 的交互式审批需显式开启，且需要兼容的客户端。A2A 没有交互式审批传输；审批存储支持需要库层面集成。
- **路径检查**把 schema 标注过的文件系统参数对照系统与凭证边界进行解析。
- **进程控制**直接使用 argv，不评估 shell 命令字符串，并强制超时；捕获的输出有长度上限。在 APCore `0.35.0` 上，可编辑中间件链被替换为第 8 步的 `HealthOnlyCircuitBreaker` `AdmissionGuard` 与受治理审计接收器；失败的命令绝不会自动重新分发（即使带有 `idempotent` 注解），因为子进程可能已经启动。旧参数 `--no-retry` 与 `--no-log-arguments` 仅作兼容空操作保留——CallPact 不再记录任何参数或输出载荷。
- **环境策略**随入口点而变。捕获式执行（MCP、A2A 与模块 JSON）会清空环境并只透传一份很小的白名单，因此 CallPact 自身环境里的密钥不会泄漏给被包裹的工具。本地 `exec`、PATH shim 与 `callpact sh` 继承调用方的环境，让读取 `GH_TOKEN`、`AWS_PROFILE`、`KUBECONFIG`、`SSH_AUTH_SOCK` 的凭证辅助程序继续可用，同时动态加载器变量（`LD_PRELOAD`、`LD_LIBRARY_PATH`、`DYLD_*`）会在子进程启动前被移除。这种继承是一个信任决策，而不是一处缺口：本地执行的工具可以使用你的凭证。
- **审计记录**直接来自受治理的审计接收器（取代了早期的 `FailureLogMiddleware`），捕获执行、拒绝与 ACL 决策，但不在审计轨迹或追踪输出中保存参数值或审批令牌凭据，并标明所使用的执行层级。

这些控制的覆盖范围是明确界定的。CallPact **不是操作系统沙箱**：被允许的进程以宿主进程的权限运行。管道的重定向由调用方的 shell 掌握，基于 schema 的路径检查只覆盖已声明的路径参数，而不是进程可能访问的每一个文件。启动器会改变命令查找顺序——`callpact sh --locked` 把 `PATH` 收窄到 shim 目录与显式 `--allow-path` 条目，但绝对路径、内建命令、函数与 `sudo` 仍然在它之外运行。扫描层级只校验 argv，并不会把推断出的语法变成复核过的契约。请在工作负载需要的账户、容器、虚拟机或操作系统隔离边界内使用 CallPact；[威胁模型](https://github.com/apstack/callpact/blob/main/docs/threat-model.md) 说明了这条边界。

## 让契约在工具变化时依然有用 { #keep-the-contract-useful-as-tools-change }

一次 CLI 升级可能改变智能体所依赖的接口。`callpact verify` 会把最新的帮助、man page 与补全信息，和记录下来的「覆盖前」来源基线做比较，而不替换现有绑定。

```bash
callpact verify --report ./drift-report.json
```

可选的显式行为用例会测试具体的调用。记录下来的证据绑定到绑定、二进制与用例的摘要；输入一旦变化或缺失，已获得的置信度就失效。该证据只覆盖被测试的那些用例。[验证指南](https://github.com/apstack/callpact/blob/main/docs/verification.md) 说明了准入规则，以及这些用例所使用的、独立的操作系统隔离。

覆盖率同样值得审计，因为一个收窄的覆盖文件可能悄悄丢掉一条路由：

```bash
callpact list --diagnostics
```

这份报告会列出每个覆盖文件从声明面中漏掉的路由——它们不可执行、不对外公布，也无法通过放宽扫描策略恢复——并且在加载了策略时，列出没有匹配到磁盘上任何模块的 ACL 授权。这些授权通常是合并产生的假象：运维人员在 `acl.yaml` 里读到一条权限，却没有任何东西能用得上它。

## 试一条你能检查的工作流 { #try-one-workflow-you-can-inspect }

挑一个你信任的已安装 CLI 和一个小任务。初始化覆盖、审阅它的绑定与策略、查看一次预检，再检查生成的审计记录。然后让某个智能体宿主无法绕过它，并在该智能体内部跑同一个任务。

CallPact 用 Rust 编写，采用 Apache-2.0 许可证。可以从[仓库](https://github.com/apstack/callpact)开始，选择[预编译二进制](https://github.com/apstack/callpact/releases)或源码安装，然后按[快速上手](https://github.com/apstack/callpact/blob/main/docs/quickstart.md)与[shell 集成指南](https://github.com/apstack/callpact/blob/main/docs/agent-shell.md)操作。

我们很想听听你想把哪个 CLI 或 API 纳入受治理的智能体工作流——以及你希望能解释清楚哪一个执行决策。
