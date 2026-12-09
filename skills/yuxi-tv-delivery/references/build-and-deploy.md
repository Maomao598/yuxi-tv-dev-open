# 手工构建 + ADB 装机 + 真机验证

## 环境常量

- ADB（不在 PATH，用全路径）：`C:/Users/<你的用户名>/dev-tools/android-sdk/platform-tools/adb.exe`
- Git Bash 调用前加 `MSYS_NO_PATHCONV=1`（否则路径被转换）
- 电视 ADB 端口 5555，管理页 HTTP 8080
- 本机 IP 192.168.1.101，网关 192.168.1.1
- 电视 IP 随 DHCP 漂移：历史上 115 / 107 / 116，每次先探测

## 连接电视

```bash
ADB="C:/Users/<你的用户名>/dev-tools/android-sdk/platform-tools/adb.exe"
MSYS_NO_PATHCONV=1 "$ADB" connect 192.168.1.100:5555
MSYS_NO_PATHCONV=1 "$ADB" devices
```

连不上（10061 拒绝/offline）时：
1. 先 ping + 扫端口找新 IP（用 `scripts/scan_tv.py`）
2. 8080 通但 5555 不通 = 无线调试被关（重启/待机后常见），请用户重新打开无线调试
3. 刚开机电视 WiFi 未就绪会 ping 不通，等一会儿重扫

## 构建（无 Gradle）

```bash
cd ".../tvguard-p0"
bash tools/build.sh
```

流程：aapt2 编译资源 → javac/d8 生成 dex → 重建 base.apk → zipalign → apksigner 签名 → 验证签名 + versionCode。输出 `build/new/tvguard-p0.apk`，脚本末尾 cp 到 udisk 的中文名 APK。

改版本号：`app/src/main/AndroidManifest.xml` 的 `versionCode`/`versionName` + `tools/build.sh` 的 cp 文件名。

## 装机

```bash
MSYS_NO_PATHCONV=1 "$ADB" install -r "…/build/new/tvguard-p0.apk"
MSYS_NO_PATHCONV=1 "$ADB" shell dumpsys package com.tvguard.p0 | grep versionCode
```

装前看 `stopped=`（应为 false）；若 force-stop 过则为 true，装完 `am start` 一次解除。

## 启动 + 写回三件套

```bash
MSYS_NO_PATHCONV=1 "$ADB" shell am start -n com.tvguard.p0/.MainActivity
# 自启三件套（恢复出厂/force-stop 后要重写）
MSYS_NO_PATHCONV=1 "$ADB" shell settings put system start_3rd_app com.tvguard.p0
MSYS_NO_PATHCONV=1 "$ADB" shell settings put system rt_pkg_white_list "com.ktcp.video,com.xiaodianshi.tv.yst,com.gitvdemo.video,com.cibn.tv,com.ixigua.android.tv.wasu,com.tencent.qqmusictv,com.kwai.tv.yst,com.hunantv.license,com.tvguard.p0"
MSYS_NO_PATHCONV=1 "$ADB" shell settings put secure enabled_accessibility_services com.tvguard.p0/com.tvguard.p0.GuardAccessibility
MSYS_NO_PATHCONV=1 "$ADB" shell settings put secure accessibility_enabled 1
```

## 真机验证三板斧（缺一不可）

```bash
# 1) 焦点
MSYS_NO_PATHCONV=1 "$ADB" shell dumpsys window 2>/dev/null | grep mCurrentFocus | head -1
# 2) 8080 后台存活
curl -s -o /dev/null -w "%{http_code}" http://<电视IP>:8080/    # 期望 200
# 3) 日志
MSYS_NO_PATHCONV=1 "$ADB" logcat -d 2>/dev/null | grep -E "TVGuard|关键关键字" | tail -20
# 4) 截图看实际画面
MSYS_NO_PATHCONV=1 "$ADB" shell screencap -p /sdcard/check.png
MSYS_NO_PATHCONV=1 "$ADB" pull /sdcard/check.png "…/check.png"
```

用 ViewImage 看截图确认视觉。常见干扰：电视停在用户开 ADB 的系统设置页（置顶窗口），返回键退不掉，需按 Home（keyevent 3）再 `am start` 拉起 App。

## 常用 keyevent

- 3 = Home（回电视桌面）
- 4 = 返回
- 26 = 电源（会深度关机，别乱用）
- 82 = 菜单键（V75 起作为壁纸隐藏入口进主界面）

## 打包体验包

```bash
python -c "
import zipfile, os
apk='tvguard-p0/udisk/语汐家电视Vxx_描述_点我安装.apk'
note='tvguard-p0/udisk/Vxx_先看我_说明.txt'
out='语汐家电视Vxx_描述_体验包.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(note,'先看我_说明.txt'); z.write(apk,'语汐家电视Vxx_点我安装.apk')
print('OK', out, os.path.getsize(out))
"
```

## 收尾

验证后恢复干净状态：品牌改回默认、测试开关还原、测试时长还原、无障碍授权和三件套写回确认、8080=200。
