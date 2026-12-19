---
name: feedback-curl-test-auth
description: curl验证线上接口先确认鉴权并带真实token;毫秒级返回是拦截;000且0.000s或报Protocol http not supported=没连上/URL含零宽字符
metadata:
  type: feedback
---

用 curl 做接口性能测量或故障复现前，先确认接口是否被鉴权拦截（如 sa-token 对 `/**` 全拦截），并带上真实 token；输出里固定打印 `%{http_code} %{time_total}s` 并看 body 片段，不要只看 time_total。

**Why:** 2026-12-03 排查 datav Redis 超时时，两个接口不带 token 都在 1ms 返回，我据此差点得出"接口正常、问题是间歇性的"；实际是 sa-token 拦截器直接返回未登录，业务代码根本没执行。用户从浏览器拿到 `sa-token` 头之后才复现出 7s / 3s 的真实耗时。

**How to apply:** 写复现命令时先取 token（登录接口或浏览器 F12 复制请求头）再测；结果异常快（毫秒级）时优先怀疑 404/鉴权拦截/参数错误，而不是性能好。`http_code=000` 且 `time_total=0.000s` 不是"快"，是**连接没建立**（应用没启动、端口未监听、或 URL 混入零宽空格等不可见字符——从聊天/网页复制的命令常见）。先 `jps`、`ss -lntp | grep <port>` 确认服务在跑，再排查 URL；这类情况下 processlist/jstack 抓到的都是空现场。另一典型症状：curl 报 `(1) Protocol http not supported or disabled in libcurl`，不是 libcurl 缺协议，而是从聊天/网页粘贴的 URL 开头带了 U+200B 零宽空格；用 `printf '%s' "$url" | od -c` 自检（正常以 h t t p 开头），手敲 URL 重试。相关：[[feedback-verify-env-facts]]、[[feedback-recheck-current-state]]。
