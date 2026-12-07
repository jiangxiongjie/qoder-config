# 家族规范核对清单（迁移收尾必跑）

来源：2026-10-14 对 `analytics-core-service` 与 biz 中台约束（`biz` 仓库 `.cursorrules`、`skills/*`、《浙图项目迁移至TC版本实施指引》）的逐条核对结论，规则均以 `acq-core-service` 实样复核。**每条都附自检命令，收尾时全部跑一遍。**

## 1. HTTP 接口风格：全 POST 化（无 PUT / DELETE）

| 操作 | 规范 | 说明 |
|---|---|---|
| 新增 | `POST /xxx`（裸）或 `POST /xxx/save` | 以参考项目实样为准 |
| 编辑 | **`POST /{id}`** | 禁止 PUT（acq 全仓 0 处 `@PutMapping`） |
| 单删除 | **`POST /delete/{id}`** | 勿用 `@DeleteMapping` |
| 批量删除 | `POST /delete` + `@RequestBody List<Long> ids` | |
| 逻辑删除 / 恢复 | `POST /logic-delete/{id}`、`POST /logic-recovery/{id}` | 路径沿用 |
| 分页 / 详情 | `GET /page`（对象绑定）、`GET /{id}` | 不变 |

> 迁移时若延用老项目的 PUT/DELETE，按此表转换后必须输出**前端契约变更清单**（逐端点列"原方法路径 → 新方法路径"），前端联调前同步。

```bash
grep -rho "@PutMapping\|@DeleteMapping" <entry 模块>/src --include=*.java | wc -l   # 目标 0
```

## 2. 命名规范

| 项 | 规范 | 常见反例 |
|---|---|---|
| 入参 DTO | `XxxFormDTO`（写）/ `XxxSearchDTO`（查） | `XxxFormDto`、`XxxSearchDto` 同包混用 |
| 出参 ODTO | `XxxODTO` / `XxxListODTO`（odto 包统一） | `XxxVO` / `XxxVo` 混用 |
| 应用服务接口 | `XxxService`，**无 I 前缀** | `IXxxService` |
| 分页基类 | `PageDTO`（`.common.model.dto`），字段 **`current` / `size`**（家族基类实测即 current/size，**勿改 pageNum/pageSize**） | 自造 `PageDto` |
| 后缀大小写 | 全统一大写 `DTO/ODTO`，同包内不得混用 | 同包 `FormDto` + `FormDTO` 并存 |

> 类名重命名**不影响 JSON**（Jackson 按属性名序列化）；分页**字段名**是请求契约，别顺手改。

```bash
grep -rnE "[A-Za-z0-9_]+Dto\b|[A-Za-z0-9_]+Vo\b|[A-Za-z0-9_]+VO\b" <src> --include=*.java | wc -l   # 目标 0
grep -rn "public interface I[A-Z]" <app 模块>/src --include=*.java | wc -l   # 目标 0
```

## 3. 事务与注解

- 写操作：`@Transactional(rollbackFor = Exception.class)` —— **必须带 `rollbackFor`**（默认只回滚 RuntimeException）。
- Swagger 全套：`@Api(tags)` + 每方法 `@ApiOperation` + `@ApiModel/@ApiModelProperty`（网关 SDK 接口扫描依赖这些元数据）。
- `@PathVariable` / `@RequestParam` **显式写 `name`**（家族红线：省略 name 会导致解析失败）。

```bash
grep -rn "@Transactional" <app 模块>/src --include=*.java          # 逐行确认带 rollbackFor
```

## 4. 逻辑删除

- DO 挂 `@TableLogic`；**禁止**在 Wrapper 手写 `.eq(XxxDO::getDeleted, 0)`（自动追加，手写纯冗余）。
- 未挂 `@TableLogic` 的存量表用 `setDeleted` 手工删除/恢复，需单独标注；能用 `deleteById` 的别用 `updateById` 兜。

```bash
grep -rn "getDeleted" <infrastructure 模块>/src --include=*.java | wc -l   # 目标 0
```

## 5. domain 层纯净（红线）

- 禁 `org.springframework.*`、禁 MP 注解与 `Model<T>`；`IPage` 出现在 domain 仓储接口是家族接受的折中。
- 运行时对象（`JdbcTemplate`、连接、`HttpServletRequest`…）不进 domain —— 归 `app.service.<域>.util` 或 infrastructure（案例：`GlcdbInfo` 从 `domain.value` 迁到 `app.service.dwmodel.util`）。

```bash
grep -rn "import org.springframework" <domain 模块>/src --include=*.java | wc -l   # 目标 0
```

## 6. 主键与表

