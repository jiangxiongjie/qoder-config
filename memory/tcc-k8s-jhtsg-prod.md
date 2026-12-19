---
name: tcc-k8s-jhtsg-prod
description: TCC 生产 K8s 集群 jhtsg-prod 事实(Kuboard/Nacos svc/Logstash/jhlib-nfs/私服镜像)与 Deployment 样板
metadata:
  type: reference
---

TCC 生产 K8s 集群，业务命名空间 `jhtsg-prod`，工作负载由 Kuboard 管理。

- **Kuboard 命名惯例**: labels `k8s.kuboard.cn/layer: svc` + `k8s.kuboard.cn/name: <workload>`，annotations `k8s.kuboard.cn/workload: <workload>`；Service 的 selector 也用这组 labels。
- **Nacos**: 集群内地址 `nacos.jhtsg-prod.svc.cluster.local:8848`，**namespace ID 用 `prod`**（与 K8s 命名空间名不同，容易看错）。账号密码在现网 deployment 里明文写在 JAVA_OPTS，参考现网即可。
- **Logstash**: `logstash.jhtsg-prod.svc.cluster.local:4560`，应用通过 `-Dlogging.logstash.host/port` 接入。
- **镜像私服**: `docker-hub.tcsoft.info:58083/ofa/<service>:<tag>`；现有 workload 都没有 imagePullSecrets，说明节点侧已配好，新服务不用加。
- **StorageClass**: `jhlib-nfs`（NFS provisioner，支持 ReadWriteMany；RECLAIMPOLICY=Retain、VOLUMEBINDINGMODE=Immediate、ALLOWVOLUMEEXPANSION=false）。容量要一次给够，事后不能扩；删 PVC 后 NFS 上数据仍在。
- **公网出口（2026-12-08 实测）**: 节点（如 jhtsg-k8s-master-2）能解析外网域名，但**没有到公网 443 的出口**，访问 `opac.jhstsg.cn`（安恒 WAF，`220.191.231.x`）全部 connect timeout。需要访问外部服务时要么让运维按域名放行，要么改用内网地址（如 OPAC 内网 `10.24.160.209:8182`）；Pod 的 DNS 与节点不同，结论要在 Pod 内 `getent hosts` / `curl` 复核。
- **样板 manifest**: 现网 `tcc-dfp-admin`（端口 19077，镜像 tag 00.00.05）。它的惯例是：所有 Spring/Nacos/Logstash 配置都用 `-D` 塞进 `JAVA_OPTS`（含 `config.prefix`、`file-extension`、三个 shared-configs）；`TZ` 只在 env 设、不挂 /etc/localtime；limits memory 4Gi / requests 512Mi；imagePullPolicy Always；terminationGracePeriodSeconds 30；**没有探针**。新服务先照此对齐，再按需加探针等改进。

**How to apply:** 给这个集群写新服务的 Deployment 时以 `kubectl -n jhtsg-prod get deploy tcc-dfp-admin -o yaml` 为模板，只替换端口/服务名/配置前缀/挂载/JVM 内存；不要在命名、标签、配置注入方式上另起一套。参见 [[tcc-analytics-k8s-deploy]]、[[feedback-sample-from-adapted-projects]]。
