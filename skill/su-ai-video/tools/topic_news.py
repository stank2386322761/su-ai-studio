#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""选题自动判型；若为新闻类，从免费公开来源采集素材并排结构草稿。

不调用付费 API，不登录，不发布。
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from studio_news_kit import write_kit

UA = "Mozilla/5.0 (compatible; SuTongxueResearch/1.0)"
TIMEOUT = 20

# ---------------------------------------------------------------------------
# 1) 判型
# ---------------------------------------------------------------------------

TYPES = [
    "新闻盘点",
    "热点故事",
    "项目清单",
    "方法拆解",
    "案例效果",
    "工具教程",
    "观点评论",
]

NEWS_TYPES = {"新闻盘点", "热点故事"}

# 规则：词 / 正则 -> (类型, 权重, 理由)
RULES: list[tuple[re.Pattern, str, int, str]] = []


def _r(pat: str, typ: str, w: int, why: str) -> None:
    RULES.append((re.compile(pat, re.I), typ, w, why))


_r(r"(一次看完|盘点|周报|月报|本周.*大事|本月.*大事|一周.*大事|每月.*大事|新闻刷屏|热点汇总|大事一览)", "新闻盘点", 5, "含盘点/周报/月报/一次看完等汇总用语")
_r(r"(\d{1,2}\s*月.{0,8}(AI|人工智能|科技).{0,8}(大事|新闻|热点))", "新闻盘点", 6, "某月/某领域大事的典型盘点标题")
_r(r"(这周|本周|这一周).{0,12}(新闻|热点|大事)", "新闻盘点", 5, "周度新闻标题")
_r(r"(哪些真厉害|不用慌|要不要慌)", "新闻盘点", 4, "与公开周报笔记相同的判断句式")
_r(r"(背后真相|极限反转|为什么.{0,8}(复职|辞职|崩盘|收购|被禁)|全面复盘|事件复盘)", "热点故事", 6, "单事件深拆句式")
_r(r"(又回|请回|复职|辞职|被炒|被裁|突然宣布|连夜|紧急|回归|重返|复任|回任|官宣.{0,8}(回归|复职|辞职))", "热点故事", 3, "事件动词，偏向单故事")
_r(r"(黄仁勋|英伟达|NVIDIA|OpenAI|Anthropic|马斯克).{0,12}(回归|重返|复职|辞职|复任|被查|被诉|被禁)", "热点故事", 5, "具名主体+职务或事件变动，按单条热点故事")
_r(r"(本周|这周).{0,6}(GitHub|github|开源).{0,8}(项目|仓库|神器|神级)", "项目清单", 7, "GitHub 周榜清单")
_r(r"(三个|四个|五个|六个|七个|八个|十个|N\s*个|\d+\s*个).{0,10}(项目|工具|神器|仓库|网站|插件|软件)", "项目清单", 6, "数量+项目清单")
_r(r"(涨星|star|Star).{0,6}(项目|仓库)", "项目清单", 3, "涨星是清单常用字段")
_r(r"(怎么做到|如何分工|要多久|分几步|只花|手把手|方法|工作流|workflow|这样分工)", "方法拆解", 5, "方法/工序提问")
_r(r"(多\s*Agent|多代理|步骤|耗时|我是怎么)", "方法拆解", 3, "方法题常见对象")
_r(r"(我是怎么|我们是怎么|我怎么).{0,6}(做|搞|跑|用)", "方法拆解", 4, "讲自己的做法，是方法拆解不是教程")
_r(r"(全自动剪完|先看成片|用\s*\d+\s*块|成本上万|效果展示|一条 MV|动态 MV)", "案例效果", 6, "先看效果再拆工艺")
_r(r"(镜头|鼓点|卡点|透视字).{0,8}(剪|做|出)", "案例效果", 3, "工艺细节展示")

