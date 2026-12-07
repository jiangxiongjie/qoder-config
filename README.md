# qoder-config

Qoder 个人资产备份：自建 skills + 个人记忆（memory）。换电脑或换工具时，clone + 一条命令恢复。

## 目录

```
skills/     22 个自建 skill（不含 gstack 与插件市场技能）
memory/     Qoder 个人记忆（MEMORY.md 索引 + 主题文件）
sync.ps1    backup / restore 同步脚本
```

各 skill 用途见 `skills/*/SKILL.md` 的 description。重点资产：

- `skills/cola-arch-migration` — 老工程 → 浙图中台 COLA 迁移
- `skills/zentao-task-brief` — 需求转禅道任务卡 + 反推补录（含脚本）
- `skills/pre-commit-safety-check` — 提交/发版前安全自检
- `skills/spec-handoff`、`skills/project-0to1` — 需求交接与 0→1 流程
- `skills/weekly-report` — 基于会话记录生成周报

## 新机器恢复

```powershell
git clone https://github.com/jiangxiongjie/qoder-config.git
cd qoder-config
.\sync.ps1 restore          # 写入 %USERPROFILE%\.qoder\skills 与 .qoder\memory
```

然后：

1. 插件市场技能（product-design、lark、ui-ux、小红书等）在 Qoder 里重装，不在本仓库。
2. gstack 那套技能（autoplan/careful/ship…）在 `~/.agents/skills`，用 `/gstack-upgrade` 重建。
3. `hallmark` 是 `~/.agents/skills/hallmark` 的符号链接，不在本仓库同步。

## 日常更新

```powershell
.\sync.ps1 backup
git add -A
git commit -m "sync skills/memory"
git push
```

## 刻意不入库

- `settings.json`、`mcp.json`、`.auth/`、`skill-usage.json`
- `plugins/`（市场缓存，可重装）
- `tc-zentao-desktop/`（含明文账号口令）
- 任何明文口令：memory 中已知的两处 MySQL 测试库口令已打码

## 仓库必须保持 Private

内容包含公司内网地址、项目结构与排障记录，仅作个人备份。
