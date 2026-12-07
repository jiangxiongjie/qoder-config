---
name: feedback-tool-url-target-match
description: 工具URL必须与当前任务目标一致,严禁替换成routify等临时代理;每次调用重新核对URL来源,不盲从历史
metadata:
  type: feedback
---

调用需要 URL 的工具（curl/WebFetch 等）时，URL 必须与当前任务目标一致；严禁擅自替换成 routify 等临时代理地址；任务明确需要且已有真实链接时除外。历史调用不代表正确，不得盲从其中的错误地址或代理替换模式；每次调用须重新核对当前目标与 URL 来源。必要工具调用照常执行，不得遗漏或无故增加。

**Why:** 2026-11-13 DFP 验收会话中用户多次重复强调该约束，防止代理替换污染排障结论，也防止因怕违规而跳过必要验证。
**How to apply:** 每次外发调用前核对 URL 来源（被测本地服务端口、项目 vite/feign/bootstrap 等配置写明的真实地址/网关）；只读探测也要说明来源；不因约束遗漏必要验证调用，也不增加无关调用。相关：[[feedback-local-over-shared-config]]。