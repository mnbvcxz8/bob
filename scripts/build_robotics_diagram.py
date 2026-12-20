#!/usr/bin/env python3
"""Draw the robotics control center architecture (GLP Robotics, GRS) as SVG, EN and ZH.

Writes Robotics/architecture.svg and Robotics/architecture-zh.svg. Shares the
drawing helpers with scripts/build_backbone_diagram.py so both diagrams look alike.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_backbone_diagram import ACCENT, FILL, FILL2, HAIR, INK, INK2, MONO, MUTE, Svg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Robotics"
W, H = 1600, 1100

L = {
    "en": {
        "title": "ROBOTICS CONTROL CENTER · GRS TECH BACKBONE",
        "year": "GLP ROBOTICS · REDRAWN 2026",
        "zS": "CUSTOMER SITES", "wa": "Warehouse A", "wb": "Warehouse B", "wn": "Warehouse N",
        "erp": "ERP", "wms": "WMS", "cust": "Customers", "field": "Deployment &\nmaintenance",
        "app": "mobile app",
        "bpmn": "BPMN", "bpmn_s": "one process model across every step",
        "zL": "APPS & IOT", "capps": "Customer\napplications", "ciot": "Customer\nIoT devices",
        "iot": "IoT devices\ncameras · sensors",
        "zB": "GRS TECH BACKBONE", "adapter": "Adapter",
        "found": "G-Hub Foundation", "found_s": "adapters · WMS/WCS controller",
        "wcs": "G-Hub WCS", "wcs_s": "task · sorting · RCS · IoT connector",
        "conf": "G-Hub Configurator", "core": "G-Hub Core Service", "logic": "application logic",
        "l_conf": "configuration", "l_core": "billing · asset · IoT data",
        "tier": "APPLICATION TIER",
        "csp": "G-CSP", "csp_s": "billing & accounting automation",
        "asp": "G-ASP", "asp_s": "asset operation automation",
        "fsp": "G-FSP", "fsp_s": "ABS · asset-backed financing",
        "ops": "GRS operations", "fund": "Funding partners",
        "zR": "VENDOR RCS", "haiq": "HaiQ", "libiao": "Libiao", "gs": "GS", "robots": "robots",
        "zD": "DATA LAKE", "sim": "Simulation", "ai": "AI", "dlo": "Data lake\noperations",
        "dlr": "Data lake\nrobotics", "viz": "Data\nvisualisation",
        "back": "Backend platform", "back_s": "TSP · OTA · PKI · diagnostics · charging · monitoring · device asset",
    },
    "zh": {
        "title": "机器人控制中心 · GRS 技术底座",
        "year": "普洛斯机器人 · 2026 重绘",
        "zS": "客户现场", "wa": "仓库 A", "wb": "仓库 B", "wn": "仓库 N",
        "erp": "ERP", "wms": "WMS", "cust": "客户", "field": "部署与运维",
        "app": "移动 App",
        "bpmn": "BPMN", "bpmn_s": "一套流程模型贯穿全程",
        "zL": "客户应用 · IoT", "capps": "客户应用", "ciot": "客户 IoT 设备",
        "iot": "IoT 设备\n摄像头 · 传感器",
        "zB": "GRS 技术底座", "adapter": "适配器",
        "found": "G-Hub 基础层", "found_s": "适配器 · WMS/WCS 控制器",
        "wcs": "G-Hub WCS", "wcs_s": "任务 · 分拣 · RCS · IoT 连接",
        "conf": "G-Hub 配置中心", "core": "G-Hub 核心服务", "logic": "应用逻辑",
        "l_conf": "配置", "l_core": "计费 · 资产 · IoT 数据",
        "tier": "应用层",
        "csp": "G-CSP", "csp_s": "计费与账务自动化",
        "asp": "G-ASP", "asp_s": "资产运营自动化",
        "fsp": "G-FSP", "fsp_s": "ABS · 资产证券化融资",
        "ops": "GRS 运营", "fund": "资金方",
        "zR": "厂商 RCS", "haiq": "HaiQ", "libiao": "立镖", "gs": "GS", "robots": "机器人",
        "zD": "数据湖", "sim": "仿真", "ai": "AI", "dlo": "运营\n数据湖",
        "dlr": "机器人\n数据湖", "viz": "数据\n可视化",
        "back": "后台平台", "back_s": "TSP · OTA · PKI · 诊断 · 充电 · 监控 · 设备资产",
    },
}


SLATE, BLUE, NAVY, GREEN = "#4b6584", "#1f6feb", "#1d4e89", "#16884a"
PURPLE, ORANGE, TEAL, RED = "#5b4bd5", "#e8770c", "#0e8a8f", "#e5484d"
LINEC = "#d0d7de"

TABS = {
    "en": {"in": "Input", "proc": "Process", "int": "Integrate", "disp": "Dispatch", "dec": "Decide",
           "mon": "Monetize", "exe": "Execute", "mem": "Remember", "ops": "Operate"},
    "zh": {"in": "接入", "proc": "流程", "int": "集成", "disp": "调度", "dec": "决策",
           "mon": "资产", "exe": "执行", "mem": "数据", "ops": "运维"},
}

ICONS = {
    "warehouse": "M3 10 L12 4 L21 10 V20 H3 Z M7 20 V13 H17 V20 M7 16.5 H17",
    "process": "M2 9 H8 V15 H2 Z M16 9 H22 V15 H16 Z M8 12 H16 M13 9.5 L16 12 L13 14.5",
    "layers": "M12 3 L21 8 L12 13 L3 8 Z M3 12 L12 17 L21 12 M3 16 L12 21 L21 16",
    "route": "M3 4 H9 V10 H3 Z M15 14 H21 V20 H15 Z M6 10 V17 H15 M9 7 H18 V14",
    "cpu": "M7 7 H17 V17 H7 Z M10 10 H14 V14 H10 Z M9.5 3 V7 M14.5 3 V7 M9.5 17 V21 M14.5 17 V21 M3 9.5 H7 M3 14.5 H7 M17 9.5 H21 M17 14.5 H21",
    "robot": "M5 9 H19 V19 H5 Z M12 5 V9 M10 4 H14 M9 13.5 V14.5 M15 13.5 V14.5 M9 17 H15 M2.5 12 V16 M21.5 12 V16",
    "db": "M5 6 A7 2.5 0 1 0 19 6 A7 2.5 0 1 0 5 6 M5 6 V18 A7 2.5 0 0 0 19 18 V6 M5 12 A7 2.5 0 0 0 19 12",
    "coin": "M3 6 H21 V18 H3 Z M14.5 12 A2.5 2.5 0 1 1 9.5 12 A2.5 2.5 0 1 1 14.5 12 M6 9 V9.5 M18 14.5 V15",
    "cube": "M12 3 L20 7.5 V16.5 L12 21 L4 16.5 V7.5 Z M4 7.5 L12 12 L20 7.5 M12 12 V21",
    "bank": "M3 9 L12 4 L21 9 Z M5.5 9 V18 M10 9 V18 M14 9 V18 M18.5 9 V18 M3 20.5 H21",
    "chart": "M4 3 V20 H21 M8 16 V11 M12 16 V7 M16 16 V12 M20 16 V9",
    "server": "M4 4 H20 V10 H4 Z M4 14 H20 V20 H4 Z M7.5 7 V7.1 M7.5 17 V17.1",
    "camera": "M2 7 H15 V17 H2 Z M15 11 L22 7.5 V16.5 L15 13",
    "phone": "M7 2.5 H17 V21.5 H7 Z M11 18.5 H13",
    "gear": "M15 12 A3 3 0 1 1 9 12 A3 3 0 1 1 15 12 M12 2.5 V6 M12 18 V21.5 M2.5 12 H6 M18 12 H21.5 M5.3 5.3 L7.8 7.8 M16.2 16.2 L18.7 18.7 M5.3 18.7 L7.8 16.2 M16.2 7.8 L18.7 5.3",
    "plug": "M9 2.5 V7 M15 2.5 V7 M6 7 H18 V11 A6 6 0 0 1 6 11 Z M12 17 V21.5",
    "sim": "M3 4 H21 V16 H3 Z M8 20.5 H16 M12 16 V20.5 M6.5 12.5 L10 9 L13 11.5 L17.5 7",
    "spark": "M12 3 L13.8 10.2 L21 12 L13.8 13.8 L12 21 L10.2 13.8 L3 12 L10.2 10.2 Z",
}

CSS = ("<style>.fl{stroke-dasharray:7 5;animation:fl 1.1s linear infinite}"
       ".fl.slow{animation-duration:2.2s}"
       "@keyframes fl{to{stroke-dashoffset:-24}}"
       ".pulse{animation:pu 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
       "@keyframes pu{0%,100%{opacity:1}50%{opacity:.55}}"
       "@media (prefers-reduced-motion:reduce){.fl,.pulse{animation:none}}</style>")


def rpath(pts, r=14):
    if len(pts) == 2:
        return f"M{pts[0][0]},{pts[0][1]} L{pts[1][0]},{pts[1][1]}"
    d = f"M{pts[0][0]},{pts[0][1]}"
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        def towards(ax, ay, bx, by):
            dx, dy = bx - ax, by - ay
            ln = max((dx * dx + dy * dy) ** 0.5, 1e-6)
            k = min(r, ln / 2) / ln
            return ax + dx * k, ay + dy * k
        ax, ay = towards(x1, y1, x0, y0)
        bx, by = towards(x1, y1, x2, y2)
        d += f" L{ax:.1f},{ay:.1f} Q{x1},{y1} {bx:.1f},{by:.1f}"
    return d + f" L{pts[-1][0]},{pts[-1][1]}"


class Flow(Svg):
    colors = set()

    def icon(self, name, x, y, size=22, color=INK2, sw=1.7):
        k = size / 24
        self.add(f'<g transform="translate({x},{y}) scale({k:.3f})"><path d="{ICONS[name]}" fill="none" stroke="{color}" '
                 f'stroke-width="{sw / k:.2f}" stroke-linecap="round" stroke-linejoin="round"/></g>')

    def tabtext(self, x, cy, text, size=12):
        if text.isascii():
            self.text(x, cy, text, size=size, color="#fff", weight=700, rotate=-90, ls=0.5)
        else:
            step = size + 3
            y0 = cy - (len(text) - 1) * step / 2
            for i, ch in enumerate(text):
                self.text(x, y0 + i * step, ch, size=size, color="#fff", weight=700)

    def tabpath(self, x, y, w, h, r):
        return f"M{x + r},{y} H{x + w} V{y + h} H{x + r} Q{x},{y + h} {x},{y + h - r} V{y + r} Q{x},{y} {x + r},{y} Z"

    def block(self, x, y, w, h, tab, color, title, sub=None, icon=None, layout="left", tw=30, tsize=17):
        r = 10
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#fff" stroke="{color}" stroke-width="1.8"/>')
        self.add(f'<rect x="{x + tw}" y="{y + 1}" width="{w - tw - 1}" height="{h - 2}" rx="{r - 1}" fill="{color}" fill-opacity=".07"/>')
        self.add(f'<path d="{self.tabpath(x, y, tw, h, r)}" fill="{color}"/>')
        if h >= 70:
            self.tabtext(x + tw / 2, y + h / 2, tab, size=12)
        else:
            self.tabtext(x + tw / 2, y + h / 2, tab, size=10.5)
        cx = x + tw
        if layout == "inline":
            if icon:
                self.icon(icon, cx + 16, y + h / 2 - 11, color=color)
            self.text(cx + 50, y + h / 2, title, size=tsize, weight=700, anchor="start", color=INK)
            self.text(cx + 50 + sum(tsize * (1.0 if ord(c) > 127 else 0.62) for c in title) + 22, y + h / 2, sub, size=13, color=INK2, anchor="start")
        elif layout == "stack":
            mid = cx + (w - tw) / 2
            self.icon(icon, mid - 14, y + 26, size=28, color=color)
            self.text(mid, y + 82, title, size=tsize, weight=700)
            if sub:
                self.add(f'<rect x="{mid - 62}" y="{y + 106}" width="124" height="24" rx="12" fill="#fff" stroke="{color}" stroke-opacity=".45"/>')
                self.text(mid, y + 118, sub, size=11, color=color)
        else:
            ix = cx + 22
            if icon:
                self.icon(icon, ix, y + h / 2 - 15, size=30, color=color)
            tx = ix + 48
            if sub:
                self.text(tx, y + h / 2 - 11, title, size=tsize, weight=700, anchor="start")
                self.text(tx, y + h / 2 + 13, sub, size=12.5, color=INK2, anchor="start")
            else:
                self.text(tx, y + h / 2, title, size=tsize, weight=700, anchor="start")

    def zone(self, x, y, w, h, tab, color, label, tw=30, ty=None):
        r = 14
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" fill-opacity=".045" stroke="{color}" stroke-opacity=".55" stroke-width="1.4"/>')
        self.add(f'<path d="{self.tabpath(x, y, tw, h, r)}" fill="{color}"/>')
        self.tabtext(x + tw / 2, ty or y + h / 2, tab, size=12)
        if label:
            self.text(x + tw + 16, y + 20, label, size=11, color=color, anchor="start", font=MONO, ls=1.2, weight=600)

    def frame(self, x, y, w, h, label):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="#b8c0c8" stroke-dasharray="4 4"/>')
        self.text(x + 18, y + 20, label, size=11, color=SLATE, anchor="start", font=MONO, ls=1.2, weight=600)

    def card(self, x, y, w, h, label, icon=None, color=SLATE, size=13, weight=500, stroke=LINEC):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{stroke}" stroke-width="1.3"/>')
        if icon and h >= 60:
            self.icon(icon, x + w / 2 - 10, y + 10, size=20, color=color)
            self.text(x + w / 2, y + h / 2 + 12, label, size=size, weight=weight)
        elif icon:
            n = len(label) * size * (0.62 if label.isascii() else 1.0)
            gx = x + w / 2 - (n + 28) / 2
            self.icon(icon, gx, y + h / 2 - 10, size=20, color=color)
            self.text(gx + 28, y + h / 2, label, size=size, weight=weight, anchor="start")
        else:
            self.text(x + w / 2, y + h / 2, label, size=size, weight=weight)

    def flow(self, pts, color, sw=2, end=True, start=False, slow=False, r=14):
        self.colors.add(color)
        k = color.lstrip("#")
        me = f' marker-end="url(#e{k})"' if end else ""
        ms = f' marker-start="url(#e{k})"' if start else ""
        d = rpath(pts, r)
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity=".18" stroke-width="{sw + 3}" stroke-linecap="round"/>')
        cls = "fl slow" if slow else "fl"
        self.add(f'<path class="{cls}" d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{me}{ms}/>')

    def num(self, x, y, n, color):
        self.add(f'<circle class="pulse" cx="{x}" cy="{y}" r="17" fill="{color}" fill-opacity=".18"/>')
        self.add(f'<circle cx="{x}" cy="{y}" r="12" fill="{color}" stroke="#fff" stroke-width="2.5"/>')
        self.text(x, y + 0.5, str(n), size=12, color="#fff", weight=700)

    def svg(self):
        marks = "".join(
            f'<marker id="e{c.lstrip("#")}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" '
            f'orient="auto-start-reverse"><path d="M1,1 L9,5 L1,9 z" fill="{c}"/></marker>' for c in sorted(self.colors))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
                f'{CSS}<defs>{marks}</defs><rect width="{W}" height="{H}" fill="#fff"/>' + "".join(self.parts) + "</svg>\n")


def person(s, x, y, label, color=SLATE):
    s.add(f'<circle cx="{x}" cy="{y}" r="8" fill="none" stroke="{color}" stroke-width="1.8"/>'
          f'<path d="M{x - 14},{y + 28} V{y + 22} Q{x - 14},{y + 12} {x},{y + 12} Q{x + 14},{y + 12} {x + 14},{y + 22} V{y + 28}" '
          f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>')
    s.text(x, y + 46 + label.count("\n") * 8, label, size=13, weight=500)


def cylinder(s, x, y, w, h, label, c=TEAL):
    ry = 10
    s.add(f'<path d="M{x},{y + ry} V{y + h - ry} A{w / 2},{ry} 0 0 0 {x + w},{y + h - ry} V{y + ry}" fill="#fff" stroke="{c}" stroke-width="1.6"/>'
          f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="{c}" fill-opacity=".15" stroke="{c}" stroke-width="1.6"/>')
    s.text(x + w / 2, y + h / 2 + 8, label, size=13, weight=500)


def draw(t):
    s = Flow()
    s.colors = set()
    tb = TABS["en" if t["zS"].isascii() else "zh"]
    s.text(40, 40, t["title"], size=13, color=NAVY, anchor="start", font=MONO, ls=1.8, weight=700)
    s.text(W - 40, 40, t["year"], size=12, color=SLATE, anchor="end", font=MONO, ls=1.6)

    # A · customer sites
    s.zone(40, 74, 1520, 166, tb["in"], SLATE, t["zS"])
    whs = (("wa", 260), ("wb", 450), ("wn", 700))
    for k, x in whs:
        s.add(f'<rect x="{x}" y="92" width="170" height="134" rx="10" fill="#fff" stroke="{LINEC}" stroke-width="1.3"/>')
        s.icon("warehouse", x + 14, 102, size=18, color=SLATE)
        s.text(x + 40, 111, t[k], size=13, weight=600, anchor="start")
        s.card(x + 14, 132, 142, 36, t["erp"], size=13, weight=400)
        s.card(x + 14, 176, 142, 36, t["wms"], size=13, weight=400)
    s.text(660, 160, "· · ·", size=20, color=SLATE)
    person(s, 1270, 112, t["cust"])
    person(s, 1440, 112, t["field"])

    # BPMN
    s.block(240, 262, 1320, 50, tb["proc"], BLUE, t["bpmn"], t["bpmn_s"], icon="process", layout="inline", tw=30, tsize=16)
    for _, x in whs:
        s.flow([(x + 85, 228), (x + 85, 260)], BLUE, start=True)
    s.num(915, 287, 1, BLUE)

    # B · apps & IoT
    s.frame(40, 336, 180, 434, t["zL"])
    s.card(58, 372, 144, 78, t["capps"], icon="phone")
    s.card(58, 492, 144, 78, t["ciot"], icon="gear")
    s.card(58, 632, 144, 84, t["iot"], icon="camera", color=BLUE, stroke=BLUE)

    # C · backbone
    s.frame(240, 336, 1320, 434, t["zB"])
    for x in (400, 510, 620):
        s.card(x, 362, 100, 40, t["adapter"], size=13, stroke=BLUE)
        s.flow([(x + 50, 314), (x + 50, 360)], BLUE)
        s.flow([(x + 50, 404), (x + 50, 430)], NAVY, sw=1.6, slow=True)
    s.block(270, 432, 430, 96, tb["int"], NAVY, t["found"], t["found_s"], icon="layers")
    s.block(270, 596, 430, 110, tb["disp"], GREEN, t["wcs"], t["wcs_s"], icon="route")
    s.flow([(485, 530), (485, 594)], NAVY, sw=1.8, start=True, slow=True)
    s.flow([(204, 411), (236, 411), (236, 470), (268, 470)], SLATE, sw=1.6, slow=True, r=10)
    s.flow([(204, 531), (240, 531), (240, 632), (268, 632)], SLATE, sw=1.6, slow=True, r=10)
    s.flow([(204, 674), (268, 674)], BLUE, sw=1.8)
    s.card(780, 362, 200, 54, t["conf"], icon="gear", color=NAVY, size=14)
    s.block(780, 450, 200, 150, tb["dec"], NAVY, t["core"], t["logic"], icon="cpu", layout="stack", tw=28, tsize=14)
    s.flow([(702, 455), (740, 455), (740, 389), (778, 389)], NAVY, sw=1.6, slow=True, r=10)
    s.text(748, 432, t["l_conf"], size=11, color=SLATE, anchor="start", font=MONO)
    s.flow([(702, 500), (740, 500), (740, 540), (778, 540)], NAVY, sw=1.6, slow=True, r=10)
    s.text(788, 618, t["l_core"], size=11, color=SLATE, anchor="start", font=MONO)

    # application tier
    s.zone(1022, 346, 326, 380, tb["mon"], PURPLE, None, ty=568)
    for (k, ks, ic), y in ((("csp", "csp_s", "coin"), 360), (("asp", "asp_s", "cube"), 470), (("fsp", "fsp_s", "bank"), 580)):
        s.add(f'<rect x="1066" y="{y}" width="268" height="86" rx="10" fill="#fff" stroke="{PURPLE}" stroke-opacity=".6" stroke-width="1.4"/>')
        s.icon(ic, 1082, y + 28, size=30, color=PURPLE)
        s.text(1126, y + 32, t[k], size=18, weight=700, anchor="start", color=PURPLE)
        s.text(1126, y + 58, t[ks], size=12.5, color=INK2, anchor="start")
        s.flow([(982, 525), (1010, 525), (1010, y + 43), (1064, y + 43)], PURPLE, r=12)
    s.text(1200, 710, t["tier"], size=11, color=PURPLE, font=MONO, ls=1.4, weight=600)
    s.num(1010, 440, 4, PURPLE)
    person(s, 1462, 466, t["ops"])
    person(s, 1462, 586, t["fund"])
    s.flow([(1440, 486), (1336, 486)], SLATE, sw=1.6, slow=True)
    s.flow([(1440, 606), (1336, 606)], SLATE, sw=1.6, slow=True)
    s.flow([(1440, 230), (1440, 330), (1200, 330), (1200, 358)], SLATE, sw=1.6, slow=True)
    s.add(f'<rect x="1394" y="319" width="92" height="22" rx="11" fill="#fff" stroke="{LINEC}"/>')
    s.text(1440, 330, t["app"], size=11, color=SLATE)

    # D · vendor RCS
    s.zone(240, 800, 660, 190, tb["exe"], ORANGE, t["zR"])
    for i, k in enumerate(("haiq", "libiao", "gs")):
        x = 292 + i * 200
        s.card(x, 834, 170, 54, t[k], icon="robot", color=ORANGE, size=15, weight=700, stroke=ORANGE)
        s.flow([(485, 708), (x + 85, 832)], ORANGE)
        s.add(f'<line x1="{x + 85}" y1="890" x2="{x + 85}" y2="920" stroke="{ORANGE}" stroke-opacity=".5" stroke-dasharray="2 3"/>')
        s.add(f'<rect x="{x + 30}" y="920" width="110" height="32" rx="16" fill="{ORANGE}" fill-opacity=".1"/>')
        s.text(x + 85, 936, f'{t["robots"]} × n', size=12, color=ORANGE, weight=600)
    s.num(430, 770, 2, ORANGE)

    # E · data lake
    s.zone(930, 800, 630, 190, tb["mem"], TEAL, t["zD"])
    s.card(972, 834, 112, 54, t["sim"], icon="sim", color=TEAL, size=13)
    s.card(972, 900, 112, 54, t["ai"], icon="spark", color=TEAL, size=13)
    cylinder(s, 1104, 836, 128, 118, t["dlo"])
    cylinder(s, 1252, 836, 128, 118, t["dlr"])
    s.card(1400, 834, 140, 120, t["viz"], icon="chart", color=TEAL, size=14, weight=600, stroke=TEAL)
    s.flow([(1086, 861), (1102, 872)], TEAL, sw=1.6)
    s.flow([(1382, 895), (1398, 895)], TEAL, sw=1.6)
    s.flow([(702, 650), (760, 650), (760, 780), (1070, 780), (1070, 832)], TEAL)
    s.num(880, 780, 3, TEAL)

    # backend platform
    s.block(240, 1012, 1320, 58, tb["ops"], ORANGE, t["back"], t["back_s"], icon="server", layout="inline", tw=30, tsize=16)
    s.flow([(1316, 1010), (1316, 958)], TEAL, sw=1.6, slow=True)
    return s.svg()


def main():
    import build_backbone_diagram as bb
    bb.W, bb.H = W, H
    OUT.mkdir(exist_ok=True)
    for lang, name in (("en", "architecture.svg"), ("zh", "architecture-zh.svg")):
        (OUT / name).write_text(draw(L[lang]), encoding="utf-8")
        print("wrote", OUT / name)


if __name__ == "__main__":
    main()
