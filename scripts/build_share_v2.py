"""
Share cards and share tags, version 2: one square card per page, made for chat apps.

WeChat (without JS-SDK), QQ, Feishu, DingTalk and most messengers show a small square
thumbnail next to the title and a line or two of description. A logo grid turns to mush
at that size, so each page gets one card: its app icon large and centred, the name and a
one-line introduction under it. The index card carries Bob's portrait and the name.

  python3 scripts/build_share_v2.py           # build all cards into share/v2/ and patch every page head
  python3 scripts/build_share_v2.py --cards   # cards only
  python3 scripts/build_share_v2.py --tags    # page heads only

Icons live in scripts/share-icons/ (1024 px where the source exists).
"""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
ICONS = os.path.join(HERE, "share-icons")
OUT = os.path.join(ROOT, "share", "v2")
SITE = "https://bob.vehicledesign.studio"
os.makedirs(OUT, exist_ok=True)

W = H = 1200
BG = (244, 244, 242)
INK = (24, 24, 26)
MUTE = (112, 112, 118)

PINGFANG = "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc"
def font(paths, size, index=0):
    for p in paths:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, size=size, index=index)
            except Exception: pass
    return ImageFont.load_default()
F_NAME = font(["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"], 78)
try: F_NAME.set_variation_by_name("Semibold")
except Exception: pass
# PingFang SC: index 3 Regular, 11 Semibold
F_ZH = font([PINGFANG, "/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc"], 40, 3)
F_ZH_BIG = font([PINGFANG, "/System/Library/Fonts/Hiragino Sans GB.ttc"], 92, 11)
F_NAME_ZH = font([PINGFANG, "/System/Library/Fonts/Hiragino Sans GB.ttc"], 76, 11)
F_FOOT = font([PINGFANG, "/System/Library/Fonts/Hiragino Sans GB.ttc"], 26, 3)
has_cjk = lambda t: any("\u4e00" <= c <= "\u9fff" for c in t)
F_MONO = font(["/System/Library/Fonts/SFNSMono.ttf", "/System/Library/Fonts/Menlo.ttc"], 26)

# page, card, icon, name on the card, og:title, description (WeChat shows about two lines)
PAGES = [
    ("index.html", "index", None, None, "王波 Bob Wang｜AI 作品集",
     "产品与 AI 负责人，曾任 CTO、集团副总裁。13 个 AI 作品：智能汽车产品定义、AI 原型、翻译与语音 App、预测模型、终端工具、老系统的 AI 入口，多数独立完成并已上线。"),
    ("product-design-studio.html", "pds", "pds", "Product Design Studio", "Product Design Studio｜王波 AI 作品集",
     "从人的意图，到工程的现实。一套 AI 框架把 3,400 条工程需求变成约 250 个产品能力，场景设计从一句话推到规格。"),
    ("pixelforge-artifax.html", "artifax", "artifax", "PixelForge/Artifax", "PixelForge/Artifax｜王波 AI 作品集",
     "一句话描述功能，几分钟变成可点击的座舱界面原型。带领 4 名工程师搭建的 AI 工作流。"),
    ("sublay.html", "sublay", "sublay", "Sublay", "Sublay｜王波 AI 作品集",
     "轻点 iPhone 背面两下，任何屏幕换成你的语言，每一行留在原位。识别和翻译都在手机上完成。"),
    ("waycraft.html", "waycraft", "waycraft", "Waycraft", "Waycraft｜王波 AI 作品集",
     "聊着天把整趟旅行排好：对话变成地图上的行程。从想法到 App 独立完成。"),
    ("gistory.html", "gistory", "gistory", "Gistory", "Gistory｜王波 AI 作品集",
     "每句话，都记下，都翻译。iPhone、iPad、Apple Watch 和 Mac 上的听写与翻译，通话实时字幕，全在设备上完成。"),
    ("forecastru.html", "forecastru", "forecastru", "ForecastRU", "ForecastRU｜王波 AI 作品集",
     "为俄罗斯新车市场训练的四个预测模型，136 次实验，提前一个月的整体误差 6.0%。"),
    ("shelr.html", "shelr", "shelr", "Shelr", "Shelr｜王波 AI 作品集",
     "Swift 写的 macOS 终端，约 12 MB：一个窗口 16 个本地或 SSH 终端，内置浏览器给终端里的 AI 用。"),
    ("dejob.html", "dejob", "dejob", "DEjob", "DEjob｜王波 AI 作品集",
     "不懂德语也能在德国找工作：汇集全德职位，用中文呈现在一条信息流里。"),
    ("foresee.html", "foresee", "foresee", "境见 Foresee", "境见 Foresee｜王波 AI 作品集",
     "把 10 万字易学典籍提炼成案例库，让 AI 像老练的解卦人那样推理。"),
    ("notisa.html", "notisa", "notisa", "Notisa", "Notisa｜王波 AI 作品集",
     "在德国不再错过关键期限：按街区把税务日、假期和福利窗口写进日历。"),
    ("guru.html", "guru", "guru", "Guru", "Guru｜王波 AI 作品集",
     "即见，即说。先看真实的中国行程，再开口，AI 当场在页面上高亮、打开、重组。已上线。"),
    ("yinian.html", "yinian", "yinian", "一念 One Thought", "一念 One Thought｜王波 AI 作品集",
     "架在模型之上的推理层：多个模型各司其职，用六爻检验，少样本正确率 85% → 100%。"),
    ("crm-agent.html", "crm", "crm", "CRM Agent Layer", "CRM Agent Layer｜王波 AI 作品集",
     "十年前的 Oracle APEX CRM 不重建，在前面加一层业务命令层：AI 只做页面上本来就有的动作，以真人身份执行，涉及钱的写入由本人确认。"),
]

