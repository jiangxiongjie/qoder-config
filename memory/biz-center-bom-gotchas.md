---
name: biz-center-bom-gotchas
description: TCC 父 BOM tc-1.0.1→tc-1.0.2 连带变化：Boot2.7 禁循环引用、bootstrap 需 starter、import 校验、openGauss 驱动、springfox 兼容类、druid 1.2.23；tc-1.0.2 冷构建缺 nacos/seata/messaging(父 POM 未声明 Aliyun、私仓代理 502)
metadata:
  type: reference
---

TCC 中台父 BOM `biz-center-dependencies` 两个版本的差异（2026-11-18 实测）：

| | tc-1.0.1 | tc-1.0.2 |
|---|---|---|
| Spring Boot | 2.3.12 | 2.7.18 |
| Spring Cloud | Hoxton.SR12 | 2021.0.5 |
| Spring Cloud Alibaba | 2.2.9 | 2021.0.5.0 |
| bootstrap.yml | 默认启用，直接生效 | 必须显式加 `spring-cloud-starter-bootstrap` |
| config-client | 2.2.x，无 import 校验 | 3.1.3，未配 `spring.config.import` 时启动报 `No spring.config.import property has been defined` |
| nacos-client | 1.x（HTTP） | 2.2.0（gRPC） |

- `biz-center-common` 会传递引入 `spring-cloud-starter-config`，即使服务只用 Nacos 也会触发上面的 import 校验。
- `biz-center-common` 还**传递引入 `rocketmq-spring-boot-starter 2.0.4`**（pom 不写也有）：自动配置的 `defaultMQProducer()` 只创建不启动，`RocketMQTemplate.afterPropertiesSet()` 统一 start；若工程自定义 DefaultMQProducer bean 并提前 start，会二次 start 抛 `The producer service state not OK, maybe started once, RUNNING`（连锁报在 rocketMQTemplate/transactionHandlerRegistry）。2.0.4 消费端不支持批量消费与消费端 ACL（批量 2.1.0 才有且写死 32/批）。
- **Boot 2.7 默认禁止循环引用**（2.3 允许）：迁移服务里 app 层 Service 互相注入会启动报 "dependencies of some of the beans form a cycle"；兄弟工程惯例是改为依赖 domain repository 解环，不要加 `spring.main.allow-circular-references`（analytics/acq/dfp/brain/message 都没开）。
- **openGauss 驱动**：`org.opengauss:opengauss-jdbc`（BOM 管版本 5.1.0-og）需各工程 infrastructure pom **显式声明**（analytics/acq/dfp/brain 都有）；漏了启动报 `ClassNotFoundException: org.opengauss.Driver`（Druid/flyway 初始化数据源即触发，与 flyway.enabled 无关）。
- `flyway-core` 被钉在 **4.2.0** 的原因：openGauss JDBC 元数据声明为 PG 9.2，Flyway 5+ 社区版不再支持。
- **springfox 3.0.0（biz-center-common 传递引入，spring.factories 强制注册 OpenApiAutoConfiguration）与 Boot 2.7 不兼容**：启动炸 `documentationPluginsBootstrapper` NPE `PatternsRequestCondition.getPatterns() condition is null`（Boot 2.6+ 默认 PathPatternParser）。**`spring.mvc.pathmatch.matching-strategy=ant_path_matcher` 放 bootstrap.yml 实测无效**（2026-11-18 验证：target/classes 里配置存在但 NPE 依旧——bootstrap 属性落在父(引导)环境，主上下文 @ConfigurationProperties/WebMvcProperties 绑定只看主环境属性源）；application.yml 或 main 里 setDefaultProperties 理论可行，但用户反感临时新增配置文件。**正确修法（公共包 2026-11-17 16:23 快照已内置）**：`cn.com.tcsoft.common.config.SpringfoxCompatibilityConfiguration`（@Configuration(proxyBeanMethods=false) + @ConditionalOnWebApplication(SERVLET)，WebMvcConfigurer.configurePathMatch + 静态 BeanPostProcessor 过滤 PathPattern handler mappings），非 spring.factories 注册、**靠组件扫描 `cn.com.tcsoft.common` 激活**：acq 扫 `cn.com.tcsoft` 自动生效；behav 只扫 `cn.com.tcsoft.behav`，需启动类 `@Import(SpringfoxCompatibilityConfiguration.class)`；dfp 发（scanBasePackages=`cn.com.tcsoft.dfp`）2026-11-24 同样在 `DfpApplication` 加该 `@Import` 后 NPE 消失。**analytics 不报不是配置差异**——它扫包也到不了 common，其运行镜像/依赖早于 11-17 公共包变更（springfox+兼容类均该快照才进公共包），用新快照重构同样会踩。
- **druid 与 openGauss**：BOM 管 `com.alibaba:druid` 1.1.20，不识别 `jdbc:opengauss`（dbType null），StatFilter 解析驱动初始化语句 `RESET ROLE` 报 "merge sql error"（每物理连接一条，非致命）。behav 2026-11-18 升 1.2.23，但版本覆盖最初只写在 `behavcontext/pom.xml`，**starter 是根 pom 的兄弟模块、继承不到**（starter 依赖树仍是 BOM 1.1.20，线上旧包 1.1.17）；2026-12-17 已把 druid 1.2.23 的 dependencyManagement 移到根 `pom.xml`（starter 实测解析 1.2.23）。即使 1.2.23，解析器仍不支持 RESET ROLE；无 druid 监控面板时把 Nacos 数据源 `filters: stat,slf4j` 改为 `filters: slf4j`（去掉 stat，删 `druid.stat.*` connection-properties）即可清零。BOM 的 druid.version 属性改不动，须在工程自己的 dependencyManagement 显式声明。
- 只加 `spring.cloud.config.import-check.enabled=false` 只能消错：bootstrap*.yml 仍不加载，Nacos 配置依旧为空。正确做法是加 `spring-cloud-starter-bootstrap`（建议再设 `spring.cloud.config.enabled=false` 关掉 Config Server 客户端，避免探测 localhost:8888）。
- 覆盖 imported BOM 的 property 无效（如 `nacos.client.version`）；要改版本须在工程自己的 dependencyManagement 里显式声明。
- 受影响的同族 core 服务：brain、analytics、dfp、behav（都从 tc-1.0.1 迁到了 tc-1.0.2）。
- 这也是"analytics 以前不用加、现在同样会报"的原因，不是 analytics 特殊。

