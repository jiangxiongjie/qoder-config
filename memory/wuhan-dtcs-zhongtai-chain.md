---
name: wuhan-dtcs-zhongtai-chain
description: 武汉图书馆中台版(TCC)数据链路工程对应:DTCS-Client/Server/loadInterlib(datax-web+Vertica),含已知TCC适配坑
metadata:
  type: reference
---

武汉图书馆 中台版(TCC) 数据链路（2026-11-18 梳理；链路 = 采集→转发→ETL→数仓）：

- **采集端 DTCS-Client-prod**（`D:\idea\project\DTCS-Client-prod`）：按 `TaskVersionEnum`(TCC/INTERLIB) 分两支，读各馆业务库（interlib Oracle / TCC 中台 MySQL/KingBase/HighGo/DM），按**固定列序**导出 CSV（各 DAO 的 `items[]` 数组顺序即契约），上传 DTCS-Server。CSV 按**位置**对齐，client 列序必须和 loadInterlib 的 COPY 列序一致。
- **转发端 DTCS-Server**（`D:\idea\project\DTCS-Server`，data380.com）：只做文件接收/存储，`/serve/sendEtlNotice` 触发 loadInterlib，本身无中台逻辑。
- **ETL 端 loadInterlib**（`D:\idea\project\loadInterlib-dev-prod`，另有 loadInterlib/-dev/-zhuhai 多版本）：生产用 `origin/dev2026` 分支；读 CSV 建 Vertica 数仓 `${glc}_dim_*` 表。中台适配靠 `containsTccVersionGlc(glc)`（查 `lib_structure_info.tcc_version=1`），仅对部分表追加 org_id/biblios_id/id。dev2026 新增 `std_*` 标准表结构（`src/main/resources/sql/dataware-std-schema.sql` + `docs/architecture/dataware-std-schema.md`），fact_loan 有 `switch.loan-service-v2.enabled` 开关（走 LoanServiceV2Impl 的 CTAS/INSERT INTO）。
- **另一条路径（Doris）**：dataz-bi 中台版 `ods_*`（datasetId=3，根表 ods_log_cir）→ Doris GLC 表，用 shell 脚本转换，口径见 [[zhongtai-glc-transform-design]]。
- **调度 / 目标库**：调度是 **datax-web**（不是 DolphinScheduler；日志含 "datax-web job execute"），任务类型用 **Shell任务**（不是 DataX任务，后者只做表→表搬数）；目标 Vertica `10.10.6.42:5433 / interlib / dbadmin`；glc 示例 `P2GD020003TCC`。执行器**缺 vsql**（Shell 任务自检 exit 2）→ 用户选定改走 **Python任务 + Python 驱动直连 Vertica（PG 协议 5433；驱动 vertica_python→pg8000→psycopg2 自动试）**，无需 vsql/数据源。「数据源管理」只对 JDBC 类任务（DataX/SQL/Glue）生效，**Shell 任务不认数据源**，且平台无独立「SQL任务」类型。Vertica 命名坑：**不能用库名做前缀**（`interlib.表` 会被当 schema）；ods_* 与 glc 目标都在 **`public` schema**（库由连接 `-d interlib` 指定）。执行器连 Python 驱动也没装（vertica_python/pg8000/psycopg2 全无）→ Python 脚本内**内置纯标准库 PG 协议客户端**（socket 实现 PostgreSQL v3，支持明文/MD5 认证）直连 Vertica 5433，实测连上、7 张维表建成，无需 pip/vsql。

- **Vertica UDF 坑**：函数按「名字+参数类型」精确解析——`get_horoscope(date)` 匹配不到 timestamp 实参（birthdate 是 timestamp），要按**实际入参类型**建函数（TIMESTAMP 版）。转换依赖 4 个库侧 UDF：`get_cls_en/get_cls_cn/get_horoscope/get_animal_zodiac`，需在目标库预建（`CREATE OR REPLACE FUNCTION ... RETURN ... AS BEGIN ... END;`），缺则建表报 42883。

已知 TCC 适配坑（前次分析，落地前需按当前代码复核）：client HoldingDaoImpl TCC 分支 checkrecno/cirtype 仍读旧列名（中台应为 book_check_id/cir_type_id）；ReaderDaoImpl 启用的 tccNeedColumns 过度精简会丢 rdsort1~5/rdphone 等；loadInterlib HoldingService 的 zip2csv 只取前 26 列，会丢弃 client 追加的 biblios_id 列。
