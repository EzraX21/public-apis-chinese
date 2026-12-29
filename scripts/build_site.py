#!/usr/bin/env python3
"""Build the Chinese localization: data/apis.zh.json, README.md (中文), site/assets/data.js

Pipeline:
  data/apis.json (English, from scripts/parse_readme.py README.en.md)
  + translations/categories_zh.json        (category names)
  + translations/zh/part*.zh.txt           (translated descriptions)
  -> data/apis.zh.json, README.md, site/assets/data.js
"""
import json
import os
import re
import sys
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOW_PARTIAL = "--partial" in sys.argv

AUTH_ZH = {"No": "无", "`No`": "`无`"}
HTTPS_ZH = {"Yes": "是", "No": "否", "`Yes`": "`是`"}
CORS_ZH = {"Yes": "是", "No": "否", "Unknown": "未知", "`Unknown`": "`未知`"}
AUTH_LABEL = {"No": "无需鉴权", "`apiKey`": "需要密钥", "`OAuth`": "OAuth",
              "`X-Mashape-Key`": "需要密钥", "`User-Agent`": "请求头标识", "`No`": "无需鉴权"}
CAT_ICONS = {
    "动物": "🐾", "动漫": "🎎", "反恶意软件": "🦠", "艺术与设计": "🎨", "身份认证与授权": "🔐",
    "区块链": "⛓️", "图书": "📚", "商业": "💼", "日历": "📅", "云存储与文件共享": "☁️",
    "持续集成": "🔁", "加密货币": "🪙", "货币兑换": "💱", "数据校验": "✅", "开发工具": "🛠️",
    "词典": "📖", "文档与效率": "📄", "电子邮件": "📧", "娱乐": "🎭", "环境": "🌿",
    "活动": "🎪", "金融": "🏦", "美食饮品": "🍜", "游戏与漫画": "🎮", "地理编码": "🗺️",
    "政府": "🏛️", "健康": "🏥", "招聘": "🧑‍💼", "机器学习": "🤖", "音乐": "🎵",
    "新闻": "📰", "开放数据": "📊", "开源项目": "💻", "专利": "📜", "个性": "🔮",
    "电话": "📞", "摄影": "📷", "编程": "⌨️", "科学与数学": "🔬", "安全": "🛡️",
    "购物": "🛒", "社交": "💬", "体育与健身": "⚽", "测试数据": "🧪", "文本分析": "🔤",
    "物流追踪": "📦", "交通运输": "🚄", "短链接": "🔗", "车辆": "🚗", "视频": "🎬",
    "天气": "⛅",
}

# ---- load ----
data = json.load(open(os.path.join(ROOT, "data", "apis.json"), encoding="utf-8"))
cat_zh = json.load(open(os.path.join(ROOT, "translations", "categories_zh.json"), encoding="utf-8"))

zh = {}
for fn in sorted(os.listdir(os.path.join(ROOT, "translations", "zh"))):
    if not fn.endswith(".zh.txt"):
        continue
    for line in open(os.path.join(ROOT, "translations", "zh", fn), encoding="utf-8"):
        line = line.strip()
        if not line or "=" not in line:
            continue
        k, v = line.split("=", 1)
        zh[k.strip()] = v.strip()

entries = data["entries"]
# global index: flat order == categories flattened order (parse guarantee);
# JSON reload decouples the two lists, so walk categories and match by position/desc
gi = 0
for c in data["categories"]:
    for e in c["entries"]:
        assert entries[gi]["desc"] == e["desc"], "entry order mismatch"
        entries[gi]["_gi"] = gi
        gi += 1
assert gi == len(entries), "entry order mismatch"

