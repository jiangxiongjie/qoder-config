---
name: feedback-backend-default-over-frontend
description: 前端缺选项/字段时优先后端默认与"以现有配置为准"兜底，不轻易要求改前端
metadata:
  type: feedback
---

前端页面缺少新选项或字段时，优先在后端做默认值/推导兜底（例如保存时以数据源配置为准覆盖 database_type、服务端归一化数据），而不是先要求前端加选项或改表单。

**Why:** 用户在达梦上线排障时明确说"先后端默认实现可以吗，先不依靠前端改（不想改前端部分）"——前端改动的协调、联调、发版成本比后端兜底高。

**How to apply:** 提方案时先给"后端自愈/默认值/以主数据为准"的路径并说明覆盖范围；确实无法后端推断的（如新建数据源时的类型下拉）再单列前端最小改动。与 [[feedback-reuse-existing-ui]]、[[feedback-prefer-ui-over-manual-db]] 一起使用。
