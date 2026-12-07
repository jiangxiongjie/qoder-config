---
name: feedback-remove-dead-config
description: 用不到的遗留配置整块剔除(配置表/样例/注释),不留"无需配置"说明行——说明本身会误导
metadata:
  type: feedback
---

迁移/清理时发现没有任何代码读取的遗留配置 key，把配置级引用（README 配置表行、Nacos/本地样例、注释说明）全部删除，不要保留"本服务不读取、无需配置"这类注记。

**Why:** 2026-11-16 brain-core-service 清理 cas.*（老版 SSO 四件套 + upload-img-url）时，我曾在配置表和样例注释里留"无需配置"说明行，用户明确说"cas 用不到就剔除掉吧,避免误导"——key 出现在配置文档里就会让人误以为是本服务的配置项。

**How to apply:** 先 grep 确认无代码消费再删；同名业务功能（如 CAS 用户授权绑定管理页、brain.auth-user 白名单）是真实功能要保留，只删配置级引用。部署侧够不到的配置（Nacos/ConfigMap/服务器文件）给精确删除片段交用户执行，不承诺代改。相关 [[feedback-requirement-scope-validation]]。