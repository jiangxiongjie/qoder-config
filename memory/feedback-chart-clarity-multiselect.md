---
name: feedback-chart-clarity-multiselect
description: 分组图表轴标签须含全部分组维度避免同名歧义;指标选择器默认应支持多选对比
metadata:
  type: feedback
---

展示分组统计图表时：轴/图例标签必须能唯一标识每个分组（按周期+单位分组时标签应为"2025年 研发部"，不能只显示"研发部"导致两根同名柱分不清）；指标选择器默认支持多选（柱状/折线每个指标一个系列）；饼图等单指标视图要明确提示当前展示的是哪个指标。

**Why:** 2026-11-13 DFP 统计验收用户指出柱状图"不够明确吧,还有应该要允许多选吧"——同名"研发部"无法区分周期、单选指标无法对比。
**How to apply:** 设计/审查任何统计图表（DFP 统计、analytics BI 等）先检查标签唯一性与多指标对比能力；单指标视图加显式提示。相关：[[feedback-ui-affordance]]、[[feedback-record-issues-proceed]]。