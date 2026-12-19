---
name: feedback-release-versioning-simple
description: 分支/发布/回退治理拒绝 tag+release分支体系；版本身份用构建产物(日期+commit)+一张发布台账，回退分层处理、优先向前修复
metadata:
  type: feedback
---

讨论分支规划、发版、回退时，不要端出 tag 发布 + release 分支 + 按域台账的完整体系；先给"最小可落地"方案：保留 dev/main 两条分支，版本身份用**构建产物名（日期 + commit 短哈希）**，旧产物归档不重建，发布记录一张 5 列表（日期/服务/产物名/commit/配套 core 版本）。

**Why:** 2026-12-07 讨论 wisdom-admin-service 与 wisdom-admin-web-gt-dev 融合仓库的回退问题时，我先给了 tag 发布模型（annotated tag + hotfix + 按域记录），用户直接反馈"tag 这种模式太复杂了，也不够清晰吧，还有别的方案么"。用户规模下，commit 哈希 + 产物归档已经能唯一标识版本，tag 是冗余概念。

**How to apply:**
- 回退分层判断，不要默认整包回退：core 出问题只换该 core 的旧镜像，其他 core 不动；融合包（一个 BFF jar / 一个前端 dist）出问题优先向前修复——从当前生产版本切 hotfix，revert 该业务域的提交，发新版本，不要"回到旧 tag"（会连带其它域的新功能）。
- 只有多环境灰度、合规审计、需对外出具发布凭证时，才建议补 tag；先问这些前提是否成立。
- 旧构建产物必须留档（SNAPSHOT 依赖下重建旧 commit 不可复现）；构建时把 commit/日期写进产物（后端 /version 或 readme.txt，前端 version.json）。
- 单域回退能成立的前提是提交纪律：一个提交只改一个域（feat(analytics)/feat(dfp)），共享文件改动单独提交；给建议时顺带检查这条是否已满足。
- 用户描述一个担心的场景时，先用实际数据判断它是否成立（例如统计两域混合提交数），再决定要不要为它设计机制；不要为低频假设场景上重治理。相关：[[feedback-minimal-incremental-design]]、[[feedback-confirm-understanding]]、[[feedback-ops-deploy-simple]]。
