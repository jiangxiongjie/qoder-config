#!/usr/bin/env bash
# 把扁平 7 模块结构收拢为 <context>context/ 聚合层（acqcontext / analyticscontext 同构套法）
#
# 用法:
#   scripts/nest_context_modules.sh <项目根> <服务前缀> <上下文名> <服务根包> [--dry-run]
# 示例:
#   scripts/nest_context_modules.sh /d/idea/project/analytics-core-service analytics-core-service analyticscontext cn.com.tcsoft.analytics
#
# 说明:
#   - 服务前缀 = 扁平模块前缀（analytics-core-service → 期望存在 analytics-core-service-{common,client,domain,infrastructure,app,entry,starter}）
#   - 上下文名 = 聚合层名与业务模块前缀（analyticscontext → analyticscontext-common ...）
#   - 服务根包 = 仅启动类用的包（业务包根由本脚本下沉一层为 <服务根包>.<上下文名>）
#   - 本脚本只处理 java 包前缀 / 模块目录 / pom 坐标；执行前务必: 1) 备份 2) 关闭 IDE（文件占用会导致 mv 失败，脚本会自动改用复制）
#   - 参考实现: 2026-10-14 analytics-core-service 实际收拢（含 Mapper XML namespace/resultMap、@MapperScan 同步）
set -euo pipefail

if [ $# -lt 4 ]; then
  echo "用法: $0 <项目根> <服务前缀> <上下文名> <服务根包> [--dry-run]"
  exit 2
fi

ROOT="$1"; SVC="$2"; CTX="$3"; SVCPKG="$4"; MODE="${5:-apply}"
LAYERS="common client domain infrastructure app entry"

[ -d "$ROOT" ] || { echo "ERROR: 项目根不存在: $ROOT"; exit 2; }
cd "$ROOT"

for m in $LAYERS; do
  [ -d "$SVC-$m" ] || { echo "ERROR: 缺少扁平模块 $SVC-$m（脚本仅适用于扁平结构）"; exit 2; }
done
[ -d "$SVC-starter" ] || { echo "ERROR: 缺少 $SVC-starter"; exit 2; }
[ -e "$CTX" ] && { echo "ERROR: $CTX 已存在，先清理再执行"; exit 2; }

if [ "$MODE" = "--dry-run" ]; then
  echo "[dry-run] 将执行: 模块目录 $SVC-{layers} → $CTX/$CTX-<layer>；包目录下沉 $SVCPKG.<layer> → $SVCPKG.$CTX.<layer>；pom 坐标改造；根 pom modules = $CTX + $SVC-starter"
  exit 0
fi

SVCPKG_RE="$(printf '%s' "$SVCPKG" | sed 's/\./\\./g')"

# 1) 移动模块目录
mkdir -p "$CTX"
for m in $LAYERS; do
  if mv "$SVC-$m" "$CTX/$CTX-$m" 2>/dev/null; then
    echo "moved: $m"
  else
    echo "WARN: mv 失败（疑似文件占用），改用复制: $m"
    cp -r "$SVC-$m" "$CTX/$CTX-$m"
  fi
done

# 2) java 包目录下沉一层（每个模块 java 树下应只有本层目录）
for m in $LAYERS; do
  layer_dir=$(find "$CTX/$CTX-$m/src/main/java" -type d -name "$m" 2>/dev/null | head -1 || true)
  if [ -z "$layer_dir" ]; then echo "WARN: 未找到层目录 $m，跳过"; continue; fi
  pkg_root=$(dirname "$layer_dir")
  mkdir -p "$pkg_root/$CTX"
  mv "$layer_dir" "$pkg_root/$CTX/$m" && echo "pkg nested: $m"
done

# 3) 内容替换：java + xml + yml（含 @MapperScan 字符串与 Mapper XML namespace/resultType）
for m in $LAYERS; do
  find "$CTX/$CTX-$m/src" -type f \( -name "*.java" -o -name "*.xml" -o -name "*.yml" -o -name "*.properties" \) \
    -exec perl -pi -e "s/${SVCPKG_RE}\.$m([^a-zA-Z0-9_])/${SVCPKG}.${CTX}.$m\$1/g" {} +
done
find "$SVC-starter/src" -type f \( -name "*.java" -o -name "*.xml" -o -name "*.yml" -o -name "*.properties" \) \
  -exec perl -pi -e "s/${SVCPKG_RE}\.(common|client|domain|infrastructure|app|entry)([^a-zA-Z0-9_])/${SVCPKG}.${CTX}.\$1\$2/g" {} +
echo "content replaced"

# 4) pom 改造
VER=$(grep -A2 "<artifactId>${SVC}</artifactId>" pom.xml | grep -oE '<version>[^<]+' | head -1 | sed 's/<version>//')
[ -n "$VER" ] || { echo "ERROR: 无法从根 pom 解析版本号"; exit 2; }

# 4.1 六个模块 pom: parent artifactId → CTX, 自身与内部依赖坐标 → CTX-*
for m in $LAYERS; do
  perl -pi -e "s|<artifactId>${SVC}</artifactId>|<artifactId>${CTX}</artifactId>|g" "$CTX/$CTX-$m/pom.xml"
done
find "$CTX" -mindepth 2 -maxdepth 2 -name pom.xml \
  -exec perl -pi -e "s/${SVC}-(common|client|domain|infrastructure|app|entry)/${CTX}-\$1/g" {} +

# 4.2 聚合 pom
cat > "$CTX/pom.xml" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>cn.com.tcsoft</groupId>
        <artifactId>${SVC}</artifactId>
        <version>${VER}</version>
    </parent>
    <artifactId>${CTX}</artifactId>
    <packaging>pom</packaging>
    <modules>
        <module>${CTX}-common</module>
        <module>${CTX}-client</module>
        <module>${CTX}-domain</module>
        <module>${CTX}-infrastructure</module>
        <module>${CTX}-app</module>
        <module>${CTX}-entry</module>
    </modules>
</project>
EOF
echo "aggregator pom written: $CTX/pom.xml"

# 4.3 根 pom: modules 块 + 依赖管理坐标
perl -0777 -pi -e "s|<modules>\\s*(?:<module>[^<]+</module>\\s*)+</modules>|<modules>\\n        <module>${CTX}</module>\\n        <module>${SVC}-starter</module>\\n    </modules>|s" pom.xml
perl -pi -e "s/${SVC}-(common|client|domain|infrastructure|app|entry)/${CTX}-\$1/g" pom.xml

# 4.4 starter pom: 六个业务依赖坐标
perl -pi -e "s/${SVC}-(common|client|domain|infrastructure|app|entry)/${CTX}-\$1/g" "$SVC-starter/pom.xml"

echo "== 完成。请依次执行 =="
echo "1) 残留检查:  grep -rnE '${SVCPKG_RE}\.(common|client|domain|infrastructure|app|entry)[^a-zA-Z0-9_]' $CTX $SVC-starter/src --include=*.java | grep -v $CTX   # 应为空"
echo "2) 编译验证:  mvn -B clean compile -DskipTests"
echo "3) 核对 Mapper XML namespace / @MapperScan 已指向 ${SVCPKG}.${CTX}.*"
echo "4) 若步骤 1 走了复制回退，确认编译通过后再删除旧的 ${SVC}-<layer> 目录"
