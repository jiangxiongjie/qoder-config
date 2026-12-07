---
name: xhs-api-key-usage
description: 小红书插件API Key有额度限制，不要每次工作流都调用搜索类插件，按需使用
metadata:
  type: feedback
---

小红书数据搜索插件（xiaohongshu-search/dailytop/lowtop/crawler）有API调用额度限制。

**Why:** 用户明确说明API有额度限制，不需要每次都调用。

**How to apply:**
- 不要每篇笔记都调用搜索类插件
- 优先使用排期表+去重索引来决定选题
- 只在需要新灵感或验证方向时才调用搜索插件
- API Key: ak_d3f5c5ad288047df9b760503b2d83039（已配置）
