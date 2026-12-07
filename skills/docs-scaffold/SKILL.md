---
name: docs-scaffold
description: Intelligent project documentation manager. Supports four modes - scaffold (init docs/ directory structure), generate-readme (analyze codebase and generate meaningful README), add-module (generate requirement and architecture docs for new feature modules), classify (auto-sort loose documents into correct docs/ subdirectories). Use when the user mentions docs, documentation, README, project structure, scaffolding, new module, feature documentation, or organizing documents.
---

# docs-scaffold

Intelligent documentation manager for team collaboration projects. Supports four modes based on user intent.

**Language rule**: All generated documents MUST use **中文** as the primary language. Section headers, descriptions, comments, and placeholder text should all be in Chinese. Technical terms (e.g., API, SQL, Docker) can remain in English.

## Mode Detection

Determine which mode to run based on user request:

| User Intent | Mode |
|---|---|
| "初始化文档", "创建docs结构", "scaffold" | **scaffold** |
| "生成README", "更新README", "项目说明" | **generate-readme** |
| "新增模块文档", "给XX模块生成文档", "记录新功能" | **add-module** |
| "整理文档", "归类文档", "这个文件放哪" | **classify** |

If unclear, ask the user which mode they need. Multiple modes can run in sequence (e.g., scaffold then generate-readme).

---

## Mode 1: scaffold

Initialize the standard `docs/` directory structure.

### Step 1: Detect existing structure

Check the project root for `docs/` and each subdirectory:

```
docs/
├── README.md
├── ai-prompts/
├── requirements/
├── prototypes/
├── architecture/
│   ├── system-design.md
│   └── database/
└── decisions/
    └── 000-template.md
```

Mark each as **exists** or **missing**.

### Step 2: Create missing directories and files

Create missing directories. Create template files only if they don't exist. For template content, see [templates.md](templates.md).

For empty directories, create `.gitkeep` to ensure Git tracks them.

### Step 3: Update .gitignore

Append these rules to `.gitignore` if not already present:

```gitignore
# Documentation - large binary files
docs/prototypes/*.png
docs/prototypes/*.jpg
docs/prototypes/*.jpeg
docs/prototypes/*.gif
docs/prototypes/*.svg
docs/prototypes/*.pdf
docs/prototypes/*.sketch
docs/prototypes/*.fig
docs/prototypes/*.xd
```

Never remove existing rules.

---

## Mode 2: generate-readme

Analyze the codebase and generate a **meaningful** `docs/README.md` with real project information.

### Step 1: Scan project structure

Read and analyze these files (if they exist) to understand the project:

| File/Directory | What to Extract |
|---|---|
| `package.json` / `pom.xml` / `go.mod` / `requirements.txt` / `Cargo.toml` | Project name, dependencies, scripts |
| Root directory listing | Module structure, framework type |
| `src/` or `app/` structure | Key feature modules |
| `.env.example` / `docker-compose.yml` | Environment setup |
| `Makefile` / `justfile` / `scripts/` | Build and run commands |
| Existing `README.md` (root) | Current description (avoid duplication) |

### Step 2: Generate README content

Write `docs/README.md` with **real data from the project**, not placeholders:

```markdown
# {project-name}

## 项目简介

{基于代码分析自动生成 — 2-3 句话概括项目做什么、核心价值、目标用户}

## 技术栈

| 类别 | 技术 |
|------|------|
| 开发语言 | {检测到的语言} |
| 框架 | {检测到的框架} |
| 数据库 | {从依赖或配置中检测} |
| 构建工具 | {从 scripts 或 Makefile 中检测} |

## 项目结构

{自动生成的关键目录树，2-3 层深度，附简要中文注释}

## 快速开始

{从检测到的 scripts、Dockerfile 或 Makefile 自动生成 — 真实命令，非占位符}

## 模块概览

{列出每个主要模块/目录及一行中文说明}

| 模块 | 路径 | 说明 |
|------|------|------|
| {名称} | {路径} | {用途说明} |

## 文档索引

- [需求文档](./requirements/) — 功能需求描述
- [架构设计](./architecture/) — 系统架构与数据库定义
- [决策记录](./decisions/) — 架构决策记录（ADR）
- [AI 提示词](./ai-prompts/) — 可复用的 AI Prompt 模板
```

### Step 3: Confirm with user

Show the generated README and ask if any sections need adjustment before writing.

---

## Mode 3: add-module

Generate requirement and/or architecture documentation for a new feature module.

