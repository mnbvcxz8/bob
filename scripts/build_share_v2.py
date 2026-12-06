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
    ("index.html", "index", None, None, "Bob｜AI & Technology Executive",
     "产品与 AI 负责人，曾任 CTO、集团副总裁。13 个 AI 作品：智能汽车产品定义、AI 原型、翻译与语音 App、预测模型、终端工具、老系统的 AI 入口，均为独立完成并已上线。"),
    ("product-design-studio.html", "pds", "pds", "Product Design Studio", "Product Design Studio｜Bob · AI & Technology Executive",
     "从人的意图，到工程的现实。一套 AI 框架把 3,400 条工程需求变成约 250 个产品能力，场景设计从一句话推到规格。"),
    ("pixelforge-artifax.html", "artifax", "artifax", "PixelForge/Artifex", "PixelForge/Artifex｜Bob · AI & Technology Executive",
     "一句话描述功能，几分钟变成可点击的座舱界面原型。独立搭建的 AI 工作流。"),
    ("sublay.html", "sublay", "sublay", "Sublay", "Sublay｜Bob · AI & Technology Executive",
     "轻点 iPhone 背面两下，任何屏幕换成你的语言，每一行留在原位。识别和翻译都在手机上完成。"),
    ("waycraft.html", "waycraft", "waycraft", "Waycraft", "Waycraft｜Bob · AI & Technology Executive",
     "聊着天把整趟旅行排好：对话变成地图上的行程。从想法到 App 独立完成。"),
    ("gistory.html", "gistory", "gistory", "Gistory", "Gistory｜Bob · AI & Technology Executive",
     "每句话，都记下，都翻译。iPhone、iPad、Apple Watch 和 Mac 上的听写与翻译，通话实时字幕，全在设备上完成。"),
    ("forecastru.html", "forecastru", "forecastru", "ForecastRU", "ForecastRU｜Bob · AI & Technology Executive",
     "为俄罗斯新车市场训练的四个预测模型，136 次实验，提前一个月的整体误差 6.0%。"),
    ("shelr.html", "shelr", "shelr", "Shelr", "Shelr｜Bob · AI & Technology Executive",
     "Swift 写的 macOS 终端，约 12 MB：一个窗口 16 个本地或 SSH 终端，内置浏览器给终端里的 AI 用。"),
    ("dejob.html", "dejob", "dejob", "DEjob", "DEjob｜Bob · AI & Technology Executive",
     "不懂德语也能在德国找工作：汇集全德职位，用中文呈现在一条信息流里。"),
    ("foresee.html", "foresee", "foresee", "境见 Foresee", "境见 Foresee｜Bob · AI & Technology Executive",
     "把 10 万字易学典籍提炼成案例库，让 AI 像老练的解卦人那样推理。"),
    ("notisa.html", "notisa", "notisa", "Notisa", "Notisa｜Bob · AI & Technology Executive",
     "在德国不再错过关键期限：按街区把税务日、假期和福利窗口写进日历。"),
    ("guru.html", "guru", "guru", "Guru", "Guru｜Bob · AI & Technology Executive",
     "即见，即说。先看真实的中国行程，再开口，AI 当场在页面上高亮、打开、重组。已上线。"),
    ("yinian.html", "yinian", "yinian", "一念 One Thought", "一念 One Thought｜Bob · AI & Technology Executive",
     "架在模型之上的推理层：多个模型各司其职，用六爻检验，少样本正确率 85% → 100%。"),
    ("crm-agent.html", "crm", "crm", "ERP/CRM Agent", "ERP/CRM Agent｜Bob · AI & Technology Executive",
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

# One deep field per project, toned from its icon: (top, bottom, glow behind the icon)
TONES = {
    "pds":        ((22, 66, 52),  (8, 30, 24),   (70, 170, 130)),
    "artifax":    ((24, 52, 58),  (8, 22, 26),   (90, 170, 180)),
    "sublay":     ((30, 52, 86),  (11, 20, 38),  (110, 150, 220)),
    "waycraft":   ((34, 48, 42),  (12, 18, 16),  (214, 162, 70)),
    "gistory":    ((70, 50, 36),  (26, 18, 13),  (240, 190, 140)),
    "forecastru": ((48, 34, 26),  (16, 12, 9),   (236, 98, 56)),
    "shelr":      ((24, 56, 44),  (7, 20, 16),   (110, 210, 160)),
    "dejob":      ((52, 44, 22),  (18, 15, 8),   (220, 170, 50)),
    "foresee":    ((46, 28, 14),  (12, 8, 5),    (250, 150, 60)),
    "notisa":     ((14, 72, 52),  (5, 28, 20),   (40, 200, 140)),
    "guru":       ((28, 46, 72),  (9, 16, 28),   (200, 165, 100)),
    "yinian":     ((78, 36, 24),  (28, 13, 9),   (240, 120, 70)),
    "crm":        ((16, 52, 50),  (6, 18, 18),   (60, 220, 190)),
}
WHITE = (246, 244, 240)
F_TITLE = font(["/System/Library/Fonts/SFNS.ttf"], 86)
try: F_TITLE.set_variation_by_name("Semibold")
except Exception: pass
F_TITLE_ZH = font([PINGFANG, "/System/Library/Fonts/Hiragino Sans GB.ttc"], 84, 11)
F_CAPS = font(["/System/Library/Fonts/SFNS.ttf"], 28)
try: F_CAPS.set_variation_by_name("Medium")
except Exception: pass
F_HERO = font(["/System/Library/Fonts/SFNS.ttf"], 150)
try: F_HERO.set_variation_by_name("Semibold")
except Exception: pass
TAGLINE = "AI & Technology Executive"

def field(top, bottom, glow, cy, radius=470, strength=70):
    """Vertical gradient, a soft glow behind the subject, a vignette and fine grain."""
    import numpy as np
    y = np.linspace(0, 1, H)[:, None, None]
    g = np.array(top)[None, None, :] * (1 - y) + np.array(bottom)[None, None, :] * y
    g = np.repeat(g, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - W / 2) ** 2 + (yy - cy) ** 2) / radius
    a = (np.exp(-d ** 2 * 1.1) * strength / 255.0)[..., None]
    g = g * (1 - a) + np.array(glow)[None, None, :] * a
    v = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    g = g * (1 - 0.28 * np.clip(v - 0.35, 0, 1)[..., None])
    g = g + np.random.default_rng(7).normal(0, 2.2, (H, W, 1))
    return Image.fromarray(np.clip(g, 0, 255).astype("uint8")).convert("RGBA")

