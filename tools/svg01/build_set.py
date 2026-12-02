"""VIDEO-SVG-01 set builder: mid/field tiers, alternatives B+C, contact
sheets, compositions, manifest. Original programmatic artwork, $0 spend."""
from __future__ import annotations
import hashlib
import json
import math
import subprocess
from pathlib import Path

from generate import (ALIVE, DEAD, INJURED, HDR, SVG, REPO, alive_hero,
                      dead_hero, injured_hero, limbs, boot, brodie_helmet,
                      head_group, write)

RSVG = r"D:\tools\rsvg-convert.exe"
BG = "#111815"

# ------------------------------------------------------------- mid tier
# Same character/skeleton, simplified: no straps/folds/face, thicker strokes.


def alive_mid(p=ALIVE):
    s = [HDR.format(title="Living soldier, mid",
                    desc="Original vector artwork VIDEO-SVG-01, mid tier.")]
    s.append('<ellipse cx="128" cy="234" rx="52" ry="7" fill="#000000" opacity="0.3"/>\n')
    hip, sho = (132.0, 160.0), (142.0, 102.0)
    s.append(limbs([hip, (112.0, 186.0), (100.0, 220.0)], p["shade"], 17, "leg_far"))
    s.append(limbs([sho, (132.0, 128.0), (140.0, 148.0)], p["shade"], 12, "arm_far"))
    s.append(f'<g id="equipment"><rect x="96" y="98" width="32" height="42" rx="9" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="3"/></g>\n')
    s.append(f'<g id="torso"><path d="M{sho[0]-15},{sho[1]} L{sho[0]+15},{sho[1]} '
             f'L{hip[0]+17},{hip[1]+12} L{hip[0]-17},{hip[1]+12} Z" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="3" '
             f'stroke-linejoin="round"/></g>\n')
    s.append(limbs([(hip[0] + 3, hip[1]), (152.0, 186.0), (162.0, 220.0)],
                   p["primary"], 18, "leg_near"))
    s.append(limbs([(sho[0] + 5, sho[1] + 4), (156.0, 128.0), (148.0, 148.0)],
                   p["primary"], 12, "arm_near"))
    s.append(boot("M152,207 L178,207 L183,220 L183,224 L152,224 Z", p["boot"], "boot_front"))
    s.append(boot("M90,207 L116,207 L121,220 L121,224 L90,224 Z", p["boot"], "boot_rear"))
    s.append(head_group(154, 66, 16, p["primary"], p["highlight"], p["outline"]))
    s.append(brodie_helmet(154, 56, 24, 6.0, 16, p["primary"], p["highlight"], p["outline"]))
    s.append("</svg>\n")
    return "".join(s)


def dead_mid(p=DEAD):
    s = [HDR.format(title="Fallen soldier, mid",
                    desc="Original vector artwork VIDEO-SVG-01, mid tier.")]
    s.append('<ellipse cx="128" cy="234" rx="62" ry="7" fill="#000000" opacity="0.3"/>\n')
    s.append(limbs([(118.0, 208.0), (82.0, 212.0), (50.0, 220.0)], p["primary"], 18, "legs"))
    s.append(f'<g id="torso"><path d="M110,194 L172,198 L174,222 L110,222 Z" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="3" '
             f'stroke-linejoin="round"/></g>\n')
    s.append(limbs([(164.0, 206.0), (140.0, 212.0), (122.0, 215.0)], p["primary"], 12, "arm"))
    s.append(boot("M38,210 L58,208 L62,226 L44,228 Z", p["boot"], "boots"))
    s.append(head_group(196, 208, 15, p["primary"], p["highlight"], p["outline"]))
    s.append(brodie_helmet(194, 198, 24, 6.0, 15, p["primary"], p["highlight"], p["outline"]))
    s.append("</svg>\n")
    return "".join(s)


