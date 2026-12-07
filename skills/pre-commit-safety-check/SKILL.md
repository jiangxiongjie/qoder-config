---
name: pre-commit-safety-check
description: 提交/发版前的发布安全自检。当用户要求提交代码、生成或确认 commit message、提交前检查、打包部署、上线发版、整理部署交付包，或问“可以提交了吗 / 帮我看看再提交 / 写个 commit message”时使用。检查线上后端服务是否已屏蔽 swagger-ui.html、doc.html 等接口文档入口，以及部署后能否通过 /readme.txt、/version、/version/info 等 HTTP 入口直接用浏览器读取当前版本标识（commit、分支、构建时间）。先给自检结论和证据，再给 commit message；不代替用户执行 commit。
---

# 提交前发布安全自检

## 何时执行

- 生成 commit message 之前（每次都要，不因改动小跳过）
- 用户说：提交、commit、提交前看一下、可以提了吗、帮我写提交信息
- 用户说：打包、部署、发版、上线、交付部署包、写部署说明
- 用户明确说“跳过检查”时才跳过

本 skill 只检查和起草，不执行 `git commit` / `git push`，除非用户另行明确要求。

## 输出顺序（硬性）

1. **发布安全自检**：两项，各标 ✅通过 / ⚠️待确认 / ❌风险，附证据（`文件:行` 或 Nacos 配置项）
2. 出现 ⚠️/❌ 时，给最小修复动作（改哪个开关、加哪条规则），并问是否先修再提交
3. **commit message**（用户要才写；未要求提交时只做提醒）
4. 一句话说明证据边界，例如“生产配置在 Nacos，本地仓库无法验证”

不要用 ⚠️ 阻塞用户；只有 ❌（线上接口文档可能暴露）才建议先修后提。

## 检查一：线上接口文档入口必须屏蔽

以下任一在线上可访问都算风险：

| 技术栈 | 风险路径 |
|---|---|
| Springfox / Swagger2 | `/swagger-ui.html`、`/swagger-ui/`、`/swagger-resources/**`、`/v2/api-docs` |
| Knife4j | `/doc.html`、`/v3/api-docs`、`/v3/api-docs/swagger-config`、`/webjars/**` |
| springdoc | `/swagger-ui/**`、`/v3/api-docs/**` |
| 同风险面 | actuator：`/actuator/env`、`/actuator/beans`、`/actuator/configprops` |

检查顺序：

1. 定位该服务生产配置：`application-prod.yml|properties`、`bootstrap-prod.*`、`application-prd.*`、`application-online.*`；同时看 `application.yml` 的默认值是否被生产 profile 覆盖
2. 搜索开关关键字：`springfox.documentation.enabled`、`knife4j.enable`、`knife4j.production`、`springdoc.api-docs.enabled`、`springdoc.swagger-ui.enabled`、`swagger.enabled`、`doc.html`
3. 判定：
   - 生产配置显式关闭（`false`）或 `knife4j.production=true` → ✅
   - 生产未覆盖、默认开启 → ❌
   - 开关位于 Nacos / 配置中心、仓库不可见 → ⚠️，列出需要核对的 key
   - 已关闭但鉴权白名单仍放行文档路径 → ⚠️（当前 404，但开关一开就暴露；建议删除白名单或按环境隔离）
   - 开关开启且白名单放行 → ❌
4. 若仓库含网关/BFF：检查路由是否把上述路径转发到公网；网关层应直接拒绝，而不是只靠下游服务
5. 验收标准：线上访问返回 **404**。返回 200 是暴露；返回 401/403 也会暴露入口存在

最小修复（按栈选一条）：

```yaml
# Springfox
springfox:
  documentation:
    enabled: false
# Knife4j
knife4j:
  enable: false        # 或 production: true
# springdoc
springdoc:
  api-docs:
    enabled: false
  swagger-ui:
    enabled: false
```

网关示例：在路由/过滤器层拦截上述路径并返回 404；不要仅依赖鉴权返回 403。

Nacos 等共享配置：只提示用户在控制台核对或修改，不擅自改共享配置。

## 检查二：readme.txt 必须能通过浏览器 / HTTP 直接读取

