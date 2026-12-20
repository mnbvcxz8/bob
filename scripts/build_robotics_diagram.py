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


BG = "#fbfbfd"
CARD = "#ffffff"
LINE = "#e3e3e8"
GRAY, BLUE, INDIGO, ORANGE, TEAL = "#8e8e93", "#0071e3", "#5e5ce6", "#e8890c", "#0f9bb3"


class Pretty(Svg):
    """Card style: soft shadows, tinted zones, one colour per zone."""

    def card(self, x, y, w, h, r=12, fill=CARD, stroke=LINE, sw=1, shadow=True, tint=None, op=0.07):
        f = ' filter="url(#sh)"' if shadow else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{f}/>')
        if tint:
            self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{tint}" fill-opacity="{op}" stroke="none"/>')

    def node(self, x, y, w, h, label, sub=None, color=None, size=15, weight=500, strong=False):
        if strong:
            self.card(x, y, w, h, r=14, stroke=color, sw=1.6, tint=color, op=0.06)
        else:
            self.card(x, y, w, h, stroke=LINE if not color else color, sw=1 if not color else 1.2, tint=color, op=0.05 if color else 0)
        tc = INK if not (color and not strong) else color
        if sub:
            n = sub.count("\n") + 1
            self.text(x + w / 2, y + h / 2 - 9 * n, label, size=size, weight=600 if strong else weight, color=tc)
            self.text(x + w / 2, y + h / 2 + 12 + 7 * (n - 1), sub, size=12, color=MUTE)
        else:
            self.text(x + w / 2, y + h / 2, label, size=size, weight=600 if strong else weight, color=tc)

    def area(self, x, y, w, h, label, color):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{color}" fill-opacity="0.035" stroke="{color}" stroke-opacity="0.28" stroke-width="1.2"/>')
        self.add(f'<circle cx="{x + 24}" cy="{y + 24}" r="4" fill="{color}"/>')
        self.text(x + 36, y + 24.5, label, size=11.5, color=color, anchor="start", font=MONO, ls=1.6, weight=600)

    def flow(self, pts, color, sw=1.8, end=True, start=False, dash=None):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        mk = color.lstrip("#")
        me = f' marker-end="url(#e{mk})"' if end else ""
        ms = f' marker-start="url(#s{mk})"' if start else ""
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{me}{ms}{ds}/>')

    def num(self, x, y, n, color):
        self.add(f'<circle cx="{x}" cy="{y}" r="14" fill="{color}" stroke="#fff" stroke-width="3"/>')
        self.text(x, y + 0.5, str(n), size=13, color="#fff", weight=700)

    def svg(self):
        marks = "".join(
            f'<marker id="{k}{c.lstrip("#")}" viewBox="0 0 10 10" refX="{8 if k == "e" else 2}" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
            f'<path d="M1,1 L9,5 L1,9 z" fill="{c}"/></marker>'
            for k in ("e", "s") for c in (GRAY, BLUE, INDIGO, ORANGE, TEAL, "#c7c7cc")
        )
        sh = ('<filter id="sh" x="-10%" y="-10%" width="120%" height="140%">'
              '<feDropShadow dx="0" dy="1.5" stdDeviation="2.5" flood-color="#1d1d1f" flood-opacity="0.08"/></filter>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
                f'<defs>{marks}{sh}</defs><rect width="{W}" height="{H}" fill="{BG}"/>' + "".join(self.parts) + "</svg>\n")


def person(s, x, y, label, color=GRAY):
    s.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{color}" fill-opacity=".9"/>')
    s.add(f'<path d="M{x - 16},{y + 31} Q{x - 16},{y + 13} {x},{y + 13} Q{x + 16},{y + 13} {x + 16},{y + 31} z" fill="{color}" fill-opacity=".9"/>')
    s.text(x, y + 52 + label.count("\n") * 8, label, size=13, weight=500)


def warehouse(s, x, y, color=GRAY):
    s.add(f'<path d="M{x},{y + 9} L{x + 10},{y} L{x + 20},{y + 9} L{x + 20},{y + 20} L{x},{y + 20} z" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"/>'
          f'<rect x="{x + 6}" y="{y + 12}" width="8" height="8" fill="{color}" fill-opacity=".5"/>')


