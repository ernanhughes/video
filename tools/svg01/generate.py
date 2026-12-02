"""VIDEO-SVG-01 generator: programmatic original vector artwork (no inference).

Direction A (selected): historical silhouette, side view facing right,
256x256 viewBox, ground anchor (128, 232). Same character reposed.
v2: connected joints, full-height figure.
"""
from __future__ import annotations
import hashlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SVG = REPO / "examples/infographics/irish-war-losses/assets/svg"

ALIVE = {"primary": "#78965B", "highlight": "#A6BB87", "shade": "#4E6339",
         "boot": "#3F3A2F", "strap": "#4E6339", "outline": "#33411F"}
DEAD = {"primary": "#858B8E", "highlight": "#B9BDBF", "shade": "#5B6063",
        "boot": "#3A3C3E", "strap": "#5B6063", "outline": "#333638"}
INJURED = {"primary": "#B45450", "highlight": "#D48178", "shade": "#7C3A37",
           "boot": "#3E2F2E", "strap": "#7C3A37", "outline": "#4A2220"}

HDR = ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">\n'
       '<title>{title}</title>\n<desc>{desc}</desc>\n')


def limbs(points, color, width, gid):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return (f'<g id="{gid}"><path d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round"/></g>\n')


def boot(path_d, color, gid):
    return (f'<g id="{gid}"><path d="{path_d}" fill="{color}" '
            f'stroke="#22241F" stroke-width="2" stroke-linejoin="round"/></g>\n')


def brodie_helmet(cx, cy, rx, ry, dome_h, primary, highlight, outline, gid="helmet"):
    return (f'<g id="{gid}">'
            f'<path d="M{cx-rx},{cy} A{rx},{dome_h} 0 0 1 {cx+rx},{cy} Z" '
            f'fill="{primary}" stroke="{outline}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{primary}" '
            f'stroke="{outline}" stroke-width="2.5"/>'
            f'<ellipse cx="{cx-4}" cy="{cy-1}" rx="{rx*0.45:.1f}" ry="{ry*0.5:.1f}" '
            f'fill="{highlight}" opacity="0.55"/></g>\n')


def head_group(cx, cy, r, primary, highlight, outline):
    return (f'<g id="head"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{primary}" '
            f'stroke="{outline}" stroke-width="2.5"/>'
            f'<circle cx="{cx+6}" cy="{cy+2}" r="{r*0.45:.1f}" fill="{highlight}" '
            f'opacity="0.35"/></g>\n')


