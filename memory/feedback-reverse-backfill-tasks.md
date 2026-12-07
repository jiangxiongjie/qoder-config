---
name: feedback-reverse-backfill-tasks
description: 禅道任务"结果反推"补录：从实际完成的 git/会话反推内容与时间，用插件包内 zentao_backfill.py 补时间并生成执行记录
metadata:
  type: feedback
---

禅道任务按"结果反推"补录：从实际完成的 git 提交/Qoder 会话反推任务内容、起止时间和工时，而不是"先禅道下发 → Qoder 开发"。

**Why:** 用户认为先下发任务的描述常常不准/偏移/不够详细，导致 Qoder 开发浪费；以实际完成的内容去下发和标记禅道任务时间才合理。

**How to apply:**
- 流程：先盘点实际工作痕迹（`git log` + Qoder 会话 `list_chat_sessions`）→ 用户在禅道网页建任务/指派（保持 wait，给任务 ID）→ 跑插件包内 `skills/zentao-task-executor/scripts/zentao_backfill.py --workspace --task-id --start --finish --hours --summary`，一条命令同时补禅道时间并生成执行记录（写端点机制见 [[tc-zentao-plugin]]）。
- 任务粒度按**交付物边界**拆（后端迁移 vs BFF/前端接入），不按 commit 拆；4 天/21h 是正常密度，不是"太大"。
- 反推补录的执行记录不含测试证据/会话 JSON/人工验收——这三处没发生过，且与用户已有手工任务的空字段一致，不应伪造。
- 脚本放在插件包 skills 目录（未改官方插件代码），**插件升级会整包覆盖**需另存副本；补录后重启 Qoder（或重开该工作区面板）才能看到执行记录。
