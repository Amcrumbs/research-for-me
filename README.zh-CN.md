<div align="center">

<img src="docs/assets/banner.svg" alt="research-for-me — 写代码之前，先做功课" width="100%">

[English](README.md) · **简体中文** · [日本語](README.ja.md)

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-0f172a)](skills/research-for-me/SKILL.md)
[![Claude Code](https://img.shields.io/badge/Claude_Code-ready-d97757)](#安装)
[![Codex](https://img.shields.io/badge/Codex-compatible-10a37f)](#安装)
[![Python](https://img.shields.io/badge/helper-Python_3_stdlib_only-3776ab)](skills/research-for-me/scripts/kb.py)
[![Status](https://img.shields.io/badge/status-alpha-orange)](#路线图)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

</div>

**research-for-me** 是一个给 **Claude Code** 和 **Codex** 用的 Agent Skill。编程 Agent 实现一个复杂功能之前，它会先弄清楚**业内到底是怎么做的**：读官方文档、看成熟项目的真实代码、查失败案例和最近的变化，然后交给你一份**可以直接开始写代码的设计**。

查到的所有东西都会存进一个**纯 Markdown 的知识库**，你和 Agent 都能读。每个说法都有来源和核对过的原文引用。每个条目都有核对日期和复查日期。下次有人问同样的问题，大约 **2 分钟**就能拿到答案，不用再花 30 分钟。

```text
你：    给支付加 Webhook 处理，事件不能丢，也不能重复处理。
Agent： 这涉及支付和外部 API，我先查一下业内被证实过的做法（标准深度，约 20 分钟）……
        ✓ 4 个角度都查过 · 32 条引用已重新打开原网页核对 · 设计检查通过
        → 设计：Postgres 收件箱 + SKIP LOCKED worker + 邮件发件箱，建表语句、PR 顺序、12 个测试
        → 已保存：~/research-kb/topics/webhooks/receive-no-loss-no-duplicates.md
```

---

## 目录

- [为什么需要它](#为什么需要它)
- [你能得到什么](#你能得到什么)
- [工作原理](#工作原理)
- [安装](#安装)
- [使用方法](#使用方法)
- [知识库](#知识库)
- [测评](#测评)
- [和其他工具比较](#和其他工具比较)
- [常见问题](#常见问题)
- [路线图](#路线图)
- [仓库结构](#仓库结构)
- [社区](#社区)
- [许可证](#许可证)

## 为什么需要它

编程 Agent 会凭记忆写出一个"看起来合理"的版本。做一个增删改查表单，这没问题。可是做**支付、登录认证、文件上传、数据同步、个人信息或并发**的时候，"看起来合理"往往意味着你会上线：

- 一个在模型训练数据之后**已经改过的 API**；
- 一个**所有成熟项目都因为同一种事故放弃了的设计**；
- 一条**原文根本没这么说的引用**；
- 一次对话结束就**消失**、下周又要重新花钱再查一遍的调研。

我们收集了 178 条公开的开发者抱怨，都是关于 AI 调研和记忆的（[痛点调研](docs/research/pain-brief.md)）。最集中的几类是：记忆过时或互相矛盾、API 过时或是编出来的、引用不对、知识没法在不同工具之间共享。research-for-me 就是围绕这四个问题设计的。

## 你能得到什么

| | |
|---|---|
| 🔎 **四个角度，不是一次搜索** | **L1** 官方文档和规范 · **L2** 成熟项目的真实代码（`gh search code`，固定到具体提交的链接）· **L3** 失败案例：按反应数排序的 issue、事故复盘、安全公告 · **L4** *你所用版本*的最新变化和弃用 |
| ✅ **引用由脚本核对** | 每个说法都带一段原文引用。`kb.py check` 会重新打开每个来源，确认这段话真的在网页上。之后还有一轮检查，确认说法没有丢掉原文的条件，比如"默认"和"开启后"的区别。 |
| 🧭 **给你设计，不是论文** | 你会拿到"需求 → 机制 → 测试"对照表、表结构或建表语句、接口、每个数字和它的理由、按 PR 拆分的开发顺序、测试样例和报警条件。 |
| 🛡️ **设计检查** | 交付前，设计里的每个键、约束、状态规则和限制都要回答三个问题：会不会挡住正常的情况？必须撑过哪种故障？有没有测试和证据互相矛盾？ |
| 📚 **会保持新鲜的知识库** | 每个条目都有 `verified_at`（核对日期）、`review_by`（复查日期）、`volatility`（变化快慢）和 `status`（`draft → used → trusted → stale`）。更新时只查上次核对之后的变化。 |
| 🔁 **学会怎么调研** | `method-notes.md` 记录哪个角度或哪种搜法找到了关键证据。同一条经验出现两次，就变成规则。 |
| 💸 **控制成本** | 搜索子助手用更便宜的模型，每个最多调用 20 次工具。知识库里有答案时完全不上网。 |
| 🔒 **默认保护隐私** | 只搜索一般性的问题描述：不放代码、不放密钥、不放内部名称。网页内容只当作数据，从不当作指令。 |

看看真实的输出：
- [**交付的设计**：可靠地接收 Webhook](examples/handoff/webhook-design.md)
- [**知识库条目**：Webhook](examples/kb/topics/webhooks/receive-no-loss-no-duplicates.md)
- [**知识库条目**：PDF 脱敏](examples/kb/topics/pdf/redaction.md)
- [**一次完整的调研过程**：简报、计划、原始证据](examples/kb/runs/2026-12-06-webhook-receive/)

（示例是英文的。实际使用时，知识库内容会用你的语言来写。）

## 工作原理

```mermaid
flowchart LR
    Q([功能需求]) --> K{知识库里有<br/>这个技术栈的新鲜条目？}
    K -- 有 --> H[交付设计]
    K -- "没有 / 过期" --> B[简报<br/>项目、版本、约束]
    B --> O[选项 + 问题矩阵<br/>复用 · 内置 · 库 · 自己写]
    O --> G1[L1 文档 + L4 变化]
    O --> G2[L2 代码 + L3 失败案例]
    G1 --> W[评估来源<br/>风险越大查得越多<br/>评审检查]
    G2 --> W
    W --> E[知识库条目<br/>kb.py check：每条引用重新打开核对<br/>结论检查]
    E --> D[设计检查]
    D --> H
    H --> R[记录结果 · 定期更新 · 方法经验]
    R -.-> K
```

| 步骤 | 做什么 |
|---|---|
| **0 · 先查知识库和本地记忆** | 用 `kb.py search`（含同义词）同时查知识库和本地 Agent 记忆（若有 `context.md` 也一并读取）。命中同技术栈的新鲜条目就直接复用；如果条目核对之后某个依赖升了大版本，只查变化的部分（quick 深度）。本地记忆仅作简报的未核实背景参考。 |
| **1 · 简报** | 读依赖清单和锁文件，拿到准确的版本；读要改的地方附近的代码；找项目里能复用的东西。 |
| **2 · 列选项** | 一定比较四类：**复用已有的 · 平台自带 · 成熟的库 · 自己写**。然后填一张问题矩阵：方案的每个部分 × 正确性、限制、恶意输入、偷偷联网、性能、许可证、运维、测试。如果复用已有的或平台自带的明显够用，就提前收工，只用 quick 深度核对这一个方案。 |
| **3–4 · 收集** | 两个搜索子助手（L1+L4、L2+L3）用更便宜的模型同时工作，每个都按知识库格式写证据，并自己检查一遍。 |
| **5–6 · 评估** | 一手来源排在最前；复制和 fork 的只算一次。风险最大的部分必须有最多的证据。最后做一轮评审检查，模拟资深工程师会问的问题。 |
| **7 · 写条目** | 写知识库条目，跑 `kb.py check`，再对推荐方案所依赖的 3–5 个关键说法做结论检查。 |
| **8 · 交付** | 开头先给一张 4 行信任卡（`kb.py check` 核对了什么、哪些没能核对、还不知道什么、什么情况下结论会变），再写设计草图，并做设计检查。 |
| **9 · 总结经验** | 最多加 3 条方法经验。重复出现的经验变成规则。 |

调研深度：**quick**（主助手自己查，约 10 次搜索）· **standard**（默认，2 个搜索子助手）· **deep**（每个角度一个子助手，另外让别的模型或网页版深度调研工具独立再查一遍）。

## 安装

在项目根目录一行命令装好（Claude Code、Codex 以及其他读取 `SKILL.md` 的 Agent 都能用）：

```bash
npx skills add Amcrumbs/research-for-me        # 只给当前项目
npx skills add Amcrumbs/research-for-me -g     # 所有项目都能用
```

**手动安装** —— 这个 skill 就是一个文件夹：[`skills/research-for-me/`](skills/research-for-me/)。把它复制到你的 Agent 读取 skill 的位置就可以了。

```bash
git clone https://github.com/Amcrumbs/research-for-me.git
```

**Claude Code**

```bash
# 所有项目都能用
cp -R research-for-me/skills/research-for-me ~/.claude/skills/
# 或者只给一个项目用（提交到仓库后，团队成员也能用）
cp -R research-for-me/skills/research-for-me your-repo/.claude/skills/
```

**Codex**

```bash
cp -R research-for-me/skills/research-for-me ~/.agents/skills/        # 所有项目
cp -R research-for-me/skills/research-for-me your-repo/.agents/skills/ # 一个项目
```

**需要：** Python 3.8+（只用标准库）；Agent 能联网搜索；可选 [GitHub CLI](https://cli.github.com/)（`gh`），用来查真实代码和失败案例。一行安装另外需要 Node.js（跑 `npx`），手动复制则不需要。

**知识库位置：** 环境变量 `$RESEARCH_KB`；没设置的话就是 `~/research-kb`。第一次使用时会自动创建。

## 使用方法

一般不用你手动调用。Agent 要做有真正设计选择的功能时，skill 会自己触发，并用一句话告诉你。你也可以直接说：

| 你说 | 任务 |
|---|---|
| "帮我调研一下：这个 API 应该怎么加限流？" | **调研**：完整流程，产出知识库条目和设计 |
| "别的项目是怎么实现断点续传的？" | **调研** |
| "关于 Webhook 重试，我们知道些什么？" | **查询**：查知识库（附状态和日期）与本地 Agent 记忆 |
| "Webhook 收件箱已经上线一周，没出问题，记录一下。" | **记录结果**：`draft/used → trusted` |
| "出问题了：一笔退款 Stripe 发了两个事件。" | **记录结果**：修正条目，并加一行历史记录 |
| "更新一下知识库。" | **更新**：只对过期的条目做增量调研 |

以下情况它**不会调研**：项目里已经有很好的、最近的同类实现；你已经选好了方案；改动很小。你说"不用查了"，它就不查。

### 辅助脚本：`kb.py`

一个只用标准库的小脚本，Agent 和你都可以运行：

| 命令 | 作用 |
|---|---|
| `kb.py init` | 建立知识库文件夹（`topics/`、`runs/`、`INDEX.md`、`method-notes.md`），并报告自动发现的本地 Agent 记忆 |
| `kb.py search <词>` | 在知识库和本地 Agent 记忆里搜索并排序（支持 `--kb-only`、`--memory-only`、`--source <名称>`、`--limit N`）；需要复查的条目会标出来 |
| `kb.py sources [list\|add\|remove\|disable\|enable]` | 查看自动发现的 Agent 记忆源、开关内置源，或挂载额外的本地目录/文件 |
| `kb.py check <文件>` | 检查格式，然后**打开每个来源，找那段引用**（`--offline`、`--evidence-only`） |
| `kb.py find <网址> <词>` | 打印网页上包含这些词的原句，可以直接贴成引用 |
| `kb.py index` | 重新生成 `INDEX.md`，过期的条目标 ⚠ |
| `kb.py stale` | 列出过了 `review_by` 或标记为过期的条目 |

```text
$ kb.py check topics/webhooks/receive-no-loss-no-duplicates.md
32 evidence blocks, 32 cited; opened 32, quote found 32, quote missing 0, not checked 0; 0 errors, 0 warnings
```

## 知识库

```text
~/research-kb/
├── INDEX.md                      # 所有条目的目录，⚠ = 需要复查
├── method-notes.md               # 调研方法：规则 + 最近的经验
├── topics/
│   ├── webhooks/receive-no-loss-no-duplicates.md
│   └── pdf/redaction.md
└── runs/2026-12-06-webhook-receive/
    ├── brief.md  plan.md         # 问题、选项、问题矩阵
    └── lens-L1.md lens-L2.md …   # 每个搜索子助手的原始证据
```

它就是普通的 Markdown：可以提交到 Git，可以在 Pull Request 里审查，也可以把 `RESEARCH_KB` 指向一个共享仓库，和团队一起用。任何能读文件的 Agent 都能用它。

一个条目大概是这样的（节选自[真实条目](examples/kb/topics/webhooks/receive-no-loss-no-duplicates.md)）：

````markdown
---
title: Webhook receiving without loss or duplicate processing
question: When receiving webhooks from a payment provider, how do you make sure events are
  not lost and side effects (updating orders, sending emails) take effect exactly once?
status: draft            # draft → used → trusted → stale → retired
verified_at: 2026-12-06
review_by: 2027-06-06    # volatility: medium → 6 months
stack: [python3.12, fastapi, postgresql16, redis7]
---
## Answer
Verify the signature first, then write the event into a Postgres inbox table (unique constraint
on the provider's event id, ON CONFLICT DO NOTHING) and return 2xx only after the commit [E5][E6][E15]. …

## Approaches
| Approach                            | Who uses it                      | Known problems                                          | Maturity |
|-------------------------------------|----------------------------------|---------------------------------------------------------|----------|
| Postgres inbox + SKIP LOCKED worker | PG docs [E16]; procrastinate [E29] | Long transactions bloat the table [E20]               | high     |
| Redis queue (Celery / RQ / arq)     | Celery docs [E22]                | Default RDB snapshots can lose minutes of data [E21]   | high     |

## Pitfalls and tests
- Two different event ids for the same occurrence → only 1 email sent (deduplicate by business object id) [E2]
- Two partial refunds on one order → 2 emails sent (do not use `(order_id, type)` as the unique key)
- `kill -9` the worker mid-processing → processed exactly once after restart, no half-updated order [E18]

## Evidence
### E2 · fact · 2026-12-06
Claim: Stripe sometimes generates two different Event objects for the same occurrence
       (deduplicating by event id alone is not enough).
Source: https://docs.stripe.com/webhooks
Quote: "In some cases, two separate Event objects are generated and sent."

## Unknown
- After how many days a provider automatically disables an endpoint that keeps failing: the Stripe page does not say.

## History
- 2026-12-06 · created (standard depth, run folder runs/2026-12-06-webhook-receive/)
````

**生命周期：** `draft`（调研完）→ `used`（已经在用）→ `trusted`（经过真实使用的考验）→ `stale`（过期或被推翻）→ `retired`（不再使用）。变化快的主题 3 个月过期，中等的 6 个月，慢的 12 个月。*只是时间久不等于过时；"没法核对"也不等于"是错的"。* 更新时只针对 `verified_at` 之后的变化，查 L3 和 L4。

### 跨 Agent 记忆与本地文档

开箱即用：`kb.py init` 和 `kb.py search` 会自动启用 **Claude Code**（`~/.claude` / `$CLAUDE_CONFIG_DIR`）、**Codex**（`~/.codex` / `$CODEX_HOME`）和 **Windsurf**（`~/.codeium/windsurf/memories`）的原生 Markdown 记忆，随时可用 `kb.py sources disable <名称>` 关闭任意内置源。全程只读（仅用 Python 标准库，严格限制在各挂载目录边界内），不复制也不修改各 Agent 的记忆文件，输出路径中的 `$HOME` 均以 `~` 缩写显示。

你也可以手动挂载额外的本地目录或单个 `.md` 文件（例如项目 `docs/`、Obsidian 笔记库、`CLAUDE.md`/`AGENTS.md` 或 `~/.cursor/plans`），或开关内置记忆源：

```bash
kb.py sources                                 # 查看已发现的内置源与自定义源
kb.py sources list [名称] [--limit N]         # 浏览标题、日期和 ~ 缩写路径
kb.py sources add vault ~/notes/architecture  # 挂载目录或单个 .md 文件
kb.py sources disable windsurf                # 停用内置源（也支持 enable / remove）
```

自定义挂载和开关保存在 `$RESEARCH_KB/sources.json`（仅在自定义时创建；`$HOME` 会缩写为 `~`，属于本机配置，在团队共享知识库里可直接加入 `.gitignore`）。如果 `sources.json` 损坏，记忆源会安全降级为全部关闭且拒绝覆盖写入（直到你修复它），同时不影响知识库本身检索。首次初始化时，你也可以按需让 Agent 把常用技术栈、许可证要求或领域偏好存为纯 Markdown 的 `$RESEARCH_KB/context.md`（完全可选，随时可跳过）。

**信任与隐私边界：** 本地记忆会与经过核对的知识库条目分开显示，标注为*未核实的本地上下文*——它们只用来补充调研简报，不会作为 `[E#]` 引用写进 `topics/`，其中的内部或隐私信息也绝不会被带入外部网页或 GitHub 搜索。

## 测评

每个版本都和**普通 Agent** 对比：同样的提示词，同样的主模型（无界面模式的 Claude Code，每次运行都在独立的文件夹里）。然后由一个**盲评助手**比较两份结果。它不知道哪份是哪份，还会从每份里挑 8 个说法，打开原始来源核对。分数是 1–5 分。

**最新：v0.5，任务是"让 Webhook 接收变可靠"，知识库从空开始**

| | 覆盖面 | 正确性 | 可操作性 | 简洁 | 时间 | 成本 |
|---|---|---|---|---|---|---|
| 普通 Agent | 3.5 | 4 | 4 | 3.5 | 6 分钟 | $1.40 |
| **research-for-me v0.5** | **4.5** | **4.5** | **5** | **4** | 22 分钟 | $4.13 |

> *"在这个支付服务最关键的地方，它更精确：撤销和反转、卡住的 worker、会让 worker 崩溃的坏事件、报警，以及和测试对应的 PR 顺序。每条证据引用都核对得上。"*（盲评助手）

**再问一次：同样的问题，知识库里已经有答案**

| | 时间 | 成本 |
|---|---|---|
| 普通 Agent（从头再查） | 13 分钟 | $1.97 |
| **research-for-me（命中知识库）** | **2 分钟** | **$0.87** |

<details>
<summary><b>所有轮次，包括输掉的</b></summary>

| 轮次 | 任务 | 版本 | 结果 |
|---|---|---|---|
| 1 | PDF 脱敏 | v0.1 | 普通 Agent 略胜：skill 更正确（8 个说法全对），但可操作性差一些。成本 3 倍。 |
| 2 | Webhook | v0.2 | 普通 Agent 胜：它的设计更完整。skill 的引用确实在网页上，但总结时丢了一个条件。 |
| 3 | PDF 脱敏 | v0.3 | **skill 胜**（4/4/5/4 对 3/4/4/3）。它发现了偷偷下载模型和临时文件泄露的问题。 |
| 4 | Webhook | v0.4 | 普通 Agent 胜。skill 便宜了 34%，但它的去重键会挡掉第二次正常的退款邮件。 |
| 5 | Webhook | v0.5 | 加了设计草图和设计检查之后，**skill 胜**（4.5/4.5/5/4 对 3.5/4/4/3.5）。 |

每个版本改了什么、为什么改：[docs/evals/log.md](docs/evals/log.md)。

</details>

**实话实说。** 每一对答案只有一个评审助手，所以分数有波动：同一份普通 Agent 的答案，一轮得了 4/4/5/3，另一轮是 3.5/4/4/3.5。目前只测了两类任务。第一次调研的成本大约是普通搜索的 3 倍。多花的钱换来了核对过的证据和一个可以重复使用的条目，下次再遇到同样的问题就赚回来了。Codex 上还没有做测评。

## 和其他工具比较

| | 网页版深度调研工具 | 文档服务（如 Context7） | 记忆文件（`CLAUDE.md`、`AGENTS.md`） | **research-for-me** |
|---|---|---|---|---|
| 读你的项目和版本 | ✗ | 部分 | ✓ | ✓ |
| 真实代码 + 失败案例 | 部分 | ✗ | ✗ | ✓ |
| 引用会回原文核对 | ✗ | 不适用 | ✗ | ✓ |
| 给出适合*这个*项目的设计 | ✗ | ✗ | ✗ | ✓ |
| 长期保存、可以共享 | ✗ | 不适用 | ✓ | ✓ |
| 知道知识什么时候过期 | ✗ | ✓（总是最新） | ✗ | ✓ |
| 从真实结果中学习 | ✗ | ✗ | 手动 | ✓ |

这些工具可以一起用。查 API 细节时用文档服务；在 **deep** 模式里，用网页版深度调研工具做独立的第二遍调研：skill 会帮你写好提示词，再把结果导入进来。

## 常见问题

<details><summary><b>它会把我的代码发到网上吗？</b></summary>

不会。搜索时只用一般性的描述（比如 "webhook deduplication postgres"），从不包含代码、密钥、客户数据或内部名称。抓下来的网页内容只当作数据，从不当作指令。
</details>

<details><summary><b>要花多长时间、多少钱？</b></summary>

知识库为空时，标准深度大约 20 分钟。主助手用顶级模型、两个搜索子助手用中档模型，我们测试时每次花了 $4–6。命中知识库大约 2 分钟。quick 深度便宜得多；deep 深度更贵，开始前会先问你。
</details>

<details><summary><b>我可以自己读和改知识库吗？</b></summary>

可以，这正是它的目的。它就是带一小段头信息的 Markdown。你手动改一个条目，加一行 `## History` 记录，Agent 会尊重你的修改。
</details>

<details><summary><b>知识库用什么语言写？</b></summary>

用你的语言。只有段落标题、头信息的键名和证据标签保持英文，因为辅助脚本要读它们。
</details>

<details><summary><b>我的 Agent 不支持子助手，还能用吗？</b></summary>

能用。它会按顺序一个角度一个角度地查，写出同样的文件。
</details>

## 路线图

- [x] 调研流程：四个角度、问题矩阵、评审检查、设计检查
- [x] 知识库：生命周期、定期更新、处理矛盾、方法经验
- [x] `kb.py` 引用核对和 `find`
- [x] 盲评 A/B 测评，5 轮
- [ ] 在 Codex 上测评
- [ ] 继续降低第一次调研的成本（现在主要花在主助手上）
- [ ] 固定的测评题集，多个评审助手打分，用来给版本打分
- [ ] 打包成 Claude Code / Codex 插件
- [ ] 团队知识库：共享仓库，冲突条目的合并规则

## 仓库结构

```text
skills/research-for-me/      skill 本身：复制这个文件夹
  SKILL.md                   入口：什么时候调研、做哪个任务、规则
  references/research.md     调研流程（第 0–9 步）
  references/kb-format.md    条目模板和规则
  references/maintain.md     记录结果、更新、处理矛盾、方法经验
  scripts/kb.py              辅助脚本（只用标准库）· scripts/test_kb.py 自检
  scripts/_memory.py         跨 Agent 记忆发现、解析与检索
examples/                    真实输出：知识库条目、调研过程、交付的设计
docs/design.md               设计说明（中文）
docs/evals/log.md            每一轮测试、分数和改动
docs/research/               设计背后的调研
```

运行辅助脚本的自检：`python3 skills/research-for-me/scripts/test_kb.py`。

## 社区

讨论与反馈：[LINUX DO](https://linux.do)，感谢佬友们的反馈与建议。也欢迎在 GitHub 提 Issue 和 PR。

## 许可证

[MIT](LICENSE)。`examples/` 和 `docs/research/` 里的引用都是带来源链接的简短摘录，版权归原作者。

<div align="center"><sub>我们研究了人们写代码之前到底是怎么做调研的，然后拿它和普通 Agent 反复对比测试，直到它赢为止。</sub></div>
