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


def cylinder(s, x, y, w, h, label):
    ry = 12
    s.add(f'<path d="M{x},{y + ry} L{x},{y + h - ry} A{w / 2},{ry} 0 0 0 {x + w},{y + h - ry} L{x + w},{y + ry}" '
          f'fill="{FILL}" stroke="{HAIR}" stroke-width="1.2"/>')
    s.add(f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="{FILL2}" stroke="{HAIR}" stroke-width="1.2"/>')
    s.text(x + w / 2, y + h / 2 + 8, label, size=13)


def person(s, x, y, label, sub=None):
    s.add(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{INK2}" stroke-width="1.6"/>')
    s.add(f'<path d="M{x - 15},{y + 30} Q{x - 15},{y + 13} {x},{y + 13} Q{x + 15},{y + 13} {x + 15},{y + 30}" fill="none" stroke="{INK2}" stroke-width="1.6"/>')
    s.text(x, y + 52, label, size=13, weight=500)
    if sub:
        s.text(x, y + 72 + (label.count("\n") * 8), sub, size=11, color=MUTE)


def draw(t):
    s = Svg()
    s.text(40, 46, t["title"], size=13, color=INK, anchor="start", font=MONO, ls=2, weight=600)
    s.text(W - 40, 46, t["year"], size=13, color=MUTE, anchor="end", font=MONO, ls=2)

    # ── customer sites ──
    s.zone(40, 80, 1520, 160, t["zS"])
    whs = (("wa", 260), ("wb", 450), ("wn", 700))
    for k, x in whs:
        s.rect(x, 100, 170, 124, fill=FILL, r=12)
        s.text(x + 85, 120, t[k], size=13, color=MUTE)
        s.box(x + 20, 138, 130, 34, t["erp"], size=13, weight=400)
        s.box(x + 20, 180, 130, 34, t["wms"], size=13, weight=400)
    s.text(660, 162, "· · ·", size=18, color=MUTE)
    s.rect(1180, 100, 360, 124, fill=FILL, r=12)
    person(s, 1270, 120, t["cust"])
    person(s, 1440, 120, t["field"])

    # ── BPMN ──
    s.rect(240, 262, 1320, 50, fill=FILL, stroke=INK2, r=12, sw=1.4)
    s.text(300, 287, t["bpmn"], size=15, weight=600, anchor="start")
    s.text(372, 287, t["bpmn_s"], size=13, color=MUTE, anchor="start")
    for _, x in whs:
        s.line([(x + 85, 224), (x + 85, 260)], color=ACCENT, sw=1.6, arrow_start=True)
    s.badge(915, 287, 1)

    # ── customer apps & IoT (left) ──
    s.zone(40, 330, 180, 440, t["zL"])
    s.box(58, 380, 144, 70, t["capps"], size=13)
    s.box(58, 500, 144, 70, t["ciot"], size=13)
    s.box(58, 640, 144, 76, t["iot"], size=13, fill="#eaf2fd", stroke=ACCENT, color=ACCENT)

    # ── backbone ──
    s.zone(240, 330, 1320, 440, t["zB"])
    for i, x in enumerate((400, 510, 620)):
        s.box(x, 362, 100, 40, t["adapter"], size=13, weight=500)
        s.line([(x + 50, 312), (x + 50, 360)], color=ACCENT, sw=1.6)
        s.line([(x + 50, 402), (x + 50, 430)])
    s.box(270, 432, 430, 96, t["found"], t["found_s"], size=17, fill=FILL, stroke=INK2)
    s.box(270, 596, 430, 110, t["wcs"], t["wcs_s"], size=17, fill=FILL, stroke=INK2)
    s.line([(485, 530), (485, 594)], arrow_start=True)
    s.line([(202, 415), (268, 470)])
    s.line([(202, 535), (268, 630)])
    s.line([(202, 678), (268, 670)], color=ACCENT, sw=1.6)
    # configurator and core service
    s.box(780, 362, 200, 54, t["conf"], size=14)
    s.rect(780, 450, 200, 150, fill=FILL, stroke=INK2, r=12, sw=1.4)
    s.text(880, 525, t["core"], size=14, weight=500)
    s.rect(818, 462, 124, 26, fill=FILL2, r=13)
    s.text(880, 475, t["logic"], size=11, color=MUTE)
    s.line([(700, 455), (778, 389)])
    s.text(750, 432, t["l_conf"], size=11, color=MUTE, anchor="middle", rotate=-40)
    s.line([(700, 500), (778, 540)])
    s.text(722, 530, t["l_core"], size=11, color=MUTE, anchor="middle", rotate=27)
    # application tier
    for (k, ks), y in ((("csp", "csp_s"), 360), (("asp", "asp_s"), 470), (("fsp", "fsp_s"), 580)):
        s.box(1040, y, 290, 86, t[k], t[ks], size=17, fill="#eaf2fd", stroke=ACCENT, color=ACCENT)
        s.line([(982, 525), (1010, 525), (1010, y + 43), (1038, y + 43)], color=ACCENT, sw=1.6)
    s.text(1185, 700, t["tier"], size=12, color=ACCENT, font=MONO, ls=1.6, weight=600)
    s.badge(1010, 440, 4)
    person(s, 1450, 470, t["ops"])
    person(s, 1450, 590, t["fund"])
    s.line([(1415, 513), (1332, 513)], dash="5 4")
    s.line([(1415, 623), (1332, 623)], dash="5 4")
    s.line([(1440, 226), (1440, 340), (1185, 340), (1185, 358)], dash="5 4")
    s.rect(1394, 330, 92, 22, fill="#ffffff", stroke=HAIR, r=11)
    s.text(1440, 341, t["app"], size=11, color=MUTE)

    # ── vendor RCS and robots ──
    s.zone(240, 800, 660, 190, t["zR"])
    for i, k in enumerate(("haiq", "libiao", "gs")):
        x = 280 + i * 205
        s.box(x, 836, 170, 54, t[k], size=15, weight=500)
        s.line([(485, 708), (x + 85, 834)], color=ACCENT, sw=1.6)
        for j in (-1, 1):
            s.line([(x + 85, 890), (x + 85 + j * 34, 930)], dash="3 4", arrow_end=False)
        s.rect(x + 25, 930, 120, 30, fill=FILL, r=15)
        s.text(x + 85, 945, t["robots"] + " ×n", size=12, color=MUTE)
    s.badge(430, 770, 2)

    # ── data lake ──
    s.zone(930, 800, 630, 190, t["zD"])
    s.box(950, 836, 120, 54, t["sim"], size=14)
    s.box(950, 900, 120, 54, t["ai"], size=14)
    cylinder(s, 1100, 836, 130, 118, t["dlo"])
    cylinder(s, 1250, 836, 130, 118, t["dlr"])
    s.box(1400, 836, 140, 118, t["viz"], size=14, fill=FILL, stroke=INK2)
    s.line([(1070, 863), (1098, 880)])
    s.line([(1380, 895), (1398, 895)])
    s.line([(702, 650), (760, 650), (760, 780), (1050, 780), (1050, 834)], color=ACCENT, sw=1.6)
    s.badge(880, 780, 3)

    # ── backend platform ──
    s.rect(240, 1010, 1320, 60, fill=FILL, stroke=INK2, r=12, sw=1.4)
    s.text(270, 1040, t["back"], size=15, weight=600, anchor="start")
    s.text(450, 1040, t["back_s"], size=13, color=MUTE, anchor="start")
    s.line([(1315, 1008), (1315, 956)], dash="5 4")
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
