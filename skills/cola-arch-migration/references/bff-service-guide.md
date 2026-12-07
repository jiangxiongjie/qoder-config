# BFF / admin-service 配套指南

来源：2026-10-19 `wisdom-admin-service` 落地实操（对标 `staff-admin-service`）+ `wisdom-admin-web` / `tcc-analytics-prod` 盘点结论。**core 迁移（L1-L7）完成后，前端若为独立管理平台，按本指南补 BFF 层。**

## 一、先定位：BFF 是不是"迁移接收方"

**不是。** 常见误解：把 core 迁移后剩下的老 Controller 全塞进 BFF。正确判断顺序：

1. 先 diff 源项目与 core 的 Controller，确认迁移覆盖率
2. 未迁移的 Controller 按性质分流：
   - **领域逻辑**（直连库/数仓、有 Mapper/Service 实现）→ 继续迁 core
   - **聚合/适配**（多来源拼装、无自有数据、纯转发+VO）→ 进 BFF
3. 若源项目已 100% 迁入 core（如 tcc-analytics-prod 28 个 Controller 中 27 个已迁，仅剩特定馆专用的 ActivityStat），则 **BFF 是新建适配层**，不是迁移接收方

```bash
# 迁移完整性核对（在项目父目录执行）
find <源项目>/src -name "*Controller.java" -exec basename {} .java \; | sort > /tmp/src.txt
find <core>/<ctx>-entry -name "*Controller.java" -exec basename {} .java \; | sort > /tmp/core.txt
comm -23 /tmp/src.txt /tmp/core.txt   # 仅在源项目：未迁移，逐个判断
comm -13 /tmp/src.txt /tmp/core.txt   # 仅在 core：迁移期新增
```

## 二、何时建 BFF / 何时不建

| 信号 | 结论 |
|---|---|
| 管理前端独立部署、需要页面级 VO/枚举文案/树结构 | 建 BFF |
| 一个前端调用 2 个以上 core 的数据 | 建 BFF（聚合价值） |
| 需要统一鉴权/菜单权限/操作日志 | 建 BFF |
| 前端只调一个 core、且接口形态即页面形态 | 不建，前端直连 core |
| BFF 只是原样转发、无任何转换 | 不建，纯负担 |

**范围原则：一个 admin-service 聚合多个 core**（staff-admin-service 聚合 10+ 个 `*context-client`），对应一个统一管理前端（如 wisdom-admin-web）。**不要 1 个 core 配 1 个 admin**。

**推进方式：渐进式。** 先只接一个域（如 analytics），跑通"前端 → BFF → Feign → core"链路，再按需加域。不要一次覆盖前端全部 20 个服务前缀——会退化成超级单体网关。

## 三、项目骨架（对标 staff-admin-service）

```
<service>-admin-service/
├── pom.xml                          # parent: bff-dependencies
├── Dockerfile
├── .gitignore
├── README.md
└── src/main/
    ├── java/cn/com/tcsoft/
    │   ├── XxxAdminApplication.java # 排除 DataSourceAutoConfiguration
    │   ├── config/                  # FeignDecoder、GlobalProperties...
    │   ├── controller/<域>/         # 按业务域分包
    │   ├── service/<域>/ + impl/    # Feign 调用 + ODTO→VO + 聚合
    │   └── model/vo/<域>/           # 面向前端的 VO
    └── resources/
        ├── bootstrap.yml            # 端口、应用名、subsystemid、flyway=false
        ├── bootstrap-local.yml
        └── bootstrap-dev.yml
```

**pom 关键点**：

- parent `cn.com.tcsoft:bff-dependencies:tc-1.0.1-SNAPSHOT`
- 依赖 `bff-common`、`bff-gateway-sdk` + 各 core 的 `*context-client`
- 每个依赖排除 `bwaf-*` 四个包（同 staff-admin）
- **不引入**数据源/MyBatis/Flyway

**启动类**：

```java
@EnableScheduling
@EnableDiscoveryClient
@EnableFeignClients(basePackages = {"cn.com.tcsoft"})   // 含各 client SDK 包
@SpringBootApplication(exclude = {DataSourceAutoConfiguration.class})
public class XxxAdminApplication { ... }
```

