---
name: feedback-cache-replace-verify-data
description: 缓存/预计算替代实时查询前必须现网证明新旧口径一致并保留回退;用户要求"确认数据是对的";年度/低频统计数据用户倾向定时缓存(日级刷新)而非复杂SQL优化;定时刷新失败或空结果必须保留旧值
metadata:
  type: feedback
---

把实时查询换成读缓存/复用已有字段做性能优化时，**改代码前必须先证明新旧两条路径同口径、同结果**，并在代码里保留"缓存缺失→回退原查询"的兜底。

**Why:** 2026-12-03 datav `paperResource` 9.77s，方案是把 `getBorrowTotal`（Oracle `log_cir`+`HOLDING` 去年 COUNT）换成复用 Redis 里 `borrowBookInfo` 的"去年"行。用户明确要求"确认这改法数据是对的吗，不要搞错了"。核对发现两条 SQL 的 FROM/JOIN、11 个 LOGTYPE、`orglocal IN` 过滤、`localCode` 构造（同一张 `getFillLocalCode(LOG_CIR_LOCAL=359)`）逐字一致，且现网返回值 `2025 YEARTOTALCNT=104304` 与接口里武汉理工被 patch 的 `zztswjl=104304` 完全相等，确认后才动手改。若口径有差（缓存由旧版 jar 写入、过滤条件不同、年份取错），改完会静默算错数，界面上看不出来。2026-12-03 `paperHoldInfo` 的 5 次 Oracle 馆藏统计也按同模式改为 `paperHoldLocalInfo` 日级缓存（基线：南湖49950/余家头23669/西院2173/东院4852，monthLocal 10 行缺 2026-08）。

**How to apply:** ①逐项对比 SQL：表、连接方式、过滤值、时间范围、计数方式（COUNT(1)/COUNT(*) 对同一结果集等价）；参数来源是否同一（同表同枚举）。②用现网数据各跑一次，比对关键数值（缓存里的行 vs 接口里被该查询填充的字段）。③始终保留回退分支，缓存缺行（如去年 0 借阅无分组行）时走原查询。④确认缓存刷新周期带来的滞后业务能否接受（datav 的 cache key 每天 1:00 刷新）。⑤跨年取"去年"时 JVM 与 DB 时区必须一致，否则零点附近可能取错年。⑥Oracle 未加引号的别名返回大写列名（如 `YEARNUM`/`YEARTOTALCNT`），取值注意大小写。⑦ 年度/低频统计（"今年新增馆藏""去年外借量"这类）用户明确倾向"加缓存定时刷新，反正年数据不需要那么实时"——按 Project 现有模式新增 Redis key、由每日 1:00 定时任务 + 启动缺失检查刷新，接口读缓存 + 回退；发版后新 key 不存在时启动会异步重灌，刚开始一两分钟接口走回退（慢），别在这个窗口测。⑧ 现网校验的便利手法：让接口响应同时包含"缓存来源"和"被现算填充的字段"（如 borrowBookInfo 的 YEARTOTALCNT 与武汉理工 zztswjl），一次请求即可对比。⑨ 定时刷新必须"宁可旧不要空"（用户明确要求"查超时或没内容就不更新缓存"）：每项独立 try/catch，null/空集合/空 Map 一律跳过不覆盖；不要在计算前 delete 旧 key（计算失败就会留下空值）；多子模块组合值要校验结构完整（如四个子模块的 list 都非空）才写；刷新打开始/结束和耗时日志，便于判断是否与备份/导入撞车、以及 1 点任务是否压力过大。相关：[[feedback-requirement-scope-validation]]、[[feedback-timeout-diagnosis]]。