def injured_mid(p=INJURED):
    s = [HDR.format(title="Injured soldier, mid",
                    desc="Original vector artwork VIDEO-SVG-01, mid tier.")]
    s.append('<ellipse cx="128" cy="234" rx="56" ry="7" fill="#000000" opacity="0.3"/>\n')
    hip, sho = (112.0, 214.0), (150.0, 194.0)
    s.append(limbs([hip, (78.0, 220.0), (48.0, 222.0)], p["shade"], 17, "leg_far"))
    s.append(f'<g id="torso"><path d="M102,202 L152,186 L162,200 L120,222 Z" '
             f'fill="{p["primary"]}" stroke="{p["outline"]}" stroke-width="3" '
             f'stroke-linejoin="round"/></g>\n')
    s.append(limbs([hip, (134.0, 198.0), (106.0, 226.0)], p["primary"], 18, "leg_near"))
    s.append(limbs([sho, (146.0, 212.0), (144.0, 226.0)], p["primary"], 12, "arm_support"))
    s.append(boot("M42,214 L58,212 L60,226 L46,228 Z", p["boot"], "boot_rear"))
    s.append(boot("M100,220 L114,218 L116,230 L104,232 Z", p["boot"], "boot_front"))
    s.append(head_group(168, 170, 15, p["primary"], p["highlight"], p["outline"]))
    s.append(brodie_helmet(166, 160, 24, 6.0, 15, p["primary"], p["highlight"], p["outline"]))
    s.append("</svg>\n")
    return "".join(s)


# ----------------------------------------------------------- field tier
# Minimal glyphs: posture + colour carry the meaning at 4-20 px.


def field_svg(state, p):
    # Chunky glyphs: fill enough of the 256 viewBox to survive 24px and 16px
    # display. Posture + colour carry the meaning.
    if state == "alive":
        body = (f'<rect x="102" y="138" width="52" height="92" rx="22" fill="{p}"/>'
                f'<circle cx="128" cy="114" r="25" fill="{p}"/>'
                f'<ellipse cx="128" cy="94" rx="46" ry="13" fill="{p}"/>')
        title = "Living soldier, field"
    elif state == "dead":
        body = (f'<rect x="34" y="184" width="152" height="42" rx="21" fill="{p}"/>'
                f'<circle cx="204" cy="205" r="23" fill="{p}"/>'
                f'<ellipse cx="202" cy="189" rx="40" ry="11" fill="{p}"/>')
        title = "Fallen soldier, field"
    else:
        body = (f'<path d="M68,220 L150,166" stroke="{p}" stroke-width="46" '
                f'stroke-linecap="round"/>'
                f'<circle cx="170" cy="148" r="23" fill="{p}"/>'
                f'<ellipse cx="168" cy="132" rx="40" ry="11" fill="{p}"/>')
        title = "Injured soldier, field"
    return (HDR.format(title=title, desc="Original vector artwork VIDEO-SVG-01, field tier.")
            + f"<g id=\"glyph\">{body}</g>\n</svg>\n")


# ------------------------------------------------------- alternatives B/C
def editorial_svg(state):
    """B: modern geometric pictogram, bolder, no kit detail."""
    pal = {"alive": ("#7FA663", "#33411F"), "dead": ("#9AA0A4", "#333638"),
           "injured": ("#C06A63", "#4A2220")}[state]
    fill, ol = pal
    if state == "alive":
        inner = (f'<circle cx="150" cy="64" r="18" fill="{fill}" stroke="{ol}" stroke-width="4"/>'
                 f'<path d="M132,40 A18,14 0 0 1 168,40 Z" fill="{fill}" stroke="{ol}" stroke-width="4"/>'
                 f'<path d="M128,92 L164,92 L172,168 L120,168 Z" fill="{fill}" stroke="{ol}" stroke-width="4" stroke-linejoin="round"/>'
                 f'<path d="M132,168 L118,224 M160,168 L174,224" stroke="{fill}" stroke-width="20" stroke-linecap="round"/>'
                 f'<path d="M128,104 L108,148 M164,104 L184,148" stroke="{fill}" stroke-width="13" stroke-linecap="round"/>')
    elif state == "dead":
        inner = (f'<rect x="52" y="188" width="128" height="30" rx="15" fill="{fill}" stroke="{ol}" stroke-width="4"/>'
                 f'<circle cx="202" cy="203" r="18" fill="{fill}" stroke="{ol}" stroke-width="4"/>'
                 f'<path d="M178,181 A24,12 0 0 1 226,181" fill="{fill}" stroke="{ol}" stroke-width="4"/>')
    else:
        inner = (f'<path d="M70,210 L150,170" stroke="{fill}" stroke-width="26" stroke-linecap="round"/>'
                 f'<circle cx="168" cy="152" r="18" fill="{fill}" stroke="{ol}" stroke-width="4"/>'
                 f'<path d="M144,130 A24,12 0 0 1 192,130" fill="{fill}" stroke="{ol}" stroke-width="4"/>')
    return (HDR.format(title=f"Alt-B {state}",
                       desc="Design alternative B: modern editorial pictogram.")
            + inner + "\n</svg>\n")


