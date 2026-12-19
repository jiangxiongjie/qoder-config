---
name: behav-collect-source-location
description: 行为采集(behav)各工程对应关系+SDK下载/旧nginx location/五渠道信封格式+当前存储栈(Vertica事件表/RocketMQ,已弃MongoDB)与无数据销毁机制
metadata:
  type: reference
---

behav 埋点采集系统迁移到浙图中台 COLA 的各工程对应（与 [[dfp-core-source-location]] 同家族模式）：

- **新 core**：`D:\idea\project\behav-collect-core-service`（COLA，`behavcontext` 聚合层 + 六业务 jar + 根级 starter；包根 `cn.com.tcsoft.behav`，域 collect/meta/statis；端口 20023 / subsystemid 200023）。
- **迁移源（旧采集端）**：`D:\idea\project\behav_collect_new\collect_server`，旧包 `com.tcsoft.dataz.logcollect.server`。注意存在多份 collect_server 副本（`behav_collect`、`behav_collect_lite`、`behav-collect-single`），本次迁移基线是 **behav_collect_new**（core 根 pom description 写明"迁移自 collect_server"）。
- **废弃代理**：`D:\idea\project\tcc-behav-collect` 是旧代理（转发到 collect_server），旧前端 API base 前缀 `/tcc-behav-collect` 即指向它，不是业务实现所在。
- **旧前端（移植蓝本）**：`wisdom-admin-web`（Vue2 + antdv1）的行为采集模块在 `src/views/StBehaCollection`（api.js + overView/Index.vue + metaEvent/{Event,AddEdit,AddAttr}.vue + eventProp/Event.vue）。API 面覆盖：client_app、project、library、event-info（含 getEventDetail/addEventAttr/deleteEventAttr）、attribute-info（含 getAttrDetail）、receiveRule（getConfig/insert/update + download/js）、receive-url、overview/statis。
- **BFF**：`wisdom-admin-service`（bff-dependencies），behav 域控制器在 `cn/com/tcsoft/controller/behav`；已接 analyticscontext-client + dfpcontext-client。
- **新前端**：`wisdom-admin-web-gt-dev`（Vue3 + antdv4 + Vite），api 在 `src/api/modules`、页面在 `src/views`。

**采集链路与渠道要点（2026-11-18 从旧版实样核实，不在仓库代码里）：**
- SDK 是神策定制版（starter resources `sdk/js/colldata-full.js`，文件名 tc-colldata-full.2.14.js）；下载接口 `/sdk/download/js` 动态把 `COLLECT_SERVER_URL` 占位符替换为 `receive_url_config.httpsUrl`——**客户拿到的 js 自带上报地址，页面零配置**；web 渠道所有平台共用同一个 server_url（旧值 `https://www.data380.com/sa.gif`）。
- 上报格式：`GET {server_url}/sa.gif?data=<base64(神策event)>&ext=crc%3D<hash>`（image 方式）；SDK init 参数 `server_url`/`client_id`（事件 JSON 顶层带 client_id，采集侧校验其已在 collect_app 注册）。
- 旧链路：nginx 三处 location 写 JSON 日志 → logstash file input（behav/applet/opac_search_log 目录）+ filter（json 解析、urldecode req_body、split "&" 转 hash 成 ex_param、date 生成 @timestamp）→ kafka。旧 nginx location 路径：`^~ /sa.gif`（web）、`/applet-log`（返回 200 "ok"）、`= /analytics/api/opac3/log`（返回 JSONP `call_fn("1")`）。
- 五渠道消息格式差异：web/applet=信封+ex_param.data（base64 神策 event）；opac=信封+req_body（urldecode 后 query 串，mid=1 检索/2 图书详情点击）；sso=原始表单 Map（校验 clientId 后直写 sso_access_log）；serverjdk=神策批量 data_list 拆单条。旧 kafka 失败语义：web 失败重投、其余渠道失败丢弃。
- 新 core 对应实现：HTTP 端点路径与旧 nginx location 完全一致（/sa.gif、/applet-log、/analytics/api/opac3/log），端点重建信封后入 RocketMQ（见 [[behav-rocketmq-migration]]）；本地联调测试页 `docs/test/sdk-local-test.html`。

**Why:** 旧源有多份同名 collect_server 副本，且旧前端走的是废弃代理前缀 `/tcc-behav-collect`，容易查错地方或误判迁移完成度；SDK/nginx/logstash 链路细节只存在于旧版配置和线上请求，仓库代码看不出来。

**How to apply:** 查 behav 旧接口/表结构去 `behav_collect_new/collect_server`；移植前端以 `StBehaCollection` 为蓝本（遵循 [[feedback-old-version-baseline]]、[[feedback-reuse-existing-ui]]）。core 的 meta/statis Controller 路径与旧前端一致且 `implements XxxServiceI`（入站双契约），BFF 可直接 Feign 调用。截至 2026-11-16：BFF 的 behavcontext-client 依赖与 CollectAppController 均整段注释、gt-dev 无 behav 模块——后端 core 迁完但 BFF + 新前端尚未接通；SDK 下载路径由旧 `/receiveRule/download/js` 变为 core `/sdk/download`，对接需核对。

**存储栈现状（2026-12-07 核正，旧记忆里"MongoDB + Kafka"已过时）：**
- 海量行为事件全部落 **Vertica** 列存：`evt_pre_pageview` / `evt_pre_web_click` / `evt_pre_mpv_iew_screen` / `evt_dif_opac_search` / `evt_dif_activity_*` / `sso_access_log` / `OPAC_SEARCH_LOG` / `BOOK_DETAIL_CLICK_LOG`；字段含 `login_id`/`rdid`（借阅证号）、`anonymous_id`（设备指纹）、`ip_*` 归属地、`ua_*`、`keyword`、`element_content`。
- **MongoDB 已废弃**：`LogConsumerServiceImpl` 里 `mongodbService.save` 已注释掉，pom 无 mongo 依赖；旧集合 `track`/`track_<event>` 只存在于老 `log_collect` 库。配置元数据 + `log_user`（账号↔设备指纹映射）+ `ip_info` 落 MySQL/openGauss。通道是 **RocketMQ**（迁移前 Kafka），topic `${app}-${profile}-topic`，tag `log_coll/applet_coll/opac_coll/sso_coll/serverjdk_coll`。
- **本系统没有任何数据销毁机制**：全仓无 `DELETE FROM`/`TRUNCATE`/`DROP TABLE`/`expireAfterSeconds`/retention/归档任务，只有内存缓存 TTL（`OverviewServiceImpl`、`CacheData`）。海量流水与 `log_user` 永久保留——这是合规缺口，不要误以为有清理。

旧库元数据种子线索（2026-11-19）：`behav_collect_lite/src/main/resources/sql/init.sql` 有 event_info/attr_info/event_attr_relation 的插入范例（仅英文示例行，不是生产数据）；`behav_collect_new/collect_server/src/main/resources/db/config_db.sql` 只有 DDL + receive_* 种子。生产元数据（含中文显示名）必须从老 MySQL `log_collect` 导出，不能靠仓库文件反推。