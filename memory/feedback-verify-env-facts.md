---
name: feedback-verify-env-facts
description: 环境主机/IP/端口/连接关系结论必须实测取证(ifconfig/ss/ps/docker inspect)，不从readme或日志客户端IP推断；docker inspect 要分清镜像与容器；同一数据库不同来源的账号口令可能不同
metadata:
  type: feedback
---

给"哪台机器、哪个端口、连的是谁"这类结论前，先实测或让用户跑取证命令（`ifconfig`、`ss -tnp`、`ps -ef`、`docker inspect`、`iptables -t nat -S`），再下判断；推断要显式标成"待核实"。

另一个取证陷阱：`docker inspect <名字>` 在容器与镜像同名时会**返回镜像**——输出只有 `RepoTags/RepoDigests/Parent/RootFS/Size` 等镜像字段，没有 `HostConfig/State/NetworkSettings`；go template 取 `.HostConfig` 会报 `map has no entry for key "HostConfig"`。判断标准：有 `.State`/`.NetworkSettings` 才是容器；拿不到就改用容器 ID。

同一数据库**不同来源的账号口令可能不同**：容器内 socket（root@localhost，如 `MYSQL_ROOT_PASSWORD`）和应用 TCP 连的 root@'主机IP'/'%' 是两套授权。用一个口令连不上，不能推断"库连不上"，要按应用实际来源（`-h<宿主IP> --protocol=TCP`）去试，或直接从部署配置取应用口令。

**Why:** 2026-12-03 排查 datav Redis 超时时，我依据 readme 的大屏访问地址和 SLOWLOG 客户端 IP 推断 datav 在 `10.143.217.154`，建议把 Redis host 改成 154；用户用 `ifconfig` 证明实际是 `10.143.217.155`。154 是另一台机器，按错误建议改线上配置会连错实例。同一次排查里 `docker inspect redis` 返回的是 `redis:latest` 镜像，导致取不到 HostConfig 白折腾了一轮。另一次给用户脚本里写 MySQL 口令 `<REDACTED-容器socket口令>`，被纠正"密码不是这个"——那是容器 socket 的 root，应用 TCP 用的是 `<REDACTED-应用TCP口令>`（真实口令只在本地记忆/密码管理器，不入 git）。

**How to apply:** 排障时先给一条能定性的取证命令再展开推理；任何要落到线上配置修改的地址，必须先用实测输出确认；用 docker inspect 时先看输出里有没有 `State`，没有就换成容器 ID。相关：[[feedback-tool-url-target-match]]、[[feedback-recheck-current-state]]、[[feedback-confirm-understanding]]。
