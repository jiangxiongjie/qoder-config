# 文档模板参考

docs-scaffold 模式 1（scaffold）使用的模板。仅在文件不存在时创建。

## docs/README.md

```markdown
# [项目名称]

## 项目简介

[简要描述项目 — 一到两段话]

## 技术栈

| 类别 | 技术 |
|------|------|
| 开发语言 | — |
| 框架 | — |
| 数据库 | — |
| 构建工具 | — |

## 快速开始

[如何在本地启动项目 — 最少步骤]

## 文档索引

- [需求文档](./requirements/) — 功能需求描述
- [架构设计](./architecture/) — 系统架构与数据库定义
- [决策记录](./decisions/) — 架构决策记录（ADR）
- [AI 提示词](./ai-prompts/) — 可复用的 AI Prompt 模板
```

> **注意**：使用模式 2（generate-readme）时，此模板会被基于真实项目数据自动生成的版本替代。

## docs/architecture/system-design.md

```markdown
# 系统架构

## 概述

[系统的高层描述]

## 架构图

[插入或描述架构图]

## 核心组件

- **[组件 1]**：[职责描述]
- **[组件 2]**：[职责描述]

## 数据流

[描述数据在系统中的流转过程]

## 技术选型

[关键技术决策及简要理由 — 链接到 decisions/ 中的 ADR]
```

## docs/decisions/000-template.md

```markdown
# ADR-{编号}：{标题}

## 状态

[提议 | 已采纳 | 已废弃 | 被 ADR-{编号} 取代]

## 日期

[YYYY-MM-DD]

## 背景

[是什么问题或情况促使需要做这个决策？]

## 决策

[我们提议和/或正在做的变更是什么？]

## 影响

### 正面
- [好处 1]

### 负面
- [ drawbacks 1]

### 风险
- [风险 1]
```

## 空目录占位文件

在以下目录中创建 `.gitkeep`（空文件），确保 Git 能追踪这些目录：

- `docs/requirements/.gitkeep`
- `docs/ai-prompts/.gitkeep`
- `docs/prototypes/.gitkeep`
- `docs/architecture/database/.gitkeep`

> `.gitkeep` 说明：Git 默认不追踪空目录。放一个空的 `.gitkeep` 文件是社区约定，确保目录结构能被完整提交到仓库。当目录有了真正的文档后，`.gitkeep` 可以删除。
