---
name: feedback-scheduler-shell-script
description: 交付给调度平台(datax-web Shell任务)的ETL脚本要做成可直接粘贴执行版(sh兼容+自检);建表SQL禁用同值重复列
metadata:
  type: feedback
---

给调度平台（datax-web / Shell 任务，经 vsql 等客户端执行）交付建表/转换脚本时：

- **必须做成"可直接粘贴进任务脚本内容就能执行"的版本**：POSIX sh 兼容（不用 bash 数组、不用 `set -o pipefail`，sh/bash 都能跑）；连接参数写死在配置区；`set -e` 让失败非 0 退出（这样才能触发报警）；开头跑前自检客户端是否存在 + 源/目标连通性；调度表单建议"串行执行"、超时给足。
- **Why**：用户多次明确要"再给一份可以复制进 datax 直接执行的"；执行器解释器可能是 sh、且常缺客户端（如 vsql），自检能把问题提前暴露而不是跑到一半失败。
- **建表/转换 SQL 不能出现同值重复列**：如 `libcode AS _libcode` 与 `libcode AS libcode_` 这种同值两列。用户会指出"这个重复了吧"，并要求**全量排查冗余**（不止指出的一处）。
- **执行器缺客户端时的退路**：若平台无独立「SQL任务」类型、执行器又没装数据库客户端（如 vsql），改用 **Python任务 + Python 驱动直连**（Vertica 走 PG 协议 5433；脚本按 vertica_python→pg8000→psycopg2 自动试、连不上非 0 退出）。「数据源管理」只对 JDBC 类任务（DataX/SQL/Glue）生效，**不能免除 Shell 任务对客户端的依赖**——想靠"引入数据源"绕开 vsql 不成立。
- **Python任务(glueSource)整段内联下发，粘贴不全会截断**：曾截在 ~2.7KB，导致 `SyntaxError: unterminated triple-quoted string`——不是平台硬长度限制（13KB 全量第二次能跑），是复制/粘贴没粘全；粘完务必在任务框拉到底确认末尾完整。执行器连 DB 驱动都没有时，可把**纯标准库 PG 协议客户端**（socket 实现 PostgreSQL v3，明文/MD5 认证）内联进 Python 脚本，免 pip、免 vsql 直连 Vertica 5433。
- **How to apply**：交付脚本前先做成 paste-ready + 自检；写列清单时逐列核对是否同值重复，发现后按 [[feedback-systemic-bulk-fix]] 全量清理。若执行器缺客户端，先确认平台有无 SQL 任务，否则给 Python 任务版；连接/密码/schema 落库前用一条 `select ...` 让用户实测确认（schema 常是 public，不是库名）。相关链路见 [[wuhan-dtcs-zhongtai-chain]]。
