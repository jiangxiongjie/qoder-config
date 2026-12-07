---
name: brain-migration-project-mapping
description: 智慧大脑(武汉data-view-api-wuhan)中台化各工程对应关系:brain-core-service/BFF/前端/端口/菜单权限/网关注册案例
metadata:
  type: reference
---

武汉理工智慧大脑（老服务 `data-view-api-wuhan`，端口 8848、context `/datav`，大屏 ws + 管理端一体）中台化各工程对应（2026-11-16 落定）：

- **新 core**：`D:\idea\project\brain-core-service`（服务名 brain-core-service，端口 20075 / subsystemid 200075；服务根包 `cn.com.tcsoft.brain`，业务包根 `cn.com.tcsoft.brain.braincontext`，context 聚合层 7 模块家族套法）
- **BFF**：并入 `wisdom-admin-service`（端口 30073），brain 域前缀 `BffApiPrefixes.BRAIN = /tcc-brain`；前端请求路径 `/wisdom-admin-service/tcc-brain/xxx`
- **老源**：`D:\idea\project\data-view-api-wuhan`（CAS SSO 过滤器链在 src/.../datav/auth/cas；doc/ 有 P6上线配置指南.md、统一身份认证集成方案 docx）；cas.* 配置块属老部署遗产，新 core/BFF 无代码读取
- **前端**：`D:\idea\project\wisdom-admin-web-gt-dev`（Vue3.5 + ant-design-vue 4.x + Pinia——用户纠正过：不是 Vue2 的 wisdom-admin-web）；wisdom-admin-web 的 `views/wisdomBrain` 是温州旧版功能基线；gt-dev 菜单动态路由 component 指向 views 相对路径（如 `wisdomBrain/config/paramConfig/Index`）
- **端口占用**：staff-core 20001、analytics-core 20073、dfp-core 20074、brain-core 20075；wisdom-admin BFF 30073、staff-admin 4560(dev)
- **菜单表**：`ofa_menu`（库 tcc-ofa-dev，生产换对应库），列 menu_id/parent_id/menu_name/path/component/sort/hidden/subsystem_id；案例 SQL 在 `wisdom-admin-web-dev/migration/attachment_menu.sql`、`ofa_menu_convert.sql`
- **权限码**：冒号三段 `域:资源:操作`（实样 `dfp:dfpColumn:insert`），BFF Controller 用 `@RequiresPermissions` 挂载
- **网关注册**：starter 引 `com.tc:tc-api-sdk:1.0.0`（acq 实样）；网关库 `gw_biz_app_api_auth` 为 `bff-internal-app` 授权接口
- **Nacos 案例**：analytics-core-service 的 bootstrap-prod.yml（namespace prod、shared-configs 模式）；BFF 本地直连 core 用 `feign.instances.<服务名>: http://localhost:<端口>`
- **构建**：所有 mvn 命令带 `-Dmaven.repo.local=D:/idea/maven-repository`；gt-dev 的 .vue script 内 JSX 不可用（vite 未开 jsx 插件），customRender 用 h() 渲染函数
- 设计/计划/上线文档：老项目 doc/ 目录（设计方案、P6上线配置指南、展示端搭建计划）
