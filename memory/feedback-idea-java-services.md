---
name: feedback-idea-java-services
description: 本地 Java 服务重启优先让用户在 IDEA 操作（用户要看日志、避免杀其进程）；CLI 能否启动取决于配置中心可达性
metadata:
  type: feedback
---

本地 Java 服务需要启动/重启时，默认让用户在 IDEA 操作，不要用命令行后台启动 core/BFF。

**2026-11-18 修正：** CLI 并非对所有服务必败。brain-core-service 在修好 bootstrap、并把 nacos-client 钉到 1.4.2 后，`java -jar` 与 `mvn spring-boot:run`（加 `--spring.cloud.nacos.discovery.enabled=false`）实测能正常启动。此前"CLI 必败、Nacos 命名空间为空"的结论，实际是 Nacos 2.x 客户端 gRPC 拉不到只开放 HTTP 的 lsp Nacos（见 [[tcc-nacos-instances]]），不是配置未导入。偏好仍保留：日常重启由用户在 IDEA 做，便于看日志且不会误杀其进程。

**Why:** ①用户明确说“我现在手动在 idea 启动这俩项目，这样报错，我能看到日志输出”，需要实时看控制台错误。②2026-10-30 实测 CLI 启动 dfp-core-service 必败：默认 profile 依赖 Spring Cloud Config `localhost:8888`（不可用）；加 `-Dspring.profiles.active=local` 则读共享 Nacos `lsp-nacos.tccloud.com` 的 `lsp-core-local` 命名空间，其中 shared-configs 全为空 → 数据源 "Failed to determine a suitable driver class"。可用的数据库/配置只存在于用户的 IDEA 运行配置里。详见 [[feedback-local-over-shared-config]]。

**How to apply:** 需要本地服务时直接请用户在 IDEA 启动并等确认，不要尝试 CLI 启动。被此阻塞时：清楚说明 blocker + 用户需做的操作后立即结束回合，不要用 sleep+curl 轮询等用户操作——2026-10-30 会话里轮询烧掉了约 6/20 个 goal 回合。前端 dev server / 构建仍可由 agent 负责。

**轮询复发场景（2026-10-30 二次实证）：** goal 模式下系统会反复注入"Continue working"提示，这些是系统消息**不是用户确认**——即使已声明"不再轮询"，每条 continue 又触发一次 curl 探测（同一天又烧掉 3 个回合）。规则：blocked 后对同端点最多探测一次；之后只有当用户消息含明确行动信号（"已重启"/"继续"出现在用户亲自说明之后）才再探测；纯系统 continue 一律只回报状态即停。

**"已重启"要核对进程是否真的换了（2026-11-11 实证）：** 用户回复"我已重启"后，core 的 PID/启动时间仍是最初的 10:52，新升级类和新代码均未加载，导致修复验证连续失败。验证方法（PowerShell）：`Get-Process -Id <pid> | Select Id,StartTime`（或 `jps -l | grep DfpApplication` 拿 PID），启动时间必须晚于本次改动时间。用户可能只重启了 BFF/前端或以为已重启；启动时间不符时说明证据并请其重启 core，不要用旧进程的测试结果判断代码修复无效。另：local profile 的 core 日志默认只输出 IDEA 控制台，无文件可读；需要堆栈时要么请用户贴控制台，要么在 `logback-spring-local.xml` 加文件 appender（2026-11-11 已加 `logs/dfp-core-service/dfp-core-service.log`）。

**CLI 复测仍必败（2026-11-11）：** 在不停用户进程的前提下，用 `mvn spring-boot:run -Dspring-boot.run.profiles=local -Dserver.port=20075` 起第二实例也失败：Spring Cloud Config `localhost:8888` 不通，Nacos `lsp-core-local` 的 shared-configs 全为空 → `Failed to determine a suitable driver class`。说明可用数据库配置/凭据只在用户的 IDEA 运行配置里，必须在 IDEA 重启（不要 kill 用户进程后冒险 CLI 启动）。

**用户期望 agent 自己重启（2026-11-11）：** 用户直接问"遇到需要重启，你不直接帮我重启么"。要先说明为什么不能（IDEA 托管的进程、CLI 启动失败），不要默认用户愿意反复手动重启；把后端改动攒成一批再请求重启，并给出准确 PID/启动时间与本次改动时间的对比证据。文件日志已加后可自取堆栈，减少依赖用户贴控制台。

**核对不符后停止重复请求（2026-11-11 收尾）：** 本会话多次请求重启、用户也回复"已重启"，但 PID/启动时间始终未变（30964，11:48:52），系统 continue 又反复推动。规则：核对启动时间不符时说明证据 → 给出"重启 + `/goal resume`"的下一步 → 用交接文档（待验证步骤+命令）收尾并停止；不要每轮重复请求，也不要用旧进程结果判断新修复无效。

**攒批重启是有效做法（2026-11-11 实证）：** 会话末把后端改动（写库大小写、阈值提示、历史比对移除、字段配置实时生效）攒成一批编译后再请用户重启一次（最终 PID 6268，16:29 启动），重启后所有累积修复一次性验证通过（提交 200、审核通过、阈值提示带方向幅度）。教训：宁可等改动齐了重启一次，也不要每改一处就重启一次；请求重启时给出"本次重启将生效的 N 项改动"清单。
