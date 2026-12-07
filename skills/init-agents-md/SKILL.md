---
name: init-agents-md
description: 扫描项目结构，在仓库根生成项目级 AGENTS.md（Qoder 自动加载的持久上下文与约束文件）。当用户说"初始化 AGENTS.md / 创建项目说明 / 设置项目上下文 / 看看这个项目要注意什么"，或刚进入一个不熟悉的老仓库（尤其 Java 多模块 Maven / Spring Boot / COLA 工程）开始工作时使用，即使没提 AGENTS.md。
---

# 初始化 AGENTS.md

## 为什么要做

Qoder 会把仓库根目录的 `AGENTS.md` 作为持久指令加载。写好它，后续每次会话都不用重新摸技术栈、模块划分和构建命令，也能把"不能做的事"（如禁止提交 dist、接口前缀、环境约束）固化下来。目标是一份**精炼的上下文文件**，不是完整项目文档。

## 工作流程

### 1. 只读扫描

- **根目录**：`ls -la`，了解顶层结构与隐藏配置。
- **构建文件**（读根目录存在的）：
  - Java/Kotlin：`pom.xml`、`build.gradle`；Maven 多模块重点读根 pom 的 `<modules>`、`<parent>`/BOM、`maven.compiler.*`、`java.version`。
  - JS/TS：`package.json`（scripts、dependencies、engines）；monorepo 看 `pnpm-workspace.yaml`/`turbo.json`。
  - Python/Go/Rust：`pyproject.toml`/`requirements.txt`、`go.mod`、`Cargo.toml`。
- **框架与中间件**：`src/main/resources/*.yml|*.properties` 里的 Nacos/bootstrap、数据源、MyBatis、Feign、RocketMQ/Kafka、Redis 等服务名与开关位置（**只记位置，不抄口令和真实地址**）。
- **CI/工具**：`.github/workflows/`、`.gitlab-ci.yml`、`Jenkinsfile`、`Dockerfile`、lint/format 配置。
- **模块地图**：进入各子模块看目录与包根，给每个模块一句话职责；找到启动模块（`*-starter`/`*-entry`/`Application` 类）。
- **项目用途**：读 `README.md` 标题与简介。
- **Git 状态**：`git status -sb`、`git remote -v`（只读）。

### 2. 多模块 Java 工程专项

这类仓库最容易写得有用，务必采集：

- 模块清单与依赖方向（谁是 client 契约、谁是实现、谁只做打包）。
- **分层约定**：包根命名、Controller/Service/Mapper 位置、DTO/Entity 转换位置；COLA 工程记录 context 聚合层与六层 jar 的边界（domain 不依赖 infrastructure、client 只放契约）。
- **构建命令**：
  - 全量：`mvn clean package -DskipTests`
  - 单模块（含依赖）：`mvn -pl <module> -am clean package -DskipTests`
  - 全量编译失败时，单类验证可退回 `javac -cp <依赖classpath>`（仅验证语法/引用，不产出部署包）。
- **JDK 版本**与私有仓库要求（仅写"需配置公司 mirror"，不写地址与账号）。
- 启动/运行方式（`java -jar` 还是 IDE Run），以及本地依赖的配置中心方式（如本地 `bootstrap-local.yml`，**不保存共享 Nacos**）。

### 3. 生成 AGENTS.md

写入仓库根 `AGENTS.md`，简体中文，**只写扫描到的真实信息，不编造**；没有的小节直接省略。建议控制在 80 行内。

```markdown
# <项目名> 开发指南

## 项目概览

<一句话用途，来自 README 或代码分析>

## 技术栈

- 语言/运行时：<如 Java 17 / Spring Boot 2.7>
- 框架/架构：<如 COLA 多模块、Vue3 + antdv4>
- 关键依赖：<按用途列 3-5 个>

## 模块地图

| 模块 | 职责 |
|---|---|
| <module-a> | <一句话> |

## 常用命令

- 全量构建：<实际命令>
- 单模块构建：<实际命令>
- 测试：<实际命令>
- 代码检查：<实际命令，没有则省略>

## 代码约定

- 分层/边界：<如 domain 不得依赖 infrastructure>
- 命名/风格：<从配置与现有代码推断>
- 测试约定：<如测试与源码同目录>

## 配置与环境

- 配置入口：<配置文件路径>
- 环境差异：<如通过 spring.profiles.active 区分>

## 注意事项

- <项目特有约束：接口前缀、禁止提交目录、迁移中的旧码不要扩展等>
```

### 4. 自查与汇报

- 命令与构建文件一致？版本号与 pom/package.json 一致？模块职责有依据？
- 有没有把敏感信息（口令、内网 IP、真实地址、token）写进去？有则删掉，只留配置位置。
- 汇报：生成了什么、覆盖哪些要点、发现哪些值得注意的坑；不要罗列扫描过程。

## 注意事项

- 已有 `AGENTS.md` 时**先读内容再问用户**是更新还是保留，不覆盖。
- 除写入 `AGENTS.md` 外全程只读。
- 不写成完整文档，不加入许可证/贡献指南等无关章节。
- 事实以当前文件为准，不凭印象补全。
- 写入后**不要 git add/commit**，由用户决定是否提交或加入 .gitignore。
