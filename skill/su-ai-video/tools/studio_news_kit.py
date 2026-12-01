#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把采集结果整理成材料包、口播提纲和镜头表草稿。不编造事实，空白留给人工核对后填写。"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import Any

OFFICIAL_HINTS = (
    "nvidia.com",
    "nvidianews.",
    "sec.gov",
    "openai.com",
    "blog.google",
    "deepmind.google",
    "anthropic.com",
    "huggingface.co",
    "github.blog",
    "reuters.com",
    "apnews.com",
    "afp.com",
)

NUMBER_RE = re.compile(
    r"(?<![\w.])(?:(?:US\$|\$|€|£|¥|约)?\s?\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*(?:%|％|亿美元|亿元|万亿|百万|万|美元|元|人|天|日|小时|个百分点)?"
)
QUOTE_RE = re.compile(r"[“「『\"]([^”」』\"]{4,180})[”」』\"]")


def _shanghai_now() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M %Z")


def is_official(url: str, source_name: str = "") -> bool:
    blob = f"{url} {source_name}".lower()
    return any(h in blob for h in OFFICIAL_HINTS)


def extract_claims(item: dict[str, Any]) -> dict[str, Any]:
    blob = f"{item.get('title') or ''} {item.get('summary') or ''}"
    numbers = []
    for m in NUMBER_RE.finditer(blob):
        s = m.group(0).strip()
        if s and s not in numbers and not re.fullmatch(r"\d{4}", s):  # skip bare years
            numbers.append(s)
    quotes = [q.strip() for q in QUOTE_RE.findall(blob)]
    return {"numbers": numbers[:8], "quotes": quotes[:5]}


def enrich_item(item: dict[str, Any]) -> dict[str, Any]:
    out = dict(item)
    claims = extract_claims(item)
    out["numbers"] = claims["numbers"]
    out["quotes"] = claims["quotes"]
    official = is_official(item.get("url") or "", item.get("source_name") or "")
    out["source_kind"] = "官方或一手优先候选" if official else "报道或评论，须回溯一手"
    out["verify_status"] = item.get("verify_status") or "未打开"
    out["has_face_risk"] = False  # 工具无法可靠判脸，默认待人工看画面
    out["face_note"] = "若打开后发现人脸，须替换、裁切或匿名化去脸后再用，并注明已去脸。"
    return out


def material_pack(topic: str, typ: str, items: list[dict[str, Any]], errors: list[dict] | None = None) -> str:
    enriched = [enrich_item(it) for it in items]
    official = [i for i in enriched if i["source_kind"].startswith("官方")]
    with_numbers = [i for i in enriched if i.get("numbers")]
    with_quotes = [i for i in enriched if i.get("quotes")]
    with_media = [i for i in enriched if i.get("media_url")]
    lines = [
        f"# 材料包：{topic}",
        "",
        f"- 题型：{typ}",
        f"- 生成时间：{_shanghai_now()}",
        f"- 条目 {len(enriched)}；官方域优先候选 {len(official)}；含数字 {len(with_numbers)}；含引号句 {len(with_quotes)}；RSS 自带媒体 {len(with_media)}",
        "- 核对状态默认「未打开」。口播要用的事实必须改成「已打开，字段一致」后才能进定稿。",
        "- 不要人脸出镜；带脸素材须去脸。不要搬用他人成片画面。",
        "",
        "## 缺口（工具无法自动补齐）",
        "",
        "- [ ] 当事方官网或监管披露的一手链接（若下面官方候选仍不够）",
        "- [ ] 关键数字的单位、时点、口径（官方称 / 报道称 / 估算）已向原文核对",
        "- [ ] 时间线每个节点都有日期和 URL",
        "- [ ] 可用且已去脸或无脸的画面链接，并记录许可",
        "- [ ] 易误传点清单（职务、主体、时间）已对照原文",
        "",
        "## 官方或一手优先候选",
        "",
    ]
    if not official:
        lines.append("（本轮没有识别到官方域链接，须人工补一手来源。不要用模型记忆顶替。）")
        lines.append("")
    for i, it in enumerate(official, 1):
        lines.append(_item_md(i, it))
    lines += ["## 全部条目", ""]
    for i, it in enumerate(enriched, 1):
        lines.append(_item_md(i, it))
    if errors:
        lines += ["## 未能抓取的源", ""]
        for e in errors:
            lines.append(f"- {e.get('source')}: {e.get('error')}  \n  {e.get('url')}")
        lines.append("")
    lines += [
        "## 人工核对记录",
        "",
        "| URL | 核对状态 | 采用的数字/原句 | 去脸 | 备注 |",
        "| --- | --- | --- | --- | --- |",
        "|  | 未打开 |  | 不涉及/已去脸 |  |",
        "",
    ]
    return "\n".join(lines)


