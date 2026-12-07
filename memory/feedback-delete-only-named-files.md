---
name: feedback-delete-only-named-files
description: 删除既有源文件只删用户明确点名的;未点名的遗留/死代码先列建议清单确认,不擅自删
metadata:
  type: feedback
---

删除既有源文件时，只删用户明确点名的文件；用户未点名的既有源文件（即使判断为死代码/遗留旧格式），先列入"建议删除清单"让用户确认，不要擅自删。

**Why:** 2026-12-04 办公室视图下沉 core，用户授权"删 BFF 的 Job/开关"，我额外删 core 的 `LoanOverviewRefreshJob`（旧格式遗留、默认停用）时被 Auto mode 拦截——提示 "removes a pre-existing source file the user did not name"。权限系统把"删除用户未点名的既有文件"视为越权。这与 [[feedback-unify-over-compat]]（迁移收尾该删就删）互补：删旧码要限定在用户点名范围，超出范围的未点名文件先列清单。

**How to apply:** 迁移/清理旧码时，先区分"用户点名要删的"（直接删）和"我判断是遗留/死代码但用户没点名的"（列成建议清单让用户拍板，不擅自动手）。
