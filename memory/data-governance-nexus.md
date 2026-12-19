---
name: data-governance-nexus
description: 数据治理相关仓库对应关系：dataz_nexus(用户唯一作者的数据治理平台)、governance/dataHub(无git的前身与方案稿)、DQS数据质量、tcc-data-user-tag用户画像，及各自归属
metadata:
  type: reference
---

数据治理方向的仓库都在 `D:\idea\project` 下，**真正的主战场是 `dataz_nexus`**，其余是前身/方案稿/周边系统：

- **`dataz_nexus` —— 图书馆数据治理平台，用户唯一作者（2026-03 至 2026-10 活跃）**：Java 17 / Spring Boot 3.2 / MyBatis-Plus / 达梦 DM8 / Doris / Redis / Quartz / Aviator / Knife4j；仓库自带 `docs/architecture/system-design.md`、`prd.md`、`user-manual.md`。能力覆盖：元数据与数据标准（18 张治理表，如 `meta_table_info`/`meta_column_mapping`/`tag_info`/`tag_rule`/`tag_mapping`，字段级标签映射 + 正则校验）、数据质量稽核引擎（策略模式 + `CheckStrategyRegistry`，含正则字段/条件谓词/父子表/跨表/去重/UDF 函数六类策略）、血缘（`lineage_config`）与版本差异比对（`version_comparison`/`comparison_detail`）、UDF 治理与 Aviator 表达式求值、SQL 同步项 dry-run 静态校验 + 零行探测与 `sync_scope`（ALL/SQL_ONLY）、Quartz 三任务（`DataSyncJob`/`GovernanceCheckJob`/`GovernanceCleanupJob`）、Caffeine 缓存优化首页概览。
- **`governance/`（内含 gocernance）**：同一平台的前身版本，包名同为 `com.dataz.nexus`，CLAUDE.md 写明是武汉图书馆数据治理平台；**无 git 记录**，无法用提交证明归属。
- **`dataHub`**：更早期的方案稿，含《数据治理标准规范-多源数据接入.md》与完整治理表设计（`table_metadata`/`field_metadata`/`tag_dictionary`/`table_lineage`/`field_lineage`/`quality_rule`/`quality_check_result`）；技术栈偏 SpringBoot3 + Vertica/MySQL + Kafka + XXL-JOB + ES；**无 git 记录**。
- **数据质量管理系统 DQS**（`dataz-dqs-prod`、`tcc-dataz-dqs`，另有 dataz-dqs / dataz-dqs-code 早期分支）：定义 10 类质量规则（空值/值域/规范/逻辑/重复/及时/记录缺失/平衡性/离群值/波动性）+ 权重评分，含 `DspEvaluateDetail`/`ScanDataTrend`。用户参与度不高（几个提交），主要做**达梦适配、Hikari 数据源切换、迁中台（2024-09）、质量概览输出给智慧大脑**。
- **`tcc-data-user-tag` 用户画像/标签平台**：规则引擎算标签与分群，主体由同事（欧文杰）开发，用户只做达梦 / Doris 适配与排障 —— 只能写"参与"。

**Why:** 用户 2026-12 明确说"还有数据治理项目"，而治理能力分散在 nexus / governance / dataHub / DQS 四个仓库，容易漏掉或重复写。

**How to apply:** 介绍数据治理时以 `dataz_nexus` 为唯一主项目（他独立从 0 到 1），governance 与 dataHub 作为前身/方案稿合并叙述、不单独占篇幅；DQS 与用户画像按"参与/适配"写，不夸大成主导。归属判断以 `git log --author="jiangxiongjie"` 复核（governance/dataHub 无 git，需用户口头确认）。
