---
name: report-cron-automations
description: 日报/周报已由本地自动化任务定时产出（周一~周四17:40日报，周五17:40周报），周五不再重复出日报
type: feedback
---

2026-11-24 用 `mcp__builtin__qoder_cron` 建了两个本地自动化任务：

- 工作日日报自动生成 `5879a0c2-d03b-457b-9b33-0e7742ce8228`，cron `40 17 * * 1-4`（Asia/Shanghai）
- 每周五周报自动生成 `85e28d95-8125-4cd8-ba4d-abd6a8517a93`，cron `40 17 * * 5`

**Why:** 用户要求每周固定产出，不想再手工喊"今日日报"。日报刻意排除周五，因为周五 17:40 那份是周报，同一天出两份会重复。

**How to apply:**
- 17:40 后用户问"今天日报呢/怎么没生成"，先用 qoder_cron list 看 lastRunStatus，而不是手工重新生成一份。
- 调时间或改格式用 `qoder_cron update`（改 schedule 会整体替换），不要新建重复任务。
- 两个任务是 local 执行（要读本机会话历史，云端环境取不到），model=efficient、outputMode=independent、bypassPermissions；执行时需本机开着 Qoder，否则不产出。
- 生成逻辑仍依赖 skill `C:\Users\admin\.qoder\skills\weekly-report\SKILL.md` 与 `scripts/week-range.mjs`；改格式模板优先改 skill，任务提示词只引用流程要点。
