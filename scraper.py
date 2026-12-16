"""BCCI cricket updates collector.
bcci.tv se naye Match Highlights, baaki videos aur News articles dhoondhta hai,
public/highlights.json mein save karta hai, aur har nayi cheez Telegram par bhejta hai.
"""
import json, os, re, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

BASE = "https://www.bcci.tv"
LIST_PAGES = ["/", "/latest-videos", "/videos?tags=domestic", "/videos?tags=international",
              "/news", "/news?tags=international", "/news?tags=domestic"]
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public", "highlights.json")
UA = {"User-Agent": "Mozilla/5.0 (BCCI updates tracker)"}
IST = timezone(timedelta(hours=5, minutes=30))
MAX_ITEMS = 1500          # json file chhoti rahe
MAX_TG_PER_RUN = 25       # ek run mein itne se zyada Telegram message nahi

TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")
ICON = {"Highlights": "🏏", "Video": "🎬", "News": "📰"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def meta(html, prop):
    m = re.search(r'<meta[^>]+property="%s"[^>]+content="([^"]*)"' % re.escape(prop), html)
    return m.group(1).replace("&amp;", "&").replace("&#x27;", "'").replace("&quot;", '"') if m else ""


def to_ist(iso):
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.astimezone(IST).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return datetime.now(IST).strftime("%Y-%m-%d %H:%M")


def category(slug):
    s = slug.lower()
    if re.search(r"(^|-)ind-w-|women|-w-vs-|-vs-[a-z]+-w-", s):
        return "Women"
    if re.search(r"^(s-)?ind-|-vs-ind-|india-|indias-|team-india", s):
        return "International"
    return "Domestic"


def find_links():
    links = set()
    for p in LIST_PAGES:
        try:
            html = get(BASE + p)
        except Exception as e:
            print("list page failed", p, e, file=sys.stderr)
            continue
        links.update(re.findall(r'href="(/videos/s-[^"?#]+)"', html))
        links.update(re.findall(r'href="(/news/article/[^"?#]+)"', html))
    return links


def details(path):
    html = get(BASE + path)
    m = re.search(r'"(?:uploadDate|datePublished)"\s*:\s*"([^"]+)"', html)
    when = to_ist(m.group(1)) if m else to_ist("")
    slug = path.rstrip("/").split("/")[-1]
    if path.startswith("/news/"):
        kind = "News"
    elif "highlights" in slug:
        kind = "Highlights"
    else:
        kind = "Video"
    return {
        "title": meta(html, "og:title") or slug.replace("-", " ").title(),
        "url": BASE + path,
        "thumbnail": meta(html, "og:image"),
        "type": kind,
        "category": category(slug),
        "uploaded": when + " IST",
        "sort": when,
    }


def send_telegram(item):
    if not (TG_TOKEN and TG_CHAT):
        return False
    text = (f"{ICON.get(item['type'], '🏏')} <b>{item['title']}</b>\n"
            f"📂 {item['type']} · {item['category']}\n🕒 {item['uploaded']}\n🔗 {item['url']}")
    data = urllib.parse.urlencode({"chat_id": TG_CHAT, "text": text, "parse_mode": "HTML"}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data=data, timeout=30)
        time.sleep(1)
        return True
    except Exception as e:
        print("telegram failed", e, file=sys.stderr)
        return False


def main():
    items = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            items = json.load(f).get("items", [])
    known = {i["url"] for i in items}
    first_run = not items

    new = []
    for path in sorted(find_links()):
        if BASE + path in known:
            continue
        try:
            new.append(details(path))
        except Exception as e:
            print("detail failed", path, e, file=sys.stderr)
        time.sleep(0.5)

    # pehle run mein purana sab Telegram par nahi bhejte (spam se bachne ke liye)
    if not first_run:
        priority = {"Highlights": 0, "News": 1, "Video": 2}
        for item in sorted(new, key=lambda i: (priority[i["type"]], i["sort"]))[:MAX_TG_PER_RUN]:
            send_telegram(item)

    items = sorted(items + new, key=lambda i: i["sort"], reverse=True)[:MAX_ITEMS]
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.now(IST).strftime("%Y-%m-%d %H:%M IST"), "items": items},
                  f, ensure_ascii=False, indent=1)
    print(f"{len(new)} new, {len(items)} total")


if __name__ == "__main__":
    main()
