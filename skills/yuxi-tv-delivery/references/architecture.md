# 架构与状态机（tvguard-p0）

## 项目定位

局域网、零云费、U 盘/ADB 部署的安卓电视学习 + 防沉迷工具。到点弹题，答对指定道数才放行看电视；家长用电脑/手机网页管理。包名 `com.tvguard.p0`，项目根 `C:/Users/<你的用户名>/WorkBuddy/2026-12-07-08-43-34/tvguard-p0`。

## 核心约束（不可触碰）

- **V33 主界面视觉冻结**：布局、配色、字号、按钮、图标、间距、文案、主题、动画一律不改。用户明确要求："电视的界面固定住了，下次如果我提示要改，那么你必须让提醒我确认清楚。" 模糊诉求必须先复述具体改动、等确认。
- 主界面显示的版本号固定为 "V33版本"，不随 versionCode 变。
- 弹题页、倒计时页、时钟壁纸不属于 V33 冻结范围，但改动前说明影响。

## 类职责速查（30 个 Java 类）

| 类 | 职责 |
|---|---|
| `TvGuardApp` | Application 入口，全局 TAG、初始化 |
| `GuardCore` | 守护核心单例：1 秒 tick、到点弹题、看门狗、HomeSoftGuard、心跳、计时状态 |
| `GuardService` | 前台服务（基石层），保活 + 通知标题（含品牌名） |
| `GuardAccessibility` | 无障碍服务（第二核心）：系统绑定拉起 GuardCore、HomeGuard 拦截回桌面、开机拉主界面 |
| `BootReceiver` | 开机/亮屏广播接收（BOOT_COMPLETED/SCREEN_ON/USER_PRESENT/STR 变体） |
| `MainActivity` | V33 冻结主界面 + 隐藏菜单键入口 + 挂载常驻壁纸 |
| `WelcomeOverlay` | 常驻深色夜景时钟壁纸（品牌信号屏），每秒 tick 刷品牌 |
| `QuizActivity` | 全屏闯关弹题页：状态机、随机抽题、答对放行、PIN/远程解锁、错题、TTS |
| `HomeworkTimerActivity` | 写作业倒计时：15/30/45/60、圆环、8 圈柔波、粉/蓝主题、铃声语音 |
| `WebServer` | 内嵌 HTTP Server（8080）：家长控制台 HTML/CSS/JS + REST API |
| `Settings` | SharedPreferences 持久化：规则、计时状态、品牌前缀、开关 |
| `QuestionBank` | 题库抽取、洗牌、按年级/学科/册别选题 |
| `WrongBank` / `CustomBank` | 错题本 / 家长自定义题 |
| `PinyinBank` / `PinyinView` / `StoryScrollView` | 低年级注音、逐字拼音渲染、长故事滚屏 |
| `LowGradeActivity` | 低年级专题（识字/词语/故事） |
| `Db` | SQLite 事件日志、规则表（注意：现场常显示 db=false，不依赖它做关键计数） |
| `Disguise` | 桌面马甲（显示名切换） |
| `GuardState` | 守护层级判定（基石层 / 基石+无障碍增强） |
| `SelfTest` / `StartupTrace` / `CrashLogger` / `UsbLog` / `UsbUtil` | 自检、启动追踪、崩溃日志、U 盘日志 |
| `UiKit` | 统一 UI 组件（chip/card/button/pill、金色焦点 `#FFD166`） |
| `TtsHelper` / `TtsAudio` | 语音朗读、音频焦点 |
| `XfyunAsr` | 讯飞 ASR（历史遗留，电视端朗读判分已废弃） |
| `Feedback` | 家长反馈本地留档 |

## 数据流

```
家长网页(WebServer /api/rules) → Settings(持久化)
                                      ↓
GuardCore(每秒 tick 读 Settings) → 到点 launchQuiz → QuizActivity
                                      ↓
QuizActivity 答对/解锁 → completeQuiz/resetSession → Settings 重置计时状态
                                      ↓
WebServer /api/status ← 网页每秒轮询（已观看、弹题次数、品牌、层级）
```

## 品牌名约定（V76）

- `brandName() = brand_prefix + "家电视"`，`brand_prefix` 默认"语汐"，网页可改。
- 实时同步四处：V33 主界面大标题、时钟壁纸品牌、守护通知标题、网页各处标题（各有一秒/两秒轮询检查变化）。
- 桌面图标名 + 无障碍名是 Manifest 里 `@string/app_name` 静态资源，**运行时改不了**，需重装包才变——网页上有注明。

## 版本约定

- versionCode 每次迭代 +1，versionName `0.xx-p0-vxx-描述`。
- 构建脚本 `tools/build.sh` 末尾 cp 成 `udisk/语汐家电视Vxx_描述_点我安装.apk`。
- 交付包 = 先看我_说明.txt + APK，zip 放项目根。
- 当前 V78（versionCode 78）。
- 改题库后必须重跑 `tools/gen_lowgrade_pinyin.py` 再构建。

## 冻结界面清单（V33 三行主界面）

守护状态 / 时长·年级 / 题库切换 / 暂停守护 / 一键自检 / 立即弹题测试 / 无障碍授权 / 写作业倒计时 / 家长地址。这三行元素一个没动过；迭代只加功能入口或改文字，不动布局配色字号。
