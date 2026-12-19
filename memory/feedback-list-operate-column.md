---
name: feedback-list-operate-column
description: 列表操作列按钮多时用"更多图标下拉"(简洁模式),平铺只在按钮少/列宽足时用;多按钮平铺换行用户觉得不好看
metadata:
  type: feedback
---

列表（表格）操作列按钮 ≥3 个或列宽不足时，用**"⋯ 更多"图标 + hover 下拉**承载操作，不要平铺一排按钮。

**Why:** 用户在 DFP 表格填报列表看到"填报数据/审核进度/历史数据"平铺：列宽不够→换行（行高一高一低）→按钮溢出盖住左侧"发布时间"列，明确说"不好看"。改为简洁模式（更多图标下拉）后接受。antdv4 `fixed: right` 列尤其容易因内容溢出/换行与相邻列错位。

**How to apply:** 新建/改列表操作列时按钮多默认简洁模式（DFP 已有 `TableOperate` 简洁模式 + `useSimpleMode(uniqueCode, defaultSimple)` 可页面级默认开启，保留表头齿轮开关让用户可切回平铺）；若坚持平铺，操作列至少给足宽度（3 个四字按钮约 220px）并允许 `flex-wrap` 防溢出。相关：[[feedback-progress-popup-over-inline]] [[feedback-ui-affordance]]。
