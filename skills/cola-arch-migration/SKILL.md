---
name: cola-arch-migration
description: Migrate a legacy single-module Spring Boot service (cn.com.tcc / ofa-common based) to the 浙图中台 (biz-center) COLA multi-module architecture used by acq-core-service and analytics-core-service. Use when the user asks to 迁移架构 / 改造为 COLA / 拆多模块 / 切 biz-center-dependencies / 对齐中台架构, or names a legacy project + a reference project (acq-core-service) and wants the same skeleton (context 聚合层 + common/client/domain/infrastructure/app/entry/starter，即 acqcontext / analyticscontext 套法). Drives an incremental L1-L7 migration with compile/dependency verification at each step, plus a final family-conventions checklist and an optional L8 BFF/admin-service companion (bff-dependencies, one admin aggregating multiple core services, Feign SDK consumption, local direct-connect debugging). Also use when the user asks to 建 admin-service / BFF / 管理后台对接层 / 补管理端接口 / 一个 admin 接多个 core.
---

# COLA 中台架构迁移

## Overview

把一个老的单模块 Spring Boot 服务（典型特征：`cn.com.tcc` 包名、`ofa-dependencies` 父 BOM、`ofa-common` 脚手架、经典 controller/service/mapper/model 三层）改造成浙图中台标准的 **7 模块 COLA 架构**，与 `acq-core-service` / `analytics-core-service` 同构。

目标形态：父 pom（`packaging=pom`）+ 上下文聚合层 `<context>context/`（内含 `<context>context-{common,client,domain,infrastructure,app,entry}` 六个业务 jar，即 acqcontext / analyticscontext 套法）+ 根级 `<service>-starter` 启动 jar；业务按域横铺到每个 jar 内，Entity/DO/DTO/ODTO 四层解耦，Repository 接口在 domain、实现在 infrastructure。业务包根 = `<service>.<context>context.<layer>`（如 `cn.com.tcsoft.analytics.analyticscontext.domain`），启动类在服务根包。**context 聚合层套法是家族对齐必须项（acq/analytics 实测），不是可选项。**

**核心原则：增量迁移，每阶段独立可编译、可回退，不做大爆炸。** 参考 `analytics-core-service` 是从 `tcc-analytics-prod` 迁移而来的真实产物，本 skill 的流程和模板均从该次迁移验证提炼。

## 何时使用

- 用户说"参照 acq-core-service / analytics-core-service 把 X 项目迁移到中台架构"
- 用户说"拆多模块 / 改 COLA / 切 biz-center-dependencies / 对齐中台治理体系"
- 老项目是单模块 + ofa 体系，需要接入浙图中台（统一 BOM、Nacos 治理、可独立发布 client SDK）
- core 迁移完成后，用户要为独立管理前端补 BFF / admin-service（参照 staff-admin-service），或询问"一个 admin 是否聚合多个 core / Nacos 配置怎么组织"

## 前置：必须先收集的输入

迁移前向用户确认或从源项目推断以下参数，缺失的用 AskUserQuestion 一次问齐（不要逐个问）：

| 参数 | 示例（analytics-core-service） | 来源 |
|---|---|---|
| 源项目路径 | `D:\idea\project\tcc-analytics-prod` | 用户给 |
| 目标项目路径 | `D:\idea\project\analytics-core-service` | 用户给（新项目目录） |
| 参考项目路径 | `D:\idea\project\acq-core-service` | 默认 acq，可让用户指定 |
| 包名 | 服务根包 `cn.com.tcsoft.analytics`；业务包根 `cn.com.tcsoft.analytics.analyticscontext` | 从 artifactId 推；业务包根 = 服务根包 + `.<context>context` |
| groupId | `cn.com.tcsoft` | 固定 |
| artifactId | `analytics-core-service` | 用户给 |
| 父 BOM 版本 | `biz-center-dependencies:tc-1.0.1-SNAPSHOT` | 参照 acq 根 pom，须先验证私服已发布 |
| 端口 / subsystemid | `20073` / `200073` | 保留源项目端口；subsystemid 参照 acq 规则 |
| 业务域清单 | `core / dwmodel / readerbehavior / aireport` | 从源项目子包划分推断 |

**第一步动作**：读参考项目 `acq-core-service` 的根 pom、starter pom、启动类、一条完整业务链路（Entity/DO/Repository/RepositoryImpl/Mapper/app service/controller），把真实签名作为模板基线。不要凭记忆写 biz-center-common 的类签名——见 `references/pitfalls-and-verification.md`。

## 迁移流程（L1-L7，增量）

每个阶段完成后必须跑验证脚本（`references/pitfalls-and-verification.md` §验证清单），通过了才进下一阶段。任何阶段失败按该阶段的回退方案退回，不硬推。

