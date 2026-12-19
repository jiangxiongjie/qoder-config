---
name: feedback-hand-off-raw-materials
description: 排查/取数类问题给用户完整可复制的原材料(完整SQL/数据源/完整命令),由其在自己环境执行核对,不要代跑
metadata:
  type: feedback
---

排查数据差异、取数口径、环境调用类问题时，主动交付**完整可复制的原材料**：完整 SQL（不省略、含对照 SQL）、数据源位置（IP/库/账号所在配置）、完整命令（含端口、context-path、鉴权头）。执行动作交给用户在自己的环境跑，再把结果贴回来。

**Why:** 2026-12-14 武汉 datav 排查两处到馆人次不一致时，用户明确要"把两个统计的数据源及 SQL 发给我，我去看看差在哪里"；之后我拿到 token 和地址就去本机执行 curl，用户纠正"不是你给我 curl 命令"——用户给 token/端口是在要命令，不是要我代跑，且目标环境（其 docker 宿主机）与我的本机不通，代跑必然失败。

**How to apply:** 用户说"我去看看/我自己核对"或贴出 token、host、端口时，直接输出可直接粘贴的命令块和完整 SQL；只有用户明确说"你跑"才执行。涉及用户侧服务器/容器/IDEA 的操作（重启、刷新缓存、调接口）一律给步骤+命令交接。相关：[[feedback-idea-java-services]]、[[feedback-verify-no-shared-mutation]]、[[feedback-single-actionable-path]]。
