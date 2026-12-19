# 项目目录 → 产品/客户映射

按会话 cwd 的目录名归类。映射随项目演进可能过时，归类时以会话实际内容为准；发现新映射或错误时更新本文件。

| cwd 目录名 | 产品块【】 | 子项 |
|---|---|---|
| dfp-core-service / wisdom-admin-service / wisdom-admin-web-gt-dev | 广州图书馆 | 填报系统（DFP 新版，三仓库同一子项） |
| ofa-dataz-dfp | 广州图书馆 | 填报系统（旧版） |
| analytics-core-service | 广州图书馆 | 决策系统 |
| tcc-behav-collect / behav-collect-core-service | 广州图书馆 | 用户行为分析（埋点采集/迁移，含新版采集服务） |
| data-dfp-core / wisdom-admin-web | 广州图书馆 | 填报系统（旧版后端与旧前端） |
| dataz-bi-all | BI报表 | — |
| tcc-ibm-bookhouse-prod | 温州图书馆 | 驾驶舱 |
| wzsf-unions-api | 温州图书馆 | 城市书房 |
| DTCS-Client-prod / DTCS-Server | 数据采集系统（DTCS） | — |
| data-view-api-wuhan / brain-core-service / guangzhou-data-center | 智慧大脑（数据展示中心） | 中台版后端与大屏前端 |
| data-view-api-hn / zhlib2021-datav-hn | 智慧大脑（数据展示中心） | 湖南大屏（语音助手等外接能力） |
| tc-crawler-core-prod / tcc-recommend | 联合检索爬虫 | — |
| syntra-admin-web-dev | 数据治理平台 | — |

## 归类规则

- 同一客户的多个子系统合并进一个产品块，块内用 (1)(2)(3) 分子项。
- 广州图书馆块内子项顺序沿用：决策系统、填报系统、用户行为分析迁移。
- 产品块排序：沿用上期周报顺序；无参照时按本周投入时间降序。
- 跨产品的基础设施工作（如中台安全排查）归【中台版项目】。
- 纯闲聊、工具测试类会话不计入。