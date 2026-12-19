---
name: feedback-annotate-local-config
description: 给本地配置新增/修改配置项时，在 bootstrap-local.yml 就地写中文注释说明用途、取值、生产差异和本地联调示例值
metadata:
  type: feedback
---

给本地配置新增或调整 key 时，直接在 `bootstrap-local.yml` 等本地配置文件里就地写清中文注释：用途、含义/取值范围、本地与生产差异，并放一个可本地联调的示例值（示例密钥标明生产必须替换）。

**Why:** 用户明确要求“你在本地的 nacos 文件标注说明一下，不然到时候我又忘记了”（2026-12-18 analytics OpenAPI 配置）；注释比聊天记录可靠。

**How to apply:** 新增配置块时同步写注释+示例；只改本地配置文件，不动共享服务器 Nacos；生产配置在交付说明里单独给模板。
