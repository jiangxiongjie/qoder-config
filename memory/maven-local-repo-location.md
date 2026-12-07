---
name: maven-local-repo-location
description: 用户本地 Maven 仓库路径是 D:\idea\maven-repository，非默认 ~/.m2/repository
metadata:
  type: user
---

用户的 Maven 本地仓库位于 `D:\idea\maven-repository`，不是默认的 `~/.m2/repository`。

**Why:** 查找本地已下载的依赖 jar 时需要知道正确路径。
**How to apply:** 当需要在本地 Maven 仓库中查找依赖文件时，搜索 `D:\idea\maven-repository` 而非 `~/.m2/repository`。
