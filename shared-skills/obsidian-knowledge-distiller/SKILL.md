---
name: obsidian-knowledge-distiller
description: >-
  跨工具、跨电脑自动扫描本地 AI 对话日志与工具自带记忆（Codex、Qoder、Claude Code、Antigravity/Orca 的会话与 memory 目录），
  增量提取并过滤噪音，按去项目化架构模式、创业 Idea、个人 OS 三个维度提纯为带反思与举一反三的常青原子笔记，
  支持定期生成 MOC 主题综合手册、自动建立已有知识库双链、打上 auto-draft 安全阀并输出《每日沉淀日报》。
  当用户要求“沉淀今天/最近的 AI 对话”、“整理 AI 聊天记录或工具记忆到 Obsidian”、“生成知识沉淀日报”、“主题综合复盘/生成 MOC”或每日定时触发知识蒸馏时使用。
---

# Obsidian 自动化知识沉淀 Skill（跨工具 · 跨电脑 · 常青方法论版）

本 Skill 不写死任何本机路径。所有机器相关配置（Obsidian Vault 路径、本机实际存在的 AI 日志目录、目录映射覆盖、每机独立增量游标）均保存在当前电脑的 `~/.config/obsidian-knowledge-distiller/` 中，实现一套 Skill 在 Windows / macOS / Linux 及多个 AI 客户端间无缝复用。

> 辅助脚本位置（相对本 `SKILL.md` 所在目录）：`scripts/distiller_helper.py`（零第三方依赖，仅使用 Python 3 标准库）。
> 运行脚本前，先用当前 Skill 目录的绝对路径解析 `scripts/distiller_helper.py`。

---

## 核心沉淀哲学（防“项目流水账”铁律）

1. **去项目化抽象（De-projectize）**：个人知识库沉淀的是**跨项目可复用的设计模式、决策模型、避坑红线与思维方法**，不是具体项目的 Git Log。**严禁照抄**项目专属类名、表名、具体接口路径与字段明细（这些属于代码仓库 `docs/`）；当前项目仅在末尾保留 2-3 句脱敏后的「来源案例」作为记忆锚点。
2. **强制反思与举一反三**：每张卡片不能停留在“记录发生了什么”，必须提炼出**反模式（避坑红线）**与**下次类似场景开工前的可迁移 Checklist**。
3. **常青演进 + 两层综合**：优先以稳定主题命名常青卡片（不以日期打头），跨项目遇到同类问题时持续追加演进到同一张卡片；当某一领域积累 ≥ 3 张卡片或定期复盘时，综合提炼为 `MOC_<主题>.md` 方法论地图。

---

## 运行模式

- **常规增量沉淀（默认）**：扫描上次成功沉淀以来的增量对话（首次运行默认回溯 24 小时），写入/演进 Obsidian 常青卡片与日报，最后原子提交状态。
- **回溯补录模式**：用户指定时间范围（如“沉淀最近 3 天”或“回溯 72 小时”）时，给 `collect` 传入 `--since-hours 72`。
- **预览模式（Dry-run）**：用户说“先预览/演练，不要写入文件”时，照常执行 `collect` 与 `index`，仅在回复中展示拟生成的卡片清单与摘要，**不写任何 Vault 文件**，且最后执行 `commit-state --discard`。
- **主题综合复盘模式（Synthesize / MOC）**：用户要求“整理某个专题/做月度综合/生成 MOC”时，跳过日志采集，运行 `index` 盘点现有常青卡片，按领域聚类提炼或更新 `Knowledge/02_Areas/MOC_<领域主题>.md`，串联核心原则、反模式与跨项目演进脉络。
- **配置/重探模式**：用户更换电脑、更换 Vault 或新增日志目录时，运行 `init` 重新探测或更新配置。

---

## 执行工作流（严格按顺序执行）

### Step 0: 本机环境探测与目录就绪
1. 检查当前电脑配置并确保目标目录存在：
   ```bash
   python "<SKILL_DIR>/scripts/distiller_helper.py" init
   python "<SKILL_DIR>/scripts/distiller_helper.py" ensure-dirs
   ```
