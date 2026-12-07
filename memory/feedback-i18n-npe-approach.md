---
name: feedback-i18n-npe-approach
description: Prefer architectural alignment over configuration fixes for framework dependency issues
metadata:
  type: feedback
---

When encountering NullPointerExceptions from framework utilities (like ofa-common's I18nUtil), prefer mimicking the architecture of existing similar projects rather than adding configuration workarounds.

**Why:** The user corrected my initial approach of creating I18nConfig and message resource files. They pointed out that ofa-common should already contain these resources, so the real issue was our project's architectural choice to inherit BaseController which triggers I18nUtil. The correct fix was to follow tcc-recommend's pattern: don't inherit BaseController, use custom ApiResp wrapper instead.

**How to apply:** When debugging framework-level dependency issues in Spring Boot projects using shared libraries like ofa-common, first check how sibling/similar projects handle the same functionality. If they avoid the problematic inheritance chain or configuration, adopt their approach rather than trying to "fix" missing configurations. This applies especially to internationalization, authentication, and other cross-cutting concerns managed by shared base libraries.

**Second instance (2026-11-18, behav RocketMQ):** 启动报 `producer service state not OK, RUNNING`（自写 producer bean 与 starter 自动配置冲突）时，用户明确指示"最好先参考一下 message-core-service，它是怎么做的"，最终按 message-core 的用法（RocketMQTemplate + 不自定义 producer bean、不 exclude 自动配置）复刻解决，而不是我最初提议的加 exclude 配置。对中台框架/中间件问题，**先看 message-core-service / acq / analytics 等兄弟 core 服务怎么接**，再决定方案。

**Third instance (2026-11-18, behav springfox 启动 NPE):** springfox 3.0.0 + Boot 2.7 的 `documentationPluginsBootstrapper` NPE，我先反复试配置开关（ant_path_matcher 放 bootstrap.yml、main 里 setDefaultProperties）均失败，且用户反感临时新增 application.yml 并追问"为什么 analytics 不会有这个问题"；最终发现公共包已自带官方修复 `cn.com.tcsoft.common.config.SpringfoxCompatibilityConfiguration`，启动类 `@Import` 即解决。教训：框架兼容问题优先翻共享包/兄弟工程是否已有官方修复实现，再考虑属性开关或排除依赖。

**Related learning - Middle platform pagination convention:** The user also corrected my understanding of pagination parameter naming. Middle platform collect_server and tcc-recommend both use `current` and `size` (not `pageNum` and `pageSize`). Always verify actual parameter names from reference projects before implementing. Use `Integer` wrapper types (not primitive `int`) for optional request parameters to avoid Spring MVC null translation warnings.
