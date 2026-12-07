---
name: feedback-menu-permission-deliverables
description: 菜单/权限交付必须带中文名称+功能说明;用户平台实际菜单结构为准,文档与SQL跟随实际
metadata:
  type: feedback
---

菜单/权限类交付（清单、SQL、平台配置说明）必须为每个权限编码配中文权限名称和一句功能说明（控制哪个按钮/行为），不能只给编码。

**Why:** 用户在中台平台手工建菜单、录权限，需要照说明录入；2026-11-12 DFP 日志合并时用户明确要求“除了权限编码还要有权限的描述”并让写进清单文档。另外用户实际建的菜单结构可能与文档不一致（例：把附件管理放在系统管理下而非一级），此时应对齐文档/SQL 到用户实际配置，而不是要求用户改回。

**How to apply:** 交付 DFP/中台菜单或权限时：①每个 perm_code 附名称+说明；②先确认用户平台已建菜单的实际挂载位置，文档与初始化 SQL 跟随实际结构；③权限作废（如 dfp.configLog.view）要同步清掉前端常量、SQL、文档三处，并提醒用户删除平台上旧菜单。相关：[[feedback-record-issues-proceed]]。

**交付时还要说明"补在哪个菜单"和两套编码体系（2026-11-24）：** 用户会直接问"补在表格填报里边么"。回答需给出：①每个码挂载的菜单建议；②系统里可能并存**旧版冒号码**（如 `dfp:dfpTable:dataView`，旧 Controller 的 Shiro `@RequiresPermissions` 校验）与**新版点码**（如 `dfp.tablePublish.dataView`，前端 `v-has-permission`），两套不能互相替代；③挂在哪个菜单不影响 Shiro 校验，真正生效的是角色被授予该码，授完需重新登录刷新权限。

**DFP 双轨权限的坑（2026-11-27）：** 在平台给"发布表格"菜单补旧码 `dfp:dfpTable:*` 后，`dfp.tablePublish.add` 被挤掉，用户现象是"新增按钮消失"（v-has-permission 无权限即移除 DOM）。排障交付时按"按钮→接口→码"逐项列对照表，并分别标注**前端显隐码**与**后端鉴权码**，两套都需角色勾选+重新登录；详细对照见项目记忆 dfp-bff-permission-dual-track。

**gt-dev 按钮权限的排障特征（2026-11-19）：** `v-has-permission` 在无权限时直接把元素从 DOM 移除，用户看到的现象是"原功能没了"（如 behav 数据接入指南的"下载sdk"，权限码 `behav.dataAccess.download`）。遇到"功能缺失"先查该按钮权限码是否在平台"功能权限"录入并分配给角色，再怀疑前端实现缺失；交付新页面时把按钮权限码一并列进清单。