> **模块套法（家族对齐必须项）**：业务模块统一收在上下文聚合层内 —— `<context>context/<context>context-{common,client,domain,infrastructure,app,entry}`，聚合 pom artifactId = `<context>context`；parent 链：子模块 → `<context>context` → 根 pom，starter 留在根级。扁平 7 模块是历史形态；存量扁平项目用 `scripts/nest_context_modules.sh` 一键收拢（也适用于本次 analytics 之后的新项目）。L2-L7 中"新建 X 子模块"均指 `<context>context-X`。

### L1 — 包名 + 父 BOM 切换（不动模块结构）
最低风险的基础步。在目标目录从源项目复制全部内容（排除 `.git/target/logs/.idea/*.sql dump`），然后：
1. 物理搬目录：`src/main/java/cn/com/tcc` → `src/main/java/<新顶层包路径>`（含 test）
2. 批量改包名：用 `scripts/rename_packages.sh` 改 `package`/`import`，脚本自带残留校验（必须 0 残留）
3. 改根 pom：父 BOM `ofa-dependencies` → `biz-center-dependencies`，groupId → `cn.com.tcsoft`，artifactId → 新名，`ofa-common` → `biz-center-common`
4. 改 `bootstrap.yml`：`spring.application.name`、加 `subsystemid`；改 `bootstrap-{env}.yml` 的 nacos data-id
5. 验证：`mvn validate` 通过（确认新父 BOM 能从私服拉到）

### L2 — 抽 common 模块
新建 `common` 子模块，搬入枚举/常量/通用工具/异常/通用 config。common 只依赖 `biz-center-common`，**不得**依赖任何其他业务模块。

