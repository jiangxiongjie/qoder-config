# 踩坑清单与验证

从 analytics-core-service 真实迁移（256 文件，L1-L7）+ 2026-10-14 家族规范核对轮（与 biz 中台约束逐条比对）提炼。**这些"想当然"的做法实测不可行或有坑，务必先读。**

## 一、实测不可行的归位（PRD 原方案被推翻）

| 想当然的做法 | 为什么不行 | 正确做法 |
|---|---|---|
| Job 放 `infrastructure.job.<域>` | Job 依赖 app 层服务接口，会造成 infrastructure → app 反向依赖 | Job 放 `app.job.<域>` |
| 全局 config 放 `starter.config` | 被 app 层注入的 config（如 `AIProps`）会形成 app → starter 循环依赖 | 这类 config 放 `common.config` |
| 域专用 util 放 `infrastructure.util` | 若 util 依赖 app 服务接口（如 `DruidDataSourceUtil`/`GlcdbInfoUtil`），会 infrastructure → app | **以依赖方向为准，不以域归属为准**：依赖 app 的放 `app.service.<域>.util` |
| 每个 Controller 建入站 `I*ServiceI` Feign 契约并 implements | 若本服务无任何外部 Feign 调用方，纯属无用代码 | 先确认是否有外部调用方；无则不建，Controller 直接 `extends BaseController` |
| client 不依赖 domain | DTO 内嵌领域实体时做不到 | 尽量让 DTO 自包含、不内嵌 Entity；实在不行 client→domain（记为待改进技术债） |

## 二、biz-center-common 基础类适配（高频启动失败点）

ofa-common → biz-center-common 切换后，基础类签名可能不一致。**不要假设，先反编译或查 jar 里的真实签名**。analytics 项目补齐了：
- `BaseController.addRestData(...)`（5 个重载）——biz-center-common 未必提供同名基类，analytics 干脆自研 `BaseController` 放 `common.controller`
- `JsonUtil.fromJsonArray(String, Class)`
- `AdminFeign.checkOfaToken(String)`
- `ResultStateEnum` 切到 `cn.com.tcsoft.common.enums.ResultStateEnum`

若某个基础类新 BOM 里没有：在 `<AID>-common` 中自研补齐，或（下策）保留 ofa-common 兜底依赖并存。

## 三、Mapper XML 陷阱（编译期发现不了，启动即失败）

- XML 的 `namespace` 必须 = Mapper 接口**新**全限定名（包名改了极易漏）
- XML 的 `resultType`/`parameterType` 必须指向**存在**的类（老包名的要全改）
- Mapper 泛型从 `BaseMapper<Entity>` 改为 `BaseMapper<XxxDO>` 后，XML 里映射的字段/类型要对齐 DO
- 死文件（对应 Mapper 已删）要清掉
- XML 统一放 **starter** `resources/mapper/`，不放 infrastructure

## 四、批量改包名陷阱

- 用**单词边界**匹配：`cn\.com\.tcc\b`，避免把 `cn.com.tccxxx` 误伤
- 改完必须 grep 验证残留 = 0（`scripts/rename_packages.sh` 自带）
- 物理目录要和 package 声明一致：改完 package 声明后，文件所在目录结构必须同步移动，否则 42 个文件包声明与磁盘目录不符（analytics 踩过的坑）
- 断链 import：包名变了但 import 没跟上的，编译会集中报错，逐个修

## 五、老项目技术债——迁移时顺手治理，但别扩大范围

迁移只做架构改造，**不引入新业务功能**。但以下老项目常见问题应在迁移中一并处理（因为它们会阻碍新架构落地）：
- 明文密钥（bootstrap.yml 里的 AI api-key、README 里的账密）→ 移到 Nacos 加密配置，从仓库删除
- `${}` 拼接 SQL（SQL 注入）→ 迁移时改 `#{}`
- PO 直接透传到 Controller 返回值（泄漏 password 等字段）→ 新架构天然解决（Entity/DO/VO 分离），确保 entry 只返回 VO
- 硬编码内网 IP（docker.host、nacos 地址）→ 配置化，别照搬进新 pom
- 依赖版本冲突（老 fat jar 里 Spring Boot 多版本共存、SNAPSHOT）→ 新 BOM 统一收敛