- **tc-1.0.2 的第三方依赖未在私仓缓存时，冷构建会卡在依赖解析**（2026-11-19 实测）：`biz-center-common:tc-1.0.2-SNAPSHOT` 带入 `spring-cloud-starter-alibaba-nacos-discovery/config 2021.0.5.0`、`spring-cloud-starter-alibaba-seata 2021.0.5.0`、`spring-messaging 5.3.31`、`spring-boot-starter-undertow 2.2.28.Final`；私仓代理 502 时这些坐标全部 404。业务服务若走 Tomcat（`spring-boot-starter-web`），应从 `biz-center-common` 排除 `spring-boot-starter-undertow`（brain 早已排除；dfp/analytics/behav 2026-11-19 补上），否则 Undertow 只是无用的第二容器，还会多 3 个缺失包。`spring-messaging` 经 nacos-config 链条带入，不能靠排除 nacos-client 去掉。
- **tc-1.0.2 父 POM 的仓库声明与 skill 文档不一致**：私仓里 `biz-center-dependencies:tc-1.0.2-SNAPSHOT`（-8）和 `bff-dependencies`（-7）的 `<repositories>` 整段是注释状态，未声明 `https://maven.aliyun.com/repository/public`；实际版本是 Spring Cloud 2021.0.5 + SCA 2021.0.5.0，而 `biz/skills/upgrade-jdk17-spring.md` 写的是 SC 2021.0.9 + SCA 2021.0.6.0。以私仓制品为准，见 [[biz-migration-skills-docs]]、[[tcc-nexus-jenkins-repo]]。
- `biz-center-common` 里 seata-spring-boot-starter 直接声明 1.4.1，但工程 BOM 会覆盖成 SCA 管的 1.6.1（依赖树实测）。
- **analytics 实际踩坑与修复（2026-12-19，tc-1.0.2 + JDK17 首次本地冷启动）**：① springfox NPE：`AnalyticsApplication` 已加 `@Import(SpringfoxCompatibilityConfiguration.class)`（scanBasePackages 不含 common）；② Spring Cloud 2021 移除 Ribbon：starter 必须显式加 `spring-cloud-starter-loadbalancer`，否则空 url 的 Feign（如 staffcontext-client 的 `StaffOrgServiceI`）启动报 `No Feign Client for loadBalancing defined`；本地 `discovery.enabled=false` 还需在 bootstrap-local 配 `feign.instances.staff-core-service: http://localhost:20001`（否则实际调 staff 找不到实例）；③ Spring 5.3 起 `allowedOrigins("*")` + `allowCredentials(true)` 抛 `IllegalArgumentException`，analytics 已直接删掉 core 的 CORS 配置（WebConfig.addCorsMappings + bootstrap.yml `cors.enabled`）：浏览器只经 BFF/网关同源访问，core 是内部服务不应自带 CORS；④ core 启动类 `@EnableFeignClients` 已收窄为只扫 `cn.com.tcsoft.staff`（原扫 `cn.com.tcsoft.analytics` 会多注册 26 个 BFF 用的无用 Feign Bean）。

- **biz-center-common 的 WebConfigurer 用严格 ObjectMapper，会让 Feign 因上游新增字段直接失败（2026-12-19 线上实证）**：`cn.com.tcsoft.common.config.WebConfigurer.configureMessageConverters` 新建 `MappingJackson2HttpMessageConverter` 并塞入 `new ObjectMapper()`（未关 `FAIL_ON_UNKNOWN_PROPERTIES`，默认 true）。Spring Cloud OpenFeign 的 `SpringDecoder` 复用 MVC 的 message converters，所以任一 Feign 客户端（staff/message 等）的上游服务在 ODTO 里新增字段时，老版本 client jar 会抛 `UnrecognizedPropertyException: Unrecognized field "xxx" ... not marked as ignorable`。实例：dfp-core-service 线上打包旧 `staffcontext-client`，staff-core 返回新增 `openingMode` → `loadUsers()` 异常被 catch 成空列表 → 审核站内信 `[dfp-notice] 跳过站内信`。规避：核心服务与上游 client 快照同步重建；根治：在服务自己的 Feign 配置里定义宽松 `Decoder`（关闭 FAIL_ON_UNKNOWN_PROPERTIES），不要依赖 Boot 的 `spring.jackson.*`（被这里的 new ObjectMapper 绕过）。

**Why:** 升级 BOM 时只关注 JDK 17 容易漏掉这些连带变化，表现为与业务无关的启动失败或构建失败。
**How to apply:** 任何迁到 tc-1.0.2 的 core 服务，starter 模块都应有 `spring-cloud-starter-bootstrap`；排查启动失败先对照此表。见 [[tcc-nacos-instances]]、[[brain-local-startup-state]]。
