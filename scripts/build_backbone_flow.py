#!/usr/bin/env python3
"""Vehicle Backbone: the 2026 diagram (Backbone/diagram.webp, 2000x1024) plus a
transparent SVG of moving dashes laid over its connector lines.

Outputs, all in Backbone/:
  diagram-1200.webp   smaller copy for phones and the homepage
  flow.svg            overlay in the diagram's own coordinates (0 0 2000 1024)
  card-2026.webp      1600x1000 card: the diagram centred on its own background
  logo.webp           320x200 copy of the card for the menu
  flow-card.svg       the overlay placed to match card.webp
  share.jpg           1200x630 social card

Each flow is a path in diagram pixels, drawn from source to target; the dash
pattern moves along it with CSS (off under prefers-reduced-motion).
Run: python3 scripts/build_backbone_flow.py [--check]   (--check writes a
proof image with the paths drawn solid, to line them up with the picture)
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "Backbone"
W, H = 2000, 1024

# zone colours, a little stronger than the diagram's own
VEH, CLD, CUS, ENT = "#2563eb", "#0d9488", "#7c3aed", "#ea7a00"

FLOWS = [
    # vehicle <-> cloud ecosystem, HMI, in-car
    (CLD, "M1145,285 H449 V249"),          # ecosystem services down to the car
    (CLD, "M449,286 H358 V398"),           # ... and to the cluster
    (VEH, "M450,292 V355"),                # car bus to HMI
    (VEH, "M450,412 V443"),                # HMI <-> central computing
    (VEH, "M560,377 H996"),                # HMI to B2C identity
    (VEH, "M628,567 H732 V509 H797"),      # modem uplink, cloud data to IoT hub
    (VEH, "M732,567 V681 H1045"),          # internet data to Kafka
    # connected services
    (CLD, "M1125,681 H1165"),              # Kafka into the cloud apps
    (CLD, "M827,509 H855"),                # IoT hub to command extension
    (CLD, "M968,515 H1048"),               # command service to identity
    (CLD, "M1167,509 H1140"),              # cloud apps to identity
    (CLD, "M928,577 V610"),                # telemetry extension to analytics
    (CLD, "M1097,548 V634 H997"),          # telemetry service to analytics
    (CLD, "M1128,378 H1141 V425 H1165"),   # B2C identity into the cloud apps
    (CLD, "M1251,326 V358"),               # ecosystem into the cloud apps
    (CLD, "M1280,716 V694"),               # cloud services up to the apps
    (CLD, "M812,806 V597"),                # IoT edge up to the hub
    (CLD, "M1250,794 V770"),               # cache engine to cloud services
    # out to customers and partners
    (CUS, "M1388,525 H1432"),
    (CUS, "M1460,524 H1581"),
    (CUS, "M1731,524 H1771"),
    (CUS, "M1441,470 V328"),               # API up to charging
    (CUS, "M1515,261 L1554,256 L1578,252 L1590,248 L1614,237 L1638,226 L1662,215 L1674,214 H1698"),
    (CUS, "M1515,275 H1698"),
    (CUS, "M1515,292 L1542,296 L1566,300 L1578,303 L1590,311 L1614,317 L1638,326 L1662,335 L1674,336 H1698"),
    (CUS, "M1555,524 V653 H1691 V686"),    # to partner portal
    (CUS, "M1591,653 V686"),               # to employee
    # enterprise & digital manufacturing
    (ENT, "M280,945 H340"),
    (ENT, "M525,945 H590"),
    (ENT, "M1015,945 H1122"),
    (ENT, "M1430,941 H1630"),
    (ENT, "M435,978 V1002 H1122"),
    (ENT, "M1430,980 H1889 V782"),         # transitional apps to the experience store
    (ENT, "M812,903 V840"),                # manufacturing up to the IoT edge
    (ENT, "M1250,902 V847"),               # transitional apps up to the API
]

def svg(view_w, view_h, transform="", width=4.5, dash=(3, 27)):
    """width and dash are in diagram pixels; the card is shown smaller, so it gets bolder marks."""
    g_open = f'<g transform="{transform}">' if transform else "<g>"
    paths = "".join(f'<path d="{d}" stroke="{c}"/>' for c, d in FLOWS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {view_w} {view_h}" width="{view_w}" height="{view_h}">'
            "<style>"
            f"path{{fill:none;stroke-width:{width};stroke-linecap:round;stroke-dasharray:{dash[0]} {dash[1]};animation:f 1.1s linear infinite}}"
            f"@keyframes f{{to{{stroke-dashoffset:-{dash[0] + dash[1]}}}}}"
            "@media (prefers-reduced-motion:reduce){path{animation:none;opacity:0}}"
            "</style>"
            f"{g_open}{paths}</g></svg>")

def parse(d):
    """Points along an M/L/H/V/C path (curves sampled), for the proof image."""
    import re
    toks = re.findall(r"[MHVLC]|-?[\d.]+", d)
    pts, i, x, y = [], 0, 0, 0
    while i < len(toks):
        t = toks[i]; i += 1
        if t == "M": x, y = float(toks[i]), float(toks[i + 1]); i += 2; pts.append((x, y))
        elif t == "L": x, y = float(toks[i]), float(toks[i + 1]); i += 2; pts.append((x, y))
        elif t == "H": x = float(toks[i]); i += 1; pts.append((x, y))
        elif t == "V": y = float(toks[i]); i += 1; pts.append((x, y))
        elif t == "C":
            c = [float(v) for v in toks[i:i + 6]]; i += 6
            x0, y0 = x, y
            for s in range(1, 21):
                u = s / 20
                bx = (1-u)**3*x0 + 3*(1-u)**2*u*c[0] + 3*(1-u)*u*u*c[2] + u**3*c[4]
                by = (1-u)**3*y0 + 3*(1-u)**2*u*c[1] + 3*(1-u)*u*u*c[3] + u**3*c[5]
                pts.append((bx, by))
            x, y = c[4], c[5]
    return pts

def main():
    src = Image.open(B / "diagram.webp").convert("RGB")
    assert src.size == (W, H), src.size
    if "--check" in sys.argv:
        im = src.copy(); dr = ImageDraw.Draw(im)
        for c, d in FLOWS: dr.line(parse(d), fill=c, width=3)
        out = Path(sys.argv[sys.argv.index("--check") + 1]); im.save(out); print("proof:", out); return

    src.resize((1200, round(H * 1200 / W)), Image.LANCZOS).save(B / "diagram-1200.webp", quality=84, method=6)
    (B / "flow.svg").write_text(svg(W, H))

    # card: fit the width, centre vertically on the diagram's own background colour
    s = 1600 / W
    ch = round(H * s); top = (1000 - ch) / 2
    bg = src.getpixel((W // 2, 4))   # the white above the title
    card = Image.new("RGB", (1600, 1000), bg)
    card.paste(src.resize((1600, ch), Image.LANCZOS), (0, round(top)))
    card.save(B / "card-2026.webp", quality=80, method=6)
    card.resize((320, 200), Image.LANCZOS).save(B / "logo.webp", quality=82, method=6)   # menu thumbnail
    (B / "flow-card.svg").write_text(svg(1600, 1000, f"translate(0 {top:.1f}) scale({s})", width=7.5, dash=(5, 31)))

    share = Image.new("RGB", (1200, 630), bg)
    sw = 1200; sh = round(H * sw / W)
    share.paste(src.resize((sw, sh), Image.LANCZOS), (0, (630 - sh) // 2))
    share.save(B / "share.jpg", quality=86, optimize=True, progressive=True)
    for f in ["diagram.webp", "diagram-1200.webp", "flow.svg", "card-2026.webp", "logo.webp", "flow-card.svg", "share.jpg"]:
        print(f"{f:20s} {(B / f).stat().st_size / 1024:7.1f} KB")

if __name__ == "__main__":
    main()
