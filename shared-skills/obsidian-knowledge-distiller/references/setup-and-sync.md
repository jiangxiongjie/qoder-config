# 跨电脑 & 多工具部署与配置指南

本 Skill 采用 **“Skill 本体与本机配置彻底解耦”** 的架构：
- **Skill 本体**（`SKILL.md` + `scripts/` + `references/`）：零硬编码路径，可直接通过 Git 同步到任意 Windows / macOS / Linux 电脑。
- **本机配置与增量状态**（`~/.config/obsidian-knowledge-distiller/`）：每台电脑独立维护，绝不随 Vault 同步互相覆盖。

---

## 1. 本机配置文件说明 (`~/.config/obsidian-knowledge-distiller/config.json`)

首次运行 `python scripts/distiller_helper.py init` 时，脚本会自动探测本机的 Obsidian Vault 与已安装的 AI 工具日志目录并生成该文件。你也可以随时手动微调：

```json
{
  "machine_name": "WorkPC",
  "obsidian_vault": "/path/to/your/ObsidianVault",
  "vault_dirs": {
    "daily_brief": "Knowledge/00_Inbox/Daily_Brief",
    "business_logic": "Knowledge/02_Areas/Business_Logic",
    "ideas": "Knowledge/03_Atoms/Ideas",
    "personal_os": "Knowledge/03_Atoms/Personal_OS",
    "index_roots": ["Knowledge/02_Areas", "Knowledge/03_Atoms"]
  },
  "sources": [
    {
      "name": "codex",
      "type": "codex",
      "path": "/Users/you/.codex/sessions",
      "enabled": true
    },
    {
      "name": "qoder",
      "type": "qoder",
      "path": "/Users/you/.qoder/projects",
      "enabled": true
    },
    {
      "name": "claude",
      "type": "claude",
      "path": "/Users/you/.claude/projects",
      "enabled": true
    },
    {
      "name": "antigravity_orca",
      "type": "antigravity",
      "path": "/Users/you/Library/Application Support/orca/agy-sessions",
      "enabled": true
    },
    {
      "name": "my_custom_logs",
      "type": "generic",
      "path": "/path/to/exported/ai_logs",
      "enabled": true
    }
  ],
  "default_lookback_hours": 24,
  "max_turn_chars": 1800,
  "max_session_chars": 12000,
  "max_total_chars": 80000
}
```

### 环境变量覆盖（可选）
- `OBSIDIAN_DISTILLER_CONFIG`：指定自定义 `config.json` 路径
- `OBSIDIAN_VAULT_PATH`：临时覆盖目标 Obsidian Vault 路径
- `OBSIDIAN_DISTILLER_STATE`：指定自定义 `state.json` 路径

---

## 2. 自动探测规则（跨平台）

### Obsidian Vault 自动探测
读取 Obsidian 客户端原生注册表（按优先级）：
- **Windows**：`%APPDATA%\obsidian\obsidian.json`
- **macOS**：`~/Library/Application Support/obsidian/obsidian.json`
- **Linux**：`~/.config/obsidian/obsidian.json` 和 `~/.var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json`

优先选择当前 `open: true` 或最近打开（`ts` 最大）的 Vault；若存在多个 Vault，交互式初始化时会提示选择并持久化到 `config.json`。

### AI 工具日志自动探测
仅自动启用**当前电脑上真实存在**的目录：
| 工具 | 默认探测路径 | 日志格式 |
| :--- | :--- | :--- |
| **Codex** | `~/.codex/sessions` | `**/*.jsonl` (`response_item` / `event_msg`) |
| **Qoder** | `~/.qoder/projects` | `**/*.jsonl` (`user` / `assistant`) |
| **Claude Code** | `~/.claude/projects` | `**/*.jsonl` (`user` / `assistant`) |
| **Antigravity (Orca)** | Win: `%APPDATA%\orca\agy-sessions`<br>macOS: `~/Library/Application Support/orca/agy-sessions`<br>Linux: `~/.config/orca/agy-sessions` | `**/brain/*/.system_generated/logs/transcript.jsonl` |
| **Antigravity (Standalone)** | `~/.gemini/antigravity/brain` | `**/.system_generated/logs/transcript.jsonl` |
| **Qoder 记忆** | `~/.qoder/memory` (`type: memory`) | `**/*.md`（自动跳过 `MEMORY.md` 与内网/路径映射类记忆） |
| **Claude Code 记忆** | `~/.claude/projects` (`type: claude_memory`) | `**/memory/*.md`（同上安全过滤） |
| **Codex 记忆** | `~/.codex/memories` (`type: memory`) | `**/*.md`（若存在则自动启用） |
| **其他 / 手动导出** | 在 `config.json` 的 `sources` 中添加 `"type": "generic"` | `*.md`, `*.txt`, `*.json`, `*.jsonl` |

---

## 3. 在新电脑上快速复用（多工具共享）

将 `~/.agents/skills/obsidian-knowledge-distiller` 通过 Git 仓库同步到新电脑后，为各 AI 工具建立链接指向同一份 Skill 目录：

### Windows (PowerShell，无需管理员权限，使用 NTFS Junction)
```powershell
$src = "$HOME\.agents\skills\obsidian-knowledge-distiller"
foreach ($dir in @("$HOME\.codex\skills", "$HOME\.claude\skills", "$HOME\.qoder\skills")) {
    if (Test-Path $dir) {
        $dst = Join-Path $dir "obsidian-knowledge-distiller"
        if (-not (Test-Path $dst)) {
            New-Item -ItemType Junction -Path $dst -Target $src | Out-Null
        }
    }
}
```

### macOS / Linux (Bash / Zsh)
```bash
SRC="$HOME/.agents/skills/obsidian-knowledge-distiller"
for dir in "$HOME/.codex/skills" "$HOME/.claude/skills" "$HOME/.qoder/skills"; do
  if [ -d "$dir" ] && [ ! -e "$dir/obsidian-knowledge-distiller" ]; then
    ln -s "$SRC" "$dir/obsidian-knowledge-distiller"
  fi
done
```

### 定时每日执行建议
- **Antigravity / Orca**：可直接使用 `/schedule` 设置每日定时触发（例如每晚 22:30 运行 `obsidian-knowledge-distiller`）。
- **Codex / Claude Code / Qoder**：也可通过操作系统定时任务（Windows 任务计划程序 / macOS `launchd` / Linux `cron`）调用无头 CLI 触发本 Skill。
- **多电脑并发安全**：每台电脑的 `state.json` 均保存在各自本机，同一天的 `YYYY-MM-DD_沉淀日报.md` 采用按设备追加模式，因此多台电脑同步同一个 Obsidian Vault 时不会互相覆盖或漏扫。
