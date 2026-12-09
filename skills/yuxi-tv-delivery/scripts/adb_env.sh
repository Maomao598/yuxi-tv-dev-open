#!/usr/bin/env bash
# ADB 环境模板：source 本文件后直接用 $ADB，并自动连接电视。
# 用法：source adb_env.sh [电视IP]   例：source adb_env.sh 192.168.1.100

export ADB="C:/Users/<你的用户名>/dev-tools/android-sdk/platform-tools/adb.exe"
TV_IP="${1:-192.168.1.100}"
export TV_IP

adb() { MSYS_NO_PATHCONV=1 "$ADB" "$@"; }
export -f adb 2>/dev/null || true

echo "ADB: $ADB"
echo "TV : $TV_IP"
"$ADB" connect "$TV_IP:5555" 2>&1 | tail -1
"$ADB" devices 2>&1 | tail -n +2

# 常用检查函数（source 后可调用）
check_status() {
  echo "=== 8080 ==="
  curl -s -o /dev/null -w "%{http_code}\n" "http://$TV_IP:8080/"
  echo "=== status ==="
  curl -s "http://$TV_IP:8080/api/status" 2>/dev/null
  echo
}
check_focus() {
  echo "=== 焦点 ==="
  "$ADB" shell dumpsys window 2>/dev/null | grep mCurrentFocus | head -1
}
screenshot() {
  local name="${1:-check.png}"
  "$ADB" shell screencap -p "/sdcard/$name"
  "$ADB" pull "/sdcard/$name" "./$name" 2>&1 | tail -1
}
export -f check_status check_focus screenshot 2>/dev/null || true
