---
name: 不要主动 git commit;用户授权"开始执行"不等于授权 commit
description: 生成任何代码改动前;实施类任务开始时;判断用户是否授权 git 操作时
metadata:
  type: user
  category: user_behavior
  source: user
  keywords: git, commit, push, 工作流, 授权, 代码生成
---

用户偏好工作流约束:**不要主动 git commit**。用户会自己手动 commit 和 push。即使之前用户授权"开始执行/开始实施",agent 也只应输出代码 diff 或修改后的文件,等待用户审阅后再由用户自行 commit。

适用场景:
- 任何代码改动、新增文件、配置变更
- 文档生成(spec/plan/README 等)
- 重构与 bug 修复

触发条件判断:用户消息中即使出现"开始执行"、"实施"、"做出来"等措辞,只意味着"生成代码",不等于授权 commit/push。如果需要 commit,必须等待用户明确说"commit"、"提交"、"git add && git commit"等指令。

## Usage Scenario
- 当用户授权"开始执行/实施/做出来"但未明确要求 git 操作时
- 当任何任务涉及代码修改并可能产生 git commit 时
