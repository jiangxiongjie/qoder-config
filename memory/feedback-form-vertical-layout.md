---
name: feedback-form-vertical-layout
description: 管理端弹窗/表单字段统一纵向排列，不用 a-space 横向堆多个字段，避免弹窗横向溢出需左右滑动
metadata:
  type: feedback
---

管理端（DFP/gt 前端 antdv4）弹窗内表单字段应**一个 a-form-item 一行纵向排列**，不要用 `<a-space>` 把多个 a-form-item 横向堆一行——弹窗宽度固定时横向排列会溢出、需要左右滑动才能填完整，体验差。

**Why:** 2026-12-01 用户实测数据源连接器弹窗、接口弹窗、指标定义弹窗里的横向字段（数据库类型/主机/端口、库名/账号/密码、超时/限流/状态、方式/路径等）都要左右滑动才能填，明确要求"直接统一往下排"。

**How to apply:** 做/改管理端弹窗表单时，字段默认纵向一行一个；带 `wrap` 的 a-space（能自动换行）和页面顶部工具栏按钮行（select+按钮）不受此限，可保留。改完弹窗宽度可适当保持（560/640px 纵向也放得下）。相关 [[feedback-ui-affordance]]、[[feedback-design-discussion-style]]。
