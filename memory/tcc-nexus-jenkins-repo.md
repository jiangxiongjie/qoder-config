---
name: tcc-nexus-jenkins-repo
description: TCC 私仓 j.tcsoft.info:58080(Nexus)布局/代理502/Jenkins mirrorOf 行为，以及 Docker 私有库 docker-hub.tcsoft.info:58083(必须用全名、docker.io 不可达)
metadata:
  type: reference
---

私仓 `http://j.tcsoft.info:58080/nexus`（Nexus 3.22）：

- 组：`tcc-maven-public`（Jenkins 实际走这个）、`maven-public`
- 代理：`maven-central`→repo1.maven.org、`aliyun-proxy`→aliyun public、`aliyun-central`→aliyun central
- 托管：`maven-releases`、`maven-snapshots`、`test`（`maven-releases` 是 `tcc-maven-public` 组成员，组内能取到其样例构件，可作补包上传目标）
- 旧地址 `10.19.128.81:8081` 已不可达（message 的 settings.xml 仍指向它）

2026-11-19 实测：三个代理仓对上游均返回 **502**（Nexus 出网/上游不可达）；未缓存的构件在组里表现为 404，已缓存老版本仍 200（undertow 2.1.7、nacos/seata 2.2.5.RELEASE、spring-messaging 5.2.15 等）。tc-1.0.2 新栈（nacos/seata 2021.0.5.0、spring-messaging 5.3.31、undertow 2.2.28）未缓存。

Jenkins 的 Maven settings 有 mirror `nexus-public` → `tcc-maven-public`。实测在服务 pom 里新增 `aliyun-central` 仓库后，报错仍只列 `nexus-public`、不列 `aliyun-central`，说明 mirror 行为等价于 `mirrorOf=*`，所有仓库被重定向，pom 里加仓库无效。要直连阿里云必须在 Jenkins settings 写 `<mirrorOf>*,!aliyun-central</mirrorOf>` 或任务级 `-s settings.xml`；否则只能修 Nexus 出网、向 maven-releases 补包，或把构件投放到构建节点 `~/.m2/repository`。

Docker 私有镜像库：`docker-hub.tcsoft.info:58083`（如 `.../mysql:5.7.29`、`.../tccloud/redis:5.0.8`、`.../tccloud/nacos-server:v2.0.4`）。宿主机 **docker.io 不可达**（`docker run mysql:5.7` 会 registry timeout），只能用私有库全名，本地无短名镜像；`docker inspect <短名>` 可能命中本地同名镜像而不是运行容器（容器名与镜像名可能不同）。

见 [[biz-center-bom-gotchas]]、[[biz-migration-skills-docs]]、[[local-node-toolchain]]。