2. 处理异常与多 Vault 场景：
   - 若 `init` 提示**未探测到 Obsidian Vault**，询问用户本机 Vault 路径后执行 `init --vault "<路径>"`。
   - 若首次初始化探测到**多个 Vault** 且处于交互对话中，向用户确认目标 Vault（默认已选中最近打开的 Vault）；无人值守定时任务直接使用配置中的默认 Vault。
   - 若用户要求自定义目标子目录或追加非标准日志目录，参考 [references/setup-and-sync.md](./references/setup-and-sync.md)。

### Step 1: 增量采集与预处理（会话 + 工具记忆双通道）
1. 执行增量采集脚本（自动读取本机 `state.json`，按文件级游标只读新增对话及发生变更的 `[MEMORY]` 记忆文件；自动剔除 tool output、长代码块、纯子代理汇报、索引/环境拓扑类记忆与本 Skill 自运行会话，并对常见密钥与命令行密码脱敏）：
   ```bash
   python "<SKILL_DIR>/scripts/distiller_helper.py" collect --format markdown
   ```
   - 如用户指定回溯窗口，附加 `--since-hours <小时数>`；如只想单独扫描记忆通道，可加 `--source qoder_memory --source claude_memory`。
   - 如需避免终端输出截断，可加 `--output "<临时文件路径>"` 后分段读取。
2. **短路判断**：若采集结果显示新增有效条目数为 `0`（`new_sessions: 0`），**直接输出“无新增对话或记忆，跳过沉淀”并结束任务**（不生成空白日报，不修改 Vault）。

### Step 2: 语义级噪音过滤（去粗取精）
通读 Step 1 输出的干净对话摘要与 `[MEMORY]` 记忆条目，**直接丢弃**无长期跨项目复用价值的内容：
- 纯代码报错修复、依赖安装排障、API/语法查询、拼写检查、简单翻译。
- 一次性的格式转换、临时测试指令、纯操作性命令（如“写个 commit message”“查下 git log”）。
- 定时自动生成的工作日报/周报汇总类元会话、子代理单句汇报。
- `[MEMORY]` 中属于**公司内网拓扑/IP/环境配置、本机磁盘路径、具体项目源码定位或一次性缺陷清单**的条目。
- 仅在某个具体项目中有意义、无法抽象出通用规律或踩坑心法的局部改动。
- 没有形成结论、洞察或可复用认知的闲聊。

**特别约束（针对 `[MEMORY]` 来源）**：严禁 1:1 照搬工具记忆成零碎卡片！必须先检索现有索引，**优先合并演进**到已有的 `Pattern_*` / `SOP_*` / `OS_*` / `Idea_*` 常青卡片中。

**只保留**能抽象出长期复用模式、架构权衡、产品/商业启发或个人认知演进的片段。
> 若语义过滤后无高价值内容，**绝不强行凑数**；简短告知用户本次扫描均为操作/排错噪音，执行 `commit-state` 推进游标即可结束。

### Step 3: 扫描现有知识库索引（用于双链联想与常青演进）
1. 运行索引脚本获取当前 Vault 中 `Knowledge/02_Areas/` 与 `Knowledge/03_Atoms/`（或 `config.json` 中配置的 `index_roots`）下的所有现有笔记摘要（天然隔离 `MyselfInformation/`、`Tcsoft/`、`99_Private_Local/` 等非索引目录）：
   ```bash
   python "<SKILL_DIR>/scripts/distiller_helper.py" index
   ```
2. 将返回的 `[[笔记名]]`、标签、别名与摘要作为“已有知识图谱索引”：
   - **常青合并优先（防碎片化）**：如果新提纯的模式/Idea/原则与已有卡片属于同一主题（即使是完全不同的项目产生的新案例），**优先在原卡片末尾追加 `## YYYY-MM-DD 跨项目案例与反思演进`**，不要重复建档。
   - **双链联想**：若新卡片与已有笔记在痛点、架构模式、商业逻辑或思维模型上存在强关联，必须在正文 `## 关联与联想` 中用 `[[已有笔记名]]` 建立精准双链（名称与索引中文件名完全一致，不带 `.md`）。