### L3 — 抽 client 模块
新建 `client` 子模块，搬入 DTO（入参）/VO（出参）/**出站** `@FeignClient` 接口。
- 关键决策：**入站 Feign 双契约（`I*ServiceI` + Controller implements）只在有外部服务调用本服务时才建**。analytics 项目实测无外部调用方，直接取消，只保留出站 Feign。先问用户"本服务是否被其他服务 Feign 调用"。
- **出站 Feign 优先引对方已发布的中台 SDK**（如 `staffcontext-client`），不手抄接口复刻。引入三步：pom 依赖 + `@EnableFeignClients(basePackages)` 加对方包 + 注入接口调用（**漏扫描包 = 编译过、启动报找不到 Bean**）。老 ofa 兜底接口（ofa-admin 的 `AdminFeign` 等）在对应中台服务有 SDK 后删除替换。
- `@FeignClient` 注解**只能**出现在 client 模块。

### L4 — 抽 domain 模块
新建 `domain` 子模块。把老的 `model/po/*` 拆成两份：
- 纯领域 Entity（**去掉所有 MyBatis-Plus 注解和 `Model<T>` 继承**）→ `domain.model.<域>.*`
- 统计/分析类值对象 → `domain.value.<域>.*`
- 新建 Repository 接口 → `domain.repository.<域>.*`（继承 `BaseRepository<T,ID>`）
- domain **不得**依赖 client/infrastructure/app/entry/starter。

### L5 — 抽 infrastructure 模块
新建 `infrastructure` 子模块：
- Mapper → `infrastructure.tunnel.database.<域>.*`（泛型从 Entity 改为 DO）
- 新建 `XxxDO`（承载 `@TableName/@TableId/@TableField/@TableLogic`）→ `infrastructure.tunnel.dataobject.<域>.*`
- 新建 `XxxRepositoryImpl extends BaseRepositoryImpl`（DO↔Entity 转换收敛在此）→ `infrastructure.repository.<域>.*`
- 5 个 DB 驱动集中声明在本模块 pom
- infrastructure **不得**依赖 client/app/entry/starter。
- **Job 不放这里**（见 pitfalls：Job 依赖 app 服务会造成反向依赖，放 `app.job.<域>`）。

### L6 — 抽 app + entry 模块
- `app`：Service 接口 → `app.api.<域>.*`，实现 → `app.service.<域>.*`（**去掉 `extends ServiceImpl`，改注入 Repository，app 层不再出现 MyBatis-Plus**），域专用 util → `app.service.<域>.util`，Job → `app.job.<域>`。app 依赖 client/infrastructure/domain/common。
- `entry`：所有 Controller 集中 → `entry.service.<域>.*`。`@RestController` **只能**在 entry。Controller `extends BaseController`，用 `addRestData(...)` 包装，注入 app 的 Service 接口。entry 依赖 client/app/common。

### L7 — 抽 starter 模块
- 根 pom 改 `packaging=pom` + 聚合全部子模块 + `dependencyManagement` 锁子模块版本
- 新建 `starter`：启动类（参照 `references/code-templates.md` 的启动类模板）+ `bootstrap*.yml` + `logback*.xml` + `mapper/*.xml` + Flyway `db/` + `Dockerfile`
- starter pom 依赖 entry + spring-boot-starter-web/actuator + nacos discovery/config + openfeign，配 `spring-boot-maven-plugin` repackage
- **全局 config 归位以依赖方向为准**：被 app 层注入的 config（如 `AIProps`）放 common，不放 starter（否则 app→starter 循环）。
- 验证：`mvn clean package` 出 fat jar；启动验证需 Nacos/Redis 环境，若无环境则明确告知用户"运行期验证待做"，不谎报成功。

### L8 — BFF / admin-service 配套（按需，core 部署后）

管理前端独立部署时补 BFF 层。**详细指南见 `references/bff-service-guide.md`**，核心要点：

1. **BFF 不是迁移接收方**：先 `comm` diff 源项目与 core 的 Controller 列表。未迁移的 Controller 中，领域逻辑继续迁 core，只有聚合/适配（多来源、无自有数据、纯转发+VO）才进 BFF；若源项目已全部迁完，BFF 是**新建适配层**。
2. **一个 admin 聚合多个 core**（对标 staff-admin-service 接 10+ 个 `*context-client`），不要 1 core : 1 admin。渐进式接入：先跑通一个域，再按需加域，不要一次覆盖前端全部服务前缀。
3. **项目形态**：单模块、parent `bff-dependencies`、`@SpringBootApplication(exclude = DataSourceAutoConfiguration.class)`、端口与 core 错开（如 core 20073 / BFF 30073）、依赖 `bff-common` + `bff-gateway-sdk` + 各 `*context-client`。
4. **一条接口三段式**：core client 契约（`XxxServiceI` + DTO/ODTO）→ core Controller `implements` 契约 → BFF Controller/Service/VO；**BFF 路径与 core 保持一致**，网关 strip 前缀后前端零改动。
5. **配置只写骨架**：端口、应用名、Nacos、Feign、日志；不写数据源/MyBatis/业务配置。Nacos 按 data-id 隔离，不存在多服务共用一份 yml；每个 core 通常只需几行 Feign 配置。
6. **本地调试直连 core**：`bootstrap-local.yml` 注释 `feign-config.yml` + `spring.cloud.nacos.config.override-none: true` + `feign.instances.<core>: http://localhost:<port>`。只改本地，不改服务器 Nacos。
7. **分页契约用 `Page` 具体类**（`com.baomidou.mybatisplus.extension.plugins.pagination.Page`），不要用 `IPage`——Feign/Jackson 无法反序列化接口类型。
8. **排障提示**：Feign 报 `HTTP状态码 -1` / `RetryableException` 且目标为 tc-gateway，是本地无法解析 K8s 内部域名导致的连接失败，不是 core 业务错误；`bff-common` 的 `FeignAuth` 只加签名头、不改 URL。

## 依赖约束矩阵（编译期强制，违反即 build 失败）

| 模块 | 允许依赖 | 禁止依赖 |
|---|---|---|
| common | biz-center-common | 所有业务模块 |
| domain | common, biz-center-common | client/infrastructure/app/entry/starter |
| infrastructure | domain, common, DB 驱动, MyBatis-Plus, Druid | client/app/entry/starter |
| client | domain, common, biz-center-common, openfeign | infrastructure/app/entry/starter |
| app | client, infrastructure, domain, common | entry/starter |
| entry | client, app, common | infrastructure/starter |
| starter | entry（间接全部）+ spring-boot | — |

注解归属硬约束：`@TableName/@TableId` 只在 infrastructure 的 `*DO`；`@FeignClient` 只在 client；`@RestController` 只在 entry。

## Resources

- `references/target-architecture.md` — 完整模块拓扑（context 聚合层套法）、包名约定、业务域横铺规则、目录骨架
- `references/code-templates.md` — 从真实产物验证过的代码模板：启动类、BaseRepository/BaseRepositoryImpl、Entity/DO/Repository/RepositoryImpl/Mapper/app service/controller 完整链路
- `references/pom-templates.md` — 根 pom + 聚合 pom + 7 个子模块 pom 模板（含依赖约束）
- `references/pitfalls-and-verification.md` — 实测踩坑清单（哪些"想当然"的归位不可行）、biz-center-common 签名适配、每阶段验证脚本与最终验收清单
- `references/family-conventions.md` — **家族规范核对清单**（HTTP POST 化 / 命名 / 事务 / 逻辑删除 / domain 纯净 / 主键 / 迁移清单项 + 自检 grep 套餐），迁移收尾必跑
- `references/bff-service-guide.md` — **L8 BFF/admin-service 指南**：定位边界、何时建/不建、项目骨架、接口三段式、配置分层、本地直连 core、tc-gateway 排障、BFF 验收清单
- `scripts/rename_packages.sh` — 批量改 package/import + 残留校验（L1 用）
- `scripts/nest_context_modules.sh` — 把扁平 7 模块收拢为 `<context>context/` 聚合层（存量项目对齐用）
