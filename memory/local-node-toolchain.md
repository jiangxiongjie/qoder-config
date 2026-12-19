---
name: local-node-toolchain
description: 本机 Node/Maven/JDK 工具链与构建注意：默认 node v20；Maven 3.6.3；JDK8 与 JDK17 并存；中台/BFF 用 JDK17，全量编译失败时单类 javac 验证
metadata:
  type: reference
---

本机开发环境（Windows，2026-11-18 实测更新）：

- Git Bash 默认 `node` **v20.17.0**（可直接跑 Vite 5）。备用 Node 24：`E:\nvm\v24.0.0\node.exe`。
- 2026-12-09 实测：nvm 可能把默认 node 切到 **v14**（`which node`=/e/nvm/nodejs/node），v14 跑 eslint 报 `Cannot find module 'node:module'`（synckit 依赖）。用 `"/e/nvm/v24.0.0/node.exe" node_modules/eslint/bin/eslint.js --fix <file>` 绕过；`npm run build` 不受影响（vite 用项目自带 node 解析）。
- Maven 3.6.3：`D:\idea\apache-maven-3.6.3`；本地仓库 `D:\idea\maven-repository`（见 [[maven-local-repo-location]]）。
- JDK 并存：`D:\java\jdk1.8`（默认 JAVA_HOME，`java -version`/`mvn -v` 默认走 1.8）、`D:\java\jdk-17.0.12`、`D:\java\jdk-21.0.8`、`D:\java\jdk8u502`。
- **JDK17 工程**（biz-center BOM `tc-1.0.2` 起 `java.version=17`、`maven.compiler.release=17`，如 brain-core-service、analytics-core-service、behav-collect-core-service）不能用默认 JDK8 编译，会报 invalid target release。
  - CLI：`JAVA_HOME="D:/java/jdk-17.0.12" "D:/idea/apache-maven-3.6.3/bin/mvn" ...`；Maven 3.6.3 + JDK17 实测 package/compile 通过。
  - 2026-11-19 实测：behav-collect-core-service 用 `JAVA_HOME=/d/java/jdk-17.0.12 mvn -o -q -DskipTests compile` 全模块离线编译通过（依赖已在本地仓库）。
  - 2026-11-24：dfp-core-service 已升 JDK17/BOM tc-1.0.2，命令行同样用 `JAVA_HOME=/d/java/jdk-17.0.12 mvn -o -q compile`（默认 mvn 走 JDK8 会失败）；BFF 首次依赖的新 client 需先 `install -pl dfpcontext/dfpcontext-client -am`。Git Bash 里跑 `java -cp`/`javac -cp` 分隔符**必须用 `;`**（用 `:` 会 ClassNotFound）；javac/java/javap 在 `D:\java\jdk-17.0.12\bin`。
  - 2026-11-27：BFF wisdom-admin-service 依赖 bff-common tc-1.0.2（class 61），必须 `JAVA_HOME=D:/java/jdk-17.0.12 mvn ...`；本地离线全量 `mvn -o compile` 会挂在 braincontext-client 缺类（`service/brain/impl/DatavOfficeServiceImpl` 引用 LoanMonthlyODTO/HoldingSummaryODTO，包不存在）——既有环境问题，不代表本次改动有错。只验证改动类：`mvn -o -q dependency:build-classpath -Dmdep.outputFile=D:/cp.txt` 导出依赖，`export CLASSPATH="target/classes;$(cat D:/cp.txt)"` 后 `javac -encoding UTF-8 -proc:none -d tmp 文件...`；classpath 直接传 `-cp` 会报 "Argument list too long"，必须走环境变量。
  - IDEA：Project SDK=17 不代表 Maven 用 17。Maven 走 `Settings → Build, Execution, Deployment → Build Tools → Maven → Runner → JRE`（brain 工程曾为 `1.8`，这就是"Maven 还在用 JDK8"的原因）；`Importing → JDK for importer` 是另一项，需一并确认。
  - 2026-11-18 实测：默认 `mvn -v` = Java 1.8.0_131（runtime `D:\java\jdk1.8\jre`）；brain 用上述 JAVA_HOME 可 package/install，`java -jar` 与 `mvn spring-boot:run` 均能启动。
  - 离线 `mvn -o` 遇到本次新引入依赖（如 tomcat-annotations-api 9.0.83）会失败，首次构建去掉 `-o` 联网拉一次。
  - 2026-11-19 实测：JDK17 下 `maven-help-plugin:3.2.0` 的 `help:evaluate`/`effective-pom` 会抛 `ExceptionInInitializerError`（插件过旧）；验证有效 POM/仓库改用 `dependency:tree`，或升级 help 插件。
- 本机无 kubectl（2026-11-16 确认）：k8s 集群配置只能出模板交用户/运维应用。

**Why:** Maven 的 JDK 由 JAVA_HOME（CLI）或 IDEA Maven Runner JRE 决定，与 Project SDK 无关；本机默认仍是 8，而新中台工程要求 17，混淆会直接编译失败。

**How to apply:** 构建前先 `mvn -v` 确认 Java 版本；17 工程用上面的 JAVA_HOME 前缀或改 IDEA Maven Runner JRE；旧 dfp 等 JDK8 工程继续用 `D:\java\jdk1.8`。
