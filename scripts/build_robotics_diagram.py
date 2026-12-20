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


PAPER = "#ffffff"
RULE = "#c9c9ce"
SOFT = "#6e6e73"


def tw(s, size):
    return sum(size * (1.0 if ord(c) > 127 else 0.62) for c in s)


class Ink(Svg):
    """Engineering-drawing style: line work, square corners, one accent."""

    def frame(self, x, y, w, h, label, idx):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{RULE}" stroke-width="1"/>')
        lab = f"{idx}  {label}"
        lw = tw(lab, 11) + 14
        self.add(f'<rect x="{x + 14}" y="{y - 8}" width="{lw:.0f}" height="16" fill="{PAPER}"/>')
        self.text(x + 21, y, lab, size=11, color=SOFT, anchor="start", font=MONO, ls=1.2)

    def node(self, x, y, w, h, label, sub=None, kind="plain", size=14):
        if kind == "dark":
            self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{INK}"/>')
            lc, sc, wt = "#ffffff", "#a1a1a6", 600
        else:
            sw = 1.6 if kind == "key" else 1
            st = INK if kind == "key" else INK2
            self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PAPER}" stroke="{st}" stroke-width="{sw}"/>')
            lc, sc, wt = INK, SOFT, 600 if kind == "key" else 400
        if sub:
            n = sub.count("\n") + 1
            self.text(x + w / 2, y + h / 2 - 9 * n, label, size=size, weight=wt, color=lc)
            self.text(x + w / 2, y + h / 2 + 11 + 7 * (n - 1), sub, size=11.5, color=sc, font=MONO)
        else:
            self.text(x + w / 2, y + h / 2, label, size=size, weight=wt, color=lc)

    def flow(self, pts, color=INK2, sw=1, end=True, start=False, dash=None):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        k = "a" if color == ACCENT else "k"
        me = f' marker-end="url(#{k}e)"' if end else ""
        ms = f' marker-start="url(#{k}e)"' if start else ""
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{me}{ms}{ds}/>')

    def num(self, x, y, n):
        self.add(f'<rect x="{x - 11}" y="{y - 11}" width="22" height="22" fill="{ACCENT}"/>')
        self.text(x, y + 0.5, str(n), size=12, color="#fff", weight=700, font=MONO)

    def svg(self):
        def mk(i, c):
            return (f'<marker id="{i}" viewBox="0 0 8 8" refX="8" refY="4" markerWidth="7" markerHeight="7" '
                    f'orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill="{c}"/></marker>')
        defs = mk("ke", INK2) + mk("ae", ACCENT)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
                f'<defs>{defs}</defs><rect width="{W}" height="{H}" fill="{PAPER}"/>' + "".join(self.parts) + "</svg>\n")


def person(s, x, y, label):
    s.add(f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="{INK2}" stroke-width="1.2"/>'
          f'<path d="M{x - 13},{y + 26} L{x - 13},{y + 20} Q{x - 13},{y + 11} {x},{y + 11} Q{x + 13},{y + 11} {x + 13},{y + 20} L{x + 13},{y + 26}" '
          f'fill="none" stroke="{INK2}" stroke-width="1.2"/>')
    s.text(x, y + 46 + label.count("\n") * 8, label, size=13)


