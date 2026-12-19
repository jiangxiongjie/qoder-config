---
name: dfp-core-source-location
description: 数据中枢相关系统源码位置：新架构 DFP 在 dfp-core-service，旧 DFP 在 data-dfp-core/ofa-dataz-dfp；行为采集、数据共享等
metadata:
  type: reference
---

DFP 填报系统的核心代码（controller/service/entity）在 `D:\idea\project\data-dfp-core`，例如 `src/main/java/cn/com/tcc/dfp/controller/` 下有 DfpReportDataController、DfpTableDataController、DfpDataStatisticApiPublishController、DfpMessageLogController 等真实接口。`D:\idea\project\ofa-dataz-dfp` 是基于 dfp-core 的 tcc 微服务壳工程，其 `src/main/resources/db.migration/` 下保存了各表 Kingbase/达梦版建表 SQL（含中文注释），是查表结构的最佳来源。

**新架构 DFP（COLA）源码（2026-10-22）：** 新架构 DFP 的契约/Feign 接口在 `D:\idea\project\dfp-core-service\dfpcontext\dfpcontext-client`（如 `DfpDataApiPublishServiceI`），`data-dfp-core` 是旧版核心，`ofa-dataz-dfp` 是旧版 tcc 微服务壳。查新 BFF 依赖的 DFP client 时先看 `dfp-core-service`，不要只查 `data-dfp-core`。

其他数据中枢相关工程（广州图书馆2026项目）：
- 用户行为收集：`D:\idea\project\behav_collect`（collect_client/collect_server），接口前缀 /api、/openApi（JWT 认证）；`src/main/java/com/tcsoft/dataz/logcollect/server/` 下有 receiver（WebSdkReceiver 等）。**注意：本条旧描述"MongoDB（track/users/client_app 集合）+ Kafka"已过时**，现行栈见 [[behav-collect-source-location]]（Vertica 事件表 + RocketMQ，MongoDB 已废弃）。
- 数据共享系统：`D:\idea\project\dataz-bi-all\dataz-bi-api`，关键表 api_info/app_base_info/app_authorized_api/app_visit_api_log/api_polling_log 等，建表 SQL 在 `src/main/resources/sql/dataz_bi-init.sql`；对外链路：/open-api/auth/validateAppId（换token）→ /apiInvoking/routes（URI调用）。

**Why:** 查 DFP 接口路径时在 ofa-dataz-dfp 里找不到（只有 DevController 和 TableTemplateForTccController），容易误判；实际路径统一为 `/dfpXxx/方法名` 风格（如 `/dfpReportData/submitReview`、`/dfpDataApiPublish/dataQuery/api`）。

**How to apply:** 需要上述系统的表结构或接口定义时直接查对应目录；DFP 对外数据开放接口认证方式为请求头 token（dfp_api_authorization）。

**前端/BFF 对应关系（2026-10-26）：** 旧 DFP 前端是 `wisdom-admin-web`（Vue2 + Ant Design Vue 1.7），DFP 页面在 `src/views/dfp`；`src/views/dfp_v2` 是另起的一套，用户明确要求忽略。旧前端 BFF 为 `wisdom-admin-service`，控制器前缀 `/tcc-dfp-admin`，透传 `dfp-core-service` 的 Feign client。目标前端 `wisdom-admin-web-gt-dev`（Vue3 + Ant Design Vue 4 + Vite），DFP 页面在 `src/views/dfp/`，菜单配置文档在 `docs/menu-config/dfp.menu.md`。

**归属（2026-12-12 核实）：** `data-dfp-core` 与 `ofa-dataz-dfp` 的主要作者是同事（hum、zgyPlus、`jia@huming.cn`），用户主责的是 `dfp-core-service`（2026-10-22 起从 0 搭建，提交全部是他）。`dfp-core-service` 已落地内容：7 组 P0 开放 API（附件/审核模板/字段/填报数据/任务/审核/模板）、字段管理与字段级部门权限、填报审核链路与统计汇聚、站内信对接 `message-core-service`、四种数据库初始化脚本（mysql/dm/kingbase/opengauss）、openGauss 适配、JDK17 升级、Dockerfile。写简历或项目介绍时不要把旧版核心说成他主导。