def alive_hero(p=ALIVE, title="Living soldier, hero", detail="full",
               leg_swing=0.0, arm_swing=0.0, bob=0.0):
    y0 = -bob
    hip = (132.0, 158.0 + y0)
    sho = (142.0, 100.0 + y0)
    neck = (147.0, 90.0 + y0)
    head = (154.0, 66.0 + y0)
    fknee = (154.0 + 16 * leg_swing, 186.0 + y0)
    fank = (164.0 + 24 * leg_swing, 220.0 + y0)
    rknee = (110.0 - 16 * leg_swing, 186.0 + y0)
    rank = (98.0 - 22 * leg_swing, 220.0 + y0)
    felb = (158.0 - 12 * arm_swing, 128.0 + y0)
    fhan = (150.0 - 20 * arm_swing, 150.0 + y0)
    belb = (126.0 + 12 * arm_swing, 126.0 + y0)
    bhan = (134.0 + 20 * arm_swing, 148.0 + y0)
    s = [HDR.format(title=title, desc="Original vector artwork for VIDEO-SVG-01. Side view facing right.")]
    s.append('<ellipse cx="130" cy="234" rx="54" ry="7" fill="#000000" opacity="0.35"/>\n')
    s.append(limbs([hip, rknee, rank], p["shade"], 14, "upper_leg_far"))
    s.append(limbs([(sho[0] - 4, sho[1] + 4), belb, bhan], p["shade"], 10, "arm_far"))
    s.append('<g id="equipment"><rect x="98" y="98" width="32" height="42" rx="9" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2.5"/>'
             f'<rect x="98" y="111" width="32" height="6" fill="{p["strap"]}" opacity="0.85"/>'
             f'<rect x="98" y="124" width="32" height="6" fill="{p["strap"]}" opacity="0.85"/></g>\n')
    s.append(f'<g id="torso"><path d="M{sho[0]-14},{sho[1]} L{sho[0]+14},{sho[1]-2} '
             f'L{hip[0]+16},{hip[1]-6} L{hip[0]+18},{hip[1]+14} '
             f'L{hip[0]-16},{hip[1]+14} L{sho[0]-14},{sho[1]+36} Z" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2.5" '
             f'stroke-linejoin="round"/>'
             f'<rect x="{hip[0]-15}" y="{hip[1]-16}" width="32" height="8" rx="2" '
             f'fill="{p["strap"]}"/>'
             f'<path d="M{sho[0]-4},{sho[1]+8} L{hip[0]-2},{hip[1]-6}" '
             f'stroke="{p["highlight"]}" stroke-width="3.5" opacity="0.5" '
             f'stroke-linecap="round"/></g>\n')
    s.append(f'<g id="neck"><path d="M{neck[0]-8},{neck[1]+12} L{neck[0]+8},{neck[1]+12} '
             f'L{head[0]-4},{head[1]+12} L{head[0]-14},{head[1]+8} Z" fill="{p["primary"]}" '
             f'stroke="{p["outline"]}" stroke-width="2"/></g>\n')
    s.append(limbs([(hip[0] + 3, hip[1]), fknee, fank], p["primary"], 15, "upper_leg_near"))
    s.append(limbs([(sho[0] + 5, sho[1] + 4), felb, fhan], p["primary"], 10, "arm_near"))
    s.append(f'<g id="hands"><circle cx="{fhan[0]}" cy="{fhan[1]}" r="5.5" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2"/>'
             f'<circle cx="{bhan[0]}" cy="{bhan[1]}" r="5.5" fill="{p["shade"]}" '
             f'stroke="{p["outline"]}" stroke-width="2"/></g>\n')
    s.append(boot(f"M{fank[0]-10:.0f},{fank[1]-13:.0f} L{fank[0]+8:.0f},{fank[1]-13:.0f} "
                  f"L{fank[0]+15:.0f},{fank[1]-1:.0f} L{fank[0]+15:.0f},{fank[1]+4:.0f} "
                  f"L{fank[0]-10:.0f},{fank[1]+4:.0f} Z", p["boot"], "boot_front"))
    s.append(boot(f"M{rank[0]-10:.0f},{rank[1]-13:.0f} L{rank[0]+8:.0f},{rank[1]-13:.0f} "
                  f"L{rank[0]+15:.0f},{rank[1]-1:.0f} L{rank[0]+15:.0f},{rank[1]+4:.0f} "
                  f"L{rank[0]-10:.0f},{rank[1]+4:.0f} Z", p["boot"], "boot_rear"))
    s.append(head_group(head[0], head[1], 16, p["primary"], p["highlight"], p["outline"]))
    s.append(brodie_helmet(head[0], head[1] - 10, 24, 6.0, 16, p["primary"], p["highlight"], p["outline"]))
    if detail == "full":
        s.append(f'<g id="detail" opacity="0.85"><path d="M{fank[0]-7:.0f},{fank[1]-26:.0f} '
                 f'L{fank[0]+7:.0f},{fank[1]-26:.0f}" stroke="{p["strap"]}" stroke-width="2.5"/>'
                 f'<path d="M{rank[0]-7:.0f},{rank[1]-26:.0f} L{rank[0]+7:.0f},{rank[1]-26:.0f}" '
                 f'stroke="{p["strap"]}" stroke-width="2.5"/>'
                 f'<circle cx="{head[0]+9}" cy="{head[1]+1}" r="1.8" fill="{p["outline"]}" '
                 f'opacity="0.7"/></g>\n')
    s.append("</svg>\n")
    return "".join(s)


def dead_hero(p=DEAD, title="Fallen soldier, hero"):
    s = [HDR.format(title=title, desc="Original vector artwork for VIDEO-SVG-01. Fallen, motionless, side view.")]
    s.append('<ellipse cx="128" cy="234" rx="66" ry="7" fill="#000000" opacity="0.35"/>\n')
    hip = (118.0, 210.0)
    sho = (168.0, 206.0)
    head = (196.0, 208.0)
    s.append(limbs([(120.0, 206.0), (84.0, 210.0), (52.0, 218.0)], p["shade"], 14, "upper_leg_far"))
    s.append(limbs([(150.0, 204.0), (130.0, 210.0), (112.0, 214.0)], p["shade"], 10, "arm_far"))
    s.append('<g id="equipment"><rect x="128" y="184" width="34" height="26" rx="8" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2.5" '
             f'transform="rotate(8 145 197)"/></g>\n')
    s.append(f'<g id="torso"><path d="M112,196 Q142,192 172,200 L174,220 Q144,226 110,220 Z" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2.5" '
             f'stroke-linejoin="round"/>'
             f'<rect x="138" y="194" width="7" height="26" rx="2" fill="{p["strap"]}" '
             f'transform="rotate(4 141 207)"/>'
             f'<path d="M118,202 L166,206" stroke="{p["highlight"]}" stroke-width="3.5" '
             f'opacity="0.5" stroke-linecap="round"/></g>\n')
    s.append(limbs([hip, (82.0, 214.0), (50.0, 220.0)], p["primary"], 15, "upper_leg_near"))
    s.append(limbs([sho, (142.0, 212.0), (122.0, 215.0)], p["primary"], 10, "arm_near"))
    s.append(f'<g id="hands"><circle cx="122" cy="215" r="5.5" fill="{p["primary"]}" '
             f'stroke="{p["outline"]}" stroke-width="2"/></g>\n')
    s.append(boot("M42,210 L58,208 L62,222 L48,224 Z", p["boot"], "boot_rear"))
    s.append(boot("M40,214 L56,212 L60,226 L46,228 Z", p["boot"], "boot_front"))
    # neck connector to head so nothing floats
    s.append(f'<g id="neck"><path d="M170,200 L182,200 L188,214 L176,216 Z" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2"/></g>\n')
    s.append(head_group(head[0], head[1], 16, p["primary"], p["highlight"], p["outline"]))
    s.append(brodie_helmet(head[0] - 2, head[1] - 10, 27, 6.5, 15, p["primary"], p["highlight"], p["outline"]))
    s.append("</svg>\n")
    return "".join(s)