### Step 4: 去项目化提纯与原子化路由
先阅读 [references/templates.md](./references/templates.md) 获取完整模板与命名规范。将 Step 2 留下的高价值内容拆分为**常青原子卡片**（一张卡片讲透一个可复用主题，写清“核心模式 + 关键权衡与边界 + 反思与举一反三 + 脱敏来源案例”，确保脱离原项目和原对话后依然可直接用于 RAG 检索与未来决策），按以下规则路由：

1. **架构模式与可复用方法论** -> `vault_dirs.business_logic`（默认 `Knowledge/02_Areas/Business_Logic/`）
   - 触发条件：可跨项目迁移的架构边界划分、系统设计权衡（为何选 A 弃 B）、具有普适价值的踩坑反思、可复用上线/设计 SOP。
   - 命名（**去掉日期前缀，按稳定主题命名**）：
     - 通用设计模式/架构权衡：`Pattern_简短通用主题.md`
     - 可复用核查清单/流程规范：`SOP_简短通用主题.md`
     - （`type: business`；同类主题已存在时直接追加演进，不另起新档）
2. **创业与跨界 Idea** -> `vault_dirs.ideas`（默认 `Knowledge/03_Atoms/Ideas/`）
   - 触发条件：新产品构想、商业模式灵感、用户痛点洞察、跨领域结合点子。
   - 命名：`Idea_简短核心标题.md`（`type: idea`；同名或同主题已存在时追加演进）
3. **个人习惯与思维原则** -> `vault_dirs.personal_os`（默认 `Knowledge/03_Atoms/Personal_OS/`）
   - 触发条件：暴露出的个人工作偏好、高效习惯、决策准则、沟通口径、避坑红线、AI 协作心法。
   - 命名：`OS_简短核心标题.md`（`type: personal_os`；同名或同主题已存在时追加演进）
4. **主题综合地图（按需/定期触发）** -> `Knowledge/02_Areas/MOC_<领域主题>.md`（`type: moc`）
   - 触发条件：同一领域积累 ≥ 3 张常青卡片且尚无 MOC 时，在日报中提醒用户或在用户触发“主题综合复盘”时创建/更新。

### Step 5: 写入卡片与安全阀校验
写入前逐项检查：
- **安全阀**：所有**新建**卡片的 YAML Frontmatter 必须包含 `status: auto-draft`；**更新已有卡片时严禁覆盖原文，也严禁把用户已人工审核过的 `status`（如 `reviewed` / `evergreen`）降级回 `auto-draft`**。
- **去项目化与反思双检**：确认 `Business_Logic` 卡片没有堆砌具体项目的类名/路径/表名，且包含实质性的**反模式反思**与**可迁移 Checklist**。
- **文件名合法性**：清除 `/ \ : * ? " < > |` 等跨平台非法字符。
- **隐私脱敏**：再次确认不含真实 API Key、Token、密码、内网 IP、生产域名、客户真实租户 ID 或敏感个人凭据。
- **格式严格对齐**：遵循 [references/templates.md](./references/templates.md) 中的模板 A。

### Step 6: 生成/追加《每日沉淀日报》并原子提交状态
1. 在 `vault_dirs.daily_brief`（默认 `Knowledge/00_Inbox/Daily_Brief/`）下定位 `YYYY-MM-DD_沉淀日报.md`（严格遵循模板 B）：
   - **若当天日报尚不存在**：创建完整日报文件，列出本批次新增与演进的所有 `[[双链]]` 卡片、**跨界联想与反思洞察**，以及**主题综合（MOC）建议**（若发现某主题卡片已 ≥ 3 张）。
   - **若当天日报已存在**（例如多台电脑同日同步或一天运行多次）：**严禁覆盖**，在文件末尾追加新的 `## [<machine> · HH:MM 沉淀批次]` 区块，并更新 Frontmatter 中的 `updated`。
2. **最后一步提交游标**（仅当非 Dry-run 且所有文件写入成功后执行）：
   ```bash
   python "<SKILL_DIR>/scripts/distiller_helper.py" commit-state
   ```
3. 在终端/聊天窗口向用户输出精简的执行结果摘要（扫描来源数、新增/更新卡片清单及路径、核心反思与跨界联想）。
