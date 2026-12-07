---
name: feedback-check-upgrade-version-before-create
description: 新建 Upgrade* 升级类前先列目录查已占用版本号，避免 Write 覆盖未提交的同名类
metadata:
  type: feedback
---

新建 `Upgrade*` 升级类前，先 `ls`/grep 升级目录确认目标版本号未被占用、该文件不存在；不要直接 Write 一个"以为新建"的文件名。

**Why:** 2026-11-25 我给 DFP 指标加列，直接 Write 了 `Upgrade2026112501.java`，覆盖了用户/同事已存在但未提交（untracked）的同名升级类（内容=表格发布状态列+总分馆预置字典4/字段42/模板2）。Write 对已存在文件是覆盖而非报错；因为 untracked，git 无法恢复，旧 class 也已被重新编译覆盖，最后只能靠 IDEA Local History 或按库反推重建。教训惨重。

**How to apply:** 每次新建 `UpgradeyyyyMMddxx` 前，先列 `upgrade/impl/` 目录看最大版本号和已被占用的号，选一个未占用的（本次 2501 被占、2502 才安全）；用 Write 创建前先确认文件不存在（Glob/Read 一次）。相关：[[feedback-recheck-current-state]]。