其余纯代码质量问题（上帝类拆分、命名统一）可记为独立技术债，不在迁移 PR 里做，避免 diff 失控。

## 六、每阶段验证脚本

```bash
cd <目标项目根>

# 单模块编译（每抽出一个模块就跑；-pl 用 artifactId 选择器）
mvn clean install -pl :<CTX>-<module> -am -DskipTests

# 全量编译/打包
mvn clean package -DskipTests

# 反向依赖检查（对 domain/infrastructure/app/entry 各跑一遍，应输出 OK）
mvn dependency:tree -pl :<CTX>-domain | grep -E "infrastructure|app|entry|starter" && echo "FAIL: domain 反向依赖" || echo "OK"
mvn dependency:tree -pl :<CTX>-infrastructure | grep -E "client|app|entry|starter" && echo "FAIL" || echo "OK"
mvn dependency:tree -pl :<CTX>-app | grep -E "entry|starter" && echo "FAIL" || echo "OK"

# 注解归属检查
grep -rl "@TableName\|@TableId" --include=*.java <非 infrastructure 模块> && echo "FAIL: MP 注解泄漏" || echo "OK"
grep -rl "@FeignClient" --include=*.java <非 client 模块> && echo "FAIL: Feign 泄漏" || echo "OK"
grep -rl "@RestController" --include=*.java <非 entry 模块> && echo "FAIL: Controller 泄漏" || echo "OK"

# 包名残留（L1 后应为 0）
grep -rn "cn\.com\.tcc\b" src/ */src/ | wc -l
```

## 七、最终验收清单

**编译期**
- [ ] `mvn clean install` 全 reactor BUILD SUCCESS（root + `<CTX>` 聚合 + 6 业务模块 + starter）
- [ ] 与源项目 Controller 列表 diff 过（`comm -23`），未迁移项已分类：领域逻辑→core / 聚合适配→BFF / 特定馆专用或废弃→不迁
- [ ] 若建了 BFF：路径与 core 一一对应、无数据源/Mapper 依赖、契约分页用 `Page` 不用 `IPage`（见 `references/bff-service-guide.md`）
- [ ] 家族规范核对全绿（`references/family-conventions.md`，收尾必跑）
- [ ] 反向依赖检查全 OK
- [ ] `@TableName/@TableId` 只在 infrastructure 的 `*DO`
- [ ] `@FeignClient` 只在 client
- [ ] 引入的第三方 SDK 包已加入 `@EnableFeignClients` basePackages（漏了编译过、启动才暴露）
- [ ] `@RestController` 只在 entry
- [ ] Mapper XML namespace = Mapper 接口全限定名，resultType 指向存在的类
- [ ] 包声明与磁盘目录一致，断链 import = 0

**启动期**（需 Nacos + Redis 环境）
- [ ] `mvn spring-boot:run -pl <AID>-starter` 或 `java -jar` 启动成功
- [ ] Nacos 注册中心能看到服务，subsystemid 正确
- [ ] Swagger UI 列出全部 Controller

**运行期**
- [ ] 核心 CRUD 接口跑通（新增/详情/分页/编辑/删除各挑一个域验证）
- [ ] 多源 DB 连接测试通过（逐个驱动）
- [ ] 定时 Job 正常调度
- [ ] 外部 Feign 调用（若有）正常

> **诚实报告**：无 Nacos/Redis 环境时，运行期验证做不了，明确告知用户"编译打包已通过，运行期验证待做"，**不要谎报端到端成功**（用户偏好：区分"能编译""能启动""端到端可用"）。