def cylinder(s, x, y, w, h, label):
    ry = 9
    s.add(f'<path d="M{x},{y + ry} L{x},{y + h - ry} A{w / 2},{ry} 0 0 0 {x + w},{y + h - ry} L{x + w},{y + ry}" fill="{PAPER}" stroke="{INK2}" stroke-width="1"/>'
          f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="{PAPER}" stroke="{INK2}" stroke-width="1"/>')
    s.text(x + w / 2, y + h / 2 + 6, label, size=13)


def draw(t):
    s = Ink()
    s.text(40, 42, t["title"], size=12, color=INK, anchor="start", font=MONO, ls=1.6, weight=700)
    s.text(W - 40, 42, t["year"], size=12, color=SOFT, anchor="end", font=MONO, ls=1.6)
    s.add(f'<line x1="40" y1="60" x2="{W - 40}" y2="60" stroke="{INK}" stroke-width="1.2"/>')

    # A · customer sites
    s.frame(40, 84, 1520, 156, t["zS"], "A")
    whs = (("wa", 260), ("wb", 450), ("wn", 700))
    for k, x in whs:
        s.add(f'<rect x="{x}" y="100" width="170" height="124" fill="none" stroke="{INK2}" stroke-width="1"/>')
        s.text(x + 14, 117, t[k], size=12, color=SOFT, anchor="start", font=MONO)
        s.node(x + 14, 134, 142, 36, t["erp"], size=13)
        s.node(x + 14, 178, 142, 36, t["wms"], size=13)
    s.text(660, 162, "· · ·", size=18, color=SOFT)
    person(s, 1270, 118, t["cust"])
    person(s, 1440, 118, t["field"])

    # BPMN
    s.add(f'<rect x="240" y="262" width="1320" height="50" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>')
    s.text(264, 287, t["bpmn"], size=15, weight=700, anchor="start")
    s.text(334, 287, t["bpmn_s"], size=13, color=SOFT, anchor="start")
    for _, x in whs:
        s.flow([(x + 85, 224), (x + 85, 262)], ACCENT, sw=1.4, start=True)
    s.num(915, 287, 1)

    # B · customer apps & IoT
    s.frame(40, 336, 180, 434, t["zL"], "B")
    s.node(58, 380, 144, 70, t["capps"], size=13)
    s.node(58, 500, 144, 70, t["ciot"], size=13)
    s.node(58, 640, 144, 76, t["iot"], size=13)

    # C · backbone
    s.frame(240, 336, 1320, 434, t["zB"], "C")
    for x in (400, 510, 620):
        s.node(x, 362, 100, 40, t["adapter"], size=13)
        s.flow([(x + 50, 312), (x + 50, 362)], ACCENT, sw=1.4)
        s.flow([(x + 50, 402), (x + 50, 432)])
    s.node(270, 432, 430, 96, t["found"], t["found_s"], kind="dark", size=17)
    s.node(270, 596, 430, 110, t["wcs"], t["wcs_s"], kind="dark", size=17)
    s.flow([(485, 528), (485, 596)], start=True)
    s.flow([(202, 415), (236, 415), (236, 470), (270, 470)])
    s.flow([(202, 535), (236, 535), (236, 632), (270, 632)])
    s.flow([(202, 678), (270, 678)])
    s.node(780, 362, 200, 54, t["conf"], size=14)
    s.node(780, 450, 200, 150, t["core"], kind="dark", size=14)
    s.add(f'<rect x="818" y="466" width="124" height="24" fill="none" stroke="#5a5a5f" stroke-width="1"/>')
    s.text(880, 478, t["logic"], size=11, color="#a1a1a6", font=MONO)
    s.flow([(700, 455), (740, 455), (740, 389), (780, 389)])
    s.text(748, 432, t["l_conf"], size=11, color=SOFT, anchor="start", font=MONO)
    s.flow([(700, 500), (740, 500), (740, 540), (780, 540)])
    s.text(784, 616, t["l_core"], size=11, color=SOFT, anchor="start", font=MONO)
    # application tier
    s.add(f'<rect x="1022" y="346" width="326" height="372" fill="none" stroke="{RULE}" stroke-dasharray="3 4"/>')
    for (k, ks), y in ((("csp", "csp_s"), 360), (("asp", "asp_s"), 470), (("fsp", "fsp_s"), 580)):
        s.node(1040, y, 290, 86, t[k], t[ks], kind="key", size=18)
        s.flow([(980, 525), (1010, 525), (1010, y + 43), (1040, y + 43)], ACCENT, sw=1.4)
    s.text(1185, 700, t["tier"], size=11, color=SOFT, font=MONO, ls=1.4)
    s.num(1010, 440, 4)
    person(s, 1462, 468, t["ops"])
    person(s, 1462, 588, t["fund"])
    s.flow([(1440, 486), (1330, 486)], dash="3 4")
    s.flow([(1440, 606), (1330, 606)], dash="3 4")
    s.flow([(1440, 228), (1440, 338), (1185, 338), (1185, 360)], dash="3 4")
    s.add(f'<rect x="1396" y="327" width="88" height="22" fill="{PAPER}" stroke="{RULE}"/>')
    s.text(1440, 338, t["app"], size=11, color=SOFT, font=MONO)

    # D · vendor RCS
    s.frame(240, 806, 660, 184, t["zR"], "D")
    for i, k in enumerate(("haiq", "libiao", "gs")):
        x = 280 + i * 205
        s.node(x, 838, 170, 54, t[k], kind="key", size=15)
        s.flow([(485, 706), (x + 85, 838)], ACCENT, sw=1.4)
        s.flow([(x + 85, 892), (x + 85, 924)], end=False, dash="2 3")
        s.add(f'<rect x="{x + 30}" y="924" width="110" height="34" fill="none" stroke="{INK2}" stroke-dasharray="3 3"/>')
        s.text(x + 85, 941, f'{t["robots"]} × n', size=12, color=SOFT, font=MONO)
    s.num(430, 770, 2)

    # E · data lake
    s.frame(930, 806, 630, 184, t["zD"], "E")
    s.node(950, 838, 120, 54, t["sim"], size=14)
    s.node(950, 902, 120, 54, t["ai"], size=14)
    cylinder(s, 1100, 838, 130, 118, t["dlo"])
    cylinder(s, 1250, 838, 130, 118, t["dlr"])
    s.node(1400, 838, 140, 118, t["viz"], kind="key", size=14)
    s.flow([(1070, 865), (1100, 880)])
    s.flow([(1380, 897), (1400, 897)])
    s.flow([(700, 650), (760, 650), (760, 780), (1050, 780), (1050, 838)], ACCENT, sw=1.4)
    s.num(880, 780, 3)

    # backend platform
    s.add(f'<rect x="240" y="1012" width="1320" height="58" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>')
    s.text(264, 1041, t["back"], size=15, weight=700, anchor="start")
    s.text(450, 1041, t["back_s"], size=13, color=SOFT, anchor="start", font=MONO)
    s.flow([(1315, 1012), (1315, 956)], dash="3 4")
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