def amr(s, x, y, c=ORANGE):
    s.add(f'<rect x="{x}" y="{y}" width="34" height="16" rx="5" fill="{c}" fill-opacity=".9"/>'
          f'<rect x="{x + 6}" y="{y - 8}" width="22" height="9" rx="3" fill="{c}" fill-opacity=".45"/>'
          f'<circle cx="{x + 8}" cy="{y + 18}" r="3.5" fill="{INK2}"/><circle cx="{x + 26}" cy="{y + 18}" r="3.5" fill="{INK2}"/>')


def arm(s, x, y, c=ORANGE):
    s.add(f'<rect x="{x}" y="{y + 18}" width="24" height="7" rx="2" fill="{INK2}"/>'
          f'<path d="M{x + 12},{y + 18} L{x + 8},{y + 4} L{x + 26},{y - 4}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<circle cx="{x + 8}" cy="{y + 4}" r="3.5" fill="#fff" stroke="{c}" stroke-width="2"/>'
          f'<path d="M{x + 26},{y - 4} l6,-5 M{x + 26},{y - 4} l7,3" stroke="{INK2}" stroke-width="2" stroke-linecap="round"/>')


def cylinder(s, x, y, w, h, label, c=TEAL):
    ry = 11
    s.add(f'<path d="M{x},{y + ry} L{x},{y + h - ry} A{w / 2},{ry} 0 0 0 {x + w},{y + h - ry} L{x + w},{y + ry}" fill="{CARD}" stroke="{c}" stroke-opacity=".6" stroke-width="1.2" filter="url(#sh)"/>'
          f'<path d="M{x},{y + ry} L{x},{y + h - ry} A{w / 2},{ry} 0 0 0 {x + w},{y + h - ry} L{x + w},{y + ry}" fill="{c}" fill-opacity=".06"/>'
          f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="#fff" stroke="{c}" stroke-opacity=".6" stroke-width="1.2"/>')
    s.text(x + w / 2, y + h / 2 + 8, label, size=13, weight=500)


def draw(t):
    s = Pretty()
    s.text(40, 46, t["title"], size=13, color=INK, anchor="start", font=MONO, ls=2, weight=700)
    s.text(W - 40, 46, t["year"], size=13, color=MUTE, anchor="end", font=MONO, ls=2)

    # ── customer sites ──
    s.area(40, 80, 1520, 160, t["zS"], GRAY)
    whs = (("wa", 260), ("wb", 450), ("wn", 700))
    for k, x in whs:
        s.card(x, 98, 170, 128, r=14)
        warehouse(s, x + 16, 106)
        s.text(x + 44, 117, t[k], size=13, color=INK2, anchor="start", weight=500)
        s.node(x + 16, 138, 138, 34, t["erp"], size=13, weight=400)
        s.node(x + 16, 180, 138, 34, t["wms"], size=13, weight=400)
    s.text(660, 162, "· · ·", size=20, color=MUTE)
    s.card(1180, 98, 360, 128, r=14)
    person(s, 1270, 118, t["cust"])
    person(s, 1440, 118, t["field"])

    # ── BPMN ──
    s.card(240, 262, 1320, 50, r=14, stroke=BLUE, sw=1.2, tint=BLUE, op=0.05)
    s.text(270, 287, t["bpmn"], size=15, weight=700, anchor="start", color=BLUE)
    s.text(340, 287, t["bpmn_s"], size=13, color=INK2, anchor="start")
    for _, x in whs:
        s.flow([(x + 85, 226), (x + 85, 260)], BLUE, start=True)
    s.num(915, 287, 1, BLUE)

    # ── customer apps & IoT ──
    s.area(40, 330, 180, 440, t["zL"], GRAY)
    s.node(58, 380, 144, 70, t["capps"], size=13)
    s.node(58, 500, 144, 70, t["ciot"], size=13)
    s.node(58, 640, 144, 76, t["iot"], size=13, color=BLUE)

    # ── backbone ──
    s.area(240, 330, 1320, 440, t["zB"], BLUE)
    for x in (400, 510, 620):
        s.node(x, 362, 100, 40, t["adapter"], size=13, weight=500)
        s.flow([(x + 50, 312), (x + 50, 360)], BLUE)
        s.flow([(x + 50, 402), (x + 50, 430)], "#c7c7cc")
    s.node(270, 432, 430, 96, t["found"], t["found_s"], color=BLUE, size=17, strong=True)
    s.node(270, 596, 430, 110, t["wcs"], t["wcs_s"], color=BLUE, size=17, strong=True)
    s.flow([(485, 530), (485, 594)], "#c7c7cc", start=True)
    s.flow([(202, 415), (236, 415), (236, 470), (268, 470)], GRAY)
    s.flow([(202, 535), (236, 535), (236, 632), (268, 632)], GRAY)
    s.flow([(202, 678), (268, 678)], BLUE)
    s.node(780, 362, 200, 54, t["conf"], size=14)
    s.card(780, 450, 200, 150, r=14, stroke=BLUE, sw=1.6, tint=BLUE, op=0.06)
    s.text(880, 528, t["core"], size=14, weight=600)
    s.card(818, 464, 124, 26, r=13, shadow=False)
    s.text(880, 477, t["logic"], size=11, color=MUTE)
    s.flow([(702, 455), (740, 455), (740, 389), (778, 389)], "#c7c7cc")
    s.text(748, 420, t["l_conf"], size=11, color=MUTE, anchor="start")
    s.flow([(702, 500), (740, 500), (740, 540), (778, 540)], "#c7c7cc")
    s.text(784, 616, t["l_core"], size=11, color=MUTE, anchor="start")
    # application tier
    s.add(f'<rect x="1022" y="346" width="326" height="370" rx="18" fill="{INDIGO}" fill-opacity=".04" stroke="{INDIGO}" stroke-opacity=".25" stroke-dasharray="5 5"/>')
    for (k, ks), y in ((("csp", "csp_s"), 360), (("asp", "asp_s"), 470), (("fsp", "fsp_s"), 580)):
        s.node(1040, y, 290, 86, t[k], t[ks], color=INDIGO, size=18, strong=True)
        s.flow([(982, 525), (1010, 525), (1010, y + 43), (1038, y + 43)], INDIGO)
    s.text(1185, 698, t["tier"], size=11.5, color=INDIGO, font=MONO, ls=1.6, weight=700)
    s.num(1010, 440, 4, INDIGO)
    person(s, 1450, 470, t["ops"])
    person(s, 1450, 590, t["fund"])
    s.flow([(1418, 513), (1332, 513)], GRAY, dash="4 5")
    s.flow([(1418, 623), (1332, 623)], GRAY, dash="4 5")
    s.flow([(1440, 228), (1440, 338), (1185, 338), (1185, 358)], GRAY, dash="4 5")
    s.card(1392, 327, 96, 22, r=11, shadow=False)
    s.text(1440, 338, t["app"], size=11, color=MUTE)

    # ── vendor RCS ──
    s.area(240, 800, 660, 190, t["zR"], ORANGE)
    for i, k in enumerate(("haiq", "libiao", "gs")):
        x = 280 + i * 205
        s.node(x, 836, 170, 54, t[k], size=15, weight=600, color=ORANGE)
        s.flow([(485, 708), (x + 85, 834)], ORANGE)
        for j in (-1, 1):
            s.flow([(x + 85, 892), (x + 85 + j * 36, 922)], "#c7c7cc", end=False, dash="2 4", sw=1.4)
        if k == "gs":
            arm(s, x + 34, 938); arm(s, x + 104, 938)
        else:
            amr(s, x + 32, 940); amr(s, x + 104, 940)
    s.num(430, 770, 2, ORANGE)

    # ── data lake ──
    s.area(930, 800, 630, 190, t["zD"], TEAL)
    s.node(950, 836, 120, 54, t["sim"], size=14, color=TEAL)
    s.node(950, 900, 120, 54, t["ai"], size=14, color=TEAL)
    cylinder(s, 1100, 836, 130, 118, t["dlo"])
    cylinder(s, 1250, 836, 130, 118, t["dlr"])
    s.node(1400, 836, 140, 118, t["viz"], size=14, color=TEAL, strong=True)
    s.flow([(1072, 863), (1098, 880)], TEAL)
    s.flow([(1382, 895), (1398, 895)], TEAL)
    s.flow([(702, 650), (760, 650), (760, 780), (1050, 780), (1050, 834)], TEAL)
    s.num(880, 780, 3, TEAL)

    # ── backend platform ──
    s.card(240, 1010, 1320, 60, r=14)
    s.text(270, 1040, t["back"], size=15, weight=700, anchor="start")
    s.text(450, 1040, t["back_s"], size=13, color=MUTE, anchor="start")
    s.flow([(1315, 1008), (1315, 956)], TEAL, dash="4 5")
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
