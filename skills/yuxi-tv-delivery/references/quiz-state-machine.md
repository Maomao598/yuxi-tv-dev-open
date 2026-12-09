# 弹题 / 计时 / 状态机

## 触发链路

`GuardCore` 每秒 tick：

```
reason = inactiveReason()   // 暂停/停用/时段外 → 不弹且重置本段计时
if (!isQuizShown() && elapsed >= limit) {
    setQuizShown(true); quizTriggeredAt = now; launchQuiz();
}
```

- `limit = sessionLimit > 0 ? sessionLimit : minutes`
- `elapsed = now - sessionStart`
- `inactiveReason()`：guardEnabled / pauseUntil / scheduleOn+inSchedule 三道闸
- 拉起用 `FLAG_ACTIVITY_NEW_TASK | SINGLE_TOP`，extra `new_round=true`

## 状态字段（Settings 持久化）

| 字段 | 含义 | 谁清零 |
|---|---|---|
| `quiz_shown` | 本轮是否已弹题（一次性闸门） | `completeQuiz`(答对) / `resetSession`(解锁/改时长) / **V77 看门狗** |
| `session_start` | 本段计时起点 | 同上 + 暂停期间重置 |
| `session_limit` | 奖励时长（本轮实际时长） | resetSession |
| `quiz_total` | 累计弹题次数（只增） | 不清 |

## QuizActivity 弹题页状态机

- `onCreate` / `onNewIntent(new_round)`：新一轮，重抽题、进度归零、`quiz_total+1`、blocking=true
- `onNewIntent(from_home_guard)`：HOME 软拦截拉回，保留当前题，不重抽
- `onPause`：blocking 时 800ms 后 pullBack 拉回（即时拉回）
- `GuardCore.tick` 的 HomeSoftGuard：blocking && !onTop 且 3 秒节流时兜底拉回
- `finishWith`：blocking=false → completeQuiz(有奖励) / resetSession(无奖励) → finish
- 答对：`onAnswer` 累加 correctCount，达 needCorrect 才放行
- 答错：`wrong_mode=2` 时 locked、需家长解锁；其他模式显示正确答案

## V77 弹题看门狗（修"卡死不再弹题"）

**症状**：到点弹题后不做、按 Home 回桌面，之后到点再也不弹（现场：minutes=1 但 watchedSec=1114）。

**根因**：`quizShown` 闸门只有答对/解锁才清零。切走弹题页且拉不回（无障碍未授权时 HomeGuard/HomeSoftGuard 失败）→ 闸门永久 true → tick 条件永不满足。

**修法**：GuardCore 记 `quizTriggeredAt`，每 tick 若 `isQuizShown() && (!blocking || (!onTop && since >= 10s))` → 判本次弹题作废：`QuizActivity.forceRelease()` + `setQuizShown(false)` + `setSessionStart(now)`。用 `watchdogReset` 局部标志避免本 tick 用旧 elapsed 立即重弹。

- 前 10 秒保留软拦截拉回（防沉迷不变），超 10 秒拉不回才作废。
- `forceRelease()`（QuizActivity 静态）：清 blocking/onTop、移除 pullBack/countdown 回调、runOnUiThread finish。
- 进程重启残留：`quizTriggeredAt=0` + blocking=false → 立即清理残留 quizShown。

**验证套路**：关无障碍(`accessibility_enabled=0`)复现拉不回 → 设 1 分钟 → /api/quiz 触发 → 按 Home(keyevent 3) → 观察 10 秒后"弹题看门狗：本次弹题作废重新计时"日志 → 再等 1 分钟看第二次弹题（quizTotal+1）。

## V78 家长解锁按钮显隐

- `Settings.parentUnlockVisible()` 默认 true；网页高级页 `boolRow` 开关，setRule 白名单 `parent_unlock_visible`。
- QuizActivity `applyParentBtnVisible()`：buildUi/onNewIntent/onBackPressed 三处显隐统一走它；隐藏时断开 options[2/3] 的 NextFocusDown，焦点兜底回 options[0]。
- 隐藏后孩子看不到入口，家长仍可用 `/api/unlock` 远程解锁。设置后下一次弹题生效（当前已弹出的等下一轮）。

## 验证清单

- 到点弹题：看 `到点，拉起全屏闯关 elapsed=` 日志 + quizTotal 递增
- 弹题状态：focus 应为 `com.tvguard.p0/.QuizActivity`
- 看门狗：`弹题看门狗：本次弹题作废重新计时`
- 解锁：`/api/unlock` → watchedSec 重置、焦点离开弹题页
- 家长 PIN 默认安装后自行修改（`Settings.getParentPin()`）
