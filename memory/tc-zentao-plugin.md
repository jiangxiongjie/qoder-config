---
name: tc-zentao-plugin
description: TC 禅道 = 禅道(ZenTao) + Qoder 插件 local.tc-zentao-desktop；原生表单写端点与字段规范、自定义 AI 字段、执行记录存储、反向补录
metadata:
  type: reference
---

TC 禅道：禅道(ZenTao) + Qoder 插件 `local.tc-zentao-desktop`(v0.3.9)，把禅道任务下发到 Qoder 由 AI 执行并回写时间/工时。

- 禅道地址：`http://tczentao.tcsoft.info:18051/zentao`，账号 `jiangxiongjie`
- 插件安装目录：`C:\Users\admin\.qoder\app\dev-extensions\local.tc-zentao-desktop`（`plugin.json`、`dist/node/main.cjs`、`dist/browser/view.cjs`）
- 内置技能 `zentao-task-executor`：`skills/zentao-task-executor/SKILL.md` + `scripts/zentao_task.py`
- 插件数据目录：`C:\Users\admin\.qoder\tc-zentao-desktop`（config.json 存 url/account；secrets/password 为明文密码）

读接口走 v1（`/zentao/api.php/v1`，`Token` 头鉴权，`POST /tokens` 登录，95 个只读路由）；**建任务/指派/编辑只能在禅道网页做，无写接口**。

**写任务时间走原生表单端点，不是 v1**：`POST <部署根>/task-start-<id>.json` 和 `task-finish-<id>.json`（form-urlencoded + `Token` 头 + `Referer: <该URL>`，如 `http://tczentao.tcsoft.info:18051/zentao/task-finish-21061.json`）。
- finish 必须同时传：`realStarted/aiStartTime` + `finishedDate/aiFinishTime` + `currentConsumed`(本次消耗) + `consumed`(总消耗=已有+本次) + `left:0` + `aiUsed:yes/aiScene/comment`。**漏 `currentConsumed` 会返回 HTTP 200 但静默不生效**（任务不变，consumed 仍 0）。
- start 传 `realStarted/aiStartTime/consumed/left(>0)/aiUsed/aiScene/comment`。
- 坑：v1 `/tasks/:id/start` 会把标准 `realStarted` 写成服务器当前时间（忽略表单 realStarted，只存自定义 `aiStartTime`）；v1 `/tasks/:id/finish` 报"总计消耗为0时不能完成任务"。回填历史时间必须走原生表单。

自定义 AI 字段：`aiUsed`、`aiScene`、`aiStartTime/aiFinishTime`、`aiTestStartTime/aiTestFinishTime`（`aiTestDuration` 服务端算）；`realStarted/finishedDate` 为标准开始/完成时间。用户已有手工任务只填 aiUsed+aiScene，其余 AI 字段/测试/会话/验收本就为空。

执行记录存储：`~/.qoder/tc-zentao-desktop/executions-<sha256(工作区绝对路径)>.json`（每工作区一份）+ `<工作区>/.qoder/zentao-dispatch/<executionId>/`（dispatch/state/result.json）。面板启动时从文件恢复，改文件后需重启 Qoder/重开面板才可见。

反向补录见 [[feedback-reverse-backfill-tasks]]。