def injured_hero(p=INJURED, title="Injured soldier, hero", lift=0.0):
    dy = lift * 2.0
    hip = (112.0, 214.0)
    sho = (150.0, 194.0 + dy)
    head = (168.0, 170.0 + dy)
    knee = (134.0, 198.0 + dy)
    foot = (106.0, 226.0)
    s = [HDR.format(title=title, desc="Original vector artwork for VIDEO-SVG-01. Injured, propped, side view.")]
    s.append('<ellipse cx="128" cy="234" rx="58" ry="7" fill="#000000" opacity="0.35"/>\n')
    s.append(limbs([hip, (76.0, 220.0), (48.0, 222.0)], p["shade"], 14, "upper_leg_far"))
    s.append(limbs([sho, (147.0, 214.0 + dy), (144.0, 226.0)], p["shade"], 10, "arm_support"))
    s.append(f'<g id="torso"><path d="M102,202 Q128,194 152,{186+dy} L162,{200+dy} '
             f'L120,222 Z" fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2.5" '
             f'stroke-linejoin="round"/>'
             f'<path d="M110,204 L150,{192+dy}" stroke="{p["highlight"]}" stroke-width="3.5" '
             f'opacity="0.5" stroke-linecap="round"/></g>\n')
    s.append(limbs([hip, knee, foot], p["primary"], 15, "upper_leg_near"))
    s.append(limbs([sho, (140.0, 204.0 + dy), (132.0, 200.0 + dy)], p["primary"], 10, "arm_near"))
    s.append(f'<g id="hands"><circle cx="132" cy="{200+dy}" r="5.5" fill="{p["primary"]}" '
             f'stroke="{p["outline"]}" stroke-width="2"/>'
             f'<circle cx="144" cy="226" r="5.5" fill="{p["shade"]}" stroke="{p["outline"]}" '
             f'stroke-width="2"/></g>\n')
    s.append(boot("M42,214 L56,212 L60,226 L46,228 Z", p["boot"], "boot_rear"))
    s.append(boot("M100,220 L114,218 L118,232 L104,234 Z", p["boot"], "boot_front"))
    s.append(f'<g id="neck"><path d="M150,{186+dy} L160,{190+dy} L164,{178+dy} L156,{174+dy} Z" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="2"/></g>\n')
    s.append(head_group(head[0], head[1], 16, p["primary"], p["highlight"], p["outline"]))
    s.append(brodie_helmet(head[0] - 2, head[1] - 10, 27, 6.5, 15, p["primary"], p["highlight"], p["outline"]))
    s.append("</svg>\n")
    return "".join(s)


def write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    h = hashlib.sha256(content.encode()).hexdigest()[:16]
    print(f"{path.relative_to(REPO)}  {len(content)}B  sha:{h}")


def main():
    H = SVG / "hero"
    write(H / "soldier_alive.svg", alive_hero())
    write(H / "soldier_dead.svg", dead_hero())
    write(H / "soldier_injured.svg", injured_hero())
    import math
    W = SVG / "animation/walk"
    for i in range(8):
        ph = 2 * math.pi * i / 8
        write(W / f"soldier_walk_{i+1:02d}.svg",
              alive_hero(leg_swing=math.sin(ph), arm_swing=-math.sin(ph),
                         bob=abs(math.cos(ph)) * -2.0,
                         title=f"Walk frame {i+1}/8"))
    IJ = SVG / "animation/injured"
    for i, lift in enumerate([-1.0, 0.0, 1.0]):
        write(IJ / f"soldier_injured_{i+1:02d}.svg",
              injured_hero(lift=lift, title=f"Injured breath {i+1}/3"))


if __name__ == "__main__":
    main()