- 新表：`@TableId(type = IdType.ASSIGN_ID)`（雪花）；存量自增（`AUTO`）保留并记录，不强制改造（涉及数据迁移）。
- 建表脚本按项目约定；走家族三库 Flyway 的项目见多库规范（MySQL/OceanBase/GaussDB 同步）。

## 7. 迁移清单项（《实施指引》对照）

- [ ] 服务版本 / 内部模块版本 `tc-` 前缀（按发版策略）
- [ ] starter 引入 `tc-api-sdk`（网关注册；`server-addr` / `appKey` 由网关管理员提供）
- [ ] BFF 调用场景：新接口在 `gw_biz_app_api_auth` 为 `bff-internal-app` 授权
- [ ] 无外部 Feign 调用方时**不建**入站双契约（Controller 不 implements `XxxServiceI`）
- [ ] Mapper XML `namespace` = Mapper 接口全限定名、`resultType` 指向存在的类（**编译期查不出，启动即失败**）

## 8. 批量重命名操作要点（实测踩坑）

- 兜底替换用 `s/([A-Za-z0-9_]+)Dto\b/$1DTO/g`；**`\bFormDto\b` 匹配不到 `XxxFormDto` 内部**（字母-字母无边界），必须用无左边界写法。
- `Vo\b` / `VO\b` → `ODTO` 前先全仓枚举 token（`grep -rhoE "[A-Za-z0-9_]+Vo\b|[A-Za-z0-9_]+VO\b" | sort -u`），确认无意外词。
- **I 前缀接口用精确 token 列表替换**（`\bIXxxService\b`），不要泛化 `I[A-Z]`（会误伤 `IRest`/`IDGenerate`/`InitDataJob`/`InfoCenterServiceImpl`）；`IXxxServiceImpl` 这类 impl 因右边界不匹配需单列。
- 大小写改名（`XxxDto.java`→`XxxDTO.java`）在 NTFS 上要用**两段 mv**（`mv a a.tmp && mv a.tmp B`）。
- 改类名/包名前先 `grep` XML / ftl / yml 里的字符串引用；改完编译 + 残留 grep 双验证。

## 9. 一键自检套餐（收尾跑）

按项目替换 `<ctx>`（如 analyticscontext）：

```bash
grep -rho "@PutMapping\|@DeleteMapping" <ctx>/<ctx>-entry/src --include=*.java | wc -l            # 0
grep -rnE "[A-Za-z0-9_]+Dto\b|[A-Za-z0-9_]+Vo\b" <ctx> --include=*.java | wc -l                  # 0
grep -rn "public interface I[A-Z]" <ctx>/<ctx>-app/src --include=*.java | wc -l                  # 0
grep -rn "getDeleted" <ctx>/<ctx>-infrastructure/src --include=*.java | wc -l                   # 0
grep -rn "import org.springframework" <ctx>/<ctx>-domain/src --include=*.java | wc -l            # 0
grep -rn "@Transactional" <ctx>/<ctx>-app/src --include=*.java                                   # 每处都有 rollbackFor
grep -rn "namespace=" <project>-starter/src/main/resources/mapper/                               # 与 Mapper 接口全限定名逐一对齐
```

## 10. Feign 双向使用规范（对外发布 / 引入他方）——2026-10-16 沉淀

**先分清方向**：`@FeignClient` 的 `value` 指向谁 —— 指向自己 = 对外发布的 SDK（被调）；指向别人 = 出站客户端（主调）。

| | 对外（被调 / 发布 SDK） | 引他方（主调 / 消费 SDK） |
|---|---|---|
| 代码 | 在自己 client 模块写 `XxxServiceI`（`@FeignClient` 指向自己）+ DTO/ODTO | **不写接口**，引对方包后直接注入调用 |
| 服务端 | Controller `implements XxxServiceI`（双契约，编译期锁 URL） | — |
| 联合动作 | client 包发布私服供他方依赖 | pom 引对方 client 包 + `@EnableFeignClients` 加对方包 |

**SDK 标准注解（acq 实样）**：

```java
@FeignClient(value = "服务名", url = "${feign.instances.服务名:}", path = "/xxx", contextId = "XxxServiceI")
```

- `value`：服务在 Nacos 的注册名
- `url` 占位符：直连覆盖开关（配了走直连，不配回落注册中心）
- `path`：接口统一前缀，服务端 Controller 类级 `@RequestMapping` 对齐
- `contextId`：客户端隔离键（多接口共用同一服务时必须区分，可按 contextId 单独配超时）

**原则**：谁提供服务谁发布 SDK；接口不手抄——缺方法让对方加接口发版，只升版本号。对方是老服务无 SDK（ofa-admin 等）才本地手写兜底；中台化后（staff-core-service 等替代）删兜底换官方 SDK。核对签名以**私服已发布制品**为准（对方工作区代码可能超前于已发布版本）。