def _item_md(i: int, it: dict[str, Any]) -> str:
    nums = "、".join(it.get("numbers") or []) or "（标题摘要中未抽出）"
    quotes = "；".join(f"「{q}」" for q in (it.get("quotes") or [])) or "（未抽出引号句）"
    media = it.get("media_url") or "源未提供，待补"
    return (
        f"{i}. [{it.get('title')}]({it.get('url')})  \n"
        f"   时间：{it.get('published') or '未在源中给出'}  \n"
        f"   来源：{it.get('source_name')} · {it.get('source_kind')}  \n"
        f"   核对：{it.get('verify_status')}  \n"
        f"   摘要：{it.get('summary') or '（无）'}  \n"
        f"   抽出数字：{nums}  \n"
        f"   抽出引语：{quotes}  \n"
        f"   可能的配图/视频：{media}  \n"
        f"   人脸：{it.get('face_note')}\n"
    )


STORY_BEATS = [
    ("钩子", "用结果或反差先行，并点出跟观众有什么关系。不要人脸出镜。"),
    ("纠正误区", "先改最容易传错的一点，画面必须是声明或证据页。"),
    ("时间线", "按日期一天一个结果，数字上屏并标明口径。"),
    ("原因", "建议三个，从已核对材料归纳，不要先写结论再找证据。"),
    ("影响", "对公司、行业、更大范围各一层，要有判断。"),
    ("收束", "类比或回收开头判断，加免责；不要再堆新料。"),
]

ROUNDUP_BEATS = [
    ("钩子", "时间范围 + 最大变化或焦虑点。"),
    ("方法句", "先讲发布了什么，再对比已有同类，再说要不要慌。"),
    ("分章细讲", "每条：主体、一个数字或卖点、对比、一句判断。"),
    ("快速过", "次要条目降配，不删但缩短。"),
    ("压轴", "最戏剧或已深拆过的事件，只用时间线摘要。"),
    ("收束", "回收总判断 + 数字来自出处、未逐手测。"),
]


def script_kit(topic: str, typ: str, draft: dict[str, Any] | None, items: list[dict[str, Any]]) -> dict[str, str]:
    typ = typ or "热点故事"
    beats = STORY_BEATS if typ == "热点故事" else ROUNDUP_BEATS
    if typ not in ("热点故事", "新闻盘点"):
        beats = [(typ, "按 methodology 对应模板写，事实仍须出处。")]
    sources = [it for it in items if it.get("url")][:12]
    vo = [
        f"# 口播提纲（不是定稿）：{topic}",
        "",
        f"- 题型：{typ}",
        "- 生成说明：只搭结构，空白必须用已打开核对的出处填写。没有出处的句子删掉。",
        "- 括号里的出处配音可不读。",
        "- 不要人脸出镜；画面由这些口播句驱动。",
        "",
        f"## 主线（先写一句话，再往下写）",
        "",
        "（待填）",
        "",
    ]
    for i, (name, tip) in enumerate(beats, 1):
        vo += [f"## 段 {i:02d} {name}", "", f"（写法：{tip}）", "", "（口播）", "", "（出处：）", ""]
    if sources:
        vo += ["## 可供引用的已采集链接（仍须打开核对）", ""]
        for it in sources:
            vo.append(f"- [{it.get('title')}]({it.get('url')}) · {it.get('published') or '无日期'} · {it.get('source_name')}")
        vo.append("")

    shots = [
        f"# 镜头表草稿（不是定稿）：{topic}",
        "",
        "画幅 1920×1080。每镜最短 2.5 秒。主色 #FF7A1A。无人脸出镜。画面由口播驱动。不得出现外部账号名、他人角标或外部品牌字样。",
        "",
        "| 镜号 | 对应口播段 | 画面（证据/时间线/数字卡/对比，禁止空大字页和出镜） | 文字/字幕 | 音效 | 节奏 | 最短时长 | 素材出处 URL |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    n = 1
    for i, (name, tip) in enumerate(beats, 1):
        shots.append(f"| {n:02d} | 段{i:02d} {name} | （按口播配信息画面；{tip}） |  |  | 快 | 2.5s |  |")
        n += 1
        shots.append(f"| {n:02d} | 段{i:02d} {name} | （补充证据或数字卡，无人脸） |  |  | 停 | 2.5s |  |")
        n += 1
    shots.append("")
    return {"voiceover": "\n".join(vo), "shots": "\n".join(shots)}


def write_kit(out_dir: Path, topic: str, typ: str, result: dict[str, Any]) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    col = result.get("collection") or {}
    items = col.get("items") or []
    pack = material_pack(topic, typ, items, col.get("source_errors"))
    kit = script_kit(topic, typ, result.get("draft"), items)
    files = {
        "材料包.md": pack,
        "口播提纲.md": kit["voiceover"],
        "镜头脚本草稿.md": kit["shots"],
    }
    written = []
    for name, text in files.items():
        p = out_dir / name
        p.write_text(text, encoding="utf-8")
        written.append(p)
    return written