def rounded_mask(size, r):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=255)
    return m

def dominant(im):
    small = im.convert("RGBA").resize((48, 48))
    best, n = (90, 90, 96), 0
    counts = {}
    for r, g, b, a in small.getdata():
        if a < 200 or (r > 225 and g > 225 and b > 225) or max(r, g, b) - min(r, g, b) < 18: continue
        k = (r // 24 * 24, g // 24 * 24, b // 24 * 24); counts[k] = counts.get(k, 0) + 1
    for k, c in counts.items():
        if c > n: best, n = k, c
    return best

def icon_tile(name, size=540):
    """App icon as a rounded tile; a bare logo (transparent background) sits on a white tile."""
    src = Image.open(os.path.join(ICONS, name + ".png")).convert("RGBA")
    w, h = src.size
    a = src.split()[3]
    edge_opaque = all(a.getpixel(p) > 200 for p in [(w // 2, 2), (2, h // 2), (w - 3, h // 2), (w // 2, h - 3)])
    r = int(size * 0.225)
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if edge_opaque:                      # full-bleed artwork: crop to the rounded tile
        art = src.resize((size, size), Image.LANCZOS)
        tile.paste(art, (0, 0), rounded_mask(size, r))
    else:
        bbox = a.getbbox() or (0, 0, w, h)
        art = src.crop(bbox)
        # a logo that already is a rounded tile fills ~100% of its box; a bare mark gets a white tile
        fill_ratio = sum(1 for v in art.split()[3].resize((40, 40)).getdata() if v > 128) / 1600
        if fill_ratio > 0.8:
            art = art.resize((size, size), Image.LANCZOS); tile.alpha_composite(art)
        else:
            base = Image.new("RGBA", (size, size), (255, 255, 255, 255))
            tile.paste(base, (0, 0), rounded_mask(size, r))
            inner = int(size * 0.62)
            art.thumbnail((inner, inner), Image.LANCZOS)
            tile.alpha_composite(art, ((size - art.width) // 2, (size - art.height) // 2))
    return tile, dominant(src)

def shadow_for(tile, blur=34, offset=22, alpha=70):
    sh = Image.new("RGBA", (tile.width + 160, tile.height + 160), (0, 0, 0, 0))
    a = tile.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh.paste((0, 0, 0, 255), (80, 80 + offset), a)
    return sh.filter(ImageFilter.GaussianBlur(blur))

def wrap(draw, text, f, maxw):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur); cur = ch.lstrip()
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def card(slug, icon, name, desc):
    im = Image.new("RGBA", (W, H), BG + (255,))
    tile, acc = icon_tile(icon)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W / 2 - 430, 60, W / 2 + 430, 900], fill=acc + (46,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    tx, ty = (W - tile.width) // 2, 150
    im.alpha_composite(shadow_for(tile), (tx - 80, ty - 80))
    im.alpha_composite(tile, (tx, ty))
    d = ImageDraw.Draw(im)
    y = ty + tile.height + 64
    fn = F_NAME_ZH if has_cjk(name) else F_NAME
    tw = d.textlength(name, font=fn)
    d.text(((W - tw) / 2, y + (4 if fn is F_NAME_ZH else 0)), name, font=fn, fill=INK)
    # first sentence of the description, at most two lines
    first = re.split(r"(?<=[。！？])", desc)[0]
    lines = wrap(d, first, F_ZH, 920)
    if len(lines) > 2:
        lines = lines[:2]
        while d.textlength(lines[1] + "…", font=F_ZH) > 920: lines[1] = lines[1][:-1]
        lines[1] = lines[1].rstrip("，、：；,") + "…"
    y += 112
    for ln in lines:
        lw = d.textlength(ln, font=F_ZH); d.text(((W - lw) / 2, y), ln, font=F_ZH, fill=MUTE); y += 58
    foot = "王波 · AI 作品集  ·  bob.vehicledesign.studio"
    fw = d.textlength(foot, font=F_FOOT)
    d.text(((W - fw) / 2, H - 80), foot, font=F_FOOT, fill=(150, 150, 156))
    im.convert("RGB").save(os.path.join(OUT, slug + ".jpg"), quality=88, optimize=True, progressive=True)

def index_card(desc):
    im = Image.new("RGBA", (W, H), BG + (255,))
    face = Image.open(os.path.join(ROOT, "me.jpg")).convert("RGBA").resize((520, 520), Image.LANCZOS)
    m = Image.new("L", (520, 520), 0); ImageDraw.Draw(m).ellipse([0, 0, 519, 519], fill=255)
    tile = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); tile.paste(face, (0, 0), m)
    tx, ty = (W - 520) // 2, 140
    im.alpha_composite(shadow_for(tile, alpha=60), (tx - 80, ty - 80))
    im.alpha_composite(tile, (tx, ty))
    d = ImageDraw.Draw(im)
    name = "王波 Bob Wang"
    nw = d.textlength(name, font=F_ZH_BIG); d.text(((W - nw) / 2, ty + 560), name, font=F_ZH_BIG, fill=INK)
    sub = "AI 作品集 · 12 个作品"
    sw = d.textlength(sub, font=F_ZH); d.text(((W - sw) / 2, ty + 700), sub, font=F_ZH, fill=MUTE)
    foot = "bob.vehicledesign.studio"
    fw = d.textlength(foot, font=F_MONO); d.text(((W - fw) / 2, H - 78), foot, font=F_MONO, fill=(150, 150, 156))
    im.convert("RGB").save(os.path.join(OUT, "index.jpg"), quality=88, optimize=True, progressive=True)

def esc(s): return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")

def patch(page, slug, title, desc):
    path = os.path.join(ROOT, page)
    s = open(path, encoding="utf-8").read()
    img = f"{SITE}/share/v2/{slug}.jpg"
    url = f"{SITE}/" if page == "index.html" else f"{SITE}/{page}"
    t, dsc = esc(title), esc(desc)
    s = re.sub(r"<title>[^<]*</title>", f"<title>{t}</title>", s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{dsc}">', s, count=1)
    def setp(prop, val, attr="property"):
        nonlocal s
        pat = rf'<meta {attr}="{re.escape(prop)}" content="[^"]*">'
        tag = f'<meta {attr}="{prop}" content="{val}">'
        if re.search(pat, s): s = re.sub(pat, tag, s, count=1)
        else:
            anchor = re.search(r'<meta property="og:image:height" content="[^"]*">|<meta property="og:image" content="[^"]*">', s)
            s = s[:anchor.end()] + "\n" + tag + s[anchor.end():]
    setp("og:title", t); setp("og:description", dsc); setp("og:image", img)
    setp("og:image:width", "1200"); setp("og:image:height", "1200")
    setp("og:image:type", "image/jpeg"); setp("og:image:alt", t)
    setp("twitter:card", "summary", "name"); setp("twitter:title", t, "name"); setp("twitter:description", dsc, "name"); setp("twitter:image", img, "name")
    # schema.org microdata that QQ / older WeChat crawlers read
    s = re.sub(r'\n<meta itemprop="(name|description|image)" content="[^"]*">', "", s)
    s = s.replace('<meta name="twitter:card"', f'<meta itemprop="name" content="{t}">\n<meta itemprop="description" content="{dsc}">\n<meta itemprop="image" content="{img}">\n<meta name="twitter:card"', 1)
    # WeChat's fallback picks the first sizeable image in the page body: give it the card
    s = re.sub(r'\n?<div class="wx-share"[^>]*>.*?</div>', "", s, flags=re.S)
    s = re.sub(r"(<body[^>]*>)", r'\1\n<div class="wx-share" style="display:none" aria-hidden="true"><img src="' + img + '" width="1200" height="1200" alt="" loading="lazy"></div>', s, count=1)
    open(path, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--all"
    for page, slug, icon, name, title, desc in PAGES:
        if mode in ("--all", "--cards"):
            index_card(desc) if slug == "index" else card(slug, icon, name, desc)
        if mode in ("--all", "--tags"):
            patch(page, slug, title, desc)
        print("ok", slug)
