---
name: yuxi-tv-delivery
description: "Delivery playbook for the Yuxi home TV (tvguard-p0) Android TV parental-control project and reusable Chinese-TV-domain know-how. Use when building the APK by hand, deploying via wireless ADB, diagnosing auto-start on Xiaomi/ROM TV, fixing quiz/state-machine bugs, editing the embedded parent web console, or applying these patterns to another domestic Android TV project. Contains architecture, command templates, verified pitfalls, and scan scripts."
---

# 语汐电视交付手册

「语汐家电视」项目的浓缩经验库 + 国产 Android TV 通用交付打法。按现象/任务路由到对应 reference，不必全文加载。

## 何时使用

- 任务涉及 tvguard-p0 代码、构建、装机、自启、弹题、家长网页、品牌马甲、版本迭代
- 遇到国产 TV 的"灵异现象"：开机不自启、到点不弹题、壁纸不显示、ADB 掉线、无障碍被清
- 要把这套打法迁移到另一个无 root / 无 Google Play 的国产 TV 项目

## 路由表（先判断属于哪类，再读对应文件）

| 任务 / 现象 | 读哪份 |
|---|---|
| 想知道整体架构、类职责、数据流、品牌/版本约定 | `references/architecture.md` |
| 要构建新版本、改版本号、打包体验包、ADB 装机、真机验证 | `references/build-and-deploy.md` |
| 开机自启失效、待机唤醒不起作用、无障碍/白名单被清 | `references/autostart.md` |
| 到点不弹题、弹题卡死、重复弹题、答题放行异常、计时不准 | `references/quiz-state-machine.md` |
| 改家长网页、加设置项/开关、实时刷新、status 字段 | `references/parent-web.md` |
| 现象诡异、不确定根因，想按"症状 → 已知坑"查 | `references/pitfalls.md` |
| 需要扫电视 IP/端口、准备 ADB 环境 | `scripts/scan_tv.py`、`scripts/adb_env.sh` |

## 使用原则

1. **先读 reference 再动手**：每份 reference 是本项目的踩坑浓缩，含可直接复用的命令和代码位置。
2. **真机验证不可省**：改完按 `build-and-deploy.md` 的三板斧（焦点 / 8080 / 日志 + 截图）验证。
3. **冻结纪律**：V33 主界面视觉不可擅改，详见 architecture.md 与 Agent 铁律。
4. **验证后恢复干净状态**：测试改过的品牌、开关、时长要还原，无障碍授权和三件套要写回。

## 参考脚本

- `scripts/scan_tv.py`：ping + 扫 5555/8080 端口，找电视当前 IP（DHCP 会漂移）。
- `scripts/adb_env.sh`：ADB 全路径、连接、常用 check 命令的 env 模板。

两份脚本均零第三方依赖，可直接运行或用 `python`/`bash` 调用。
