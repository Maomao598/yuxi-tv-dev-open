# 家长网页控制台（WebServer 内嵌）

## 形态

`WebServer.java` 用字符串拼接内嵌完整 HTML/CSS/JS，监听 8080（另有 8443 HTTPS 曾尝试但 Android9 TLS 握手失败，已废弃）。没有独立 html 文件。访问 `http://<电视IP>:8080/`。

## 路由（setRule 白名单是安全边界）

- `GET /` → 控制台页面
- `GET /api/status` → 状态 JSON（网页每秒轮询）
- `GET/POST /api/rules?k=&v=` → 改设置项，**走白名单，绝不开放任意文件/系统操作**
- `/api/quiz` → 向电视发弹题（主线程 startActivity，extra new_round=true）
- `/api/unlock` → 广播 `com.tvguard.p0.RESET_SESSION` 远程解锁
- `/api/bank` `/api/wrong` `/api/feedback/*` → 题库/错题/反馈

## statusJson 字段（网页实时刷新的数据源）

`minutes, watchedSec, quizTotal, brand, coreAlive, service, guardEnabled, inactiveReason, layer, db, parentUnlockVisible, accessibility, grade, bank, custom, wrong, ip, port, httpsPort, https`

网页 JS：`setInterval(tickStatus,1000); tickStatus();` 每秒取 /api/status 更新"已观看"和"弹题次数"，不刷新整页。

## 加一个设置项的标准套路

1. `Settings.java` 加字段：`readKey/writeKey`，注意默认值方向（`!"0".equals()` 表示默认开，`"1".equals()` 表示默认关）
2. `WebServer.setRule()` 白名单加分支：`else if (k.equals("xxx")) Settings.setXxx("1".equals(v))`（或 parseInt）
3. 网页控件：`boolRow("xxx","标签", Settings.xxx())` 或 `selRow`/`numRow`
4. 若需电视端实时生效：靠电视端已有轮询（Main 每 2 秒 / 壁纸每秒）检查变化，或 setRule 里触发刷新动作（如 brand_prefix 改名后 startForegroundService 刷通知）
5. 若网页要显示：`statusJson` 加字段 + JS tickStatus 里更新 DOM

## 常见坑

- `minutes` 曾漏在白名单外，网页改时长必弹"不支持的设置项"——加设置项先查白名单
- `WebServer.java` 没 import `android.os.Build`，用完整类名 `android.os.Build.VERSION.SDK_INT`
- `esc()` 方法用于 input value 防转义；按钮用 inline style 覆盖避免和 grid 的 `.btn` 冲突
- 静态资源（桌面图标名/无障碍名）运行时改不了，网页要注明"需重装才变"

## 品牌马甲（V76）

- `brand_prefix` 默认"语汐"，`brandName() = prefix + "家电视"`；只填前缀，后缀固定
- 四处实时同步：主界面大标题（tvBrandTitle 成员，refresh 每 2 秒）、壁纸品牌（tvBrand 成员，tick 每秒）、通知标题、网页标题/h1/马甲档位名/诊断提示
- 验证：`/api/rules?k=brand_prefix&v=沐沐` → status brand 变、网页 title 变、电视壁纸 2 秒内变