missing = [str(i) for i in range(len(entries)) if str(i) not in zh]
missing_mcp = [f"m{i}" for i in range(1, len(data["mcp"]) + 1) if f"m{i}" not in zh]
missing_api = [f"a{i}" for i in range(1, len(data["apilayer"]) + 1) if f"a{i}" not in zh]
total_missing = len(missing) + len(missing_mcp) + len(missing_api)
if total_missing and not ALLOW_PARTIAL:
    print(f"MISSING translations: entries={len(missing)} mcp={len(missing_mcp)} apilayer={len(missing_api)}")
    print("sample:", (missing + missing_mcp + missing_api)[:20])
    sys.exit(1)

# ---- build zh dataset ----
cats_meta = []
for c in data["categories"]:
    cz = cat_zh.get(c["name"], c["name"])
    cats_meta.append({
        "en": c["name"], "zh": cz, "icon": CAT_ICONS.get(cz, "🧩"),
        "count": len(c["entries"]),
    })
cat_by_en = {c["en"]: c for c in cats_meta}

apis = []
for e in entries:
    cm = cat_by_en[e["cat"]]
    apis.append({
        "i": e["_gi"], "n": e["name"], "u": e["url"], "c": cm["zh"],
        "d": zh.get(str(e["_gi"]), e["desc"]),
        "a": e["auth"], "h": e["https"], "s": e["cors"],
        "al": AUTH_LABEL.get(e["auth"], e["auth"]),
    })

