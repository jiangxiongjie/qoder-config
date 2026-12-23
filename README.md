# qoder-config

Qoder 个人资产备份：自建 skill + 个人记忆（memory）。换电脑或换工具时，clone + 一条命令恢复。

- **skills/**: 22 个 Qoder 专属/自建 skill，Qoder 按 `SKILL.md` 的 description 自动匹配触发
- **shared-skills/**: 跨工具共享 skill（同步至 `~/.agents/skills/`，并自动链接至 Qoder / Codex / Claude Code / Antigravity）
- **memory/**: Qoder 个人记忆，`MEMORY.md` 是索引，每个会话自动加载
- **sync.ps1**: 本机与仓库之间的双向同步脚本（支持多工具 Junction 自动重建与 `-SkipMemory` 开关）

> 仓库必须保持 **Private**：内容包含公司内网地址、项目结构与排障记录。

---

## Skill 清单

### 代码审查与质量

| Skill | 作用 |
|---|---|
| `code-review` | 双轴审查 git diff：「是否符合仓库规范」+「是否实现需求」，两个子代理并行出报告。适合 review 分支/PR/进行中的改动。 |
| `code-review-expert` | 工程级审查，按 P0–P3 分级：SOLID/架构异味、安全与可靠性风险、异常与边界 bug，并列出可删除的死代码。适合上线前风险检查、迁移后新旧对照。 |
| `diagnosing-bugs` | 硬 bug / 性能回归的六阶段诊断：建反馈回路 → 复现最小化 → 假设 → 加观测 → 修复+回归测试 → 清理。适合排不动的疑难问题。 |
| `tdd` | 测试驱动开发纪律（red-green-refactor）：先约定缝，再垂直切片，每个实现步骤前先写一个失败测试。 |
| `pre-commit-safety-check` | 提交/发版前自检：线上是否屏蔽 swagger-ui/doc.html；`/readme.txt`、`/version` 等入口是否暴露版本信息。先给结论和证据，再给 commit message，不代替提交。 |

### 迁移与架构

| Skill | 作用 |
|---|---|
| `cola-arch-migration` | 老单模块 Spring Boot（cn.com.tcc / ofa-common）→ 浙图中台 COLA 多模块。按 L1–L7 增量迁移并在每步做编译/依赖校验，附 family-conventions 清单；可选 L8 补 BFF/admin-service（bff-dependencies、Feign SDK、本地直连调试）。含 pom 模板、代码模板、坑位清单。 |
| `init-agents-md` | 扫描仓库结构，在根目录生成项目级 `AGENTS.md`（协作约束、框架与中间件位置、命令、禁止事项）。适合刚接手老仓库、尤其 Java 多模块 / COLA 工程。 |
| `improve-codebase-architecture` | 以 AI 视角探索代码库，找可测试性差、模块过浅的架构摩擦点，产出模块加深式重构的 RFC。 |
| `design-an-interface` | 「Design It Twice」：并行为一个模块生成多套差异明显的接口设计再对比，避免第一版方案直接落地。 |
| `prior-art` | 先例检索，别重复造轮子：扫 GitHub 领域项目 / 通用基座 / 厂商实践，按 L1–L6 复用等级给出「抄什么、坑在哪、能否商用」。 |

### 需求、交付与协作

| Skill | 作用 |
|---|---|
| `project-0to1` | 项目 0→1 防跑偏流程编排：目标锚定 → 基线盘点 → PRD（可勾选验收标准 + ASCII 原型）→ 最小闭环 → 契约派工 → 开发 → 分层测试 → 验收 → 复盘，每阶段有过关条件。只做流程与关卡，具体执行交给专项 skill。 |
| `spec-handoff` | 把会话里设计好的需求沉淀成交接 spec 包：ASCII 原型、决策表、范围与旧版基线、数据契约、验收标准、禁止事项、任务切分、开放问题，并生成/更新 `QODER.md` 和交接话术。 |
| `generate-frontend-integration-doc` | 根据后端已实现功能生成前端对接文档：ASCII UI 原型、接口清单、字段映射、curl 示例、注意事项，可供前端或 AI 直接开发。 |
| `zentao-task-brief` | 两个模式：① 模糊需求 → 可直接粘贴到禅道的任务卡（名称、描述、验收标准、拆分、工时、待澄清）；② 任务已做但没走禅道 → 从 git 提交/会话反推起止时间与工时，调用内置脚本补时间并生成执行记录。 |
| `weekly-report` | 基于本周 Qoder 聊天记录汇总实际工作，按固定案例格式生成周报（本周总结 + 下周计划，含耗时、任务时间、AI 参与比例、预计节省时间）。 |
| `handoff` | 把当前会话压缩成交接文档，让新会话/新同事能直接接手未完成的工作。 |
| `grill-me` | 连环质询：把方案/需求画成决策树，按轮次把当前「前沿」问题一次问完，逼出没想清楚的地方，适合开工前或方案定稿前。 |

### 文档与写作

| Skill | 作用 |
|---|---|
| `docs-scaffold` | 项目文档管理四种模式：初始化 `docs/` 结构、分析代码生成 README、为新功能模块生成需求与架构文档、把散落文档自动归类。 |
| `humanizer` | 去 AI 味：识别并修复 AI 写作痕迹（浮夸象征、营销腔、空洞分析、机械排比等），让文字更像人写的。 |
| `novel-craft` | 长篇小说全流程：定位、三层渐进问答、世界观、人物、大纲、章节写作、质量审计、去 AI 腔润色、自动验证修复；支持中断续写与并行写作。 |

### 元能力

| Skill | 作用 |
|---|---|
| `write-a-skill` | 编写新 skill：目录结构、渐进式披露、资源打包与校验。 |
| `migrate-to-shoehorn` | 把测试文件里的 `as` 类型断言迁移到 `@total-typescript/shoehorn`（小众工具，按需保留）。 |

### 跨工具共享 Skill（`shared-skills/`）

> 恢复到 `%USERPROFILE%\.agents\skills\`，同时由 `sync.ps1 restore` 自动为 Qoder / Codex / Claude Code 建立 Junction 软链接（Antigravity 直接从 `~/.agents/skills/` 自动发现）。

| Skill | 作用 |
|---|---|
| `obsidian-knowledge-distiller` | 跨工具、跨电脑自动扫描本地 AI 对话日志（Codex / Qoder / Claude Code / Antigravity / 自定义目录），按去项目化架构模式、创业 Idea、个人 OS 三维度提纯为带反思与举一反三的 Obsidian 常青卡片，支持定期生成 MOC 主题综合手册、自动建立双链与每日沉淀日报；零硬编码路径，每机独立维护配置与增量游标。 |

---

## 记忆（memory）

66 个 Markdown 文件，`MEMORY.md` 为索引，按四类组织：

- **user**：用户角色、技术栈、偏好（如 `/user-role.md`）
- **feedback**：被纠正过的做法及原因（如 `/feedback-verify-env-facts.md`）
- **project**：项目事实与决策（如 `/biz-center-bom-gotchas.md`）
- **reference**：外部资源指针（如 `/tcc-nacos-instances.md`）

恢复记忆后，新会话会自动加载 `MEMORY.md` 及其引用文件。

---

## 新机器恢复

```powershell
git clone https://github.com/jiangxiongjie/qoder-config.git
cd qoder-config
.\sync.ps1 restore      # 恢复 skills / memory / shared-skills，并为 Qoder/Codex/Claude 自动建 Junction
```

然后：

1. 重启 Qoder（及其他 AI 客户端），让 skill 与 memory 生效。
2. 首次使用 `obsidian-knowledge-distiller` 时，自动探测新电脑的 Obsidian Vault 与各 AI 工具日志目录，并在本机生成独立配置 `~/.config/obsidian-knowledge-distiller/config.json`。
3. 插件市场技能（product-design、lark、ui-ux、小红书等）在 Qoder 内重装，不在本仓库。
4. gstack 那套技能（autoplan/careful/ship…）在 `~/.agents/skills`，用 `/gstack-upgrade` 重建。
5. `hallmark` 是指向 `~/.agents/skills/hallmark` 的符号链接，不随本仓库同步。

## 日常更新

```powershell
.\sync.ps1 backup                 # 同步 skills / memory / shared-skills
.\sync.ps1 backup -SkipMemory     # 仅同步技能，跳过 memory（防覆盖仓库已脱敏的 memory）
git add -A
git commit -m "sync skills/memory"
git push
```

`backup` 自动同步 `skills/`、`memory/` 与 `shared-skills/`，并自动跳过 `hallmark` 及所有 `shared-skills/` 软链接，避免重复拷贝。

## 刻意不入库

- `settings.json`、`mcp.json`、`.auth/`、`skill-usage.json`
- `plugins/`（市场缓存，可重装）
- `tc-zentao-desktop/`（含明文账号口令）
- 明文口令：`memory/feedback-verify-env-facts.md` 中两处 MySQL 测试库口令已打码

注意：本机 memory 原文件仍含明文口令，执行 `backup` 会覆盖仓库中的打码版本。推送前请确认，或先把本机文件改成打码版。