_r(r"(怎么用|教程|入门|小白|上手|新手|从零|零基础|使用指南|保姆级)", "工具教程", 6, "教人把工具拿来用")
_r(r"(GitHub|github|Docker|ComfyUI|Cursor|Claude|ChatGPT|Notion|Obsidian).{0,10}(怎么|用法|当成|技巧)", "工具教程", 4, "具名工具 + 用法")
_r(r"(大胆断言|我认为|我觉得|以后.{0,10}(会|就是|将)|会不会.{0,8}(取代|消失|失业)|要被.{0,6}取代|还有必要|值不值得)", "观点评论", 6, "抛观点/断言")
_r(r"(为什么我|别再|劝你|真相是|没人告诉你)", "观点评论", 3, "观点句式")

# 新闻类弱线索，用于「一条新闻事件」但没有「反转」词
_r(r"(发布|开源|上市|破发|融资|发布会|官宣)", "新闻盘点", 1, "发布/资本动词（弱线索，需其它分数决定盘点还是故事）")


def classify(topic: str) -> dict[str, Any]:
    text = (topic or "").strip()
    if not text:
        return {
            "topic": topic,
            "type": None,
            "confidence": 0,
            "is_news": False,
            "scores": {t: 0 for t in TYPES},
            "reasons": ["选题为空"],
            "notes": "请提供标题或一句话描述。",
        }

    scores = {t: 0 for t in TYPES}
    reasons: dict[str, list[str]] = {t: [] for t in TYPES}
    for pat, typ, w, why in RULES:
        if pat.search(text):
            scores[typ] += w
            if why not in reasons[typ]:
                reasons[typ].append(why)

    # 长度与结构微调：很长的「A，B，C」列举更像盘点
    parts = re.split(r"[，,；;、]|以及|还有", text)
    if len(parts) >= 3 and any(k in text for k in ("月", "周", "大事", "新闻", "热点")):
        scores["新闻盘点"] += 2
        reasons["新闻盘点"].append("多个并列点，更像盘点而不是单事件")

    # 同时出现「大事一次看完」和某个具体事件：主类型盘点，标注压轴
    finale = None
    if scores["新闻盘点"] >= 4 and scores["热点故事"] >= 3:
        finale = "选题同时像盘点和故事：主类型取新闻盘点，具体事件建议放在压轴。"

    typ = max(TYPES, key=lambda t: (scores[t], TYPES.index(t)))
    top = scores[typ]
    second = sorted(scores.values(), reverse=True)[1]
    if top <= 0:
        typ = "方法拆解"
        top = 0
        reasons[typ].append("没有明显题型线索，默认不走新闻采集；请补充「周报/某事件/项目清单/怎么做/效果展示/教程/观点」等词")
        conf = 0.25
    else:
        conf = min(0.95, 0.4 + 0.1 * top + (0.1 if top - second >= 3 else 0))

    is_news = typ in NEWS_TYPES
    return {
        "topic": text,
        "type": typ,
        "confidence": round(conf, 2),
        "is_news": is_news,
        "scores": scores,
        "reasons": {k: v for k, v in reasons.items() if v},
        "finale_note": finale,
        "notes": (
            "新闻类包含「新闻盘点」和「热点故事」，将自动采集公开素材。"
            if is_news
            else "未判为新闻类，不自动采集新闻素材。若实际是新闻，请在选题里补上时间范围或事件词。"
        ),
    }


# ---------------------------------------------------------------------------
# 2) 免费采集
# ---------------------------------------------------------------------------

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "dc": "http://purl.org/dc/elements/1.1/",
    "media": "http://search.yahoo.com/mrss/",
    "content": "http://purl.org/rss/1.0/modules/content/",
}


def _now() -> dt.datetime:
    # Asia/Shanghai
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))


