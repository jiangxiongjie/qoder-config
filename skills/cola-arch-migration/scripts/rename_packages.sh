#!/usr/bin/env bash
# 批量改 Java package/import 顶层包名 + 残留校验（L1 阶段用）
#
# 用法:
#   scripts/rename_packages.sh <项目根> <旧包> <新包> [--dry-run]
# 示例:
#   scripts/rename_packages.sh /d/idea/project/analytics-core-service cn.com.tcc cn.com.tcsoft.analytics
#   scripts/rename_packages.sh . cn.com.tcc cn.com.tcsoft.analytics --dry-run
#
# 只改 package 声明行和 import 行，使用单词边界避免误伤 cn.com.tccxxx。
# 不移动物理目录（目录搬迁请单独用 git mv / IDE 重构完成后再跑本脚本对齐声明）。
set -euo pipefail

if [ $# -lt 3 ]; then
  echo "用法: $0 <项目根> <旧包> <新包> [--dry-run]"
  exit 2
fi

ROOT="$1"; OLD="$2"; NEW="$3"; MODE="${4:-apply}"

if [ ! -d "$ROOT" ]; then echo "ERROR: 项目根不存在: $ROOT"; exit 2; fi

# 把点转成正则转义的点，并加边界。
old_re="$(printf '%s' "$OLD" | sed 's/\./\\./g')"
# 左边界：行首或非[字母数字下划线点]；右边界：非[字母数字下划线]或行尾（允许后跟点，
# 这样 cn.com.tcc.controller 能匹配，但 cn.com.tccx 不会）。两个捕获组 => \1 和 \2。
PATTERN="(^|[^A-Za-z0-9_.])${old_re}([^A-Za-z0-9_]|\$)"

echo "== 扫描 .java 文件（排除 target）=="
mapfile -t FILES < <(find "$ROOT" -name '*.java' -not -path '*/target/*')
echo "共 ${#FILES[@]} 个 java 文件"

changed=0
for f in "${FILES[@]}"; do
  # 仅处理含旧包（带边界）的文件
  if grep -Eq "$PATTERN" "$f"; then
    if [ "$MODE" = "--dry-run" ]; then
      echo "[dry-run] 将修改: $f"
    else
      # 用 sed -E，把旧包替换成新包（保留前后边界字符 \1 \2）
      sed -E -i "s/${PATTERN}/\1${NEW}\2/g" "$f"
      echo "[已改] $f"
    fi
    changed=$((changed+1))
  fi
done
echo "== 命中并$([ "$MODE" = "--dry-run" ] && echo "待改" || echo "已改") $changed 个文件 =="

if [ "$MODE" = "--dry-run" ]; then
  echo "(dry-run 模式，未写入。去掉 --dry-run 实际执行。)"
  exit 0
fi

echo "== 残留校验：仍含旧包（带边界）的行数应为 0 =="
residue=$( { grep -rEn "$PATTERN" "$ROOT" --include='*.java' --exclude-dir=target || true; } | wc -l | tr -d ' ')
echo "残留行数: $residue"
if [ "$residue" -ne 0 ]; then
  echo "WARN: 仍有残留，明细："
  grep -rEn "$PATTERN" "$ROOT" --include='*.java' --exclude-dir=target | head -30 || true
  exit 1
fi

echo "== 新包出现次数（参考）=="
new_re="$(printf '%s' "$NEW" | sed 's/\./\\./g')"
grep -rE "$new_re" "$ROOT" --include='*.java' --exclude-dir=target | wc -l | tr -d ' ' || true

echo "OK: 包名替换完成，0 残留。请确保物理目录已同步移动到新包路径。"