### Step 1: Identify the module

Ask the user (if not already provided):
1. Module name (e.g., `payment`, `user-auth`)
2. Brief description of what the module does
3. Whether they want requirement doc, architecture doc, or both

### Step 2: Analyze module code

If the module code already exists in the codebase, read the relevant source files to extract:
- Key classes/functions and their responsibilities
- Data models / database tables
- API endpoints (if any)
- Dependencies on other modules
- External service integrations

### Step 3: Generate requirement document

Create `docs/requirements/{module-name}.md`:

```markdown
# {模块名} — 需求文档

## 模块概述

{该模块的目的和业务价值}

## 功能需求

### {功能 1}
- **描述**：{这个功能做什么}
- **输入**：{用户/系统的输入}
- **输出**：{预期结果}
- **业务规则**：{约束条件或逻辑}

### {功能 2}
- ...

## 非功能需求

- **性能**：{如适用}
- **安全性**：{如适用}
- **可扩展性**：{如适用}

## 数据模型

{实体描述、关键字段、关系 — 从代码中提取（如可用）}

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| {HTTP 方法} | {路由} | {功能说明} |

## 依赖关系

- {对其他模块或外部服务的依赖}
```

### Step 4: Generate architecture document

Create `docs/architecture/{module-name}.md`:

```markdown
# {模块名} — 架构设计

## 概述

{该模块在整体系统中的定位}

## 组件设计

{模块内的关键组件、各自的职责和交互关系}

## 数据流

{数据在该模块中流转的步骤描述}

## 数据库表结构

{表定义、索引、约束 — 从迁移文件或模型中提取（如可用）}

## 集成点

{该模块与其他模块或外部服务的通信方式}

## 关键设计决策

{使用的显著模式或方法 — 如有 ADR 则链接}
```

### Step 5: Update cross-references

If `docs/architecture/system-design.md` exists, append the new module to its Key Components section. If `docs/README.md` exists, append the new module to its Module Overview table.

---

## Mode 4: classify

Analyze loose documents and move them to the correct `docs/` subdirectory.

### Step 1: Scan for unclassified documents

Look for `.md` files outside `docs/` that might be documentation:
- Root-level `.md` files (excluding `README.md`, `LICENSE`, `CHANGELOG`)
- Documents in non-standard locations
- Documents the user explicitly points to

### Step 2: Analyze and classify each document

Read each document and classify based on content:

| Content Keywords / Patterns | Target Directory |
|---|---|
| 需求、功能、用户故事、验收标准、requirement、feature spec | `docs/requirements/` |
| 架构、系统设计、组件、数据流、schema、architecture | `docs/architecture/` |
| 数据库、SQL、迁移、ER 图、表定义、database、migration | `docs/architecture/database/` |
| 决策、ADR、选型、对比、rationale、decision | `docs/decisions/` |
| 提示词、AI、模板、prompt、template | `docs/ai-prompts/` |
| 原型、线框图、截图、prototype、wireframe | `docs/prototypes/` |

### Step 3: Confirm and move

Show the classification results to the user:

```
归类方案：

1. api-design.md → docs/architecture/（包含系统设计内容）
2. user-login-spec.md → docs/requirements/（包含功能需求）
3. why-redis.md → docs/decisions/（包含决策理由）

是否执行？（确认/否/调整）
```

Only move files after user confirmation. If the user wants to adjust, respect their overrides.

---

## Naming Conventions

- **Flat naming** for all documents (no version numbers):
  - ✅ `user-module.md`, `payment-module.md`
  - ❌ `v1.0-user-module.md`
- **ADR files** use sequential numbering: `001-use-postgres.md`
- **Module docs** match module directory name: module at `src/payment/` → `docs/requirements/payment.md`

## Important Rules

1. **Never overwrite** existing files — only create missing ones (ask user before overwriting)
2. **Never delete** any existing docs structure
3. Use **forward slashes** (`/`) in all file paths within file contents
4. Generate **real content** from codebase analysis, not empty placeholders
5. Always **confirm with user** before writing generated documents
6. Keep `.gitkeep` files in empty directories（`.gitkeep` 是占位文件，Git 不追踪空目录，放一个空文件确保目录能被 Git 提交；当目录有了真正的文档后可以删除 `.gitkeep`）
7. When analyzing code, read actual source files — do not guess or fabricate information
8. **所有生成的文档必须使用中文**，技术术语（如 API、SQL、Docker）可保留英文