def _get(url: str) -> tuple[int, bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, text/html;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            data = resp.read()
            ctype = resp.headers.get("Content-Type", "")
            return resp.status, data, ctype
    except Exception as e:
        return 0, str(e).encode("utf-8", "replace"), f"error:{type(e).__name__}"


def _strip(s: str | None) -> str:
    if not s:
        return ""
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


def _parse_date(s: str | None) -> str | None:
    if not s:
        return None
    s = s.strip()
    # 常见格式
    fmts = [
        "%a, %d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y %H:%M:%S %Z",
        "%a, %d %b %Y %H:%M:%S GMT",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]
    raw = s
    if raw.endswith("Z") and "T" in raw:
        raw2 = raw[:-1] + "+0000"
    else:
        raw2 = raw.replace("Z", "+0000")
    raw2 = re.sub(r"(\+\d{2}):(\d{2})$", r"\1\2", raw2)
    for f in fmts:
        for cand in (s, raw2):
            try:
                d = dt.datetime.strptime(cand, f)
                if d.tzinfo is None:
                    d = d.replace(tzinfo=dt.timezone.utc)
                local = d.astimezone(dt.timezone(dt.timedelta(hours=8)))
                return local.strftime("%Y-%m-%d %H:%M %Z")
            except Exception:
                continue
    return s


def parse_feed(xml_bytes: bytes, source_name: str, feed_url: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return items

    # RSS 2.0
    for it in root.findall("./channel/item") + root.findall("channel/item"):
        title = _strip(it.findtext("title"))
        link = _strip(it.findtext("link"))
        if not link:
            guid = it.find("guid")
            if guid is not None and (guid.get("isPermaLink") == "true" or (guid.text or "").startswith("http")):
                link = _strip(guid.text)
        desc = _strip(it.findtext("description") or it.findtext("content:encoded", default="", namespaces=NS))
        pub = it.findtext("pubDate") or it.findtext("dc:date", default="", namespaces=NS)
        img = None
        encl = it.find("enclosure")
        if encl is not None and (encl.get("type") or "").startswith(("image/", "video/")):
            img = encl.get("url")
        thumb = it.find("media:thumbnail", NS)
        if thumb is None:
            thumb = it.find("media:content", NS)
        if thumb is not None and not img:
            img = thumb.get("url")
        items.append(
            {
                "title": title,
                "url": link,
                "published": _parse_date(pub),
                "summary": desc[:400],
                "media_url": img,
                "source_name": source_name,
                "feed_url": feed_url,
                "status": "sourced",
            }
        )

    # Atom
    if not items:
        for it in root.findall("atom:entry", NS) + root.findall("{http://www.w3.org/2005/Atom}entry"):
            title = _strip(it.findtext("atom:title", default="", namespaces=NS) or it.findtext("{http://www.w3.org/2005/Atom}title"))
            link = ""
            for l in list(it.findall("atom:link", NS)) + list(it.findall("{http://www.w3.org/2005/Atom}link")):
                href = l.get("href") or ""
                if l.get("rel") in (None, "alternate") and href:
                    link = href
                    break
            if not link:
                link = _strip(it.findtext("atom:id", default="", namespaces=NS) or it.findtext("{http://www.w3.org/2005/Atom}id"))
            summary = _strip(
                it.findtext("atom:summary", default="", namespaces=NS)
                or it.findtext("atom:content", default="", namespaces=NS)
                or it.findtext("{http://www.w3.org/2005/Atom}summary")
                or it.findtext("{http://www.w3.org/2005/Atom}content")
            )
            pub = (
                it.findtext("atom:updated", default="", namespaces=NS)
                or it.findtext("atom:published", default="", namespaces=NS)
                or it.findtext("{http://www.w3.org/2005/Atom}updated")
                or it.findtext("{http://www.w3.org/2005/Atom}published")
            )
            items.append(
                {
                    "title": title,
                    "url": link,
                    "published": _parse_date(pub),
                    "summary": summary[:400],
                    "media_url": None,
                    "source_name": source_name,
                    "feed_url": feed_url,
                    "status": "sourced",
                }
            )
    return items


# 固定官方/公共源（免费、无需 key）
STATIC_FEEDS = [
    ("OpenAI News", "https://openai.com/news/rss.xml"),
    ("Google The Keyword — Product", "https://blog.google/products/rss/"),
    ("Google DeepMind Blog", "https://deepmind.google/blog/rss.xml"),
    ("Anthropic News", "https://raw.githubusercontent.com/Olshansk/rss-feeds/main/feeds/anthropic.xml"),
    # Anthropic official may 404; also try
    ("Anthropic (official news, may fail)", "https://www.anthropic.com/news/rss.xml"),
    ("Meta AI Blog", "https://ai.meta.com/blog/rss/"),
    ("NVIDIA Blog", "https://blogs.nvidia.com/feed/"),
    ("NVIDIA Newsroom (may fail)", "https://nvidianews.nvidia.com/rss"),
    ("Reuters Business (may fail)", "https://feeds.reuters.com/reuters/businessNews"),
    ("Hugging Face Blog", "https://huggingface.co/blog/feed.xml"),
    ("MIT Technology Review — AI", "https://www.technologyreview.com/topic/artificial-intelligence/feed"),
    ("The Verge — AI", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/technology-lab"),
    ("GitHub Blog", "https://github.blog/feed/"),
]


def google_news_feeds(topic: str, lang_extra: str | None = None) -> list[tuple[str, str]]:
    q = topic.strip()
    feeds = []
    queries = [q]
    # 若是「11月AI大事」类，补一个英文检索
    if re.search(r"AI|人工智能", q):
        if re.search(r"11\s*月|十一月|November", q, re.I):
            queries.append("artificial intelligence OR OpenAI OR Anthropic OR Google Gemini OR NVIDIA November 2026")
        else:
            queries.append("artificial intelligence " + q)
    if re.search(r"英伟达|NVIDIA|黄仁勋|Huang", q, re.I):
        queries.append("Jensen Huang Nvidia CEO return")
        queries.append("Jensen Huang Nvidia site:nvidianews.nvidia.com OR site:sec.gov")
    seen = set()
    for query in queries:
        if query in seen:
            continue
        seen.add(query)
        enc = urllib.parse.quote(query)
        feeds.append((f"Google News 搜索：{query}", f"https://news.google.com/rss/search?q={enc}&hl=zh-CN&gl=CN&ceid=CN:zh-CN"))
        feeds.append((f"Google News (US) ：{query}", f"https://news.google.com/rss/search?q={enc}&hl=en-US&gl=US&ceid=US:en"))
    return feeds


def collect(topic: str, max_items: int = 40) -> dict[str, Any]:
    started = _now()
    errors: list[dict[str, str]] = []
    raw: list[dict[str, Any]] = []
    feeds = google_news_feeds(topic) + STATIC_FEEDS

    for name, url in feeds:
        status, data, ctype = _get(url)
        if status != 200 or ctype.startswith("error"):
            errors.append({"source": name, "url": url, "error": ctype if status == 0 else f"HTTP {status}"})
            continue
        items = parse_feed(data, name, url)
        if not items:
            errors.append({"source": name, "url": url, "error": "已下载但未能解析出条目（可能不是 RSS/Atom）"})
            continue
        raw.extend(items)
        time.sleep(0.15)

    # 去重：url 或标题
    seen = set()
    uniq: list[dict[str, Any]] = []
    for it in raw:
        key = (it.get("url") or "").split("?")[0] or it.get("title")
        if not it.get("title"):
            continue
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)

    # 与选题相关的简单过滤：至少命中一个关键词，或来自 Google 搜索源
    tokens = [t for t in re.split(r"\s+|[,，、/|]", topic) if len(t) >= 2]
    extra = ["AI", "人工智能", "模型", "OpenAI", "Google", "Anthropic", "NVIDIA", "英伟达", "Gemini", "Claude"]
    keys = tokens + [k for k in extra if k.lower() in topic.lower() or "AI" in topic or "人工智能" in topic]
    domain_kw = re.compile(
        r"AI|A\.I\.|artificial intelligence|machine learning|LLM|大模型|人工智能|"
        r"OpenAI|Anthropic|Claude|Gemini|NVIDIA|英伟达|黄仁勋|DeepSeek|Qwen|Kimi|"
        r"GPU|芯片|机器人|robot|生成式|ChatGPT|Codex",
        re.I,
    )

    def relevant(it: dict[str, Any]) -> bool:
        blob = (it.get("title") or "") + " " + (it.get("summary") or "")
        if not domain_kw.search(blob):
            return False
        if "Google News" in (it.get("source_name") or ""):
            return True
        return any(k.lower() in blob.lower() for k in keys) or bool(domain_kw.search(blob))

    filtered = [it for it in uniq if relevant(it)]

    # 若选题含某月，能解析出日期的条目优先保留该月（UTC+8）
    month = None
    m = re.search(r"(20\d{2})\s*年\s*(\d{1,2})\s*月", topic)
    if not m:
        m2 = re.search(r"(\d{1,2})\s*月", topic)
        if m2:
            month = (_now().year, int(m2.group(1)))
    else:
        month = (int(m.group(1)), int(m.group(2)))
    if re.search(r"November\s+(20\d{2})", topic, re.I):
        month = (int(re.search(r"November\s+(20\d{2})", topic, re.I).group(1)), 11)

    def in_month(it):
        p = it.get("published") or ""
        if not month or not p:
            return False
        return p.startswith(f"{month[0]:04d}-{month[1]:02d}")

    def sort_key(it):
        p = it.get("published") or ""
        prefer = 1 if (month and in_month(it)) else 0
        return (prefer, p or "0000")

    filtered.sort(key=sort_key, reverse=True)
    if month:
        in_m = [it for it in filtered if in_month(it) or not it.get("published")]
        # 有日期但不在该月的放到后面，空间不够就先保该月
        out_m = [it for it in filtered if it.get("published") and not in_month(it)]
        filtered = in_m + out_m
    items = filtered[:max_items]

    # 标记可能配图
    for it in items:
        if not it.get("media_url"):
            it["media_url"] = None
            it["media_note"] = "该 RSS 条目未带媒体链接；请打开出处页核对照片或视频。"
        else:
            it["media_note"] = "来自 RSS enclosure/media 字段，请打开确认是否可合法使用。"

    return {
        "topic": topic,
        "collected_at": started.strftime("%Y-%m-%d %H:%M %Z"),
        "timezone": "Asia/Shanghai (UTC+8)",
        "items": items,
        "n_items": len(items),
        "n_raw_unique": len(uniq),
        "sources_tried": [{"name": n, "url": u} for n, u in feeds],
        "source_errors": errors,
        "disclaimer": "条目来自各源公开 RSS/Atom 或检索页，标题、时间、摘要以出处为准；未逐条打开核实，使用前请点开链接核对。数字与结论不要直接当成已证实事实。",
    }


# ---------------------------------------------------------------------------
# 3) 按新闻逻辑排结构草稿，并按用途分类
# ---------------------------------------------------------------------------

SECTION_HINTS = [
    ("模型与评测", re.compile(r"GPT|Claude|Gemini|Qwen|Kimi|GLM|模型|LLM|benchmark|Arena|开源模型", re.I)),
    ("工具与 Agent", re.compile(r"Agent|Cursor|ChatGPT|NotebookLM|助手|编程|IDE|自动完成", re.I)),
    ("图像与视频", re.compile(r"Sora|可灵|Kling|Seedream|Runway|Midjourney|图像|视频生成|生图|Diffusion", re.I)),
    ("世界模型与机器人", re.compile(r"机器人|Robot|Genie|World Labs|世界模型|自动驾驶|humanoid", re.I)),
    ("芯片、算力与资本", re.compile(r"NVIDIA|英伟达|黄仁勋|GPU|芯片|IPO|上市|股价|融资|台积电", re.I)),
    ("安全、科研与政策", re.compile(r"安全|漏洞|监管|出口|政策|Nature|科研|论文|lean", re.I)),
]


def classify_use(item: dict[str, Any]) -> list[str]:
    uses = []
    if item.get("media_url"):
        uses.append("可能的配图或视频")
    title = item.get("title") or ""
    if re.search(r"发布|announce|introduc|launch|开源|release", title, re.I):
        uses.append("官方发布证据")
    else:
        uses.append("报道与解释")
    if re.search(r"股价|IPO|融资|市值|营收", title):
        uses.append("资本或数据图")
    return uses


def guess_section(item: dict[str, Any]) -> str:
    blob = (item.get("title") or "") + " " + (item.get("summary") or "")
    for name, pat in SECTION_HINTS:
        if pat.search(blob):
            return name
    return "其他速览"


def build_draft(topic: str, typ: str, bundle: dict[str, Any]) -> dict[str, Any]:
    items = bundle.get("items") or []
    if typ == "热点故事":
        return {
            "type": typ,
            "template": "热点故事：钩子 → 纠正误区 → 时间线 → 若干原因 → 若干影响 → 类比收束",
            "based_on": [
                "本技能 references/methodology.md 热点故事模板",
                "素材按时间排列，先找能纠正误区的一手声明",
            ],
            "beats": [
                {"beat": "开头钩子", "do": "用结果或反差先行，5–8 秒说清「发生了什么不可思议的事」。不要先铺垫。"},
                {"beat": "纠正误区", "do": "先找出全网可能传错的一点（职务、时间、对象），配声明或官方页。"},
                {"beat": "时间线", "do": "按日期把下面素材串成一天一个结果。"},
                {"beat": "原因（建议三个）", "do": "从素材里归纳，而不是先写结论再找证据。"},
                {"beat": "影响分层", "do": "对公司、对行业、对更大范围各写一层。"},
                {"beat": "类比收束 + 免责", "do": "用一个已知旧事件收束；标明未核实的数字只是出处中的说法。"},
            ],
            "timeline_candidates": items,
            "materials_by_use": _group_uses(items),
        }

    # 新闻盘点
    sections: dict[str, list] = {}
    for it in items:
        sec = guess_section(it)
        sections.setdefault(sec, []).append(it)

    # 把最大的一节或资本/反转节留到压轴候选
    finale_sec = None
    if sections.get("芯片、算力与资本"):
        finale_sec = "芯片、算力与资本"
    elif sections:
        finale_sec = max(sections, key=lambda k: len(sections[k]))

    chapter_order = [n for n, _ in SECTION_HINTS if n in sections and n != finale_sec]
    if "其他速览" in sections:
        chapter_order.append("其他速览")

    chapters = []
    for name in chapter_order:
        group = sections[name]
        # 前几条细讲，后面快速过
        fine, quick = group[:4], group[4:]
        chapters.append(
            {
                "chapter": name,
                "tell_in_full": [_brief(i) for i in fine],
                "quick_pass": [_brief(i) for i in quick],
                "logic": "每条先写发布了什么（带出处），再写之前是否已有同类，最后判断「真厉害 / 不用慌 / 不是给你用的」。依据：本技能 methodology 新闻盘点模板",
            }
        )

    return {
        "type": typ,
        "template": "新闻盘点：时间范围钩子 → 方法句 → 分章逐条（发布+对比+判断）→ 快速过 → 压轴 → 收束与免责 → 出处表",
        "based_on": [
            "本技能 references/methodology.md 新闻盘点模板",
            "逐条：发布了什么 → 对比已有同类 → 判断；分章 + 快速过 + 压轴回收",
        ],
        "opening": {
            "do": f"用 5–8 秒给出时间范围和最大变化。选题是：「{topic}」。不要报时长除非已量过成片。",
            "method_line": "每条先讲发布了什么，再对比已经有的同类，说清哪些真厉害、哪些不用慌。数字一律标明出处，未手测。",
        },
        "chapters": chapters,
        "finale": {
            "suggested_chapter": finale_sec,
            "items": [_brief(i) for i in sections.get(finale_sec, [])] if finale_sec else [],
            "do": "压轴只留时间线或一个判断，不要在盘点里把深拆重讲一遍。若本周已有单独故事，这里回收即可。",
        },
        "ending": {
            "do": "回收开头判断；加免责；列出参考资料。可用一个具体问题收评论，不要做付费导流。",
        },
        "materials_by_use": _group_uses(items),
        "aspect_reminder": "成片按横屏 1920×1080 做，主色 #FF7A1A；不要使用对方品牌字样和紫色。每屏至少停 2.5 秒。",
    }


def _brief(it: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": it.get("title"),
        "published": it.get("published"),
        "source": it.get("source_name"),
        "url": it.get("url"),
        "summary": it.get("summary"),
        "media_url": it.get("media_url"),
        "uses": classify_use(it),
    }


def _group_uses(items: list[dict[str, Any]]) -> dict[str, list]:
    buckets = {
        "官方发布证据": [],
        "报道与解释": [],
        "可能的配图或视频": [],
        "资本或数据图": [],
    }
    for it in items:
        b = _brief(it)
        for u in b["uses"]:
            buckets.setdefault(u, []).append(b)
    return {k: v for k, v in buckets.items() if v}


# ---------------------------------------------------------------------------
# 4) 输出
# ---------------------------------------------------------------------------

def to_markdown(result: dict[str, Any]) -> str:
    c = result["classification"]
    lines = [
        f"# 选题结果：{c['topic']}",
        "",
        f"- 判型：**{c['type']}**（置信度 {c['confidence']}）",
        f"- 是否新闻类：{'是，已采集公开素材' if c['is_news'] else '否，未采集'}",
        f"- 运行时间：{result.get('ran_at')}",
        "",
        "## 判型依据",
        "",
    ]
    if c.get("finale_note"):
        lines.append(f"> {c['finale_note']}")
        lines.append("")
    for typ, rs in (c.get("reasons") or {}).items():
        lines.append(f"- {typ}（{c['scores'].get(typ, 0)} 分）：" + "；".join(rs))
    lines.append("")
    lines.append(c.get("notes") or "")
    lines.append("")

    bundle = result.get("collection")
    if not bundle:
        return "\n".join(lines)

    lines += [
        "## 采集说明",
        "",
        bundle.get("disclaimer", ""),
        "",
        f"共保留 {bundle.get('n_items')} 条（去重后相关 {bundle.get('n_raw_unique')} 条里截取）。失败源见 JSON。",
        "",
        "## 结构草稿",
        "",
    ]
    draft = result.get("draft") or {}
    lines.append(f"模板：{draft.get('template','')}")
    lines.append("")
    for s in draft.get("based_on") or []:
        lines.append(f"- 依据：{s}")
    lines.append("")
    if draft.get("opening"):
        lines.append("### 开头")
        lines.append(draft["opening"].get("do", ""))
        lines.append("")
        lines.append(draft["opening"].get("method_line", ""))
        lines.append("")
    if draft.get("beats"):
        for b in draft["beats"]:
            lines.append(f"### {b['beat']}")
            lines.append(b["do"])
            lines.append("")
    for ch in draft.get("chapters") or []:
        lines.append(f"### 章节：{ch['chapter']}")
        lines.append(ch.get("logic", ""))
        lines.append("")
        if ch.get("tell_in_full"):
            lines.append("细讲候选：")
            for it in ch["tell_in_full"]:
                media = f"  媒体：{it['media_url']}" if it.get("media_url") else ""
                lines.append(f"- [{it['title']}]({it['url']})  \n  {it.get('published') or '时间未在 RSS 中给出'} · {it.get('source')}  \n  {it.get('summary') or ''}{media}")
            lines.append("")
        if ch.get("quick_pass"):
            lines.append("快速过：")
            for it in ch["quick_pass"]:
                lines.append(f"- [{it['title']}]({it['url']}) （{it.get('published') or '无日期'} · {it.get('source')}）")
            lines.append("")
    if draft.get("finale"):
        lines.append("### 压轴")
        lines.append(draft["finale"].get("do", ""))
        if draft["finale"].get("suggested_chapter"):
            lines.append(f"建议压轴章：{draft['finale']['suggested_chapter']}")
        for it in draft["finale"].get("items") or []:
            lines.append(f"- [{it['title']}]({it['url']})  \n  {it.get('published') or '无日期'} · {it.get('source')}")
        lines.append("")
    if draft.get("ending"):
        lines.append("### 收尾")
        lines.append(draft["ending"].get("do", ""))
        lines.append("")
    if draft.get("aspect_reminder"):
        lines.append(draft["aspect_reminder"])
        lines.append("")

    lines += ["## 全部条目（带出处）", ""]
    for i, it in enumerate(bundle.get("items") or [], 1):
        media = f"  \n  可能的配图/视频：{it['media_url']}" if it.get("media_url") else ""
        lines.append(
            f"{i}. [{it['title']}]({it['url']})  \n"
            f"   时间：{it.get('published') or '未在源中给出'}  \n"
            f"   来源：{it.get('source_name')} · [源 feed]({it.get('feed_url')})  \n"
            f"   摘要：{it.get('summary') or '（无）'}{media}"
        )
        lines.append("")
    if bundle.get("source_errors"):
        lines += ["## 未能抓取的源（记下，不编造替补内容）", ""]
        for e in bundle["source_errors"]:
            lines.append(f"- {e['source']}：{e['error']}  \n  {e['url']}")
        lines.append("")
    return "\n".join(lines)


def run(topic: str, out_dir: Path | None = None, max_items: int = 40) -> dict[str, Any]:
    ran_at = _now().strftime("%Y-%m-%d %H:%M %Z")
    classification = classify(topic)
    result: dict[str, Any] = {"ran_at": ran_at, "classification": classification}
    if classification.get("is_news"):
        bundle = collect(topic, max_items=max_items)
        result["collection"] = bundle
        result["draft"] = build_draft(topic, classification["type"], bundle)
    if out_dir:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "result.md").write_text(to_markdown(result), encoding="utf-8")
        typ = (result.get("classification") or {}).get("type") or ""
        if result.get("collection"):
            write_kit(out_dir, result["classification"]["topic"], typ, result)
    return result


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="选题判型；新闻类则采集公开素材并排结构草稿")
    sub = p.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("classify", help="只判型")
    p1.add_argument("topic")

    p2 = sub.add_parser("collect", help="只采集（不判型强制执行）")
    p2.add_argument("topic")
    p2.add_argument("--out", type=Path, default=None)
    p2.add_argument("--max-items", type=int, default=40)

    p3 = sub.add_parser("run", help="判型；若是新闻类则采集并出草稿")
    p3.add_argument("topic")
    p3.add_argument("--out", type=Path, default=None)
    p3.add_argument("--max-items", type=int, default=40)
    p3.add_argument("--force-news", action="store_true", help="即使判型不是新闻也采集（仍保留原判型）")

    p4 = sub.add_parser("script", help="从已有 result.json 生成材料包、口播提纲和镜头表草稿")
    p4.add_argument("--from", dest="src", required=True, help="result.json 路径")
    p4.add_argument("--out", type=Path, default=None)

    args = p.parse_args(argv)
    if args.cmd == "classify":
        print(json.dumps(classify(args.topic), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "collect":
        bundle = collect(args.topic, max_items=args.max_items)
        out = {"ran_at": _now().strftime("%Y-%m-%d %H:%M %Z"), "collection": bundle}
        if args.out:
            args.out.mkdir(parents=True, exist_ok=True)
            (args.out / "collection.json").write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"n_items": bundle["n_items"], "errors": len(bundle["source_errors"])}, ensure_ascii=False))
        return 0
    if args.cmd == "run":
        result = run(args.topic, out_dir=args.out, max_items=args.max_items)
        if args.force_news and not result["classification"]["is_news"]:
            bundle = collect(args.topic, max_items=args.max_items)
            result["collection"] = bundle
            forced_type = "热点故事"
            result["draft"] = build_draft(args.topic, forced_type, bundle)
            result["force_news"] = True
            result["force_news_note"] = (
                "原判型不是新闻类，因 --force-news 仍采集；结构草稿按热点故事模板排，不改写 classification.type。"
            )
            if args.out:
                Path(args.out, "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
                Path(args.out, "result.md").write_text(to_markdown(result), encoding="utf-8")
                write_kit(Path(args.out), args.topic, forced_type, result)
        # brief stdout
        c = result["classification"]
        n = (result.get("collection") or {}).get("n_items", 0)
        err = len((result.get("collection") or {}).get("source_errors") or [])
        print(f"type={c['type']} conf={c['confidence']} news={c['is_news']} items={n} errors={err}")
        if args.out:
            print(f"wrote {args.out}")
        return 0
    if args.cmd == "script":
        data = json.loads(Path(args.src).read_text(encoding="utf-8"))
        c = data.get("classification") or {}
        topic = c.get("topic") or "选题"
        typ = c.get("type") or ""
        out = Path(args.out) if args.out else Path(args.src).parent
        written = write_kit(out, topic, typ, data)
        print("wrote " + ", ".join(str(p) for p in written))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