**端口命名**：BFF 与 core 错开且可对应，如 core `20073` → BFF `30073`；`subsystemid` 同端口号。

## 四、开发规范：一条接口的完整链路

### 4.1 core 侧（提供契约）

```java
// client 模块
@FeignClient(value = "<core 服务名>", url = "${feign.instances.<core 服务名>:}",
             path = "/ruleFolder", contextId = "RuleConfigFolderServiceI")
public interface RuleConfigFolderServiceI {

    @GetMapping("/list")
    RestData<Page<RuleConfigFolderODTO>> list(
        @RequestParam(value = "projectId", required = false) Integer projectId);
}
```

```java
// entry 模块：Controller implements 契约，HTTP 接口只实现一次
@RestController
@RequestMapping("/ruleFolder")
public class RuleConfigFolderController extends BaseController
        implements RuleConfigFolderServiceI { ... }
```

- 入参 `XxxFormDTO` / `XxxSearchDTO`，出参 `XxxODTO` / `XxxListODTO`
- **分页出参用 `com.baomidou.mybatisplus.extension.plugins.pagination.Page`（具体类），不要用 `IPage` 接口**——Feign/Jackson 无法反序列化接口类型
- 契约是"对外发布 SDK"方向；只有 BFF 调用时也必须建，BFF 靠它编译期校验签名

### 4.2 BFF 侧（消费契约 + 适配前端）

```java
// Controller：路径与 core 完全一致
@RestController
@RequestMapping("/ruleFolder")
public class RuleConfigFolderController {

    @Autowired
    private RuleConfigFolderService service;

    @GetMapping("/list")
    public RestData<Page<RuleConfigFolderVO>> list(
            @RequestParam(value = "projectId", required = false) Integer projectId) {
        return service.list(projectId);
    }
}
```

```java
// ServiceImpl：Feign 调用 + ODTO → VO
@Service
public class RuleConfigFolderServiceImpl implements RuleConfigFolderService {

    @Autowired
    private RuleConfigFolderServiceI ruleConfigFolderServiceI;

    @Override
    public RestData<Page<RuleConfigFolderVO>> list(Integer projectId) {
        RestData<Page<RuleConfigFolderODTO>> result = ruleConfigFolderServiceI.list(projectId);
        Page<RuleConfigFolderODTO> data = result.getData();

        Page<RuleConfigFolderVO> page = new Page<>();
        page.setCurrent(data.getCurrent());
        page.setSize(data.getSize());
        page.setTotal(data.getTotal());
        page.setPages(data.getPages());
        page.setRecords(BeanUtil.copyToList(data.getRecords(), RuleConfigFolderVO.class));

        return RestData.addRestData(page);
    }
}
```

**硬规则**：

| 项 | 规则 |
|---|---|
| 路径 | BFF 与 core 保持一致，网关 strip 前缀后前端零改动 |
| 数据 | BFF 不连数据库、不写业务 SQL、不算业务规则 |
| 转换 | ODTO→VO 收敛在 BFF Service；VO 只放页面需要的字段 |
| 分包 | `controller/<域>`、`service/<域>`、`model/vo/<域>`，按域隔离 |
| 权限 | BFF 统一 `@RequiresPermissions`，权限码按域命名（`analytics.rule.delete`） |

### 4.3 什么情况只改一边

| 改动 | core | BFF |
|---|---|---|
| 业务规则、校验、SQL、计算 | 改 | 不动 |
| 前端字段形态、文案、VO 结构 | 不动 | 改 |
| 接口签名/入参/出参 | 改契约 + Controller | 跟着改（编译期强制） |
| 新增/删除接口 | 加/删契约 + Controller | 加/删 Controller + Service + VO |

## 五、配置规范

### 5.1 能写什么 / 不能写什么

| 配置 | BFF | 说明 |
|---|---|---|
| 端口、应用名、subsystemid | ✅ | 必须与 core 不同 |
| Nacos discovery/config | ✅ | 骨架与 core 相同，namespace 按 BFF 体系（如 `bff-*`） |
| Feign 超时/日志 | ✅ | 按 core 分组，只需差异化配置 |
| 日志（logstash/file） | ✅ | 同家族规范 |
| 数据源、MyBatis、Flyway | ❌ | 排除 DataSourceAutoConfiguration |
| 业务配置（租户、AI key、数仓） | ❌ | 出现即职责越界 |
| Redis/MQ/ES | 按需 | 只在 BFF 真用到时开启 |

