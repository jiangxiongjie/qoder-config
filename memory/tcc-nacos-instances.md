---
name: tcc-nacos-instances
description: TCC Nacos 拓扑：lsp-* 命名空间在 lsp-nacos:80 与 NodePort 10.10.6.220:30848（gRPC 31848 可用）；8848/9848 是另一套老 Nacos
metadata:
  type: reference
---

TCC 环境实测（2026-11-18）存在多套 Nacos/入口：

| 入口 | 内容 | 协议/结果 |
|---|---|---|
| `lsp-nacos.tccloud.com:80`（HTTP ingress） | 命名空间 public、lsp-bff-dev、lsp-bff-local、lsp-core-dev、lsp-core-local | 仅 HTTP；2.x 客户端按 +1000 找 gRPC(1080) 不通 → 配置全部拉空 |
| `10.10.6.220:30848`（NodePort） | 与上面同一套（lsp-* 命名空间、同一份配置） | HTTP 30848 + gRPC 31848 都通；nacos-client 2.2.0 可正常拉取 |
| `lsp-nacos.tccloud.com:8848` + `9848` | 另一套老 Nacos：public/dev/test/local，没有 lsp-core-local | 端口完整但命名空间不对 |
| `tc-public-nacos.tccloud.com`（biz 侧） | biz-dev / biz-prod 等命名空间（namespace ID 就是名称本身）；共享配置含 rocketmq-config.yml 等；message-core-service 等新中台工程用这套 | `/nacos/v1/cs/configs`、`/nacos/v1/console/namespaces` **无鉴权可读** |

- 本地 core 服务优先用 `server-addr: 10.10.6.220:30848`；实测 nacos-client 2.2.0 `getConfig` 能返回 `brain-core-service.yml` 内容，不需要再钉 1.4.2。
- 若坚持 `http://lsp-nacos.tccloud.com`（80），必须用 nacos-client 1.x（1.4.2 走 HTTP 可读）；2.2.0 会逐条 `Ignore the empty nacos configuration`，最终数据源缺失。1.3.2 与 SCA 2021.0.5.0 不兼容（缺 `NacosLogging`）。
- 客户端版本随父 BOM：`tc-1.0.1` → SCA 2.2.9（Nacos 1.x）；`tc-1.0.2` → SCA 2021.0.5.0（Nacos 2.2.0）。与 JDK 17 无关。
- 验证方法：`GET http://<addr>/nacos/v1/cs/configs?dataId=<id>&group=DEFAULT_GROUP&tenant=lsp-core-local`；gRPC 端口 = HTTP 端口 + 1000（30848→31848）。实测两套 Nacos 的 v1 配置读取 API 均**无需登录**，可直接 curl 读共享配置（如 rocketmq-config.yml 的真实内容）。
- 覆盖 imported BOM 的 `nacos.client.version` property 无效；要钉客户端版本必须在工程自己的 dependencyManagement 里显式声明。
- tcc-analytics 生产（2026-11-23 实测）：运行实例连 `10.100.100.10:6847`、namespace `public`，共享配置 dataId 为 `tcc-analytics-prod.yaml`；而仓库 `bootstrap-prod.yml` 写的是 `10.103.43.76:8848` / namespace `prod`，两者不一致——以运行实例实际连接的 Nacos 地址/命名空间为准，不要按仓库 bootstrap 排查。

**浙图中台新环境 Nacos（2026-11-26 起，tsg 系列）：** `10.10.6.221:30850`，账号 `tsg-uti-app` / `Gztsg@Dev2026#01`（非 globalAdmin，namespace 列表接口 403，但配置读写可访问）。命名空间只有 `public` / `tsg-bff` / `tsg-core`；**没有 `tsg-biz`**——某些配置模板注释里的 "tsg-biz" 就是 BIZ 侧，实际应填 `tsg-core`。core（*-core-service）的配置和服务注册都在 `tsg-core`，BFF（*-admin-service、bff-gateway）都在 `tsg-bff`。调用拓扑/网关见 [[tsg-uti-app-env]]。

- 该实例是 Nacos 3.x：v1 的 console/cs/ns API 全部 404。登录仍用 `POST /nacos/v1/auth/users/login`（返回 accessToken）；查询改用 v3 admin API（header `accessToken`）：服务列表 `/nacos/v3/admin/ns/service/list?namespaceId=<ns>&pageNo=1&pageSize=200`、实例 `/nacos/v3/admin/ns/instance/list?namespaceId=<ns>&serviceName=<svc>&groupName=DEFAULT_GROUP`、配置 `/nacos/v3/admin/cs/config?dataId=<id>&groupName=DEFAULT_GROUP&namespaceId=<ns>`。
- SCA 2021.0.5.0：`spring.cloud.nacos.server-addr` / `username` / `password` 写顶层即可，config 与 discovery 会继承（metadata 默认值 `${spring.cloud.nacos.*}`），不必两处重复。

**How to apply:** core 服务配置为空/数据源缺失时，先用 HTTP API 确认配置确实存在，再核对 server-addr 与 nacos-client 版本/协议；不要误判为 Nacos 配置未导入或 JDK 问题。见 [[biz-center-bom-gotchas]]、[[brain-local-startup-state]]。
