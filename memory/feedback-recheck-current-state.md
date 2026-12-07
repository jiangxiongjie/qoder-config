---
name: feedback-recheck-current-state
description: 旧错误再次出现或用户说"我刚可能改到了"时，先读当前文件与 git diff，确认修复是否被回退，再解释或重做
metadata:
  type: feedback
---

当已被修复的问题再次出现，或用户说"我刚可能改到了/是不是我改的"时，先核对当前文件（pom/yml）和 `git diff` 的实际状态，再判断原因；不要默认上一轮的修复还在。

**Why:** 本会话用户边试边改，曾把 starter pom 与 bootstrap.yml 回退到 HEAD，导致同一个 `spring.config.import` 报错复现；若直接按旧结论解释会答错。

**How to apply:** 复现旧错误时先看 diff 缺了哪一项，明确告诉用户"你把这处改回去了"，补齐后重新验证；解释时区分"原来就有的问题"和"回退造成的问题"。见 [[feedback-confirm-understanding]]。
