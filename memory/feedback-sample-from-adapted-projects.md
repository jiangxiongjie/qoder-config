---
name: feedback-sample-from-adapted-projects
description: 中台网关注册/Nacos/菜单权限/K8s Deployment 等配置交付时,从已适配项目挖实样做案例模板,用户自填正式环境
metadata:
  type: feedback
---

上线配置类交付（网关注册、Nacos 配置、菜单 SQL、权限码、BFF 直连）时，先从已适配项目挖真实样例做成"可照抄案例模板"（占位符标注），用户自己写正式环境；不要凭空造表结构，也不要写死生产值。

**Why:** 用户原话"网关nacos那些，你给我案例就好，我在写到正式环境。具体倒是可以参考我已经适配好的几个项目"；已适配项目实样经过生产验证，格式以实际平台为准。
**How to apply:** 写 P6/上线配置类文档前，先 grep 参考项目（acq-core-service、analytics-core-service、wisdom-admin-service、staff-admin-service、wisdom-admin-web-dev/migration）的 bootstrap-prod.yml、菜单 migration SQL、@RequiresPermissions 实样、tc-api-sdk 依赖，提炼为模板交付。参见 [[feedback-menu-permission-deliverables]]、[[brain-migration-project-mapping]]。
