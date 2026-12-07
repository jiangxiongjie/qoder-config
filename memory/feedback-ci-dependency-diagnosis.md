---
name: feedback-ci-dependency-diagnosis
description: Jenkins/Maven 依赖解析失败时，先核对实际构建 commit 和 effective settings/mirror，再判断 pom、分支或本地缓存
metadata:
  type: feedback
---

排查 Jenkins/Maven 依赖缺失时，先确认两件真正生效的事：① 构建日志 `Checking out Revision` 是否为包含修复的最新提交；② 构建使用的 `settings.xml` 中 `<mirrors>/<mirrorOf>` 是否把所有仓库（包括临时新增的阿里云仓库）重定向到私仓。两项排除后，再讨论 pom、分支或本地仓库缓存。

**Why:** 2026-11-19 DFP 构建排障中，先假设“分支不同/节点缓存不同”都被用户否定（用户明确 Jenkins 分支就是 dev）；最终发现 Jenkins 的 `nexus-public` 镜像等价 `mirrorOf=*`，把服务 pom 新增的 `aliyun-central` 也吞掉，报错只列 `nexus-public`。只改 pom 不会生效。

**How to apply:** 看到 `Could not find artifact ... in <mirror-id>` 且只列出镜像仓库时，先让用户提供构建 revision 和 effective settings（`mvn help:effective-settings` 或 settings.xml 的 mirrors），不要先改 pom 或建议清空本地仓库。相关环境见 [[tcc-nexus-jenkins-repo]]。
