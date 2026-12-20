#!/usr/bin/env python3
"""Draw the vehicle backbone architecture (2019, redrawn 2026) as SVG, EN and ZH.

Writes Backbone/architecture.svg and Backbone/architecture-zh.svg next to the
site root. Rerun after editing labels or layout; PNG/WebP exports are made from
these SVGs (see scripts/render_backbone.mjs).
"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Backbone"

W, H = 1600, 1060
INK, INK2, MUTE, HAIR = "#1d1d1f", "#424245", "#86868b", "#d2d2d7"
FILL, FILL2 = "#f5f5f7", "#ffffff"
ACCENT = "#0071e3"

L = {
    "en": {
        "title": "VEHICLE BACKBONE · DIGITAL ARCHITECTURE",
        "year": "DRAWN 2019 · REDRAWN 2026",
        "zA": "IN THE VEHICLE", "zB": "CONNECTED SERVICES & CLOUD", "zC": "CUSTOMERS & PARTNERS",
        "zD": "PRODUCT, MANUFACTURING & ENTERPRISE",
        "domains": "DOMAINS", "pt": "Powertrain", "ch": "Chassis", "bat": "Battery", "body": "Body",
        "cc": "CENTRAL COMPUTING", "adas": "ADAS · FSD",
        "qnx": "QNX", "android": "Android / RTOS", "apps": "Applications", "svc": "Services / HAL",
        "hyp": "Hypervisor", "bsp": "BSP", "soc": "SoC", "eth": "Ethernet",
        "gw": "Smart\ngateway", "modem": "5G modem",
        "zonal": "Seat · Light · Audio · Camera", "zonal_s": "zonal I/O, centralised where possible",
        "hmi1": "Cluster", "hmi2": "Cockpit", "hmi3": "Maps & apps",
        "hub": "IOT HUB", "edge": "Cloud edge", "cmd": "Command ext.", "tel": "Telemetry ext.",
        "idv": "Identity · vehicle", "idu": "Identity · user (B2C)",
        "kafka": "Kafka streams", "anal": "Analytics store",
        "eco": "Ecosystem\n3rd-party · home", "chg": "Charging\nplatform",
        "capps": "Cloud applications", "capps_s": "eCommerce · charging\nnotification · partner",
        "tcs": "Telemetry & command services", "dp": "Data platform", "dp_s": "data lake · time-series DB",
        "ota": "F/SOTA", "diag": "Diagnostics", "base": "Cloud infrastructure services",
        "api": "API GATEWAY",
        "own": "OWNERS & SERVICE", "pax": "Passenger app", "tech": "Technician app", "plat": "Web platform",
        "eng": "ENGAGEMENT", "social": "Social · video · messaging", "cfa": "Customer-facing app",
        "ret": "RETAIL & SERVICE", "emp": "Employee", "pp": "Partner portal", "store": "Experience store",
        "dealer": "4S dealer", "svcst": "Service", "chst": "Charging",
        "concept": "Product concept", "concept_s": "feature / function\ninteraction · UX/UI",
        "rd": "R&D", "rd_s": "PLM · prototype",
        "mfg": "Digital factory", "mfg_s": "MES · robotics control",
        "ent": "Enterprise applications", "ent_s": "ERP · CRM · logistics",
        "staff": "Employees", "staff_s": "sales · service · ops",
        "iotedge": "IoT edge", "cache": "Cache · API",
        "f1": "signals up, commands & updates down", "f2": "one data platform",
        "f3": "one API for every channel", "f4": "same car, from design to service",
    },
    "zh": {
        "title": "汽车通用数字化架构",
        "year": "2019 设计 · 2026 重绘",
        "zA": "车端", "zB": "车联网服务与云平台", "zC": "用户与合作伙伴",
        "zD": "产品研发、数字化制造与企业应用",
        "domains": "域控制", "pt": "动力", "ch": "底盘", "bat": "电池", "body": "车身",
        "cc": "中央计算", "adas": "智驾 · FSD",
        "qnx": "QNX", "android": "Android / RTOS", "apps": "应用", "svc": "服务 / HAL",
        "hyp": "虚拟化 Hypervisor", "bsp": "BSP", "soc": "SoC", "eth": "以太网",
        "gw": "智能\n网关", "modem": "5G 模组",
        "zonal": "座椅 · 灯光 · 音响 · 摄像头", "zonal_s": "区域 I/O，尽量集中",
        "hmi1": "仪表", "hmi2": "座舱屏", "hmi3": "地图与应用",
        "hub": "IOT HUB", "edge": "云端边缘", "cmd": "指令扩展", "tel": "遥测扩展",
        "idv": "车辆身份", "idu": "用户身份（B2C）",
        "kafka": "Kafka 数据流", "anal": "分析库",
        "eco": "生态\n第三方 · 家居", "chg": "充电\n平台",
        "capps": "云端应用", "capps_s": "电商 · 充电\n通知 · 合作伙伴",
        "tcs": "遥测与指令服务", "dp": "数据平台", "dp_s": "数据湖 · 时序数据库",
        "ota": "F/SOTA", "diag": "远程诊断", "base": "云基础设施服务",
        "api": "API GATEWAY",
        "own": "车主与服务", "pax": "车主 App", "tech": "技师 App", "plat": "Web 平台",
        "eng": "用户运营", "social": "社交 · 视频 · 消息", "cfa": "用户端 App",
        "ret": "零售与服务", "emp": "员工", "pp": "合作伙伴门户", "store": "城市体验店",
        "dealer": "4S 店", "svcst": "售后", "chst": "充电站",
        "concept": "产品概念", "concept_s": "特性 / 功能\n交互 · UX/UI",
        "rd": "研发", "rd_s": "PLM · 样车",
        "mfg": "数字化工厂", "mfg_s": "MES · 机器人控制",
        "ent": "企业应用", "ent_s": "ERP · CRM · 物流",
        "staff": "员工", "staff_s": "销售 · 售后 · 运营",
        "iotedge": "IoT 边缘", "cache": "缓存 · API",
        "f1": "信号上云，指令与升级下车", "f2": "一个数据平台",
        "f3": "一套 API 服务所有渠道", "f4": "同一辆车，从设计到售后",
    },
}

FONT = '"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Noto Sans SC", sans-serif'
MONO = '"SF Mono", Menlo, ui-monospace, "PingFang SC", monospace'


class Svg:
    def __init__(self):
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill=FILL2, stroke=HAIR, r=10, dash=None, sw=1.2):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=15, color=INK, anchor="middle", weight=400, font=FONT, ls=0, rotate=None):
        lines = s.split("\n")
        lh = size * 1.25
        y0 = y - (len(lines) - 1) * lh / 2
        tr = f' transform="rotate({rotate} {x} {y})"' if rotate else ""
        for i, line in enumerate(lines):
            self.add(
                f'<text x="{x}" y="{y0 + i * lh:.1f}" font-family=\'{font}\' font-size="{size}" font-weight="{weight}" '
                f'fill="{color}" text-anchor="{anchor}" dominant-baseline="central" letter-spacing="{ls}"{tr}>{escape(line)}</text>'
            )

    def box(self, x, y, w, h, label, sub=None, fill=FILL2, stroke=HAIR, size=15, weight=500, dash=None, color=INK):
        self.rect(x, y, w, h, fill=fill, stroke=stroke, dash=dash)
        if sub:
            nsub = sub.count("\n") + 1
            self.text(x + w / 2, y + h / 2 - 9 * nsub, label, size=size, weight=weight, color=color)
            self.text(x + w / 2, y + h / 2 + 12 + 7 * (nsub - 1), sub, size=12, color=MUTE)
        else:
            self.text(x + w / 2, y + h / 2, label, size=size, weight=weight, color=color)

    def line(self, pts, color=MUTE, sw=1.4, arrow_end=True, arrow_start=False, dash=None):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        me = ' marker-end="url(#a-%s)"' % ("acc" if color == ACCENT else "mute") if arrow_end else ""
        ms = ' marker-start="url(#s-%s)"' % ("acc" if color == ACCENT else "mute") if arrow_start else ""
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"{me}{ms}{ds}/>')

    def badge(self, x, y, n):
        self.add(f'<circle cx="{x}" cy="{y}" r="13" fill="{ACCENT}"/>')
        self.text(x, y + 0.5, str(n), size=13, color="#fff", weight=600)

    def zone(self, x, y, w, h, label):
        self.rect(x, y, w, h, fill="none", stroke=HAIR, r=18)
        self.text(x + 22, y + 26, label, size=12, color=MUTE, anchor="start", font=MONO, ls=1.6)

    def svg(self):
        defs = "".join(
            f'<marker id="{k}-{n}" viewBox="0 0 10 10" refX="{8 if k == "a" else 2}" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for k in ("a", "s")
            for n, c in (("acc", ACCENT), ("mute", MUTE))
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f"<defs>{defs}</defs>"
            f'<rect width="{W}" height="{H}" fill="#ffffff"/>' + "".join(self.parts) + "</svg>\n"
        )


def draw(t):
    s = Svg()
    s.text(40, 46, t["title"], size=13, color=INK, anchor="start", font=MONO, ls=2, weight=600)
    s.text(W - 40, 46, t["year"], size=13, color=MUTE, anchor="end", font=MONO, ls=2)

    # ── Zone A: in the vehicle ──
    s.zone(40, 80, 560, 620, t["zA"])
    s.text(115, 150, t["domains"], size=11, color=MUTE, font=MONO, ls=1.4)
    for i, k in enumerate(("pt", "ch", "bat", "body")):
        y = 170 + i * 62
        s.box(60, y, 110, 44, t[k], size=14, weight=400)
        s.line([(170, y + 22), (196, y + 22)], arrow_end=True)
    s.rect(196, 140, 384, 340, fill=FILL, stroke=INK2, r=16, sw=1.6)
    s.text(388, 456, t["cc"], size=12, color=INK2, font=MONO, ls=1.6, weight=600)
    s.box(212, 160, 96, 270, t["adas"], size=14)
    rows = [("apps",), ("svc",), ("hyp",), ("bsp",), ("soc",), ("eth",)]
    s.rect(322, 160, 56, 34, fill=FILL2, r=6)
    s.text(350, 177, t["qnx"], size=13)
    s.rect(382, 160, 92, 34, fill=FILL2, r=6)
    s.text(428, 177, t["android"], size=12)
    for i, (k,) in enumerate(rows):
        y = 200 + i * 39
        s.rect(322, y, 152, 34, fill=FILL2, r=6)
        s.text(398, y + 17, t[k], size=13)
    s.box(488, 160, 78, 150, t["gw"], size=13)
    s.box(488, 322, 78, 60, t["modem"], size=12, fill="#eaf2fd", stroke=ACCENT, color=ACCENT)
    # zonal I/O and displays
    s.box(196, 512, 384, 58, t["zonal"], t["zonal_s"], size=14)
    s.line([(388, 512), (388, 482)], arrow_start=True)
    for i, k in enumerate(("hmi1", "hmi2", "hmi3")):
        x = 196 + i * 132
        s.box(x, 610, 120, 54, t[k], size=14, weight=400)
        s.line([(x + 60, 610), (x + 60, 572)], dash="3 4", arrow_end=False)

    # ── Zone B: connected services & cloud ──
    s.zone(640, 80, 560, 620, t["zB"])
    s.rect(660, 140, 40, 470, fill="#eaf2fd", stroke=ACCENT, r=10)
    s.text(680, 375, t["hub"], size=13, color=ACCENT, font=MONO, ls=3, weight=600, rotate=-90)
    # flow 1: vehicle <-> hub
    s.line([(566, 352), (658, 352)], color=ACCENT, sw=2.2, arrow_start=True)
    s.line([(566, 236), (658, 236)], color=ACCENT, sw=2.2, arrow_start=True)
    s.badge(612, 300, 1)
    # cloud edge
    s.rect(720, 140, 156, 120, fill=FILL, r=12)
    s.text(798, 160, t["edge"], size=12, color=MUTE)
    s.box(732, 176, 132, 34, t["cmd"], size=13, weight=400)
    s.box(732, 216, 132, 34, t["tel"], size=13, weight=400)
    s.line([(700, 200), (730, 200)], color=ACCENT, sw=1.6, arrow_start=True)
    s.box(720, 284, 156, 44, t["idv"], size=13, weight=400)
    s.box(720, 340, 156, 44, t["idu"], size=13, weight=400)
    s.line([(700, 306), (718, 306)], arrow_end=True)
    s.box(720, 420, 156, 48, t["kafka"], size=13, dash="5 4", stroke=ACCENT, color=ACCENT)
    s.line([(700, 444), (718, 444)], color=ACCENT, sw=1.6)
    s.box(720, 500, 156, 44, t["anal"], size=13, weight=400)
    s.line([(798, 468), (798, 498)])
    s.badge(740, 400, 2)
    # platform column
    s.box(906, 140, 102, 54, t["eco"], size=12, weight=500)
    s.box(1016, 140, 102, 54, t["chg"], size=12, weight=500)
    s.rect(900, 206, 224, 300, fill=FILL, stroke=INK2, r=14, sw=1.4)
    s.box(912, 218, 200, 84, t["capps"], t["capps_s"], size=14)
    s.box(912, 312, 200, 46, t["tcs"], size=13)
    s.box(912, 368, 200, 70, t["dp"], t["dp_s"], size=14)
    s.box(912, 448, 96, 44, t["ota"], size=13)
    s.box(1016, 448, 96, 44, t["diag"], size=13)
    for y in (200, 306, 362):
        s.line([(876, y), (888, y)], arrow_end=False)
    s.line([(888, 200), (888, 362)], arrow_end=False)
    s.line([(888, 260), (910, 260)])
    s.line([(888, 335), (910, 335)])
    s.line([(876, 444), (888, 444), (888, 403), (910, 403)], color=ACCENT, sw=1.6)
    s.line([(957, 194), (957, 216)], arrow_start=True)
    s.line([(1067, 194), (1067, 216)], arrow_start=True)
    s.box(720, 630, 460, 46, t["base"], size=14, weight=400)
    # API gateway
    s.rect(1144, 140, 40, 470, fill="#eaf2fd", stroke=ACCENT, r=10)
    s.text(1164, 375, t["api"], size=13, color=ACCENT, font=MONO, ls=3, weight=600, rotate=-90)
    s.line([(1124, 356), (1142, 356)], color=ACCENT, sw=1.6)

    # ── Zone C: customers & partners ──
    s.zone(1240, 80, 320, 620, t["zC"])
    s.text(1262, 130, t["own"], size=11, color=MUTE, anchor="start", font=MONO, ls=1.4)
    for i, k in enumerate(("pax", "tech", "plat")):
        s.box(1262, 146 + i * 46, 276, 38, t[k], size=13, weight=400)
    s.text(1262, 306, t["eng"], size=11, color=MUTE, anchor="start", font=MONO, ls=1.4)
    s.box(1262, 322, 276, 38, t["cfa"], size=13, weight=400)
    s.box(1262, 368, 276, 38, t["social"], size=13, weight=400)
    s.text(1262, 436, t["ret"], size=11, color=MUTE, anchor="start", font=MONO, ls=1.4)
    for i, k in enumerate(("emp", "pp", "store", "dealer", "svcst", "chst")):
        x = 1262 + (i % 2) * 142
        y = 452 + (i // 2) * 46
        s.box(x, y, 134, 38, t[k], size=13, weight=400)
    # flow 3: API -> channels
    for y in (165, 341, 471):
        s.line([(1186, 375), (1214, 375), (1214, y), (1260, y)], color=ACCENT, sw=1.6)
    s.badge(1214, 300, 3)

    # ── Zone D: product, manufacturing & enterprise ──
    s.zone(40, 750, 1520, 270, t["zD"])
    s.box(60, 800, 250, 110, t["concept"], t["concept_s"], size=16)
    s.box(350, 800, 220, 110, t["rd"], t["rd_s"], size=16)
    s.box(610, 800, 400, 110, t["mfg"], t["mfg_s"], size=16)
    s.box(1050, 800, 260, 110, t["ent"], t["ent_s"], size=16, fill=FILL, stroke=INK2)
    s.box(1350, 800, 190, 110, t["staff"], t["staff_s"], size=16)
    for x1, x2 in ((310, 348), (570, 608), (1010, 1048), (1310, 1348)):
        s.line([(x1, 855), (x2, 855)])
    s.line([(460, 910), (460, 980), (1180, 980), (1180, 912)], dash="5 4")
    s.badge(830, 980, 4)
    # vertical links to the cloud
    s.line([(680, 798), (680, 612)], color=ACCENT, sw=1.6, arrow_start=True)
    s.rect(640, 712, 80, 26, fill="#ffffff", stroke=ACCENT, r=13)
    s.text(680, 725, t["iotedge"], size=12, color=ACCENT)
    s.line([(1164, 798), (1164, 612)], color=ACCENT, sw=1.6, arrow_start=True)
    s.rect(1116, 712, 96, 26, fill="#ffffff", stroke=ACCENT, r=13)
    s.text(1164, 725, t["cache"], size=12, color=ACCENT)
    s.line([(1400, 702), (1400, 760), (1280, 760), (1280, 798)])
    return s.svg()


def main():
    OUT.mkdir(exist_ok=True)
    for lang, name in (("en", "architecture.svg"), ("zh", "architecture-zh.svg")):
        (OUT / name).write_text(draw(L[lang]), encoding="utf-8")
        print("wrote", OUT / name)


if __name__ == "__main__":
    main()
