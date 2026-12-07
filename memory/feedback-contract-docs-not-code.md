---
name: feedback-contract-docs-not-code
description: 定义接口契约/数据格式/开发规范时交付Markdown文档而非实现代码;用户只定格式,后端代码由同事按文档开发
metadata:
  type: feedback
---

用户在后端项目里的角色是「定义格式 + 派工」：接口契约、数据格式、开发规范以 Markdown 文档交付并留存在 docs/，业务实现代码由同事按文档开发。

**Why:** 用户明确纠正："不要直接写代码,写文档给我吧,因为我后端工作是分配下去给同事去完成的,我只是先定义好格式,然后方便后端同事按规范开发,前端同事方便对接"。我曾先建了 16 个 Java DTO 契约类，被要求删除（连同编译产物），只保留文档。

**How to apply:** brain-core-service 及同类「用户只做规格」的项目里，契约/枚举/结构用文档 + JSON 样例表达；建 DTO/Controller/Service 等实现代码留给同事（用户点名要的基础骨架除外，如目录 package-info 占位、多数据源配置骨架）。分工表等交付用聊天表格即可，不主动写进用户的 Excel（用户说"不用改Excel里边,避免浪费时间Excel我手动改就好了"）。
