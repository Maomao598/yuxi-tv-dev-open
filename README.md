# 语汐电视开发 · WorkBuddy 专家包

> 一个面向国产 Android TV 项目的 WorkBuddy 专家（Agent）+ 随附技能（Skill）。
> 沉淀自一套真实落地的家庭电视「学习 + 防沉迷」系统，可直接安装到 WorkBuddy 使用，也可拆开当方法论参考。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 这是什么

**一句话**：把「无 root 国产电视上，如何手工构建、装机、搞定开机自启、写防沉迷弹题状态机」这套硬经验，打包成一个能被 AI 直接加载的专家。

它包含两层：

| 组成 | 名称 | 作用 |
| --- | --- | --- |
| Agent 专家 | `yuxi-tv-dev`（语汐电视开发） | 专家人设 + 项目上下文 + 工作铁律（如"改界面先确认""改完必须真机验证"） |
| 随附 Skill | `yuxi-tv-delivery`（语汐电视交付手册） | 路由式知识库：架构、构建装机、开机自启、弹题状态机、家长网页、踩坑全集 + 可复用脚本 |

两者打在一个专家包里，安装一次同时获得。

## 适合谁

- 在做**国产 Android TV / 智能电视**开发，被开机自启、无障碍、HOME 拦截折磨的人
- 想了解**无 Gradle 手工构建 APK**、无线 ADB 装机、真机验证流程的人
- 想给 WorkBuddy 写自己的专家包 / Skill，需要一个完整范例的人
- 想直接拿去改造成自家「电视防沉迷 / 学习打卡」工具的人

## 它沉淀了哪些硬知识

- **手工构建链**：无 Gradle，用 `aapt2 / d8 / zipalign / apksigner` 从零打 APK
- **无线 ADB 装机**：DHCP 漂移时扫网段找电视、连 5555、装完验证 8080
- **国产 ROM 自启三件套**：`start_3rd_app` + 白名单 + 无障碍授权，以及 STR 待机唤醒的坑
- **弹题状态机**：一次性闸门 + 看门狗，解决"逃一次题就永久卡死"
- **踩坑全集**：按现象索引，比如"到点不弹题""壁纸 1 秒消失""拼音整串为空"都有现成答案

## 安装到 WorkBuddy

> 前提：已安装 WorkBuddy 桌面端。

1. 下载本仓库（Code → Download ZIP），解压得到 `yuxi-tv-dev-opensource` 文件夹。
2. 把里面的 **`yuxi-tv-dev` 整个目录**（含 `.codebuddy-plugin`、`agents`、`skills`、`avatars`、`README.md`）复制到你的 WorkBuddy 专家市场目录：

   | 系统 | 专家市场目录 |
   | --- | --- |
   | Windows | `C:\Users\你的用户名\.workbuddy\plugins\marketplaces\my-experts\plugins\` |
   | macOS / Linux | `~/.workbuddy/plugins/marketplaces/my-experts/plugins/` |

   复制后路径应为 `...\my-experts\plugins\yuxi-tv-dev\`。

3. 注册到市场索引（在 `my-experts\.codebuddy-plugin\marketplace.json` 的 `plugins` 数组里加一条）：

   ```json
   {
     "name": "yuxi-tv-dev",
     "source": "./plugins/yuxi-tv-dev",
     "description": "Android TV parental-control app expert for the Yuxi home TV project.",
     "version": "1.0.0"
   }
   ```

   或者用 WorkBuddy 自带的注册脚本：

   ```bash
   python <workbuddy安装目录>/resources/plugins/workbuddy-builtin/skills/expert-manager/scripts/register_expert.py <path-to>/yuxi-tv-dev
   ```

4. 重启 WorkBuddy，打开【专家中心 → 我的专家】，就能看到「语汐电视开发」。选中它开始对话，随附的 `yuxi-tv-delivery` 技能会自动加载。

## 目录结构

```
yuxi-tv-dev/
├── .codebuddy-plugin/
│   └── plugin.json            # 专家展示信息（名称/描述/分类/标签）
├── agents/
│   └── yuxi-tv-dev.md         # 专家人设、工作铁律、项目上下文
├── avatars/
│   └── expert.png             # 头像 512×512
├── skills/
│   └── yuxi-tv-delivery/      # 随附技能
│       ├── SKILL.md           # 路由：遇到什么情况读哪份
│       ├── references/
│       │   ├── architecture.md          # 架构与职责
│       │   ├── build-and-deploy.md      # 手工构建 + ADB 装机
│       │   ├── autostart.md             # 国产 ROM 自启三件套
│       │   ├── quiz-state-machine.md    # 弹题/计时/看门狗
│       │   ├── parent-web.md            # 家长网页控制台
│       │   └── pitfalls.md              # 踩坑全集（按现象索引）
│       └── scripts/
│           ├── scan_tv.py     # 电视 IP/端口扫描（零依赖）
│           └── adb_env.sh     # ADB 环境模板
└── README.md                  # 原项目内说明
```

## 复用与改造

- **换项目**：`agents/yuxi-tv-dev.md` 里的"项目专属"段落替换成你的项目；Skill 的 `references/` 里通用方法论（构建、装机、自启、踩坑）可直接留用。
- **改头像**：替换 `avatars/expert.png`，要求 PNG/JPG、512×512、≤500KB。
- **改展示信息**：编辑 `.codebuddy-plugin/plugin.json` 的 `name` / `description` / `categoryId` / `tags`。
- **校验专家包**：用 WorkBuddy 的 `expert-manager` 技能里的 `validate_expert.py` 检查合规性。

## 隐私与免责

- 本仓库已**脱敏**：电视 IP、本机用户名、账号 ID、默认 PIN 均已替换为示例值（如 `192.168.1.100`、`192.168.1.0/24`、`<你的用户名>`）。请根据自己的实际环境调整脚本里的 IP 段。
- `avatars/expert.png` 为 AI 生成的示意图，不涉及任何真实个人信息。
- 本项目为个人家庭场景实践，按「现状可用」提供，不附带任何担保。国产 ROM 的系统设置项可能因厂商/版本而异，请以真机实测为准。

## 支持作者

如果这个专家包帮你少踩了几个坑、省了几天时间，欢迎扫码请作者喝杯咖啡 ☕。
金额随意，纯粹是鼓励，项目本身永久免费开源。

| 微信 | 支付宝 |
| :---: | :---: |
| ![微信收款码](assets/wechat-pay.png) | ![支付宝收款码](assets/alipay-pay.png) |

> 说明：收款码图片仅用于自愿打赏，不涉及任何付费才能使用的功能。

## License

[MIT](LICENSE) —— 自由使用、修改、分发，保留署名即可。