mcps = []
for i, m in enumerate(data["mcp"], 1):
    installs = [{"l": lbl, "u": url} for lbl, url in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", m["install"])]
    mcps.append({
        "n": m["name"], "u": m["url"], "d": zh.get(f"m{i}", m["desc"]),
        "a": m["auth"], "t": m["transport"].replace("`", ""), "inst": installs,
    })

apilayer = []
for i, a in enumerate(data["apilayer"], 1):
    call = a["call"].replace('alt="Run In Postman"', 'alt="在 Postman 中运行"')
    call = re.sub(r"\[Documentation\]\(([^)]+)\)", r"[文档](\1)", call)
    apilayer.append({"n": a["name"], "u": a["url"], "d": zh.get(f"a{i}", a["desc"]), "call": call})

# featured picks (by well-known URL keywords, robust to naming)
FEATURED_KEYS = [
    "openweathermap.org", "open-meteo.com", "coingecko.com", "coinlore.com",
    "api.nasa.gov", "thecatapi.com", "dog.ceo", "openlibrary.org",
    "gutendex.com", "opentdb.com", "jikan.moe", "lyrics.ovh",
    "randomuser.me", "unsplash.com", "pexels.com", "deckofcardsapi.com",
    "dictionaryapi.dev", "football-data.org", "api.steampowered.com",
]
featured, seen = [], set()
for key in FEATURED_KEYS:
    for a in apis:
        if key in a["u"] and a["i"] not in seen:
            featured.append(a)
            seen.add(a["i"])
            break
featured = featured[:12]

stats = {"apis": len(apis), "categories": len(cats_meta), "mcp": len(mcps)}
zh_data = {"updated": datetime.date.today().isoformat(), "stats": stats,
           "categories": cats_meta, "apis": apis, "mcp": mcps, "apilayer": apilayer,
           "featured": [a["i"] for a in featured]}
json.dump(zh_data, open(os.path.join(ROOT, "data", "apis.zh.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# ---- site data.js ----
os.makedirs(os.path.join(ROOT, "site", "assets"), exist_ok=True)
payload = json.dumps(zh_data, ensure_ascii=False, separators=(",", ":"))
payload = payload.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
open(os.path.join(ROOT, "site", "assets", "data.js"), "w", encoding="utf-8").write(
    "window.API_DATA = " + payload + ";\n")

# ---- README.md (Chinese) ----
UTM = "utm_source=Github&utm_medium=Referral&utm_campaign=Public-apis-repo"
L = []
A = L.append
A('<h1 align="center">公共 API 大全</h1>')
A("")
A('<div align="center">赞助商</div>')
A("")
A("<br/>")
A("")
A("<div>")
A(f'    <p align="center"><a href="https://apilayer.com/products?{UTM}&utm_content=sponsored"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/cs1586-APILayerLogoUpdate2022-LJ_v2-HighRes.png" width="220px"><source media="(prefers-color-scheme: light)" srcset=".github/cs1586-APILayerLogoUpdate2022-LJ_v2-HighRes.png" width="220px"><img alt="APILayer logo" src=".github/cs1586-APILayerLogoUpdate2022-LJ_v2-HighRes.png" width="220px"></picture></a></p>')
A(f'    <p align="center"><a href="https://app.apilayer.com/?{UTM}&utm_content=sponsored">一个免费 API Key</a>，涵盖 IP 地理定位、邮箱校验、航班数据、股票行情与网页搜索。</p>')
A(f'    <p align="center"><a href="https://app.apilayer.com/?{UTM}&utm_content=sponsored">获取免费 API Key</a> · <a href="https://www.postman.com/apilayer/apilayer/collection/2uo8qbu/apilayer-suite">在 Postman 中试用</a> · <a href="https://discord.com/invite/hgjA78638n/?{UTM}">加入我们的 Discord</a></p>')
A(f'    <p align="center"><b>精选 API：</b> <a href="https://ipstack.com/?{UTM}&utm_content=sponsored">IPstack</a> · <a href="https://marketstack.com/?{UTM}&utm_content=sponsored">Marketstack</a> · <a href="https://aviationstack.com/?{UTM}&utm_content=sponsored">Aviationstack</a> · <a href="https://weatherstack.com/?{UTM}&utm_content=sponsored">Weatherstack</a> · <a href="https://positionstack.com/?{UTM}&utm_content=sponsored">Positionstack</a> · <a href="https://mailboxlayer.com/?{UTM}&utm_content=sponsored">Mailboxlayer</a> · <a href="https://numverify.com/?{UTM}&utm_content=sponsored">Numverify</a> · <a href="https://fixer.io/?{UTM}&utm_content=sponsored">Fixer</a> · <a href="https://serpstack.com/?{UTM}&utm_content=sponsored">Serpstack</a></p>')
A("</div>")
A("")
A("<br/>")
A("<br/>")
A("<hr/>")
A("<br/>")
A("<br/>")
A("")
A("# 免费使用公共 API")
A("")
A(f'公共 API 仓库由像你一样的社区成员以及 [APILayer](https://apilayer.com/?{UTM}) 团队人工精选维护，收录了覆盖众多领域、可直接用于自己产品的海量公共 API。它是社区多年来悉心打理的一座 API 宝库。')
A("")
A("<br >")
A("")
A(f'[APILayer](https://apilayer.com/?{UTM}) 是将 API 集成到任意产品中的最快方式，欢迎在[这里](https://apilayer.com/products/?{UTM})探索 APILayer API，为你的下一个项目助力。')
A("")
A(f'加入我们的 [Discord 服务器](https://discord.com/invite/hgjA78638n/?{UTM})，获取更新、提问答疑、参与社区闲聊语音，还有更多玩法。')
A("")
A("<br >")
A("")
A("### APILayer 精选 API")
A("| API | 描述 | 调用此 API |")
A("|:---|:---|:---|")
for a in apilayer:
    A(f"| [{a['n']}]({a['u']}) | {a['d']} | {a['call']} |")
A("")
A("")
A("<br >")
A("")
A("## MCP 服务器")
A("")
A("[模型上下文协议（Model Context Protocol）](https://modelcontextprotocol.io)服务器让 AI 代理可以把 API 当作工具来调用。你可以把 MCP 服务器安装进 Claude、Cursor、VS Code 等客户端，而不必在自己的代码里调用接口，因此这里列出的是**传输方式**和**安装渠道**，而不是 `HTTPS`/`CORS`。")
A("")
A("| 名称 | 描述 | 鉴权 | 传输方式 | 安装渠道 |")
A("|:---|:---|:---|:---|:---|")
for m in mcps:
    inst = " · ".join(f"[{x['l']}]({x['u']})" for x in m["inst"]) if m["inst"] else "–"
    A(f"| [{m['n']}]({m['u']}) | {m['d']} | {m['a']} | `{m['t']}` | {inst} |")
A("")
A("<br >")
A("")
A("## 了解更多 Public APIs")
A("")
A("<strong>更喜欢网页版？在 [publicapis.lol](https://publicapis.lol/?utm_source=github&utm_medium=readme&utm_campaign=public-apis) 浏览这份列表</strong>")
A("")
A("本 README 的全部内容都有一份可搜索的在线站点，即 public-apis 的官方之家：2,000+ 免费 API、50+ 分类，与本仓库同步并每日测试。")
A("")
A("* [浏览目录](https://publicapis.lol/?utm_source=github&utm_medium=readme&utm_campaign=public-apis)：全部分类、精选推荐与最新博客")
A("* [搜索并筛选所有 API](https://publicapis.lol/search?utm_source=github&utm_medium=readme&utm_campaign=public-apis)：支持按鉴权、HTTPS、CORS 过滤")
A("* [无需密钥的 API](https://publicapis.lol/no-api-key?utm_source=github&utm_medium=readme&utm_campaign=public-apis)：现在就能直接调用，无需注册")
A("* [实时状态](https://publicapis.lol/status?utm_source=github&utm_medium=readme&utm_campaign=public-apis)：看看今天哪些 API 可用、缓慢或宕机")
A("* [面向 AI 代理的 MCP 服务器](https://publicapis.lol/mcp?utm_source=github&utm_medium=readme&utm_campaign=public-apis)")
A("* [免费开发者工具](https://publicapis.lol/tools?utm_source=github&utm_medium=readme&utm_campaign=public-apis)：JSON 格式化、JWT 解码、cURL 转换等")
A("* [博客](https://publicapis.lol/blog?utm_source=github&utm_medium=readme&utm_campaign=public-apis)：基于本列表 API 的教程与盘点")
A("* 选择困难？[随机来一个 API](https://publicapis.lol/random?utm_source=github&utm_medium=readme&utm_campaign=public-apis) 🎲")
A("")
A("<strong>参与贡献</strong>")
A("")
A("* [贡献指南](CONTRIBUTING.md)")
A("* [本项目的 API](https://github.com/davemachado/public-api)")
A("* [Issues](https://github.com/public-apis/public-apis/issues)")
A("* [Pull Requests](https://github.com/public-apis/public-apis/pulls)")
A("* [许可证](LICENSE) ")
A("")
A("<br />")
A("")
A("## 索引")
A("")
for c in cats_meta:
    A(f"* [{c['zh']}](#{c['zh']})")
A("")
A("<br >")
A("")
render_gi = 0
for c in data["categories"]:
    cz = cat_by_en[c["name"]]["zh"]
    A(f"### {cz}")
    A("")
    A("| API | 描述 | 鉴权 | HTTPS | CORS |")
    A("|:---|:---|:---|:---|:---|")
    for e in c["entries"]:
        gidx = render_gi
        render_gi += 1
        dz = zh.get(str(gidx), e["desc"])
        auth = AUTH_ZH.get(e["auth"], e["auth"])
        https = HTTPS_ZH.get(e["https"], e["https"])
        cors = CORS_ZH.get(e["cors"], e["cors"])
        A(f"| [{e['name']}]({e['url']}) | {dz} | {auth} | {https} | {cors} |")
    A("")
A("## 许可证")
A("")
A("[MIT](LICENSE) (c) 2022 public-apis · 简体中文本地化 (c) 2025 public-apis-chinese")
A("")

readme_text = "\n".join(L)
open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write(readme_text)

print(f"OK: apis={len(apis)} mcp={len(mcps)} apilayer={len(apilayer)} featured={len(featured)} missing={total_missing}")
print(f"README.md lines={len(readme_text.splitlines())}")
print(f"data.js bytes={os.path.getsize(os.path.join(ROOT, 'site', 'assets', 'data.js'))}")
