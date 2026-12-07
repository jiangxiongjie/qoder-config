---
name: zhongtai-glc-transform-design
description: 中台版 ods_*→GLC 转换口径定稿(append版):馆代码存字符串+org_id追加、bookrecno=书目记录号、rdid=card_num/data2、Python任务为准
metadata:
  type: reference
---

中台版 ODS→GLC 转换口径（append 版，2026-11-18 定稿；明细见工作区《中台版GLC转换设计-缺陷检查.md》与《dataz-bi-流通日志数据集.md》字典）：

- **总口径 = append**：老列保留 interlib 的"代码字符串"语义（libcode←中台 libcode、dim_holding.orglib←libcode、curlib←CURLIB、orglocal←ORGLOCAL、curlocal←CURLOCAL），中台 org_id 类 id 字段全部**追加**为新列。**Why**：旧报表统计 SQL 要沿用；v3 旧脚本本就是 `org_id AS libcode`+`_libcode` 双列；两版 GLC 结构一致才能交叉比对。
- **bookrecno = 书目记录号**：dim_holding/fact_loan 取 `holding.recno`，dim_biblios 取 `BOOKRECNO`；书目 id 列命名：dim_biblios 用 `id`、dim_holding 用 `biblios_id`（两者对应，勿都叫 biblios_id）。
- dim_loc：`LIBCODE←org_id`（p_local 无馆代码字符串），追加 `id`(p_local.id，连表用) + `org_id`。
- dim_plibcode：中台无上级馆字段 → `plibcode` 先置 `'999'`，追加 `org_id`。
- dim_prctype 补 17 个参数列（中台下划线列名：lib_sign/val_date/check_fee/service_fee/id_fee/max_duty/borrow_num…，sign/score/deposity/rate/peccancynum 置 NULL）；dim_reader 补可映射列（rdsort1~5=unit/campus/major/grade/department、rdemail、rdphone、rdnation 等）。
- cls_en=`get_cls_en`(英文字母) + cls_cn=`get_cls_cn`(中文名)；get_cls_cn 为库侧 UDF 需先建（中图法大类 字母→中文），代码库只有 get_cls_en。
- **fact_loan 连 holding**：中台用 `log_cir.data7 = holding.id`（准），interlib 用 `data3 = barcode`；按 `tcc_version` 切换。
- 领域判断：中台版 id 关联用 org_id/主键 id 才准（p_libcode/p_local 实际有 org_id，曾误判"缺 org_id"）；同值重复列一律去除（如 `libcode_`=`_libcode`）。
- std_* 标准表对齐方向：std 补中台 id 列（org_id/biblios_id/id 等）+ 常用列，不扩成全量分析列。
- **执行口径以 datax Python 任务为准**（2026-12 确认）：只建 11 张表（dim_log_cirtype、dim_pbctype、dim_pbooktype、dim_prctype、dim_plibcode、dim_loc、dim_poperator、dim_biblios、dim_holding、dim_reader、fact_loan），每表带 `glc` 字符串列，建表用 `_tmp → DROP → RENAME`；`tcc_convert_analytics_model.txt` 已按此合并（重合表以 Python 为准）。
- **rdid 口径**：dim_reader.rdid=`p.card_num`、rdid_id=`p.id`；fact_loan.rdid=`data2`、rdid_id=`data6`（旧模板的 `p.id`/`data6` 已弃用）；reader_data_model 按 `data2` 分组才能与两者关联。
- **reader_data_model 不在 Python 任务内**（loan_work/dim_pholdstate/cir_fin 也不在），依赖它的规则（如 readerBorrowData1）在中台环境会缺表，需在建模任务中单独补。
