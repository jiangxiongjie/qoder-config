---
name: tcc-analytics-k8s-deploy
description: 决策分析系统(tcc-analytics)部署事实:交付包位置/镜像tag/端口/Nacos data-id//data 目录/迁 K8s 要点
metadata:
  type: reference
---

决策分析系统（图书馆事务决策支持软件 / 读者服务大数据分析软件），服务名 `tcc-analytics`，生产部署在 jhtsg-prod。

- **交付包**: `E:\archive\新建文件夹\local\部署\决策分析系统`，含 部署手册.md / 部署手册.docx、deploy.sh、deploy.env.example、sql/（analytics_dameng_init.sql、analytics_mysql_init.sql）、nacos/tcc-analytics-prod.yml、nginx.conf.example。
- **镜像**: `docker-hub.tcsoft.info:58083/ofa/tcc-analytics-service`，生产 tag `0.0.5`；老包里还有 `00.00.02-arm64` 和 `latest`，注意节点架构匹配。
- **端口** 20073；HTTP 探活/版本接口 `GET /dev/open-api/version`；启动成功日志关键字 `Started TccAnalyticsApplication`。
- **Nacos**: prefix `tcc-analytics`，配置 data-id 为 `tcc-analytics-prod.yml`（**后缀是 yml，不是 yaml**）；共享配置 `common-config.yml`、`redis-config-prod.yml`、`oss-config-prod.yml`；日志配置用镜像内置 `classpath:logback-spring.xml`（DFP 用的 `logback-spring-file.xml` 不适用）。
- **必须挂 /data**: AI 报告写 `/data/ai/report/`（`ai.reportFileStorePath`），heap dump 写 `/data/dump`。K8s 下没有 deploy.sh 的 mkdir，需要 initContainer 建目录。
- **数据库前置**: 先建模式 `TCC_ANALYTICS` 并执行 `sql/analytics_dameng_init.sql`（约 11 张表 + 种子数据），脚本开头是 DROP TABLE IF EXISTS，只能对空库执行。
- **迁 K8s 的坑**: deploy.sh 里的 `-Dspring.cloud.nacos.discovery.ip=<HOST_IP>` 不能照搬（写死宿主 IP 会让多副本注册成同一 IP），应去掉由 Pod IP 注册；`-v /etc/localtime` 也不需要，TZ env 足够。
- 任务开关 `analytics.creditEvaluateJobEnable` / `holdingSuggestModelingJobEnable` / `notLoanModelingJobEnable` 首次部署全 false，业务验收后再开。
- 前端是开发本地构建的静态包，交付包未含；K8s 下建议打成 nginx 镜像单独部署，或交给现有网关。
- **发版核对（2026-11-23 教训）**：交付用 `docker save` 成 tar.gz；它只打包本机 tag 指向的镜像，save 前不 `docker pull` 就会发旧包；`docker load` 也不会替换运行中的容器（容器仍用旧 imageID）。曾因此线上跑 2026-10-15 构建的 `00.00.02-arm64` 旧 jar（仍带反引号 `` `sql` ``、缺 `detail_route`，切达梦后报错才暴露）。核对法：容器 imageID 对比新镜像 Id；`docker cp` 出 `/app.jar` 后 `unzip -p app.jar BOOT-INF/classes/cn/com/tcc/model/po/RuleConfig.class | grep -a rule_sql`。
- 运行实例实际 Nacos 地址/命名空间/配置后缀见 [[tcc-nacos-instances]]（与仓库 bootstrap、交付包示例可能不一致，部署前核对）。

- **口令明文 landmine（2026-12-07）**：`datasource` 表以明文列存外部数仓（Vertica/Doris/Oracle）账号口令，且 `sql/analytics_dameng_init.sql` 的种子 INSERT 里**直接带着真实口令值**。凡是要交给外部（测评机构、甲方、云盘、备份仓）的文档或脚本，只写表名+行号+处置建议，绝不抄口令值；改库口令后记得轮换脚本内旧值。
- **自有库不是大数据**：`TCC_ANALYTICS` 的 16 张表全是配置/元数据（datasource、glc_info、rule_config 报表 SQL、etl_rule_config 等）；借阅流水/读者档案/信用评分全在外部数仓，按租户 `glc` 前缀拼表名实时查询，不落本库。做数据分级、容量评估、备份方案时按这个边界划分。
- **无留存策略**：无归档、无 TTL、无保留期，仅 `truncate {glc}_cre_sco_result` 重建与临时表 drop。

**How to apply:** 部署/升级/排障决策分析系统时先看交付包手册第 3/4/6 章（建库、Nacos、验证），K8s 侧参数与惯例见 [[tcc-k8s-jhtsg-prod]]。
