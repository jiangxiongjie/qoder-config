---
name: tsg-uti-app-env
description: 浙图中台新环境(tsg-uti-app)服务调用拓扑：tsg-core/tsg-bff 命名空间隔离、feign.instances 网关桥接机制、biz-gateway 路由与常见 503 判因
metadata:
  type: reference
---

浙图中台新环境（2026-11-26 起）：K8s 工作负载部署在命名空间 `tsg-uti-app`，Nacos 为 `10.10.6.221:30850`（地址/账号/v3 API 见 [[tcc-nacos-instances]]）。core 服务在 `tsg-core` 注册+放配置，BFF 在 `tsg-bff`。

**命名空间是硬隔离的：** BFF 的 Nacos 服务发现只查自己注册的那个命名空间，所以 BFF 永远看不到 `tsg-core` 里的 core 实例。不要把 BFF 的 `discovery.namespace` 改成 tsg-core——那会把 BFF 注册进 core 空间，`bff-gateway` 就路由不到它；`config.namespace` 也必须各用各的（改错就读不到自己的 yml）。

**跨空间调用靠 `feign.instances` 桥接：** core 的 client jar 里接口签名为 `@FeignClient(value="xxx-core-service", url="${feign.instances.xxx-core-service:}")`——有值就直连该 URL（路径拼接成 `{url}/{method path}`），为空才回退服务名 LB。回退 LB 时因跨空间必 503，报 `Load balancer does not contain an instance for the service xxx`。清单在 `tsg-bff/common-config.yml` 的 `feign.instances`（约 40 条，值形如 `${feign.url}/<service>`），新加的 core（behav、brain）容易漏登记——漏登记的表现就是上面那条 LB 503。

**新环境有两个网关：** `biz-gateway`（tsg-core，:20000，路由表 `tsg-core/biz-gateway.yml`，41 条，格式 `id: xxx-core-service` / `uri: lb://xxx-core-service` / `Path=/xxx-core-service/**` + `StripPrefix=1`，dfp/analytics/brain/behav 都在）和 `bff-gateway`（tsg-bff，:20000，路由各 `*-admin-service`）。正确链路：前端 → bff-gateway → BFF → biz-gateway → lb://xxx-core-service。

**旧网关失效：** `tsg-bff/common-config.yml` 里 `feign.url` 仍是老值 `http://tc-gateway.tccloud-lsp.svc.cluster.local:9090`，该网关连旧 Nacos，对新环境 core 回 503 `Unable to find instance for xxx-core-service`（响应体带 requestId，是网关返回而非 BFF LB 报错）。判因要点：BFF 自己 LB 报错文案是 "Load balancer does not contain an instance"，网关返回的 503 是 JSON 且 message 为 "Unable to find instance"。

已知缺口（2026-11-26）：`tsg-core` 无 `oss-config-local.yml`（analytics/dfp 引用；缺失只 warn 不阻断启动，但 OSS 功能无配置可用）；analytics 的 bootstrap-test/prod、behav 的 bootstrap-prod 仍指旧 Nacos。

**Why:** 这套隔离+桥接机制一半在 Nacos 配置、一半在依赖 jar 的 @FeignClient 注解里，只读仓库代码或只看一条 503 容易误判成"命名空间配错"或"服务没起来"。

**How to apply:** BFF 调 core 报 503 时按序排查：① 实例是否健康注册在 tsg-core；② 该服务是否登记在 `feign.instances`；③ `feign.url` 是否还指向旧 tc-gateway（应改为 biz-gateway 或直接按服务覆盖 instances）。改 Nacos 配置后必须重启 BFF Pod——`@FeignClient` 的 url 在启动时解析，`refresh: true` 不生效。
