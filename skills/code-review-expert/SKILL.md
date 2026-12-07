---
name: code-review-expert
description: Engineer-grade review of current git changes with P0-P3 severity: SOLID/architecture smells, security & reliability risks, error-handling/boundary bugs, and removal candidates. Use when the user wants 代码审查/安全审查/架构审查/找可以删的旧代码/上线前风险检查/迁移后新旧对照审查 (e.g. 旧版 vs COLA 新版), or says 审一下这版改动. 与 `code-review` 分工：`code-review` 做「规范 vs 需求」双轴审查，本 skill 做「工程质量 + 风险 + 可删除代码」，同一需求只选一个。
---

# Code Review Expert

## Overview

对当前 git 变更做结构化审查，输出按严重级别分级的发现清单。**默认只审不改**：只出报告，不动代码、不 git add、不 commit；只有用户明确说"修复"时才动代码，且修复后仍由用户自己决定提交。

与已有 `code-review` skill 的分工：

| 场景 | 用哪个 |
|---|---|
| 这版实现在多大程度上符合需求/issue | `code-review`（Spec 轴） |
| 代码是否符合本仓库规范 | `code-review`（Standards 轴） |
| 有没有安全漏洞、架构变坏、能删的遗留代码 | **本 skill** |
| 迁移前后新旧实现对账、找"该删没删" | **本 skill** |

## Severity Levels

| 级别 | 名称 | 含义 | 动作 |
|---|---|---|---|
| **P0** | Critical | 安全漏洞、数据丢失风险、明确的正确性 bug | 必须阻断合并 |
| **P1** | High | 逻辑错误、明显 SOLID 违背、性能回退 | 合并前应修 |
| **P2** | Medium | 代码坏味道、可维护性问题、轻微 SOLID 违背 | 本 PR 修或建后续项 |
| **P3** | Low | 风格、命名、小建议 | 可选 |

## Workflow

### 1) 圈定范围

- `git status -sb`、`git diff --stat`、`git diff` 确定改动面；需要时用 `rg` 找相关模块、调用方与契约。
- 识别入口点、归属边界、关键路径（认证、数据写入、外部调用、定时任务）。
- 边界情况：
  - **无改动**：告知用户，并询问是审暂存区还是指定 commit 区间。
  - **大 diff（>500 行）**：先按文件汇总，再按模块/功能分批审，不要一口气全铺。
  - **混合关注点**：按功能分组，不要按文件顺序罗列。

### 2) SOLID 与架构气味

读取 `<本 skill 目录>/references/solid-checklist.md`，重点看：

- **SRP**：一个类/模块承担不相关职责（Controller 里写业务、Service 里拼 SQL、Entity 兼做 DTO）。
- **OCP**：每加一种类型就改 switch/if 链，而不是扩展点。
- **LSP**：子类打破父类契约、靠 instanceof 分支兜底。
- **ISP**：宽接口带一堆空实现。
- **DIP**：高层逻辑直接 new 低层实现，绕过接口/注入。

**COLA/分层专项**（迁移审查必查）：domain 是否反向依赖 infrastructure；client 模块是否混入实现代码；entry 层是否承载业务；跨 context 是否直接调对方 infrastructure。

提出重构建议时说明"为什么内聚/耦合变好"，并给最小、可增量落地的拆分方案；非平凡重构给分步计划，不要建议大重写。

### 3) 可删除代码与收敛计划

读取 `<本 skill 目录>/references/removal-plan.md`。重点找：未被引用的类/方法/配置、注释掉的整段代码、新旧两套并存的旧实现、废弃路由/Feign client/旧 mapper、没有代码消费的配置 key。

- 区分 **现在可安全删** 与 **切换/观察期后再删**，给出验证手段（调用方 grep、灰度开关、上线观察窗口）。
- 遵守用户既有规则：**只删用户明确点名的文件**；未点名的遗留/死代码先列建议清单让用户确认，不擅自删。

### 4) 安全与可靠性

读取 `<本 skill 目录>/references/security-checklist.md`。检查注入（SQL/命令/模板）、XSS/SSRF/路径穿越、越权与租户隔离缺失、密钥/口令泄露到日志或配置、无界循环/无上限查询、不安全反序列化、竞态（check-then-act、TOCTOU、缺锁/缺唯一约束）。同时说明**可利用性**和**影响面**。

### 5) 代码质量

读取 `<本 skill 目录>/references/code-quality-checklist.md`。检查异常吞掉/过宽 catch、N+1 查询、热路径重计算、无界内存、空值与边界（空集合、数值边界、off-by-one），以及会导致"静默失败"的问题。

### 6) Java / Spring 高频映射

把上面的清单落到这类代码上时，优先查这些具体形态：

| 问题 | 典型形态 |
|---|---|
| SQL 注入 | MyBatis `${}` 拼接用户输入（应为 `#{}`）、`Statement` 拼接 |
| 异常吞噬 | `catch (Exception e) { log.error(...) }` 后继续返回成功/默认值 |
| 事务失效 | `@Transactional` 同类自调用、异常被 catch 后不抛、事务方法非 public |
| N+1 | 循环里调 mapper/Feign；应改批量查询或 join |
| 无界查询 | 列表接口无分页/无上限，导出全表进内存 |
| 竞态 | 先查后插无唯一约束、库存/状态流转无锁或乐观版本 |
| 外部调用 | Feign/HTTP 无超时、无降级、无重试上限 |
| 信息泄露 | 日志打印 token/密码/连接串/身份证；异常堆栈直接回前端 |
| 环境耦合 | 地址/口令硬编码，或读不到的默认值兜底成生产地址 |

### 7) 输出格式

```markdown
## 审查摘要

**审查范围**: X 个文件，Y 行变更
**总体结论**: [通过 / 需修改 / 建议讨论]

## 发现

### P0 - Critical
（无 或 列表）

### P1 - High
- **[file:line]** 简短标题
  - 问题描述（含触发条件与影响）
  - 建议修复

### P2 - Medium
...

### P3 - Low
...

## 可删除代码与收敛计划
（如适用）

## 其他建议
（可选，不阻断）
```

- 每条发现必须带 `文件:行号`。
- **无问题也要明确说明**：检查了什么、哪些没覆盖（如"未验证数据库迁移脚本"）、剩余风险和建议补的测试。

### 8) 后续动作确认

输出后用 `AskUserQuestion` 让用户选：全部修复 / 只修 P0-P1 / 指定条目 / 到此为止。**未确认前不动任何代码**；修复后也不自动 `git add`/`commit`。

## Resources

| 文件 | 用途 |
|---|---|
| `references/solid-checklist.md` | SOLID 坏味道提示与重构启发 |
| `references/security-checklist.md` | Web/应用安全与运行时风险清单 |
| `references/code-quality-checklist.md` | 异常处理、性能、边界条件 |
| `references/removal-plan.md` | 可删除代码与后续收敛计划模板 |
