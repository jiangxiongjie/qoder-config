# 目标架构详解

参考产物：`analytics-core-service`（从 `tcc-analytics-prod` 迁移而来，2026-10 已收拢为 `analyticscontext` 套法）；标准样板：`acq-core-service`。

## 1. 模块拓扑

父 pom（`packaging=pom`）聚合**聚合模块 + 启动模块**；6 个业务模块收在 `<context>context/` 聚合层内（acq = `acqcontext`，analytics = `analyticscontext`）：

```
<artifactId>/                          (root pom, groupId=cn.com.tcsoft, packaging=pom)
├── <context>context/                  (聚合 pom, artifactId=<context>context, packaging=pom)
│   ├── <context>context-common        通用：枚举/常量/工具/异常/通用config/BaseController
│   ├── <context>context-client        @FeignClient(出站) + DTO(入参) + ODTO(出参)
│   ├── <context>context-domain        Entity(纯领域) + query + value + repository接口 + 领域service
│   ├── <context>context-infrastructure Mapper + DO + RepositoryImpl + DB驱动 + 基础设施工具
│   ├── <context>context-app           Service接口(api) + ServiceImpl(service) + event + job + 域专用util
│   └── <context>context-entry         所有 Controller 集中层
└── <artifactId>-starter               启动类(服务根包) + bootstrap*.yml + logback + mapper/*.xml + Flyway db + Dockerfile
```

**parent 链**：`<context>context-X` → `<context>context` → 根 pom；starter 直接挂根 pom。

依赖方向（编译期强制）：
```
starter → entry → app → {client, infrastructure} → domain → common
client → domain, common
infrastructure → domain, common
```
关键反向禁止：domain 不依赖 infrastructure（Repository 接口在 domain、实现在 infrastructure，依赖倒置）；infrastructure 不依赖 client/app/entry；app 不依赖 entry/starter。

## 2. 顶层包名约定

服务根包 = `cn.com.tcsoft.<业务名>`（如 `cn.com.tcsoft.analytics`，仅启动类用）；业务包根 = 服务根包 + `.<context>context`（如 `cn.com.tcsoft.analytics.analyticscontext`）。各层包前缀（下称 `<业务包根>`）：

```
<业务包根>.client.api.<域>                        @FeignClient 接口（出站）
<业务包根>.client.api.dto.<域>                    入参 DTO（XxxFormDTO / XxxSearchDTO）
<业务包根>.client.api.odto.<域>                   出参 ODTO（XxxODTO / XxxListODTO）
<业务包根>.app.api.<域>                           Service 接口（XxxService，无 I 前缀）
<业务包根>.app.service.<域>                       Service 实现（XxxServiceImpl）
<业务包根>.app.service.<域>.util                  域专用工具类
<业务包根>.app.job.<域>                           定时任务（@Scheduled / XXL-Job）
<业务包根>.app.event.<域>                         事件发布/监听
<业务包根>.domain.model.<域>                      纯领域 Entity
<业务包根>.domain.query.<域>                      查询对象
<业务包根>.domain.value.<域>                      值对象（统计/分析类）
<业务包根>.domain.repository.<域>                 Repository 接口（extends BaseRepository）
<业务包根>.domain.repository                      BaseRepository（根，跨域共享）
<业务包根>.domain.service.<域>                    领域服务
<业务包根>.infrastructure.repository.<域>         RepositoryImpl（extends BaseRepositoryImpl）
<业务包根>.infrastructure.repository              BaseRepositoryImpl（根，跨域共享）
<业务包根>.infrastructure.tunnel.database.<域>    Mapper 接口
<业务包根>.infrastructure.tunnel.dataobject.<域>  DO（带 MyBatis-Plus 注解）
<业务包根>.infrastructure.util                    基础设施工具（不依赖 app 的）
<业务包根>.entry.service.<域>                     Controller
<业务包根>.common.enums|constant|util|exception|config|controller|model   通用
<服务根包>                                        启动类（starter 模块）
```

命名与收尾核对细则见 `references/family-conventions.md`（如出参统一 `*ODTO`、无 I 前缀、`PageDTO` 基类字段 `current/size`）。