## 八、大爆炸 vs 渐进式

**强烈建议渐进式**：L1（包名+BOM，单模块内跑通）→ L2-L7 每次抽一个模块，每步 `mvn clean install -DskipTests` 成功再进下一步。每阶段独立可编译、可回退。回退方案 = 删除该子模块 + 从根 pom 移除 module + 文件搬回原位。

## 九、存量扁平结构 → context 聚合层收拢（2026-10-14 实操沉淀）

若项目已按旧版"扁平 7 模块"建好（或做到一半想起要对齐 acq 套法），用 `scripts/nest_context_modules.sh <项目根> <服务前缀> <上下文名> <服务根包>` 一键收拢（模块目录搬迁 + 包目录下沉 + 6 段前缀替换 + pom 改造），随后跑编译与残留 grep。

实操要点（analytics 实测）：
- 先备份（tar）并**关闭 IDE**：文件占用会让 `mv` 报 "Device or resource busy"（脚本会自动降级为复制，但旧目录可能删不掉，需关闭占用进程后手动清）
- `@MapperScan` 字符串与 Mapper XML 的 `namespace`/`resultType` 都在替换范围内（脚本已含 xml/yml/properties）
- 完成标志：`mvn -B clean compile` 的 Reactor 出现 `<AID> → <CTX> → <CTX>-* → <AID>-starter` 层级

## 十、Feign / 中台 SDK 集成实测坑（2026-10-16，analytics 接 staff-core-service 沉淀）

### 坑 1：引 SDK 只加依赖、忘加扫描包

- 症状：编译通过，启动报找不到 `XxxServiceI` 的 Bean（`NoSuchBeanDefinitionException` / `UnsatisfiedDependencyException`）。
- 原因：`@EnableFeignClients(basePackages)` 未覆盖对方包，接口不会被注册为 Feign 客户端。
- 正确：`@EnableFeignClients(basePackages = {"本项目根包", "对方服务根包"})`。

### 坑 2：Service 构造器注入 Feign 接口 → 启动 BeanCurrentlyInCreationException

- 症状：`Error creating bean with name 'xxxServiceImpl': ... through constructor parameter N; nested exception is BeanCurrentlyInCreationException: Error creating bean with name '...XxxFeignClient': Requested bean is currently in creation`。
- 为什么迁移后才暴露：老项目 `@Autowired` 字段注入 + 老版本不报；改构造器注入后解析时机提前，撞上 Feign 工厂 bean 的急创建重入（带 `fallback` 的 legacy 接口 + `@Component` 同接口实现会加剧）。
- 修复：Feign 注入加 `@Lazy`（延迟到首次调用再解析）。lombok `@RequiredArgsConstructor` 场景，项目根建 `lombok.config`：

  ```
  config.stopBubbling = true
  lombok.copyableAnnotations += org.springframework.context.annotation.Lazy
  ```

  字段写 `@Lazy private final XxxServiceI xxxService;`；**验证**：`javap -v <生成的类>` 看构造器参数带 `Lorg/springframework/context/annotation/Lazy;`。
- 彻底解法（2026-10-16 实测）：把带 fallback 的 `AdminFeignClient` 整体删除、换官方 staff SDK 后隐患点消失——死接口顺手删，别只 @Lazy 兜。

### 坑 3：按对方工作区代码写 import → 编译报"程序包不存在"

- 原因：对方私服已发布包可能落后于其工作区（staff 实例：工作区是 `client.api.vo.StaffOrgVO`，私服最新 #72 还是 `client.api.odto.StaffOrgODTO`，且方法签名不同：`list(dto)` vs `list()`；顺带发现已发布版有现成的 `userRoleList(userId)` 可直接替代 `getRoleListByUserId`）。
- 正确：以**私服最新制品**为准核对签名——`javap -p -cp <jar> <接口全限定名>`；`maven-metadata` 确认最新构建号；等对方发新版再升级引用。
