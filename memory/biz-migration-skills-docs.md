---
name: biz-migration-skills-docs
description: 浙图中台 COLA 迁移与 JDK17 升级 skill 文档位置（D:\idea\project\biz\skills）及文档与实际私仓制品的差异
metadata:
  type: reference
---

公司级迁移规范与技能文档在 `D:\idea\project\biz`（git `https://gitlab.tcsoft.info:8988/tc-project/biz/biz.git`，master）：

- `skills/cola-arch-migration/`：老单模块→浙图中台 COLA 多模块迁移。`SKILL.md` + `references/`（pom-templates.md、pitfalls-and-verification.md、family-conventions.md、target-architecture.md、bff-service-guide.md、code-templates.md）。
- `skills/upgrade-jdk17-spring.md`：JDK17/Spring Boot 升级清单。文档目标为 Boot 2.7.18 + Spring Cloud 2021.0.9 + SCA 2021.0.6.0；称“两个父 POM 已显式声明 https://maven.aliyun.com/repository/public”，失败后 `mvn -U`。
- 其他：`skills/multi-database-adaptation.md`、`skills/new-module-interface.md`、`skills/remove-bizworks-dependencies.md`；业务实施指引在 `doc/浙图项目迁移至TC版本实施指引.md`。

关键提醒：文档与实际私仓制品有偏差——2026-11-19 核对 `biz-center-dependencies:tc-1.0.2-SNAPSHOT`（-8）与 `bff-dependencies`（-7），`<repositories>` 整段是注释状态、没有 Aliyun；实际版本是 SC 2021.0.5 + SCA 2021.0.5.0，不是文档写的 2021.0.9/2021.0.6.0。以私仓部署的 POM 为准。另：`message-core-service/settings.xml` 指向已下线的 10.19.128.81 且含明文 Nexus admin 口令，不要复用/传播。

见 [[biz-center-bom-gotchas]]、[[tcc-nexus-jenkins-repo]]。