## 3. 业务域横铺

老项目按顶层子包（如 `ads/advance/ai` + 根 controller/service/mapper/model）分域。迁移时给每个域起一个英文代号，代码在每个 jar 内都按 `<层>.<域>.*` 铺开。示例（analytics）：

| 域代号 | 中文 | 老子包 |
|---|---|---|
| core | 核心（规则/字典/数据源/…） | 根 `controller/service/mapper/model` |
| dwmodel | 数仓建模 | `ads/` |
| readerbehavior | 读者行为分析 | `advance/` |
| aireport | AI 报告/问数 | `ai/` |

**域划分方法**：读老项目顶层子包 + Controller 分组，与用户确认域清单和代号，再逐文件映射。

## 4. 文件类型归位决策表（老 → 新）

| 老位置 | 新位置 | 注意 |
|---|---|---|
| `model/po/Xxx.java`（带 MP 注解） | 拆两份：`domain.model.<域>.Xxx`（去注解）+ `infrastructure.tunnel.dataobject.<域>.XxxDO`（留注解） | Entity 与 DO 字段一致，靠 `DataConvertUtil.copy` 互转 |
| `model/dto/*` | `client.api.dto.<域>.*` | 入参 |
| `model/vo/*` | `client.api.odto.<域>.*` | 出参 |
| `model/analyse/*`、统计值对象 | `domain.value.<域>.*` | |
| `mapper/XxxMapper.java` | `infrastructure.tunnel.database.<域>.XxxMapper` | 泛型 `BaseMapper<XxxDO>`（原为 Entity） |
| `service/IXxxService` | `app.api.<域>.XxxService`（**去 I 前缀**） | 去掉 `extends IService<T>` |
| `service/impl/XxxServiceImpl` | `app.service.<域>.XxxServiceImpl` | 去掉 `extends ServiceImpl`，改注入 Repository；写操作 `@Transactional(rollbackFor = Exception.class)` |
| `controller/XxxController` | `entry.service.<域>.XxxController` | `extends BaseController`；映射全 POST 化（编辑 `POST /{id}`、删除 `POST /delete/{id}`，无 PUT/DELETE） |
| `enums/*`、通用 `util/*` | `common.enums` / `common.util` | |
| 域专用 `util/*` | `app.service.<域>.util`（**以依赖方向为准，不是域归属**） | 若 util 依赖 app 服务接口，绝不能放 infrastructure |
| `job/*`、`ads/job/*` | `app.job.<域>.*` | Job 依赖 app 服务，不能放 infrastructure |
| `config/*`（缓存/校验/CORS） | `common.config` | 被 app 注入的 config（如 AIProps）也放 common，不放 starter |
| `feign/*Client`（出站） | `client.api.<域>.*` | `@FeignClient` 只能在 client |
| 启动类 | starter 模块 `<顶层包>.XxxApplication` | 建议改名对齐 `<Biz>Application` |
| `bootstrap*.yml`/`logback*.xml`/`mapper/*.xml`/`db/` | starter `resources/` | Mapper XML 统一放 starter，不放 infrastructure |

## 5. Mapper XML 位置

所有 `XxxMapper.xml` 放在 **starter 模块** `src/main/resources/mapper/`（不在 infrastructure）。XML 的 `namespace` 必须等于 Mapper 接口全限定名，`resultType` 必须指向存在的类（迁移后包名变了，这两处极易漏改，编译期发现不了、启动即失败）。

## 6. 资源与配置

- 只有 `bootstrap.yml` + `bootstrap-{local,dev,test,prod}.yml`，业务配置（数据源/redis/rocketmq 等）全部托管 Nacos 共享配置，本地不写 `application.yml`。
- Nacos 同时做注册中心和配置中心，namespace 按环境区分（biz-dev/biz-prod）。
- 建表/变更走 Flyway `db/migration/V1.n__yyyyMMdd.sql`。
- 日志 `logback-spring.xml`，按 springProfile 区分环境，可挂 LogstashTcpSocketAppender。
