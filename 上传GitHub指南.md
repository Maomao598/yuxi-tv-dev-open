# 上传 GitHub 操作指南

本目录已是一个初始化好的 Git 仓库（分支 `main`，2 个本地提交，已脱敏）。
本文件是给你的操作清单——因为上传需要你的 GitHub 账号，这一步由你执行。

## 前置

1. 有 GitHub 账号（没有就去 github.com 免费注册）。
2. 安装 Git（你本机已有，版本 2.55）。

## 第一步：在 GitHub 上建一个空仓库

打开 https://github.com/new ，填写：

- Repository name：`yuxi-tv-dev`（或你喜欢的名字）
- Description：`Yuxi TV Dev - WorkBuddy expert & skill for Android TV parental-control projects`
- 选 **Public**（公开，别人才能用；选 Private 就只有你自己能看）
- **不要**勾选 "Initialize this repository with a README / .gitignore / license"——保持空仓库，否则下面 push 会冲突

点 Create repository。

## 第二步：本地关联并推送

在本目录（`yuxi-tv-dev-opensource`）打开终端，依次执行：

```bash
# 1) 关联远程仓库（把 <你的用户名> 换成你的 GitHub 用户名）
git remote add origin https://github.com/<你的用户名>/yuxi-tv-dev.git

# 2) 确认关联成功（应显示 origin 的 fetch/push 地址）
git remote -v

# 3) 推送到 GitHub（首次推送，-u 记住上游分支）
git push -u origin main
```

执行第 3 步时会弹出 GitHub 登录授权：

- 如果用浏览器弹窗，登录并授权即可；
- 如果要求输入凭证，用户名填 GitHub 用户名，**密码要填 Personal Access Token（PAT）而不是登录密码**。生成 PAT：GitHub 头像 → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token，勾选 `repo` 权限，生成后复制粘贴（token 只显示一次，先存好）。

## 第三步：验证

刷新你的 GitHub 仓库页面，应该能看到 README、LICENSE 和全部文件。
把仓库地址（形如 `https://github.com/<你的用户名>/yuxi-tv-dev`）发给别人，对方按 README 的"安装到 WorkBuddy"章节操作即可。

## 后续更新

以后改了内容，三步推送：

```bash
git add -A
git commit -m "说明这次改了什么"
git push
```

## 备选：不想用命令行

GitHub 网页版也支持直接上传：建好空仓库后，点 "uploading an existing file"，把本目录里的文件（含各子目录）拖进去，Commit changes 即可。
但这样会丢失本地的 Git 提交历史，且 `.codebuddy-plugin` 这类隐藏目录要手动确认包含进去——命令行方式更稳妥。

## 提示

- 仓库里所有敏感信息已脱敏为示例值（电视 IP `192.168.1.100`、用户名 `<你的用户名>` 等），可放心公开。
- 如果以后想让中文用户更容易搜到，可以在 GitHub 仓库 Settings 里把 Description 改成中文，并加 topics 标签：`workbuddy`、`android-tv`、`expert`、`skill`、`parental-control`。
