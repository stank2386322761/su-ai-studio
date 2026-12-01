---
name: su-ai-video
version: v1
description: >-
  「苏同学玩AI」横屏讲解视频的完整做法：给一个选题或一段内容，判型、采集带出处的素材、写 TTS
  口播稿、按导演规则设计分镜，生成可预览的动画页，配音后渲染成 1920×1080 的
  MP4。新闻、热点、项目清单、方法拆解、案例、工具教程、观点评论都适用。
---
# 苏同学玩AI · 横屏讲解视频

给你一个选题（一句话、一则新闻、一篇文章都行），做出一条 2–5 分钟、16:9 横屏、能直接发抖音的讲解视频。

**不要自己定义什么是好视频。** 每个画面怎么选，按 `references/director-rules.md` 的导演规则来，并且每一镜都要写出理由。
这些规则来自逐镜拆解过的对标片（`references/case-ft-nvidia.md`）和用户确认过的样片。

## 先读什么

| 什么时候 | 读 |
|---|---|
| 每次开工 | `references/director-rules.md`（导演规则）、`references/rules.md`（全片规则、风格包、底线） |
| 判型、写结构 | `references/topic-types.md`（7 种题型和各自的结构） |
| 新闻类采集素材 | `references/materials-standard.md`、`references/news-logic-sources.md` |
| 写口播 | `references/script-format.md` |
| 设计分镜 | `references/vo-visual-standard.md`（每种题型说到哪句上什么）、`references/shot-types.md`（镜头字段） |
| 新闻类 | `references/case-ft-nvidia.md`（对标片拆解） |
| 交付前 | `references/checklist.md` |

示例在 `examples/`：
- `news-dark/`：热点故事，暗金新闻风，12 镜，每镜都有导演理由；`research/` 里是从判型、材料包、结构到口播的前期示范
- `github/`：工具教程，清爽白蓝，34 镜
- `typist/`：观点评论，清爽白蓝，22 镜

## 环境

- Python 3.10+：`pip install playwright pillow numpy`，再 `playwright install chromium`
- ffmpeg / ffprobe
- 能联网加载 cdnjs（GSAP）和 Google Fonts。不能联网时 `npm i gsap@3.12.5`，check/render 加 `--gsap node_modules/gsap/dist/gsap.min.js`
- 配音用用户指定的 TTS（本地 Qwen3-TTS / IndexTTS，或云端接口）。要花钱的先问用户

## 流程（只在 3 个地方停下来等用户）

### 1. 判型，选风格包
```
python3 tools/topic_news.py classify "选题原文"
```
7 种题型：新闻盘点、热点故事、项目清单、方法拆解、案例效果、工具教程、观点评论。用户指定的优先，工具结果只作参考。
风格包：**新闻盘点、热点故事用暗金新闻**（`style: "dark"`）；其他用清爽白蓝（默认）。

### 2. 采集、核对素材
新闻类：
```
python3 tools/topic_news.py run "选题原文" --out work/01_素材
```
会写出 `材料包.md`、`口播提纲.md`、`镜头脚本草稿.md`。这只是第一遍：口播要用的每一条事实，都要按 `materials-standard.md` 打开原文核对，状态改成「已打开，字段一致」。查不到来源的数字不上屏。
其他题型：按题型收集真实材料（界面截图、产品画面、成品、可核数据）。
所有可上屏的图放进 `work/assets/`，记下来源。

### 3. 定结构
按 `topic-types.md` 里对应题型的结构排，不要按搜到的顺序排。先写一句「这期到底讲清楚哪一件事」。

### 4. 写口播 + 设计分镜（写成 project.json）
- 口播按 `script-format.md`：配音稿口语化，数字和英文按读法写；一镜一句，每镜至少 2.5 秒。
- 分镜按 `director-rules.md` 第 0 节，每一镜定：功能、证据物、视觉动作卡在哪个词、和上一镜的关系，写进 `why`。
- 再对照 `vo-visual-standard.md` 检查这种题型「说到哪句该上什么」。
- 照着 `examples/` 改出 `work/project.json`（字段见 `shot-types.md`）。
- 写完跑一遍 `director-rules.md` 第 9 节的导演自检。

### ⏸ 停顿 ①：用户确认稿子
发给用户：一句话主线、章节结构、口播稿（格式见 `script-format.md`：镜号｜情绪｜口播，新闻类句尾注出处）、全片声音指令。
**用户确认前，不做配音和渲染。** 改一个数字，就回到第 2 步补出处。

### 5. 出预览页，自检
```
python3 scripts/build.py work/project.json work/out/video.html
python3 scripts/check.py work/out/video.html work/out/check
```
打开 `work/out/check/sheet_*.png` 逐镜看，按 `checklist.md` 改到全过（check.py 报短镜就合并）。

### ⏸ 停顿 ②：用户确认预览
把 `video.html`（浏览器打开就能播，下面有分镜面板和导演理由）和总览图发给用户。用户点名哪镜就只改哪镜。

### 6. 配音，渲染成片
按镜生成配音：`work/out/audio/01.wav`、`02.wav` …（两位数）。然后：
```
python3 scripts/build.py work/project.json work/out/video.html --audio-dir work/out/audio
python3 scripts/render.py work/out/video.html work/out/test.mp4 --sfx-dir assets/sfx --duration 20
python3 scripts/render.py work/out/video.html work/out/final.mp4 --sfx-dir assets/sfx
```
先试 20 秒听一遍再出全片。`assets/sfx` 是占位音效，正式发布前换成 wyzowl/sfx-kit 或 Kenney 的 CC0 音效（文件名不变）。背景音乐可以不加，发抖音时在平台里选；要加就 `--music`，必须是免版权或用户提供的。

### ⏸ 停顿 ③：交付
给用户：`final.mp4`、`video.html`、`project.json`、口播定稿、材料包和出处表、还缺哪些素材（占位框清单）。
**到此为止，不自动发布。**

## 从中间进入

| 手上已经有 | 从哪步开始 |
|---|---|
| 只有选题 | 第 1 步 |
| 用户给了稿子 | 第 3 步（仍要补出处） |
| 确认过的 project.json | 第 5 步 |
| 确认过的预览和配音 | 第 6 步 |
| 只改一句 / 一镜 | 改 project.json 对应那镜，重新 build + check |

## 迭代

用户会先发几条看数据。每条发布后，把播放、点赞、完播率、评论反馈记进 `iterations.md`。
数据不好时先看前 5 秒和完播率掉得最快的位置，再改规则；改了哪条、为什么改，也记下来。
用户给新的对标片时，照 `case-ft-nvidia.md` 的方法逐镜拆，把新规律补进 `director-rules.md`，并写一份新的案例文件。
