---
name: feedback-local-over-shared-config
description: 本地调试优先用本地配置和本地服务，不要修改共享的服务器 Nacos
metadata:
  type: feedback
---

涉及 Nacos 等共享配置中心时，本地调试优先通过本地 profile 配置或启动参数覆盖，不要直接修改服务器上的共享配置。

**Why:** 服务器 Nacos 通常被多个环境和同事共用，改动会影响他人；用户在排查 Feign 路由问题时明确要求"在本地改，不要动服务器上的 nacos"。

**How to apply:** 本地调试先找本地 `bootstrap-{profile}.yml` 或 `-D` 启动参数的覆盖方案；确实需要改共享配置时先说明影响范围并征得确认。`dev`/`prod` 的配置保持原样。

**本地联调优先本地起服务（2026-10-22）：** 用户明确说"我本地启动,前后端调试吧,不用访问线上的"。能在本地复现的联调，优先本地启动 core/BFF + 前端代理/本地环境变量覆盖，不依赖线上网关；确实无法本地化的登录/菜单等再走线上，并明确说明哪些链路仍在线上。

**新业务配置放 Nacos、bootstrap-local 只连不内联（2026-11-16）：** 新增数据源/业务配置不要在 bootstrap-local 里写 `<占位符>` 内联——bootstrap-local 只负责连 Nacos（lsp-core-local 命名空间拉 brain-core-service.yml），实际配置统一放 Nacos，并维护 `docs/nacos/brain-core-service.yml` 案例文件供复制导入。注意共享 local 命名空间里开关类配置默认 false（如 brain.interlib-dw.enabled），避免影响其他本地联调同事；用户原话"本地bootstrap-local文件不要这样写,直接连nacos即可,给我案例nacos上的配置文件"。
