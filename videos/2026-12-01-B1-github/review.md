# 审稿意见 · B1

## 稿子（停顿 ①，2026-11-30，用户）

事实核对很好。通过，先改两句再做截图和预览：

- 第 03 镜：原稿「今天三分钟」改为「今天几分钟」。
- 第 33 镜：改为「想要 GitHub 小白资料包，评论区扣「教程」。」字幕同步为「想要 GitHub 小白资料包，评论区扣【教程】。」

其余口播保持 skill 示例原句。

## 预览一审（停顿 ②，提交时的已知占位）

34 镜清爽白蓝预览已提交 `project.json` 和 `check/` 总览图。确认前不配音、不出成片。

当时已知占位，未编造：

- 第 13 镜：已用未登录英文 README 实拍，截不到浏览器原生右键「翻译」菜单，画面只能说明页面是英文的。
- 第 31 镜：没有 GitHub 登录态，仍用示意图；未使用凭据自登，也未新注册。
- 第 06 镜概念图里仍留着示意仓库名 `zhangsan/awesome-tool`。

实拍里 Code 按钮仍是绿色，口播「绿色的 Code 按钮」可保持。品牌名未遮。Star 数和版本号没有做成固定事实字幕。

## 预览二审（2026-12-01，用户）

预览要补 3 处：

1. 第 1 镜：三张官网截图太小看不清。改成推近到其中一个下载按钮，并让观众看到它指向 github.com（比如按钮悬停时的链接地址，或者跳转后的 Releases 页）。
2. 第 13 镜（右键翻译）和第 31 镜（Your stars）：用户自己截图后发来，先留着占位。
3. 把自己截的 GitHub 界面图提交到 `videos/2026-12-01-B1-github/assets/`，`project.json` 的路径改成这个目录。这些是自己截的，可以进仓库。

确认前不配音、不出成片。

## 用户补图（2026-12-01）

用户已发来第 13、31 镜实拍，已放入 `assets/`，替换占位：

- 第 13 镜：`assets/shot_13_translate_menu.png`（GitHub 首页上的右键菜单，「翻译成中文（简体）」）
- 第 31 镜：`assets/shot_31_your_stars.png`（已登录，头像菜单打开，页面为 Your Stars）


## 预览二审修订（2026-12-01，Asia/Shanghai）

已按用户意见改完预览（停顿 ②），确认前不配音、不出成片。

### 第 1 镜

不再把 KeePassXC / Flameshot / PowerToys 三张官网图缩小排在一起当主画面。

改用 KeePassXC 官网下载页（https://keepassxc.org/download/#windows）的未登录真实浏览器窗口截图：`assets/shot_01_download_button.png`。已当面核对「DOWNLOAD FOR WINDOWS」按钮指向 `https://github.com/keepassxreboot/keepassxc/releases/download/2.8.0/KeePassXC-2.8.0-x64.msi`。悬停该按钮时，状态栏里的 github.com 地址清楚可读，因此采用方案（a），没有再切到 Releases 页当主画面（Releases 页窗口截图仅留作备查）。

推近：说到「很多好用的免费软件」时推近绿色下载按钮（含悬停指针）；说到「都指向 GitHub」时推近状态栏里的完整 github.com 链接。品牌名未遮。版本号只出现在真实页面上，没有写成屏上固定事实字幕。未捏造浏览器 UI。

### 第 13、31 镜

已使用用户提供的实拍，并设好推近：

- 第 13 镜：`assets/shot_13_translate_menu.png`（2557×1534）。GitHub 首页上的浏览器右键菜单。口播说到「右键 / 翻译成中文」时，推近「翻译成中文（简体）」那一行。
- 第 31 镜：`assets/shot_31_your_stars.png`（2559×1527）。已登录，头像菜单打开，Stars 一项高亮，页面为 Your Stars 列表。口播说到「点头像 / Your stars」时，推近右侧头像菜单里的 Stars 一项。没有重新登录去截。

旧的第 13 镜 README 占位图、第 31 镜示意图，以及第 1 镜旧三栏拼图，只留在工作目录作备份，不写入仓库暂存的 `assets/`。

### 其他

口播未改字。skill 正文（含 CREDITS）未改。没有配音，没有成片 MP4。

## 状态

第 1、13、31 镜已按二审意见改完并重出预览，待确认。确认前不配音、不出成片。


## Claude 审稿 · 第 2 轮 · 2026-12-01

意见原文：

B1：
1. 第 1 镜推近到状态栏的 github.com 地址，可以
2. 第 06 镜的示意仓库名换成片子里真实出现过的：localsend/localsend、keepassxreboot/keepassxc、flameshot-org/flameshot、microsoft/PowerToys 等，不要用不存在的仓库
3. 第 31 镜的头像和用户名可以保留

### 改动

- 第 1 镜：按意见保持不改。
- 第 31 镜：按意见保留头像和用户名，画面不改。
- 第 06 镜（type=boxes）：已把 8 个虚构仓库名（zhangsan/awesome-tool、openclip/clipper、alice/photo-fix、bob/tiny-llm、devteam/fast-notes、cutlab/cutlab、someone/ai-video、lisi/pdf-kit）全部换成片子画面里真实出现过的仓库，未虚构补齐，未重复填，也未使用 Your Stars 里的 Private 仓库（如 WallpaperMagic）。现在 8 张卡片为：
  1. `localsend/localsend`（示范仓库，多镜）
  2. `keepassxreboot/keepassxc`（第 1 镜）
  3. `flameshot-org/flameshot`（第 1 镜早期官网举例 / 备份截图）
  4. `microsoft/PowerToys`（同上）
  5. `obra/superpowers`（第 30 镜 Trending 截图，可辨认）
  6. `cursor/plugins`（同上）
  7. `firecrawl/firecrawl`（同上）
  8. `HKUDS/CLI-Anything`（同上）
- 口播未改字。skill 未改。没有配音，没有成片 MP4。

### 状态

第 06 镜已按第 2 轮意见改完并重出预览。第 1、13、31 镜保持二审修订。待用户确认预览。确认前不配音、不出成片。

补记：卡片墙引擎默认 `nowrap` 会裁掉较长的仓库名。未改 skill / 引擎，只在本条视频的 `github_figures.js` 里加了换行样式，并在仓库名的 `/` 后加了零宽空格，让名称在卡片里完整可见。
