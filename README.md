# qoder-config

当前工作机专属的 **Qoder 资产备份仓**：公司强绑定 Skill + 工作机个人记忆（memory）。换公司或配置纯私人电脑时无需拉取本仓。

- **skills/**: 4 个工作机/公司强绑定或小众保留 skill，Qoder 按 `SKILL.md` 的 description 自动匹配触发
- **memory/**: Qoder 工作机记忆，`MEMORY.md` 是索引，每个会话自动加载
- **sync.ps1**: 本机与仓库之间的双向同步脚本（支持 `-SkipMemory`，并自动跳过所有指向 `~/.agents/skills/` 的软链接）

> 仓库必须保持 **Private**：内容包含公司内网地址、项目结构与排障记录。
> **三仓解耦说明**：
> - 21 个纯个人跨工具通用 Skill（含 `obsidian-knowledge-distiller`、`project-0to1`、`spec-handoff`、`novel-craft`、`diagnosing-bugs`、`code-review` 等）已统一迁入独立纯个人仓库 [personal-agent-skills](https://github.com/jiangxiongjie/personal-agent-skills)，通过软链接挂载至 `~/.qoder/skills/`；
> - 纯个人 Markdown 知识库位于 [obsidian-knowledge](https://github.com/jiangxiongjie/obsidian-knowledge)。

---

## 本仓保留 Skill 清单（4 个）

| Skill | 保留在本仓的原因与作用 |
|---|---|
| `cola-arch-migration` | 强绑定公司中台规范：老单模块 Spring Boot（`cn.com.tcc` / `ofa-common`）→ 浙图中台 COLA 多模块增量迁移与 BFF 适配清单。 |
| `weekly-report` | 强绑定 Qoder 内置会话 MCP（`mcp__builtin__list_chat_sessions`）及公司项目周报模板（本周总结 + 下周计划 + 耗时/AI 占比）。 |
| `zentao-task-brief` | 强绑定公司禅道插件（`tc-zentao`）：模糊需求转禅道任务卡，或从 git/会话反推工时并补录执行记录。 |
| `migrate-to-shoehorn` | 小众工具按需保留：把 TypeScript 测试文件里的 `as` 断言迁移至 `@total-typescript/shoehorn`。 |

> 其余 20 个已迁出的通用个人 Skill 详见 [personal-agent-skills/README.md](https://github.com/jiangxiongjie/personal-agent-skills)。

---

## 记忆（memory）

Markdown 记忆文件，`MEMORY.md` 为索引，按四类组织：

- **user**：用户角色、技术栈、偏好（如 `user-role.md`）
- **feedback**：被纠正过的做法及原因（如 `feedback-verify-env-facts.md`）
- **project**：公司项目事实与决策（如 `biz-center-bom-gotchas.md`）
- **reference**：公司内网与外部资源指针（如 `tcc-nacos-instances.md`）

恢复记忆后，新会话会自动加载 `MEMORY.md` 及其引用文件。

---

## 工作机恢复

```powershell
git clone https://github.com/jiangxiongjie/qoder-config.git
cd qoder-config
.\sync.ps1 restore      # 恢复当前工作机 Qoder 专属 skills 与 memory
```

然后：

1. 拉取纯个人跨工具 Skill 仓 `personal-agent-skills` 并运行其 `.\sync.ps1 restore`（自动将 21 个通用个人 Skill 链接到 Qoder / Codex / Claude / Antigravity）。
2. 重启 Qoder，让 skill 与 memory 生效。
3. 插件市场技能（product-design、lark、ui-ux、小红书等）在 Qoder 内重装，不在本仓库。
4. gstack 套件（autoplan/careful/ship…）在 `~/.agents/skills`，用 `/gstack-upgrade` 重建。
5. 所有指向 `~/.agents/skills/` 的软链接（`hallmark`、`obsidian-knowledge-distiller` 及全部 20 个个人技能）均由 `sync.ps1` 动态识别并跳过，不随本仓同步。

## 日常更新

```powershell
.\sync.ps1 backup                 # 同步本仓 skills 与 memory
.\sync.ps1 backup -SkipMemory     # 仅同步 skills，跳过 memory（防覆盖仓库已脱敏的 memory）
git add -A
git commit -m "sync skills/memory"
git push
```

## 刻意不入库

- `settings.json`、`mcp.json`、`.auth/`、`skill-usage.json`
- `plugins/`（市场缓存，可重装）
- `tc-zentao-desktop/`（含明文账号口令）
- 明文口令：`memory/feedback-verify-env-facts.md` 中两处 MySQL 测试库口令已打码

注意：本机 memory 原文件仍含明文口令，执行 `backup` 会覆盖仓库中的打码版本。推送前请确认，或优先使用 `.\sync.ps1 backup -SkipMemory`。
