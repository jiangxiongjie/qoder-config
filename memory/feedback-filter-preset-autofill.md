---
name: feedback-filter-preset-autofill
description: 时间/范围筛选用单控件+presets,选预设必须回填可见起止日期;antdv4 presets 只接受静态数组
metadata:
  type: feedback
---

筛选区的"快捷时间范围"应做成**一个日期范围控件 + presets 快捷项**：选中快捷项后起止日期必须回填到可见输入框，查询只以该控件的值为准；不要拆成"下拉选预设 + 独立日期框"两个互不联动的控件。

**Why:** behav 概览新版把旧版 `CustomDatePicker`（快捷项与日期同控件、触发器显示"过去 30 天 | 起 至 止"）拆成了 select + range-picker，结果选"过去 30 天"日期框空白；且 computeRange 优先取自定义范围，先选自定义再切预设会仍按旧范围查询。用户明确选择单控件方案（A）来修复。

**How to apply:** gt-dev 做时间筛选默认按单控件 presets 实现，默认值给"过去 30 天"并回填；ant-design-vue 4.2.6 的 `a-range-picker` `presets` 只接受静态 `[dayjs, dayjs]` 数组，函数值不会被执行（只有已废弃的 `ranges` 支持函数）。实现后用 `@vue/compiler-sfc` 编译 + 页面实际选择快捷项验证回填。相关 [[feedback-reuse-existing-ui]]、[[feedback-ui-workflow-completeness]]。
