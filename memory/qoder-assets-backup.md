---
name: qoder-assets-backup
description: Qoder 自建 skill 与 memory 的私有备份仓（GitHub jiangxiongjie/qoder-config，本地 C:\Users\admin\Documents\qoder-config），sync.ps1 双向同步
metadata:
  type: reference
---

Qoder 个人资产备份仓：https://github.com/jiangxiongjie/qoder-config（**必须保持 Private**，含公司内网地址、项目结构与排障记录）。

- 本地路径：`C:\Users\admin\Documents\qoder-config`（2026-12-07 建立并首推）
- 备份内容：`%USERPROFILE%\.qoder\skills`（22 个自建 skill，约 60 个文件）+ `%USERPROFILE%\.qoder\memory`（66 个记忆 md，`MEMORY.md` 为索引）
- 不入库：`settings.json`、`mcp.json`、`.auth/`、`skill-usage.json`、`plugins/`（市场缓存，可重装）、`tc-zentao-desktop/`（含明文账号口令）
- `hallmark` 不在仓库：它是 `~/.agents/skills/hallmark` 的符号链接，归 gstack 管；`sync.ps1` 用 robocopy `/XD hallmark` 跳过
- 换机恢复：clone → `.\sync.ps1 restore` → 重启 Qoder；再在 Qoder 内重装插件市场技能，并用 `/gstack-upgrade` 重建 `~/.agents/skills`
- 日常更新：`.\sync.ps1 backup` → `git add -A` → `git commit` → `git push`
- 本机 git 全局关闭了证书校验（`http.sslVerify=false`），推 GitHub 时单次加 `-c http.sslVerify=true`；本机未装 `gh`，认证走 GCM 交互登录

**已知坑：** 仓库里 `memory/feedback-verify-env-facts.md` 的两处 MySQL 测试库口令已打码，但本机原文件仍含明文；执行 `sync.ps1 backup` 会用本机版本覆盖仓库中的打码版，推送前必须确认（截至 2026-12-07 未处理）。

**Why:** 用户担心换工具/换电脑后自建 skill 与记忆丢失；此前 `analytics-report-config` 技能被用过两次，如今只有 Temp 目录一份，证实了风险。
**How to apply:** 用户新增/修改 skill 或记忆、或问"备份/换机怎么恢复"时，按上述仓库与命令操作；改完记忆提醒执行 backup + commit + push。