def tracked(d, xy, text, f, fill, track, anchor_center=True):
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x, y = xy
    if anchor_center: x -= total / 2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill); x += w + track
    return total

def rim(tile, alpha=46):
    """A hairline of light on the tile's edge, so a dark icon still separates from a dark field."""
    a = tile.split()[3]
    inner = a.filter(ImageFilter.MinFilter(5))
    edge = Image.eval(Image.composite(Image.new("L", a.size, 0), a, inner), lambda v: alpha if v > 0 else 0)
    ring = Image.new("RGBA", tile.size, (255, 255, 255, 0)); ring.putalpha(edge)
    return ring

def footer(d, color):
    tracked(d, (W / 2, H - 96), "BOB  ·  " + TAGLINE.upper(), F_CAPS, color, 3.2)

def card(slug, icon, name, desc):
    top, bottom, glow = TONES[slug]
    size = 540
    tile, _ = icon_tile(icon, size)
    tx, ty = (W - size) // 2, 214
    im = field(top, bottom, glow, ty + size / 2)
    im.alpha_composite(shadow_for(tile, blur=40, offset=28, alpha=120), (tx - 80, ty - 80))
    im.alpha_composite(tile, (tx, ty))
    im.alpha_composite(rim(tile), (tx, ty))
    d = ImageDraw.Draw(im)
    fn = F_TITLE_ZH if has_cjk(name) else F_TITLE
    tw = d.textlength(name, font=fn)
    d.text(((W - tw) / 2, ty + size + 70), name, font=fn, fill=WHITE)
    footer(d, glow + (225,))
    im.convert("RGB").save(os.path.join(OUT, slug + ".jpg"), quality=90, optimize=True, progressive=True)

def index_card(desc):
    """The Ask Bob panel from the homepage (scripts/share-index.html), rendered by headless Chrome."""
    from playwright.sync_api import sync_playwright
    import io
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome", headless=True, args=["--force-color-profile=srgb"])
        pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + os.path.join(HERE, "share-index.html"))
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(400)
        png = pg.screenshot()
        br.close()
    Image.open(io.BytesIO(png)).convert("RGB").save(os.path.join(OUT, "index.jpg"), quality=90, optimize=True, progressive=True)

def esc(s): return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")

def patch(page, slug, title, desc):
    path = os.path.join(ROOT, page)
    s = open(path, encoding="utf-8").read()
    img = f"{SITE}/share/v2/{slug}.jpg?v=4"  # bump when the cards change: chat apps cache by URL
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