def articulated_svg(state):
    """C: thin technical illustration with visible joint pivots."""
    pal = {"alive": "#8AA86B", "dead": "#A7ADB1", "injured": "#C97B74"}[state]
    j = "#2B2B26"
    if state == "alive":
        inner = (f'<path d="M132,158 L112,188 L100,220 M132,158 L152,188 L164,220" fill="none" stroke="{pal}" stroke-width="8" stroke-linecap="round"/>'
                 f'<path d="M142,102 L158,128 L150,150 M142,102 L126,126 L134,148" fill="none" stroke="{pal}" stroke-width="7" stroke-linecap="round"/>'
                 f'<path d="M128,100 L146,100 L140,160 L124,160 Z" fill="none" stroke="{pal}" stroke-width="5" stroke-linejoin="round"/>'
                 f'<circle cx="154" cy="66" r="14" fill="none" stroke="{pal}" stroke-width="5"/>'
                 f'<ellipse cx="154" cy="56" rx="24" ry="5" fill="none" stroke="{pal}" stroke-width="4"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="{j}"/>' for x, y in
                            [(132, 158), (112, 188), (152, 188), (142, 102), (158, 128), (126, 126)]))
    elif state == "dead":
        inner = (f'<path d="M118,210 L82,214 L50,220" fill="none" stroke="{pal}" stroke-width="8" stroke-linecap="round"/>'
                 f'<path d="M112,196 L172,200 L174,220 L110,220 Z" fill="none" stroke="{pal}" stroke-width="5" stroke-linejoin="round"/>'
                 f'<circle cx="196" cy="208" r="14" fill="none" stroke="{pal}" stroke-width="5"/>'
                 f'<ellipse cx="194" cy="198" rx="24" ry="5" fill="none" stroke="{pal}" stroke-width="4"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="{j}"/>' for x, y in
                            [(118, 210), (82, 214), (164, 206)]))
    else:
        inner = (f'<path d="M112,214 L134,198 L106,226 M112,214 L76,220 L48,222" fill="none" stroke="{pal}" stroke-width="8" stroke-linecap="round"/>'
                 f'<path d="M102,202 L152,186 L162,200 L120,222 Z" fill="none" stroke="{pal}" stroke-width="5" stroke-linejoin="round"/>'
                 f'<circle cx="168" cy="170" r="14" fill="none" stroke="{pal}" stroke-width="5"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="{j}"/>' for x, y in
                            [(112, 214), (134, 198), (150, 194)]))
    return (HDR.format(title=f"Alt-C {state}",
                       desc="Design alternative C: articulated illustration.")
            + inner + "\n</svg>\n")


# ------------------------------------------------------------------ build
def rsvg(svg: Path, png: Path, w: int, h: int | None = None):
    png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [RSVG, "-w", str(w), *(["-h", str(h)] if h else []),
           str(svg), "-o", str(png)]
    subprocess.run(cmd, check=True, capture_output=True)


def main():
    M, F = SVG / "medium", SVG / "field"
    write(M / "soldier_alive.svg", alive_mid())
    write(M / "soldier_dead.svg", dead_mid())
    write(M / "soldier_injured.svg", injured_mid())
    write(F / "soldier_alive.svg", field_svg("alive", ALIVE["primary"]))
    write(F / "soldier_dead.svg", field_svg("dead", DEAD["primary"]))
    write(F / "soldier_injured.svg", field_svg("injured", INJURED["primary"]))
    A = SVG / "alternatives"
    for st in ("alive", "dead", "injured"):
        write(A / "A-historical" / f"soldier_{st}.svg",
              {"alive": alive_hero(), "dead": dead_hero(),
               "injured": injured_hero()}[st])
        write(A / "B-editorial" / f"soldier_{st}.svg", editorial_svg(st))
        write(A / "C-articulated" / f"soldier_{st}.svg", articulated_svg(st))
    print("TIERS+ALTS DONE")


if __name__ == "__main__":
    main()