**Nacos 是按 data-id 隔离的**，不存在"多个服务共用一份 yml"。BFF 接 10 个 core，也只需在 `feign.client.config` 里为少数需要差异化超时的 core 加几行，其余走服务发现。

### 5.2 本地调试：直连本地 core，不动服务器 Nacos

Nacos 上的 `feign-config.yml` / `<服务名>.yml` 常把 `feign.instances.<core>` 指向 tc-gateway（K8s 内部域名）。本地开发应覆盖：

```yaml
# bootstrap-local.yml
spring:
  cloud:
    nacos:
      config:
        # 本地配置优先，避免远程 feign.instances 覆盖
        override-none: true
        shared-configs:
          # 本地调试不拉取 feign-config.yml
          # - data-id: feign-config.yml

feign:
  instances:
    analytics-core-service: http://localhost:20073

bff:
  shiro:
    anon:
      - /ruleFolder/**
      - /error
```

兜底（IDEA VM options，系统属性优先级最高）：

```
-Dspring.cloud.nacos.config.override-none=true
-Dfeign.instances.analytics-core-service=http://localhost:20073
```

**只改本地文件，不改服务器 Nacos。** dev/test/prod 仍走 Nacos 网关配置。

## 六、常见问题

### Q1: Feign 报 `HTTP状态码 -1` / `RetryableException`，地址是 tc-gateway

- 本质：Feign **连接层失败**（K8s 内部域名本地无法解析），不是 core 返回错误
- 根因：Nacos 的 `feign.instances.<core>` 指向 tc-gateway，且覆盖了本地配置
- 处理：见 §5.2（注释 feign-config + `override-none` + 本地 instances）
- 注意：`bff-common` 的 `FeignAuth` 只加签名头（BIZ-USER-INFO 等），**不改 URL**，排障时不要盯错方向

### Q2: 启动报数据源错误

检查启动类是否 `exclude = DataSourceAutoConfiguration.class`，以及是否误引入了 JDBC 依赖或 core 的数据源配置。

### Q3: Feign 返回 null / 反序列化失败

- 分页用 `Page` 具体类，不用 `IPage`
- 确认 `FeignDecoder` 生效
- 确认 `RestData<T>` 泛型与契约声明一致

### Q4: 本地配置改了不生效

Nacos 配置默认优先级高于本地 `bootstrap-local.yml`。用 `override-none: true` 或 VM 系统属性覆盖；确认 IDE 已重新编译（`target/classes/*.yml` 已更新）。

### Q5: BFF 接多个 core 后配置会不会乱

不会，只要守住：① 每个 core 只加 Feign 差异化配置；② 业务配置不进 BFF；③ 依赖版本统一由 BOM 管；④ 路径/权限码按域前缀命名。单个 yml 超过 300~500 行时，用 Nacos `extension-configs` 拆文件，不用拆服务。

## 七、验收清单（BFF 层）

**编译期**
- [ ] `mvn clean package -DskipTests` BUILD SUCCESS
- [ ] BFF Controller 路径与 core 一一对应
- [ ] BFF 无 `@TableName` / Mapper / DataSource 依赖
- [ ] 契约分页类型为 `Page`，不是 `IPage`
- [ ] `@EnableFeignClients` 覆盖所有引用的 client 包

**运行期**
- [ ] Nacos 能看到 BFF 服务，subsystemid 正确
- [ ] 本地：`curl localhost:<core端口>/<path>` 与 `curl localhost:<bff端口>/<path>` 返回一致（BFF 多 VO 转换）
- [ ] 日志中 Feign 目标地址正确（本地为 `localhost:<core端口>`，环境为网关/服务发现）
- [ ] 鉴权放行仅限 local profile

> 诚实报告：只验证到"接口返回 200"不够，要说明"页面是否可用、链路是否端到端"。区分"能编译""能启动""前端可用"。