目标：部署完成后，不登录服务器、不登录系统，打开 URL 就能确认当前跑的是哪个版本。参考 dataz-bi-all 的成熟做法。

| 入口 | 返回 | 用途 |
|---|---|---|
| `GET /readme.txt` | `text/plain` | 浏览器直接打开 |
| `GET /version` | `text/plain` | 同内容别名 |
| `GET /version/info` | `application/json` | 监控/脚本解析 |

实现要点（缺一不可）：

1. **构建时注入**：`readme.txt` 在 `mvn package` 时生成到 `target/classes/`，随 jar 更新；不要手工维护 `src/main/resources/readme.txt`（否则永远是 dev/unknown）
   - Maven 用 `maven-antrun-plugin` 执行 `git rev-parse HEAD` / `--abbrev-ref HEAD` + `tstamp`，`echo` 到 `target/classes/readme.txt`；或用 `git-commit-id-plugin`
   - 仓库里有静态 `readme.txt` 且内容是 `dev` / `unknown` → ⚠️ 说明构建注入已失效
2. **Controller 读取 classpath**：启动或请求时读 classpath `readme.txt`，按 `key: value` 解析；同时提供 text 和 JSON 两个入口
3. **免登录放行**：Shiro `anon` / Spring Security `permitAll` 精确放行 `/version`、`/version/info`、`/readme.txt` 三个路径；不要放行 `/version/**`，更不要连带放行接口文档路径；只允许只读 GET
4. **上下文路径和网关**：确认 nginx 反代 / BFF 路由 / `server.servlet.context-path` 下可访问，例如 `http://host:8028/dataz_bi/readme.txt`
5. **内容边界**：只输出版本元数据；禁止输出数据库连接、密码、密钥、内网路径、环境变量。免登录入口等于公开面

代码骨架（Spring + Shiro，参考 dataz-bi-all）：

```java
@GetMapping(value = {"/version", "/readme.txt"}, produces = "text/plain;charset=UTF-8")
public @ResponseBody String version() {
    return VersionUtil.getVersion();
}

@GetMapping(value = "/version/info", produces = "application/json;charset=UTF-8")
public @ResponseBody JsonResult<Map<String, String>> versionInfo() {
    return new JsonResult<Map<String, String>>().success(VersionUtil.getVersionInfo());
}
```

```java
// 鉴权白名单：只放行这三个精确路径
filterMap.put("/version", "anon");
filterMap.put("/version/info", "anon");
filterMap.put("/readme.txt", "anon");
```

内容模板：

```text
Version Number: v4.1.4 build 2026-10-28 11:57:34
Release Date: 2026-10-28
Git Version: 9cb47717d695112464274b375b71b0e5abe21634
Git Branch: dev/feat-data-devp
Backend Artifact: dataz_bi-0.0.1-SNAPSHOT.jar
Build Java: 1.8
```

部署后验证（浏览器或 curl，不带 Cookie/Token）：

```bash
curl -s http://<host>:<port><context-path>/readme.txt
curl -s http://<host>:<port><context-path>/version/info
```

- `Git Version` 等于本次发版 commit → ✅
- 返回 401/403 → 没加免登录放行
- 返回 404 → 路由/上下文路径不对，或 readme.txt 没打进包
- 内容为 `unknown` / `dev` → 构建没有注入 Git 信息 → ⚠️
- 只有部署目录里的文件、没有 HTTP 入口 → ⚠️，不满足“浏览器直接调用”

判定：
- HTTP 可访问 + commit 与发版一致 + 无敏感信息 → ✅
- 有入口但内容过期或 unknown → ⚠️，先修构建注入
- 暴露密码、密钥、内网信息 → ❌

## 起草 commit message

- 先看 `git log --oneline -10`，跟随仓库的中文/英文与格式习惯
- 说明为什么改，不复述 diff
- 不加 AI 署名、`Co-Authored-By`，除非用户要求
- 用户只问“能提交吗”时，给结论 + 风险项，不主动执行提交

## 边界

- 不读取、不回显密钥、口令、token
- 共享配置（Nacos 等）只核对不修改
- 本地看不到生产配置时，明确写“未能验证”，不得判为 ✅
- 不为通过检查而删除或绕过安全规则
