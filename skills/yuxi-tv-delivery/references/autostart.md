# 国产 ROM 开机自启（小米 TV 实战）

## 结论：唯一稳定可行的方案

写进电视系统设置的三件套 + 无障碍授权组合。**这套是写进系统设置的，恢复出厂会清**。

```bash
ADB="C:/Users/<你的用户名>/dev-tools/android-sdk/platform-tools/adb.exe"
MSYS_NO_PATHCONV=1 "$ADB" shell settings put system start_3rd_app com.tvguard.p0
MSYS_NO_PATHCONV=1 "$ADB" shell settings put system rt_pkg_white_list "com.ktcp.video,com.xiaodianshi.tv.yst,com.gitvdemo.video,com.cibn.tv,com.ixigua.android.tv.wasu,com.tencent.qqmusictv,com.kwai.tv.yst,com.hunantv.license,com.tvguard.p0"
MSYS_NO_PATHCONV=1 "$ADB" shell settings put secure enabled_accessibility_services com.tvguard.p0/com.tvguard.p0.GuardAccessibility
MSYS_NO_PATHCONV=1 "$ADB" shell settings put secure accessibility_enabled 1
# 读回确认
MSYS_NO_PATHCONV=1 "$ADB" shell settings get system start_3rd_app
MSYS_NO_PATHCONV=1 "$ADB" shell settings get secure enabled_accessibility_services
MSYS_NO_PATHCONV=1 "$ADB" shell settings get secure accessibility_enabled
```

实际拉起主界面的是 `start_3rd_app` —— 桌面进程启动 `com.tvguard.p0/.AliasGuard`；无障碍服务是第二核心，系统绑定不走开机广播那条路。

## 走过的死路（别重复尝试）

| 尝试 | 为什么失败 |
|---|---|
| BOOT_COMPLETED 静态广播 | 小米 TV ROM 拦第三方开机广播；intent-filter 曾混用 scheme=package，已拆分但仍被拦 |
| 无障碍开机拉主界面单独用 | 有效但授权会被清（电视管家批量 forceStop 会清 enabled_accessibility_services） |
| SCREEN_ON / USER_PRESENT 接收器 | 用户说"关机开机"其实是待机(STR)唤醒，系统 uptime 连续，只发 `mitv.action.STR_BOOT_COMPLETED`，11 个接收器全是小米自家，第三方收不到 |
| `cmd package set-home-activity` 设默认桌面 | 返回 Success 但 HOME 被 `com.mitv.tvhome.permission.HOME_STATE` 锁住；且设成桌面会锁死用户没法看电视 |
| 动态注册 SCREEN_ON 接收器 | 无用——进程活着时静态接收器一样有效；解决不了进程被杀的核心 |
| 无 root 提权 / appops / dpm device owner | shell uid 2000，没权限；WRITE_SECURE_SETTINGS 无法 grant |
| 遥控器关机日志 | `killAllThirdApp forcestop com.tvguard.p0` —— 关机时会强停，所以别指望进程常驻 |

## 铁律

1. **写完无障碍授权绝不能 `am force-stop`** —— 会清掉授权、置 stopped=true，静态接收器全失效。正确顺序：写授权 → 不 force-stop → 直接重启 → 8080 验证。
2. **stopped 状态**：`am force-stop` 后置 `stopped=true`，SCREEN_ON 叫不醒。`am start` 正常启动一次即清除。日常别对 App 点"强行停止"。
3. **ADB 发保护广播无效**：`am broadcast -a android.intent.action.SCREEN_ON` 报 Permission Denial（shell uid 2000 发不了）。只能用 `input keyevent 26` 电源键真待机唤醒，但深度关机会让 WiFi/ADB 掉线，抓不到日志。
4. **每次真实验证要用遥控器开关机**：ADB 模拟替代不了。

## 验证自启

```bash
# 用户用遥控器关机再开机后：
curl -s -o /dev/null -w "%{http_code}" http://192.168.1.100:8080/   # 200 = 后台起来了
MSYS_NO_PATHCONV=1 "$ADB" logcat -d | grep -E "无障碍服务已连接|GuardCore 启动计时|家长控制台已启动"
MSYS_NO_PATHCONV=1 "$ADB" shell dumpsys window | grep mCurrentFocus   # 主界面是否弹出
```

成功标志：日志链 `无障碍服务已连接 → GuardCore 启动计时 → 家长控制台已启动`，8080 自动 200。

保留现象：开机后焦点可能停在信号源 tvplayer（主界面弹过被盖住），不影响守护/弹题。不强压前台，避免抢看电视画面。
