---
name: feedback-curl-utf8-json-chinese
description: curl 发含中文的 JSON body 在 Windows/Git Bash 会按 GBK 送出导致服务端 500;先写 UTF-8 文件再 --data-binary,别据此判定远端接口坏
metadata:
  type: feedback
---

在 Windows/Git Bash 里用 `curl --data '{"q":"三体"}'` 发中文 JSON,body 会按系统代码页(GBK)送出,服务端按 UTF-8 解析失败常直接回 500,看起来像"接口挂了"。

**Why:** 2026-12-08 排查 jhstsg OPAC 检索,`q=三体` 全部返回 `{"code":500,...,"系统异常"}`,而 `q=test` / `q=9787` 正常,一度准备下结论"OPAC 服务端故障";把同一请求体写成纯 UTF-8 字节文件后返回 `numFound=754` 完全正常。同类陷阱:在宿主机跑 `nslookup` 能解析,就断定 Pod 也能解析。

**How to apply:** 含中文的请求先落文件再发:
`printf '{"q":"\xe4\xb8\x89\xe4\xbd\x93"}' > /tmp/q.json`
`curl ... -H 'Content-Type: application/json' --data-binary @/tmp/q.json`
判定"远端接口坏"之前,必须用对方前端真实请求体 + 正确编码复现一次;域名解析要在**实际跑进程的容器/Pod 里**用 `getent hosts` 验证,不要在宿主机验完就下结论。相关:[[feedback-curl-test-auth]]、[[feedback-verify-env-facts]]。
