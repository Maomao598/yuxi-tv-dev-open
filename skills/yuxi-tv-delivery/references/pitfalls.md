# 踩坑全集（按现象索引）

遇到"灵异现象"先查这里，往往有现成答案。

## 开机 / 自启类

| 现象 | 根因 / 解法 |
|---|---|
| 开机不自启 | 小米 ROM 拦 BOOT_COMPLETED；用 start_3rd_app + 白名单 + 无障碍三件套，见 autostart.md |
| 待机唤醒不起 | 不是真关机是 STR，不发标准广播；别靠广播，靠系统设置 |
| 无障碍授权没了 | 电视管家批量 forceStop 会清；重写两项 secure settings，且写完别 force-stop |
| App stopped=true 叫不醒 | force-stop 导致；`am start` 一次清除。别对 App 点强行停止 |
| ADB 重启后掉线 | 10061 拒绝/offline，需用户重新开无线调试；8080 通常还通（守护在跑） |
| 设默认桌面失败 | HOME 被 `com.mitv.tvhome.permission.HOME_STATE` 锁；别设，会锁死用户 |

## 弹题 / 计时类

| 现象 | 根因 / 解法 |
|---|---|
| 到点不弹题（已看很久） | quizShown 闸门卡死（切走没清）；V77 看门狗已修，见 quiz-state-machine.md |
| 第二次起每次都是同一道题 | QuizActivity SINGLE_TOP 复用实例，第二次不走 onCreate；V55 加 onNewIntent 重抽 |
| 弹题次数不统计 | 计数放 onCreate/onNewIntent 新一轮，homeGuard 拉回不计；用 Settings 持久化（Db 常未连接） |
| 改时长后 behavior 不对 | setMinutes 会重置 sessionStart + quizShown + sessionLimit |
| HOME 切走弹题页又回来 | HomeSoftGuard/无障碍 HomeGuard 设计如此（提高摩擦）；超 10 秒拉不回看门狗作废 |

## 界面 / 显示类

| 现象 | 根因 / 解法 |
|---|---|
| 欢迎页 1 秒就消失 | WelcomeView 原 implements Runnable，tick 和 dismiss 共用 postDelayed(this)；改独立 dismissTask/tickTask |
| 日期显示"星期周三" | 格式 `"M月d日 星期E"` 重复；改为 `"M月d日 E"` |
| 长按故事显示不全 | 固定高度卡片里 PinyinView resolveSize 裁行；放 ScrollView（UNSPECIFIED）返回完整高度 |
| 滚屏条压住文字 | ScrollView 右侧 setPadding(20d) 留白，条画在 padding 区 |
| 壁纸不出现 | Activity 复用不走 onCreate；force-stop + am start 重挂（记得写回无障碍） |
| 拼音整串为空 | pypinyin 整串含 \n 会全空；按连续汉字分段注音回填 |
| 拼音看不清 | 用固定 0xFF6D28D9，别用 UiKit.accent()（奶油黄看不清） |
| 桌面马甲/无障碍名改不了 | Manifest 编译死的 @string 静态资源，运行时改不了，需重装包 |

## 构建 / 题库类

| 现象 | 根因 / 解法 |
|---|---|
| 改题库后注音错乱 | 必须重跑 `tools/gen_lowgrade_pinyin.py` 再构建 |
| 网页改设置弹"不支持" | 该项漏在 setRule 白名单外 |
| 签名/版本不对 | 检查 AndroidManifest versionCode 和 tools/build.sh 输出名是否同步改 |

## 验证干扰类

| 现象 | 根因 / 解法 |
|---|---|
| 截图总是系统设置页 | 用户开 ADB 的页面是置顶窗口，返回键退不掉；按 Home(3) 再 am start 拉起 App |
| 日志看不到关键事件 | 先 `logcat -c` 清空再操作，否则被旧日志淹没 |
| 电视 IP 连不上 | DHCP 漂移，扫网段；刚开机 WiFi 未就绪等一会 |

## 品牌/命名约定

- "语汐家电视"→品牌前缀语汐 + 家电视，可网页实时改四处；桌面/无障碍名静态需重装。
- 早期叫"电视守门员"，V54 改名；主界面圆圈"家"字。
- 用户核心诉求：本地化、零云费、电视端只放主要功能、家长端设置放手机/电脑网页。
