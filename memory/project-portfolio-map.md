---
name: project-portfolio-map
description: 用户参与的项目全景与归属判断（2026-12-12 快照）：哪些仓库是他主责/深度参与、哪些是同事主责或第三方，用于简历与项目介绍避免误归属
metadata:
  type: reference
---

2026-12-12 全量扫描 `D:\idea\project` 得到的归属判断（**快照，会变；用前用 `git log --author="jiangxiongjie"` 复核**）：

**他主责或深度参与**：
- `dfp-core-service`（新版填报核心，从 0 搭建，全部提交是他）、`wisdom-admin-service`（BFF）、`wisdom-admin-web-gt-dev` / `-main`（新架构前端）
- 决策分析：`analytics-core-service`（中台版）、`tcc-analytics-prod`、`analytics-api` 系列
- BI 报表引擎：`dataz-bi-api` 系列（多版本长期迭代，报表下钻、即席查询行转列、度量同环比/占比多库适配、报表订阅、文件管理与导入）
- 爬虫采集调度：`tc-crawler-core`（约一半提交；分布式节点采集与心跳监控重启、集群分馆节点分配、**跨馆实时搜索并发查多个 OPAC**、MARC 解析、ES、代理）
- 数据治理：`dataz_nexus`（唯一作者），见 [[data-governance-nexus]]
- 智慧大脑：`data-view-api-wuhan`（主力）、`data-view-api-hn`、`brain-core-service`
- 行为采集：`behav-collect-core-service`、`behav_collect_new`、`tcc-behav-collect`
- 采集 ETL：`DTCS-Client-prod`、`DTCS-Server`、`loadInterlib-dev-prod`
- 其他：`cdp-admin-service-release`（2025-12 中台决策系统迁移：报表下钻、用户标签过滤、加密、Doris 适配）、`tcc-ibm-bookhouse-prod`（城市书房：脱敏、开放时间/运营单位）、`xmlibReport`（报表统计导出）、`tc-dsp`（中国阅读活动 + 短信加密）、`guangzhou-data-center`

**不是他主责（勿写成主导）**：`data-dfp-core`、`ofa-dataz-dfp`（旧版 DFP，同事 hum/zgyPlus/`jia@huming.cn`）、`message-core-service`、`staff-core-service`、`tc-nlcdata`、`m-nlcdata`、`standard-data-view-api`、`wzsf-unions-api`、`zhlib2021`、`syntra-admin-web`、`dataz-bi-web-3.0`、`tcc-dataz-report-svr`、`dataz-utm`、`gzlib-data-separate-api`、`tcc-data-user-tag`（仅适配）

**第三方/空壳（不是他的项目）**：`kronos-pipeline`（量化回测 fork）、`data-formulator`（微软开源）、`debezium` / `dabezium`（空壳）

**Why:** 写简历、项目介绍、面试稿时最容易把"参与过"写成"主导过"，面试一追问就露馅；旧版 DFP 的误归属已经发生过一次。

**How to apply:** 对外材料里只把上面第一组写成主导/核心开发，第二组写"参与/适配"，第三组不提；数字与归属以 git log 复核后再落笔。
