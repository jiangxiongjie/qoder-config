---
name: user-role
description: 用户身份：TCC（图创）开发者蒋雄杰，5.5年经验，主责 dfp-core-service(新)、决策分析(含AI问数/报告/Agent)、dataz_nexus 数据治理平台、BI报表引擎、爬虫平台、智慧大脑与behav中台化；2026-12起求职全栈/AI Agent/大数据方向；偏好"结论/步骤在前、原理在后"，本地命令用 Windows PowerShell
metadata:
  type: user
---

用户是 TCC（图创软件）的开发者（蒋雄杰，git 提交名 jiangxiongjie123），负责 DFP 数据填报系统的开发与发布：

- 前后端都做：后端 data-dfp-core（Spring Boot）+ 宿主 ofa-dataz-dfp；前端 wisdom-admin-web（-dev 克隆做开发）。
- git/Jenkins/环境操作由本人执行：他会上机按步骤操作并把报错/日志反馈回来，所以给他"分步命令 + 验证方法"最有效（结论/操作在前，原理补充在后）。
- **本地命令在 Windows PowerShell 执行**（不是 bash/cmd）：给命令时用 PowerShell 语法（`where.exe`、`$env:JAVA_HOME`、`Select-String`、反引号续行），不要给 bash 写法。
- 提问风格偏"为什么+怎么做"（"为啥这样""这个要如何弄"），解释因果链能帮他建立心智模型；他会顺着结论继续追问下一步。
- 本地/部署环境：公司内网 Nacos/私服/Jenkins/GitLab；测试库与同事共享（改动要提示影响面）。
- 当前同时推进 analytics-core-service（浙图中台决策分析）从 tcc-analytics-prod 迁移到 COLA 架构，并新建 wisdom-admin-service BFF；会先讨论架构边界与取舍再实施，解释时给出好处与代价。
- 2026-11 起也负责 behav 埋点采集系统迁移到浙图中台 COLA（源 `behav_collect_new/collect_server`，废弃代理 tcc-behav-collect）。截至 2026-11-16 核对：core `behav-collect-core-service` 结构迁移（L1-L7）已完成且编译过（7 模块 target 齐全、client 已 install）；但 BFF `wisdom-admin-service` 的 behav 接入（behavcontext-client 依赖 + controller/behav/CollectAppController）仍整段注释、新前端 `wisdom-admin-web-gt-dev` 尚无 behav 模块（views 只有 analytics/base/dfp）——即后端迁完、BFF + 前端未接。家族规范 POST 化未做全（entry 仍有 18 个 GET 查询），旧 DevController 未迁，运行期验证需 Nacos/Vertica/Kafka 环境。工程对应见 [[behav-collect-source-location]]。
- 也负责 tcc-analytics 武汉馆生产（K8s `whtsg-prod` + Doris 数仓）的线上排障；生产故障时先给止损/恢复步骤（如清理卡住的 DB 会话），再讨论代码修复。
- 2026-10 起负责 `wisdom-admin-web-gt-dev` 新架构前端（Vue3 + Ant Design Vue 4 + Vite）迁移，当前只做决策分析和数据填报；会要求本地启动前后端联调，不依赖线上分析环境。
- 2026-10 起承担 DFP 2026 客户需求收敛：会从产品经理 + 填报人员视角挑战范围，要求维护版本化 PRD/开发计划，确认口径后再出 P0 表结构/接口契约；习惯先讨论评估、再实现。
- 当前 DFP 前端基线：旧版 `wisdom-admin-web`（Vue2 + Ant Design Vue 1.7，DFP 页面在 `src/views/dfp`）；目标 `wisdom-admin-web-gt`，迁移截至 2026-10-26 尚未启动；`src/views/dfp_v2` 存在但用户明确要求忽略。后端核心 `dfp-core-service`（COLA），BFF `wisdom-admin-service`。
- 2026-10 起也负责 dataz-bi BI 系统（Vue2 + Spring Boot）的缺陷修复与运维交付包准备，交付给运维同事部署；偏好极简部署文档。
- 2026-11 起负责武汉理工智慧大脑（data-view-api-wuhan）管理端中台化：新建 brain-core-service（COLA），BFF 并入 wisdom-admin-service，管理页并入 wisdom-admin-web-gt-dev，大屏 ws 协议零改动；联调由他手动在 IDEA 验证，正式环境配置（菜单/权限/网关/Nacos）由他自己写。工程对应见 [[brain-migration-project-mapping]]。
- 2026-11 起在 brain-core-service 上做广州图书馆数据展示中心（三页：中心馆/办公室/技术部(原版)）：角色是**定格式/契约文档/派工**，业务代码分配给同事，自己不写实现代码（曾要求删掉我先建的 DTO 类）。团队分工按版面：陈柯友=中心馆版+interlib 数仓，范爷=办公室版+填报/外部源，蒋雄杰本人=技术部版+基建+monitor/分享，比重 4:4:2 优先范/陈。见 [[feedback-contract-docs-not-code]] 与项目记忆 brain-gz-datav-scope。
- 2026-11 起负责武汉图书馆「中台版(TCC)」数据迁移：把 DTCS-Client/Server + loadInterlib 链路从 interlib 版适配到中台版，并用 shell 脚本做 ods_*→GLC 转换（Doris/Vertica）；中台适配要靠 org_id/主键 id 连表才准，偏好"老列留字符串语义 + 中台 id 字段追加"。工程与口径见 [[wuhan-dtcs-zhongtai-chain]]、[[zhongtai-glc-transform-design]]。
- 2026-11-18：behav 迁移进入 RocketMQ 联调。用户**对 RocketMQ 完全不熟**（原话"我没使用过mq"），topic/消费组/控制台操作需要一步步界面级指引（控制台点哪里、填什么值）；他会自己在 lsp-mq 控制台手动建资源，并把 IDEA 启动日志/报错原文贴回来排查。会主动提示"我可能改到了什么/分支没切过来"。
- 2026-12 起也负责武汉理工驾驶舱展示端（data-view-api-wuhan 老服务 datav）的线上排障（Redis 超时、部署环境核对等），生产主机/中间件事实见项目记忆 datav-prod-env；经常需要把技术内容整理成"可直接发给客户"的业务说明（结论先行、口语化、不暴露内部实现）。
- **归属纠正（2026-12-12 核实，重要）**：旧版 DFP `data-dfp-core`、`ofa-dataz-dfp` 的主要作者是同事（hum、zgyPlus，以及提交名 `jia <jia@huming.cn>`——**不是他**）；他真正主责的是新版 `dfp-core-service`（2026-10-22 起从 0 搭建，提交全部是他）。代码里 `@author jia` 指他本人，但 git 提交名 `jia@huming.cn` 是另一人，别混淆后把别人的工作算到他头上。
- git 身份：`jiangxiongjie123 <929073290@qq.com>`（全局 git config）；核对参与度用 `git log --author="jiangxiongjie"`。
- **能力边界**：前端早期只会做少量整改，现在主要靠 AI 编码工具辅助完成管理端页面；对外材料（简历/项目介绍）不要写成"精通前端"或"独立完成前端"。
- 参与产品原型与交互设计（管理端页面、弹窗、列表操作列等）；某市图书馆数据展示中心项目是协同 **4 名**同事并行开发（不是 2 名）。
- 累计服务 **36 家图书馆 / 高校（含 4 所高校）**，2026-12-12 由用户确认，可直接用于对外材料。
- 2026-12 起职业方向偏**大数据**：数据迁移（全量 / 增量）、统计口径与数仓 ETL 是他要突出的重点；求职目标岗位为全栈 / AI Agent 应用 / 大数据应用开发。
