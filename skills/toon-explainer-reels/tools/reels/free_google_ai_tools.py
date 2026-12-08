"""Generate the "7 free Google AI tools most people never use" reel as a HyperFrames project.

Built from tools/reels/fake_reviews_fine.py (same Scene / headline / presenter machinery and moves): cream paper + red,
a top-right "TOOLS UNLOCKED n/7" counter that ticks up per tool, one drawn mock-up per tool acting out its line,
a black "the catch" scene and a red scene for the tools Google already shut down. All facts:
videos/free-google-ai-tools/sources.md. Tool marks are drawn generically, never real logos.
Usage: .\\.venv\\Scripts\\python.exe tools\\reels\\free_google_ai_tools.py
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from duet_anime import POSES, expr_js, host  # noqa: E402

SLUG = "free-google-ai-tools"
OUT = ROOT / "videos" / SLUG
SFX_SRC = Path.home() / ".claude" / "skills" / "hypoedit-media" / "audio" / "assets" / "sfx"
VOICE = json.loads((OUT / "voice.json").read_text(encoding="utf-8"))
LINES = {l["id"]: l for l in VOICE["lines"]}
FPS = VOICE["fps"]

RED = "#EE4423"
INK = "#15161A"
MUTE = "#8E877B"
GREEN = "#1F9D55"
GOLD = "#F5B301"
HANDLE = "@aipranjal"
# tool tiles: name, initial, colour (generic marks, not logos)
TOOLS = [("Gemini", "G", "#4C6FFF"), ("NotebookLM", "N", "#1F1F1F"), ("Pomelli", "P", "#E8833A"), ("Stitch", "S", "#7C5CFF"),
         ("AI Studio", "A", "#1A73E8"), ("Antigravity", "A", "#0F9D58"), ("Jules", "J", "#C2185B")]

# ---------------------------------------------------------------- timing
FIRST = 0.22
GAP_AFTER = {"l02": .2, "l08": .32, "l09": .12, "l10": .22, "l11": .18}
LSTART = {}
_t = FIRST
for _l in VOICE["lines"]:
    LSTART[_l["id"]] = round(_t, 3)
    _t += _l["duration"] + GAP_AFTER.get(_l["id"], .14)
IDS = list(LINES)
LAST = IDS[-1]
TOTAL = round(LSTART[LAST] + LINES[LAST]["duration"] + 1.6, 2)
SCENE_START = {}
for i, lid in enumerate(IDS):
    SCENE_START[lid] = 0.0 if i == 0 else round(LSTART[lid] - .07, 3)
SCENE_END = {lid: (SCENE_START[IDS[i + 1]] if i + 1 < len(IDS) else TOTAL) for i, lid in enumerate(IDS)}
THEME = {"l09": "black", "l10": "red"}  # everything else is cream paper

# spoken words -> what the headline shows
MERGE = {
    "l01": [("seven", "7")], "l02": [("six.", "6.")], "l04": [("on brand", "on-brand")],
    "l08": [("fifteen", "15")], "l10": [("november seventeenth.", "Nov 17.")],
}
KEYS = {
    "l01": ["7 ai tools", "only use gemini."], "l02": ["other 6.", "save this"], "l03": ["podcast", "video"],
    "l04": ["your website", "on-brand posts"], "l05": ["one sentence,", "figma", "code."], "l06": ["newest gemini models", "free,"],
    "l07": ["free coding app", "ai agents"], "l08": ["while you sleep.", "15 tasks"], "l09": ["the catch.", "shuts these down"],
    "l10": ["whisk", "gemini cli", "opal"], "l11": ["while they're free,", "export everything"], "l12": ["friend", "in the caption."],
}
META = {
    "l01": ("01", "hook"), "l02": ("02", "the list"), "l03": ("03", "notebooklm"), "l04": ("04", "pomelli"),
    "l05": ("05", "stitch"), "l06": ("06", "ai studio"), "l07": ("07", "antigravity"), "l08": ("08", "jules"),
    "l09": ("09", "the catch"), "l10": ("10", "graveyard"), "l11": ("11", "the fix"), "l12": ("12", "share"),
}
# TOOLS UNLOCKED counter: value at scene start -> value after the trigger word (None = no tick)
UNLOCK = {"l03": (1, 2, "notebooklm"), "l04": (2, 3, "pomelli"), "l05": (3, 4, "stitch"), "l06": (4, 5, "google"),
          "l07": (5, 6, "antigravity"), "l08": (6, 7, "jules")}
# (line, word that triggers it, pose); None = arms down
POSE_CUES = [
    ("l01", 0, "palm"), ("l01", "most", "count"), ("l02", "other", "point"), ("l02", "save", "thumb"),
    ("l03", "pdfs", "aim"), ("l03", "podcast", "point"), ("l04", "website", "aim"), ("l05", "one", "count"),
    ("l05", "figma", "aim"), ("l06", "newest", "point"), ("l07", "ai", "aim"), ("l08", "sleep", None),
    ("l08", "fifteen", "palm"), ("l09", "catch", None), ("l09", "shuts", "shrug"), ("l10", 0, "aim"),
    ("l11", "use", "point"), ("l11", "export", "thumb"), ("l12", "send", "point"), ("l12", "links", "aim"),
    ("l12", "caption", "palm"),
]
# (line, word, expression) - see duet_anime.EXPR
EXPR_CUES = [
    ("l01", "most", "smirk"), ("l02", 0, "happy"), ("l03", 0, "neutral"), ("l03", "podcast", "shocked"),
    ("l04", 0, "smirk"), ("l05", 0, "neutral"), ("l05", "figma", "wink"), ("l06", 0, "happy"), ("l07", 0, "smirk"),
    ("l08", "sleep", "happy"), ("l08", "fifteen", "wink"), ("l09", 0, "deadpan"), ("l09", "shuts", "shocked"),
    ("l10", 0, "worried"), ("l10", "opal", "facepalm"), ("l11", 0, "neutral"), ("l11", "export", "smirk"),
    ("l12", 0, "happy"), ("l12", "links", "wink"),
]
# where the presenter stands per scene (head centre x) and how big; slides happen over the cut
SPOT = {"L": 300, "C": 540, "R": 790}
PLACE = {"l01": "C", "l02": "R", "l03": "L", "l04": "R", "l05": "L", "l06": "R", "l07": "L", "l08": "C",
         "l09": "C", "l10": "C", "l11": "R", "l12": "C"}
# (line, word, move, amount): hop, punch (scale), shake (seconds), lean
MOVE_CUES = [
    ("l01", "seven", "punch", 1.12), ("l01", "most", "punch", 1.0), ("l02", "save", "hop", 0),
    ("l03", "podcast", "hop", 0), ("l04", "posts", "hop", 0), ("l05", "figma", "hop", 0), ("l06", "free", "hop", 0),
    ("l07", "agents", "hop", 0), ("l08", "fifteen", "hop", 0), ("l09", "shuts", "lean", 0), ("l10", 0, "punch", 1.1),
    ("l10", "opal", "shake", .45), ("l11", 0, "punch", 1.0), ("l12", "caption", "hop", 0),
]


def esc(s):
    return html.escape(str(s))


def norm(w):
    return re.sub(r"[^a-z0-9+$,']", "", w.lower()).strip(",")


def tokens(lid):
    """Headline tokens with spoken-word timings (merged where the display differs from the speech)."""
    ws = LINES[lid]["words"]
    toks = [{"text": w["text"], "start": w["start"], "end": w["end"]} for w in ws]
    for spoken, shown in MERGE.get(lid, []):
        n = len(spoken.split())
        target = [norm(x) for x in spoken.split()]
        for i in range(len(toks) - n + 1):
            if [norm(t["text"]) for t in toks[i:i + n]] == target:
                toks[i:i + n] = [{"text": shown, "start": toks[i]["start"], "end": toks[i + n - 1]["end"]}]
                break
    for phrase in KEYS.get(lid, []):
        target = [norm(x) for x in phrase.split()]
        for i in range(len(toks) - len(target) + 1):
            if [norm(t["text"]) for t in toks[i:i + len(target)]] == target:
                for t in toks[i:i + len(target)]:
                    t["key"] = True
                break
    return toks


def chunks(toks):
    """Split a line into headline chunks: break at , or . (chunks of 2+ words), never more than 8 words."""
    out, cur = [], []
    for i, t in enumerate(toks):
        cur.append(t)
        last = i == len(toks) - 1
        if last or (t["text"][-1] in ",." and len(cur) >= 2) or len(cur) >= 8:
            out.append(cur)
            cur = []
    return out


def word_index(lid, word, after=0):
    ws = LINES[lid]["words"]
    if isinstance(word, int):
        return word
    return next(k for k, x in enumerate(ws) if k >= after and norm(x["text"]).startswith(norm(word)))


def at(lid, word, after=0):
    """Scene-local time of the first spoken word starting with `word` (or word index)."""
    return round(LSTART[lid] - SCENE_START[lid] + LINES[lid]["words"][word_index(lid, word, after)]["start"], 3)


def gt(lid, word):
    """Global time of a spoken word."""
    return round(LSTART[lid] + LINES[lid]["words"][word_index(lid, word)]["start"], 3)


def ft(lid):
    return round(LSTART[lid] - SCENE_START[lid], 3)


def dur(lid):
    return round(SCENE_END[lid] - SCENE_START[lid], 3)


# ---------------------------------------------------------------- small drawn pieces
def icon(name, size=34, color="#fff"):
    c = color
    paths = {
        "mail": f'<rect x="4" y="8" width="32" height="24" rx="4" fill="none" stroke="{c}" stroke-width="3.4"/><path d="M5 10l15 12 15-12" fill="none" stroke="{c}" stroke-width="3.4" stroke-linejoin="round"/>',
        "doc": f'<path d="M10 4h14l8 8v24H10z" fill="none" stroke="{c}" stroke-width="3.4" stroke-linejoin="round"/><path d="M15 20h12M15 27h12" stroke="{c}" stroke-width="3.4" stroke-linecap="round"/>',
        "check": f'<path d="M8 21l8 8 17-18" stroke="{c}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
        "cross": f'<path d="M10 10l20 20M30 10L10 30" stroke="{c}" stroke-width="5" stroke-linecap="round"/>',
        "eyeoff": f'<path d="M3 20s6-11 17-11 17 11 17 11-6 11-17 11S3 20 3 20z" fill="none" stroke="{c}" stroke-width="3.2"/><circle cx="20" cy="20" r="5" fill="{c}"/><path d="M6 34L34 6" stroke="{c}" stroke-width="3.6" stroke-linecap="round"/>',
        "send": f'<path d="M4 19L36 5 27 36l-7-12z" fill="none" stroke="{c}" stroke-width="3.4" stroke-linejoin="round"/><path d="M20 24l16-19" stroke="{c}" stroke-width="3.4"/>',
        "gavel": f'<path d="M8 34h18M22 6l12 12M16 12l12 12M19 9l-8 8 12 12 8-8z" stroke="{c}" stroke-width="3.4" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="M17 21L6 32" stroke="{c}" stroke-width="4" stroke-linecap="round"/>',
        "user": f'<circle cx="20" cy="14" r="7" fill="{c}"/><path d="M6 36a14 12 0 0 1 28 0z" fill="{c}"/>',
        "bot": f'<rect x="7" y="12" width="26" height="20" rx="6" fill="{c}"/><circle cx="15" cy="22" r="3" fill="#fff"/><circle cx="25" cy="22" r="3" fill="#fff"/><path d="M20 5v7" stroke="{c}" stroke-width="3"/><circle cx="20" cy="5" r="3" fill="{c}"/>',
        "share": f'<circle cx="30" cy="9" r="5" fill="{c}"/><circle cx="10" cy="20" r="5" fill="{c}"/><circle cx="30" cy="31" r="5" fill="{c}"/><path d="M14 18l12-7M14 22l12 7" stroke="{c}" stroke-width="3"/>',
        "cal": f'<rect x="5" y="8" width="30" height="27" rx="4" fill="none" stroke="{c}" stroke-width="3.4"/><path d="M5 16h30M13 4v8M27 4v8" stroke="{c}" stroke-width="3.4" stroke-linecap="round"/>',
        "search": f'<circle cx="17" cy="17" r="10" fill="none" stroke="{c}" stroke-width="3.6"/><path d="M25 25l10 10" stroke="{c}" stroke-width="4" stroke-linecap="round"/>',
    }
    return f'<svg width="{size}" height="{size}" viewBox="0 0 40 40">{paths[name]}</svg>'


def stars(n, size=34, on=GOLD, off="#E3DCCF"):
    star = "M20 3l5.2 10.6 11.7 1.7-8.5 8.2 2 11.6L20 29.6 9.6 35.1l2-11.6-8.5-8.2 11.7-1.7z"
    return '<span style="display:inline-flex;gap:3px">' + "".join(
        f'<svg width="{size}" height="{size}" viewBox="0 0 40 40"><path d="{star}" fill="{on if i < n else off}"/></svg>' for i in range(5)) + '</span>'


def cursor(label="", color=INK):
    tag = (f'<div style="position:absolute;left:30px;top:44px;background:{color};color:#fff;font:700 22px Inter;padding:4px 12px;border-radius:9px;white-space:nowrap">{esc(label)}</div>'
           if label else "")
    return (f'<div style="position:relative;width:150px;height:90px"><svg width="44" height="52" viewBox="0 0 44 52" style="position:absolute;left:0;top:0">'
            f'<path d="M4 3l34 22-15 3 8 17-7 3-8-17-12 10z" fill="{color}" stroke="#fff" stroke-width="3" stroke-linejoin="round"/></svg>{tag}</div>')


def avatar(letter, bg, size=54):
    return (f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{bg};color:#fff;display:flex;align-items:center;'
            f'justify-content:center;font:700 {int(size * .42)}px Inter;flex:none">{esc(letter)}</div>')


def ex_tag():
    return f'<span style="font:400 19px \'JetBrains Mono\';color:{MUTE};border:1.5px solid {MUTE};border-radius:8px;padding:2px 10px">example</span>'


def mono(text, color=MUTE, size=20):
    return f'<div style="font:400 {size}px \'JetBrains Mono\';color:{color};letter-spacing:1.5px">{text}</div>'


LCARD = ("background:#FFFFFF;border:2px solid #E6DED1;border-radius:24px;box-shadow:0 24px 50px rgba(60,40,20,.16);color:#1C1C1F;font-family:Inter")


# ---------------------------------------------------------------- composition helpers
class Scene:
    def __init__(self, lid):
        self.lid, self.sid, self.d = lid, "s" + lid[1:], dur(lid)
        self.body, self.js, self.css = "", "", ""
        self.seen = set()

    def el(self, name, style, inner, start=0.0, length=None, extra=""):
        """A clip with an inner wrapper (#sid-name-in) for tweens."""
        length = self.d - start if length is None else length
        self.body += (f'<div id="{self.sid}-{name}" class="clip abs" data-start="{start:.2f}" data-duration="{length:.2f}" style="{style}" {extra}>'
                      f'<div id="{self.sid}-{name}-in">{inner}</div></div>\n')
        return f"#{self.sid}-{name}-in"

    def tw(self, sel, frm, to, t):
        if sel.startswith("@"):
            sel = f"#{self.sid}-{sel[1:]}-in"
        if sel in self.seen:  # a later fromTo must not snap the element to its start values at load
            to = to[:-1] + ",immediateRender:false}"
        self.seen.add(sel)
        self.js += f'tl.fromTo("{sel}",{frm},{to},{max(t, 0):.3f});\n'

    def to(self, sel, to, t):
        if sel.startswith("@"):
            sel = f"#{self.sid}-{sel[1:]}-in"
        self.js += f'tl.to("{sel}",{to},{max(t, 0):.3f});\n'

    def pop(self, sel, t, frm="y:40,scale:.9,opacity:0", ease="back.out(1.7)", d=.32):
        self.tw(sel, "{" + frm + "}", "{y:0,x:0,scale:1,opacity:1,rotation:0,duration:" + f"{d}" + ',ease:"' + ease + '"}', t)


def background(sc):
    theme = THEME.get(sc.lid, "light")
    noise = ('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300">'
             '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
             '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .55 0"/></filter><rect width="300" height="300" filter="url(#n)"/></svg>')
    grain = f"url('data:image/svg+xml,{quote(noise)}')"
    bg = {"light": "background:radial-gradient(1200px 900px at 40% 35%, #FBF8F2, #EFE9DF 80%)",
          "black": "background:radial-gradient(900px 800px at 50% 45%, #2A1A16, #0E0E10 75%)",
          "red": f"background:radial-gradient(1100px 900px at 50% 40%, #FF6A3D, {RED} 70%)"}[theme]
    sc.el("bg", "left:0;top:0;width:1080px;height:1920px",
          f'<div style="width:1080px;height:1920px;{bg}"><div style="position:absolute;inset:0;background-image:{grain};opacity:.08"></div></div>',
          extra="data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion")


def headline(sc):
    theme = THEME.get(sc.lid, "light")
    toks = tokens(sc.lid)
    t0 = ft(sc.lid)
    groups = chunks(toks)
    plain = {"light": INK, "black": "#F4F1EC", "red": "#FFFFFF"}[theme]
    keyc = {"light": RED, "black": RED, "red": "#FFFFFF"}[theme]
    for gi, g in enumerate(groups):
        spans = ""
        for wi, t in enumerate(g):
            if t.get("key"):
                st = f"color:{keyc};font-family:'Playfair Display';font-style:italic;font-weight:400;font-size:80px"
            else:
                st = f"color:{plain}"
            spans += f'<span id="{sc.sid}-h{gi}w{wi}" class="hw" style="{st}">{esc(t["text"])}</span> '
        start = 0.0 if gi == 0 else round(t0 + g[0]["start"] - .02, 3)
        end = round(t0 + groups[gi + 1][0]["start"] - .02, 3) if gi + 1 < len(groups) else sc.d
        sc.el(f"h{gi}", "left:70px;top:236px;width:940px", f'<div class="hl">{spans}</div>', start=start, length=end - start)
        for wi, t in enumerate(g):
            sel = f"#{sc.sid}-h{gi}w{wi}"
            if sc.lid == "l01" and gi == 0:  # thumbnail: the opening words are already on screen at frame 0
                continue
            sc.tw(sel, "{opacity:0,y:18,filter:'blur(8px)'}", "{opacity:1,y:0,filter:'blur(0px)',duration:.2,ease:'power2.out'}", t0 + t["start"] - .03)
    sc.css += (".hl{font-family:Inter;font-weight:700;font-size:72px;line-height:1.12;letter-spacing:-1.5px}"
               ".hw{display:inline-block}")


def count_js(sc, sel, a, b, t, d=.5):
    """Tween a dollar amount in an element from a to b."""
    var = f"o{len(sc.js)}"
    sc.js += (f'const {var}={{v:{a}}};tl.to({var},{{v:{b},duration:{d},ease:"power2.out",'
              f'onUpdate:()=>{{const e=document.querySelector("{sel}");if(e)e.textContent="$"+Math.round({var}.v).toLocaleString("en-US");}}}},{t:.3f});\n')


def stamp(sc, name, text, x, y, t, rot=-9, size=66, color=RED):
    sc.el(name, f"left:{x}px;top:{y}px",
          f'<div style="border:9px solid {color};color:{color};font:700 {size}px Inter;letter-spacing:2px;padding:8px 28px;border-radius:18px;'
          f'transform:rotate({rot}deg);background:rgba(255,255,255,.82);white-space:nowrap">{esc(text)}</div>')
    sc.tw(f"@{name}", "{scale:2.6,opacity:0}", "{scale:1,opacity:1,duration:.2,ease:'power4.in'}", t)


# ---------------------------------------------------------------- presenter (one layer over the whole reel)
HOST_TOP = 1190
HEAD_X = 330  # head centre inside the 640 px frame


def host_comp():
    p = "hh"
    svg = host(p)
    # #hmv slides left/right, #hsc hops/punches/leans/shakes (origin at the chest), #hflip mirrors him on the left spot
    body = (f'<div id="host" class="clip abs" data-start="0" data-duration="{TOTAL}" style="left:0;top:{HOST_TOP}px;width:1080px;height:760px" '
            f'data-layout-allow-overflow data-layout-allow-overlap><div id="hmv" style="position:absolute;left:0;top:0;width:640px;height:760px">'
            f'<div id="hsc" style="width:640px;height:760px"><div id="hflip" style="width:640px;height:760px">{svg}</div></div></div></div>\n')
    js = ""
    # placement per scene: slide over the cut, flip when he lands on the left so his arms point into the frame
    prev = None
    for lid in IDS:
        spot = PLACE[lid]
        flip = spot == "L"
        x = SPOT[spot] - ((640 - HEAD_X) if flip else HEAD_X)
        t = SCENE_START[lid]
        if prev is None:
            js += f'tl.set("#hmv",{{x:{x}}},0);tl.set("#hflip",{{scaleX:{-1 if flip else 1},transformOrigin:"50% 50%"}},0);\n'
        elif spot != prev:
            js += (f'tl.to("#hmv",{{x:{x},duration:.26,ease:"power3.inOut"}},{max(t - .13, 0):.3f});'
                   f'tl.set("#hflip",{{scaleX:{-1 if flip else 1},transformOrigin:"50% 50%"}},{t:.3f});\n')
        prev = spot
    # body moves
    for lid, word, move, amt in MOVE_CUES:
        t = round(LSTART[lid] + LINES[lid]["words"][word_index(lid, word)]["start"] - .05, 3) if not (isinstance(word, int) and word == 0) else SCENE_START[lid]
        if move == "hop":
            js += f'tl.to("#hsc",{{y:-46,duration:.14,ease:"power2.out",yoyo:true,repeat:1}},{t:.3f});\n'
        elif move == "punch":
            js += f'tl.to("#hsc",{{scale:{amt},rotation:0,y:0,duration:.2,ease:"power3.out",transformOrigin:"50% 100%"}},{t:.3f});\n'
        elif move == "lean":
            js += f'tl.to("#hsc",{{scale:1.14,rotation:-4,y:-24,duration:.3,ease:"power3.out",transformOrigin:"50% 100%"}},{t:.3f});\n'
        elif move == "shake":
            n = int(amt / .05)
            js += (f'tl.set("#{p}-ghosts",{{opacity:1}},{t:.3f});'
                   f'tl.to("#hsc",{{x:14,duration:.05,yoyo:true,repeat:{n - 1},ease:"sine.inOut"}},{t:.3f});'
                   f'tl.to("#{p}-ghost0",{{x:-26,duration:.05,yoyo:true,repeat:{n - 1},ease:"sine.inOut"}},{t:.3f});'
                   f'tl.to("#{p}-ghost1",{{x:-52,duration:.05,yoyo:true,repeat:{n - 1},ease:"sine.inOut"}},{t:.3f});'
                   f'tl.set("#hsc",{{x:0}},{t + amt + .01:.3f});tl.set("#{p}-ghosts",{{opacity:0}},{t + amt + .01:.3f});\n')
    # expressions
    for lid, word, name in EXPR_CUES:
        t = SCENE_START[lid] if word == 0 else gt(lid, word) - .08
        js += expr_js(p, name, max(t, 0))
    # lip-sync + nods per line
    for lid in IDS:
        line = LINES[lid]
        b = LSTART[lid]
        prevq = None
        for i, v in enumerate(line["mouth"]):
            t = b + i / FPS
            q = 0 if v < .14 else (.45 if v < .4 else (.75 if v < .7 else 1))
            if q != prevq:
                js += (f'tl.set("#{p}-mo",{{scaleY:{max(q, .01)},opacity:{1 if q else 0},transformOrigin:"50% 0%"}},{t:.3f});'
                       f'tl.set("#{p}-mc",{{opacity:{0 if q else 1}}},{t:.3f});\n')
                prevq = q
        t_end = b + line["duration"]
        js += f'tl.set("#{p}-mo",{{scaleY:.01,opacity:0}},{t_end:.3f});tl.set("#{p}-mc",{{opacity:1}},{t_end:.3f});\n'
        ws = line["words"]
        for i, w in enumerate(ws):
            nxt = ws[i + 1]["start"] if i + 1 < len(ws) else w["end"] + .3
            d = min(.24, nxt - w["start"] - .02)
            if d < .09:
                continue
            rot = (2.4, -1.8, 1.4, -2.2)[i % 4]
            js += (f'tl.to(["#{p}-head","#{p}-hairback"],{{rotation:{rot},y:{-5 if i % 2 else 4},duration:{d:.2f},ease:"sine.inOut",'
                   f'svgOrigin:"330 450"}},{b + w["start"]:.3f});\n')
        for phrase in KEYS.get(lid, [])[:1]:  # brows lift on the first keyword
            first = norm(phrase.split()[0]).lstrip("$")[:4]
            k = next((i for i, x in enumerate(ws) if first and norm(x["text"]).startswith(first)), None)
            if k is None:
                continue
            js += (f'tl.to("#{p}-brows",{{y:-7,duration:.12,ease:"power2.out"}},{b + ws[k]["start"]:.3f});'
                   f'tl.to("#{p}-brows",{{y:0,duration:.25,ease:"power2.inOut"}},{b + ws[k]["start"] + .45:.3f});\n')
    # blinks
    bt = .9
    while bt + .2 < TOTAL:
        js += (f'tl.to("#{p}-eyes",{{scaleY:.08,duration:.06,ease:"none",svgOrigin:"330 290"}},{bt:.2f});'
               f'tl.to("#{p}-eyes",{{scaleY:1,duration:.08,ease:"none",svgOrigin:"330 290"}},{bt + .07:.2f});\n')
        bt += 2.9 if int(bt) % 2 else 2.3
    # breathing
    js += f'tl.fromTo("#{p}-body",{{scaleY:1}},{{scaleY:1.008,duration:1.7,yoyo:true,repeat:{int(TOTAL / 1.7)},ease:"sine.inOut",svgOrigin:"330 760"}},0);\n'
    # gestures
    cur = None
    shown = set()  # arms already brought in once: later entrances must not snap at load
    for lid, word, pose in POSE_CUES:
        ws = LINES[lid]["words"]
        t = max(LSTART[lid] + ws[word_index(lid, word)]["start"] - (.12 if isinstance(word, int) else .15), 0)
        if pose == cur:
            continue
        if cur:
            js += (f'tl.to("#{p}-arm-{cur}",{{y:340,rotation:6,duration:.2,ease:"power2.in",svgOrigin:"110 760"}},{t:.3f});'
                   f'tl.set("#{p}-arm-{cur}",{{opacity:0}},{t + .21:.3f});\n')
        if pose:
            if cur is None and t < .15:  # frame 0 is the thumbnail: start mid-wave
                js += f'tl.set("#{p}-arm-{pose}",{{opacity:1,y:0,rotation:0}},0);\n'
            else:
                ir = ",immediateRender:false" if pose in shown else ""
                js += (f'tl.fromTo("#{p}-arm-{pose}",{{opacity:1,y:340,rotation:-10}},{{y:0,rotation:0,duration:.34,ease:"back.out(1.5)",'
                       f'svgOrigin:"110 760"{ir}}},{t + (.12 if cur else 0):.3f});\n')
            shown.add(pose)
            look = {"aim": (-6, -3), "point": (-3, -4), "palm": (-2, 0), "thumb": (0, 0), "count": (-2, -1), "shrug": (0, -2), "cover": (0, 2)}[pose]
            js += f'tl.to("#{p}-look",{{x:{look[0]},y:{look[1]},duration:.2}},{t:.3f});\n'
        else:
            js += f'tl.to("#{p}-look",{{x:0,y:0,duration:.2}},{t:.3f});\n'
        cur = pose
    js += f'tl.to("#{p}-arm-palm",{{rotation:9,duration:.16,yoyo:true,repeat:5,ease:"sine.inOut",svgOrigin:"110 610"}},.2);\n'
    return composition("host", "", body, js, TOTAL, bg="transparent")


# ---------------------------------------------------------------- output
def longhand_fonts(text):
    """HyperFrames resolves bundled fonts from font-family declarations only, so expand every font: shorthand."""
    def sub(m):
        style = "italic" if m.group(1) else "normal"
        return f"font-style:{style};font-weight:{m.group(2)};font-size:{m.group(3)}px;font-family:{m.group(4).strip()}"
    return re.sub(r"font:\s*(italic\s+)?(\d{3})\s+(\d+)px\s+([^;\"]+)", sub, text)


def composition(sid, css, body, js, d, bg="#F3EFE7"):
    return longhand_fonts(
        "<template>\n<style>\n#root{position:absolute;inset:0;overflow:hidden;background:" + bg + "}\n.abs{position:absolute}\n" + css + "\n</style>\n"
        + f'<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">\n' + body + "</div>\n"
        + "<script>\n(() => {\nconst tl = gsap.timeline({ paused: true });\n" + js
        + f'window.__timelines["{sid}"] = tl;\n}})();\n</script>\n</template>\n')


def build():
    (OUT / "compositions").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "sfx").mkdir(parents=True, exist_ok=True)
    # sound effects are optional: point SFX_SRC at a folder of mp3s + manifest.json ({"name": {"duration": s}}) to add them
    manifest = json.loads((SFX_SRC / "manifest.json").read_text(encoding="utf-8")) if (SFX_SRC / "manifest.json").exists() else {}
    hosts = ""
    fns = SCENES
    for i, fn in enumerate(fns, 1):
        sc = fn()
        bg = {"light": "#F3EFE7", "black": "#0E0E10", "red": RED}[THEME.get(sc.lid, "light")]
        text = composition(sc.sid, sc.css, sc.body, sc.js, sc.d, bg=bg)
        (OUT / "compositions" / f"{sc.sid}.html").write_text(text, encoding="utf-8")
        hosts += (f'  <div id="{sc.sid}" data-composition-id="{sc.sid}" data-composition-src="compositions/{sc.sid}.html" '
                  f'data-start="{SCENE_START[sc.lid]}" data-duration="{sc.d}" data-track-index="{i}" data-track-kind="graphics" '
                  f'data-width="1080" data-height="1920" style="z-index:{i}"></div>\n')
        print(f"  {sc.sid} {SCENE_START[sc.lid]:6.2f}s +{sc.d:.2f}s")
    (OUT / "compositions" / "host.html").write_text(host_comp(), encoding="utf-8")
    hosts += (f'  <div id="host-layer" data-composition-id="host" data-composition-src="compositions/host.html" data-start="0" '
              f'data-duration="{TOTAL}" data-track-index="20" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:40"></div>\n')
    audio = ""
    for lid, line in LINES.items():
        audio += (f'  <audio id="vo-{lid}" class="clip" data-start="{LSTART[lid]}" data-duration="{line["duration"]}" '
                  f'data-track-index="30" data-volume="1" src="{line["file"]}"></audio>\n')
    busy = []  # end time per sfx track: each clip goes on the first track that is free, so none overlap
    for n, (t, name, vol) in enumerate(sorted(x for x in sfx_list() if x[1] in manifest)):
        shutil.copy2(SFX_SRC / f"{name}.mp3", OUT / "assets" / "sfx" / f"{name}.mp3")
        d = round(min(manifest[name]["duration"], TOTAL - t - .01), 2)
        k = next((i for i, e in enumerate(busy) if e <= t), None)
        if k is None:
            busy.append(0)
            k = len(busy) - 1
        busy[k] = t + d + .01
        audio += (f'  <audio id="sfx-{n}" class="clip" data-start="{t:.2f}" data-duration="{d}" data-track-index="{31 + k}" '
                  f'data-volume="{vol}" src="assets/sfx/{name}.mp3"></audio>\n')
    index = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ margin:0; width:1080px; height:1920px; overflow:hidden; background:#F3EFE7; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{hosts}{audio}</div>
<script>
  window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""
    (OUT / "index.html").write_text(index, encoding="utf-8")
    print(f"wrote {OUT} ({TOTAL}s)")



# ---------------------------------------------------------------- reel-specific helpers
def icon2(name, size=34, color="#fff"):
    c = color
    paths = {
        "pdf": f'<path d="M10 4h14l8 8v24H10z" fill="none" stroke="{c}" stroke-width="3.4" stroke-linejoin="round"/><text x="21" y="31" text-anchor="middle" font-family="Inter" font-weight="700" font-size="9" fill="{c}">PDF</text>',
        "play": f'<rect x="3" y="8" width="34" height="24" rx="7" fill="{c}"/><path d="M17 14l9 6-9 6z" fill="#fff"/>',
        "bookmark": f'<path d="M10 5h20v31l-10-7-10 7z" fill="{c}"/>',
        "download": f'<path d="M20 5v20M11 17l9 9 9-9M7 33h26" stroke="{c}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
        "moon": f'<path d="M27 6a14 14 0 1 0 8 22A12 12 0 0 1 27 6z" fill="{c}"/>',
        "branch": f'<circle cx="12" cy="8" r="4" fill="none" stroke="{c}" stroke-width="3"/><circle cx="12" cy="32" r="4" fill="none" stroke="{c}" stroke-width="3"/><circle cx="28" cy="14" r="4" fill="none" stroke="{c}" stroke-width="3"/><path d="M12 12v16M28 18c0 8-16 6-16 10" stroke="{c}" stroke-width="3" fill="none"/>',
        "lock": f'<rect x="8" y="18" width="24" height="18" rx="4" fill="{c}"/><path d="M13 18v-5a7 7 0 0 1 14 0v5" stroke="{c}" stroke-width="3.6" fill="none"/>',
        "headphones": f'<path d="M6 26v-6a14 14 0 0 1 28 0v6" stroke="{c}" stroke-width="3.6" fill="none"/><rect x="4" y="24" width="8" height="12" rx="3" fill="{c}"/><rect x="28" y="24" width="8" height="12" rx="3" fill="{c}"/>',
        "globe": f'<circle cx="20" cy="20" r="15" fill="none" stroke="{c}" stroke-width="3.2"/><path d="M5 20h30M20 5c6 6 6 24 0 30M20 5c-6 6-6 24 0 30" stroke="{c}" stroke-width="2.6" fill="none"/>',
    }
    if name not in paths:
        return icon(name, size, color)
    return f'<svg width="{size}" height="{size}" viewBox="0 0 40 40">{paths[name]}</svg>'


def tile(name, letter, col, size=86, dim=False):
    """Generic app tile: coloured rounded square with the initial (not the real logo) and the name under it."""
    op = ".28" if dim else "1"
    return (f'<div style="width:{size + 40}px;text-align:center;opacity:{op}">'
            f'<div style="width:{size}px;height:{size}px;margin:0 auto;border-radius:{int(size * .28)}px;background:{col};color:#fff;'
            f'display:flex;align-items:center;justify-content:center;font:700 {int(size * .48)}px Inter;box-shadow:0 10px 24px rgba(0,0,0,.18)">{letter}</div>'
            f'<div style="margin-top:10px;font:700 21px Inter;color:{INK};white-space:nowrap">{esc(name)}</div></div>')


def tool_head(i, chip):
    """Card header for tool i: tile + name + green FREE chip with the limit."""
    name, letter, col = TOOLS[i]
    return (f'<div style="display:flex;align-items:center;gap:18px;margin-bottom:18px">'
            f'<div style="width:66px;height:66px;border-radius:18px;background:{col};color:#fff;display:flex;align-items:center;justify-content:center;font:700 34px Inter">{letter}</div>'
            f'<div style="flex:1"><div style="font:700 36px Inter;letter-spacing:-.5px">{esc(name)}</div>'
            f'<div style="margin-top:4px;display:inline-block;background:#E5F5EC;color:{GREEN};font:700 19px \'JetBrains Mono\';padding:4px 12px;border-radius:8px">{chip}</div></div></div>')


def meta_bar(sc, value):
    """'// 03 - topic' left, TOOLS UNLOCKED n/7 right. Returns the counter selector."""
    theme = THEME.get(sc.lid, "light")
    mute = {"light": MUTE, "black": "#8D8A86", "red": "#FFE1D6"}[theme]
    acc = {"light": RED, "black": RED, "red": "#FFFFFF"}[theme]
    n, topic = META[sc.lid]
    sc.el("meta", "left:70px;top:176px;width:940px",
          f'<div style="display:flex;justify-content:space-between;font:400 24px \'JetBrains Mono\';color:{mute};letter-spacing:2px">'
          f'<span>// {n} &mdash; {esc(topic)}</span><span>TOOLS UNLOCKED <b id="{sc.sid}-cnt" style="color:{acc};font-weight:700">{value}</b><b style="color:{acc}">/7</b></span></div>')
    return f"#{sc.sid}-cnt"


def base(sc, value):
    background(sc)
    cnt = meta_bar(sc, value)
    headline(sc)
    return cnt


def tick(sc, cnt):
    """Tick TOOLS UNLOCKED on the scene's trigger word with a +1 pop."""
    a, b, word = UNLOCK[sc.lid]
    t = at(sc.lid, word)
    var = f"u{sc.sid}"  # one stepped tween drives the number, so seeking back and forth stays right
    sc.js += (f'const {var}={{v:{a}}};tl.to({var},{{v:{b},duration:.05,ease:"steps(1)",onUpdate:()=>{{'
              f'const e=document.querySelector("{cnt}");if(e)e.textContent=String(Math.round({var}.v));}}}},{t:.3f});\n')
    sc.el("plus", "left:860px;top:214px;width:150px",
          f'<div style="text-align:right;font:700 30px Inter;color:{GREEN}">+1 free</div>', start=t, length=1.1)
    sc.tw("@plus", "{y:10,opacity:0}", "{y:-6,opacity:1,duration:.25,ease:'power2.out'}", t)
    sc.to("@plus", "{y:-30,opacity:0,duration:.35,ease:'power2.in'}", t + .7)
    return t


def card(sc, name, inner, top=540, t=.05, width=860, zoom=1.15):
    """Tool card centred under the headline, zoomed up so the small UI text reads on a phone."""
    sc.el(name, f"left:{int((1080 - width * zoom) / 2)}px;top:{top}px",
          f'<div style="zoom:{zoom}"><div style="{LCARD};width:{width}px;padding:28px 32px">{inner}</div></div>')
    sc.pop(f"@{name}", t, frm="y:60,opacity:0", d=.32)


# ---------------------------------------------------------------- the scenes
def s01():
    sc = Scene("l01")
    base(sc, 1)
    grid = ""
    for i, (n, l, c) in enumerate(TOOLS):
        grid += f'<div id="s01-t{i}" style="position:relative">{tile(n, l, c, 104)}' + (
            "" if i == 0 else f'<div style="position:absolute;right:20px;top:-8px;width:40px;height:40px;border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center">{icon2("lock", 22)}</div>') + '</div>'
    sc.el("grid", "left:70px;top:560px;width:940px",
          f'<div style="display:grid;grid-template-columns:repeat(4,1fr);row-gap:36px;justify-items:center">{grid}</div>')
    for i in range(1, 7):
        sc.js += f'tl.set("#s01-t{i}",{{opacity:.3}},0);\n'
    t_m = at("l01", "most")
    sc.tw("#s01-t0", "{scale:1}", "{scale:1.18,duration:.18,yoyo:true,repeat:1,ease:'power2.out'}", t_m)
    sc.el("free", "left:600px;top:1030px",
          f'<div style="background:{RED};color:#fff;font:700 40px Inter;padding:10px 26px;border-radius:999px;transform:rotate(-4deg)">ALL FREE</div>')
    sc.pop("@free", at("l01", "free") - .05, frm="scale:1.8,opacity:0", ease="power4.out", d=.25)
    return sc


def s02():
    sc = Scene("l02")
    base(sc, 1)
    grid = "".join(f'<div id="s02-t{i}">{tile(n, l, c, 96)}</div>' for i, (n, l, c) in enumerate(TOOLS[1:], 1))
    sc.el("grid", "left:70px;top:560px;width:940px",
          f'<div style="display:grid;grid-template-columns:repeat(3,1fr);row-gap:34px;justify-items:center">{grid}</div>')
    t_o = at("l02", "other")
    for i in range(1, 7):
        sc.tw(f"#s02-t{i}", "{opacity:.3,scale:.9}", "{opacity:1,scale:1,duration:.22,ease:'back.out(2)'}", t_o + (i - 1) * .09)
    sc.el("save", "left:140px;top:1000px",
          f'<div style="display:flex;align-items:center;gap:14px;background:{INK};color:#fff;font:700 32px Inter;padding:16px 30px;border-radius:18px">'
          f'{icon2("bookmark", 34, GOLD)}Save this</div>')
    sc.pop("@save", at("l02", "save") - .1, frm="y:40,opacity:0,scale:.8", ease="back.out(2)")
    return sc


def s03():
    sc = Scene("l03")
    cnt = base(sc, 1)
    t_p = at("l03", "pdfs")
    srcs = (f'<div style="display:flex;gap:16px">'
            f'<div id="s03-a" style="display:flex;align-items:center;gap:10px;border:2px solid #E6DED1;border-radius:14px;padding:12px 18px;font:700 24px Inter">{icon2("pdf", 34, RED)}report.pdf</div>'
            f'<div id="s03-b" style="display:flex;align-items:center;gap:10px;border:2px solid #E6DED1;border-radius:14px;padding:12px 18px;font:700 24px Inter">{icon2("play", 34, "#FF0033")}youtube.com/...</div></div>')
    bars = "".join(f'<div style="width:10px;height:{h}px;border-radius:5px;background:{INK}"></div>'
                   for h in (18, 34, 52, 28, 60, 40, 22, 48, 64, 30, 44, 20, 56, 36, 26, 50, 32, 58, 24, 42))
    audio = (f'<div id="s03-au" style="margin-top:22px;display:flex;align-items:center;gap:18px;background:#F4EFE7;border-radius:18px;padding:18px 22px">'
             f'<div style="width:60px;height:60px;border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center">{icon2("headphones", 32)}</div>'
             f'<div style="flex:1"><div style="font:700 26px Inter">Audio Overview</div>'
             f'<div id="s03-wave" style="display:flex;align-items:center;gap:5px;height:66px;margin-top:4px">{bars}</div></div></div>')
    video = (f'<div id="s03-vi" style="margin-top:16px;display:flex;align-items:center;gap:18px;background:#F4EFE7;border-radius:18px;padding:18px 22px">'
             f'<div style="width:60px;height:60px;border-radius:14px;background:{RED};display:flex;align-items:center;justify-content:center">{icon2("play", 34, "#fff")}</div>'
             f'<div style="font:700 26px Inter">Video Overview</div></div>')
    card(sc, "nb", tool_head(1, "FREE &middot; 3 AUDIO + 3 VIDEO / DAY") + srcs + audio + video)
    sc.tw("#s03-a", "{x:-80,opacity:0}", "{x:0,opacity:1,duration:.25}", t_p - .05)
    sc.tw("#s03-b", "{x:80,opacity:0}", "{x:0,opacity:1,duration:.25}", at("l03", "youtube") - .05)
    sc.tw("#s03-au", "{opacity:0,y:20}", "{opacity:1,y:0,duration:.25}", at("l03", "podcast") - .1)
    sc.tw("#s03-wave", "{scaleY:.4}", "{scaleY:1,duration:.25,yoyo:true,repeat:7,ease:'sine.inOut',transformOrigin:'50% 50%'}", at("l03", "podcast"))
    sc.tw("#s03-vi", "{opacity:0,y:20}", "{opacity:1,y:0,duration:.25}", at("l03", "video") - .1)
    tick(sc, cnt)
    return sc


def s04():
    sc = Scene("l04")
    cnt = base(sc, 2)
    url = (f'<div style="display:flex;align-items:center;gap:12px;border:2px solid #E6DED1;border-radius:999px;padding:12px 20px;font:400 26px Inter;color:#55504A">'
           f'{icon2("globe", 30, MUTE)}<span id="s04-url"></span><span style="color:{RED}">|</span></div>')
    sw = "".join(f'<div style="width:62px;height:62px;border-radius:14px;background:{c}"></div>' for c in ("#6B3E26", "#E8B04A", "#F6EBDD", "#2F5D50"))
    dna = (f'<div id="s04-dna" style="margin-top:20px;display:flex;align-items:center;gap:14px">{mono("BUSINESS DNA", MUTE, 20)}{sw}'
           f'<div style="font-family:\'Playfair Display\';font-style:italic;font-size:40px;margin-left:8px">Aa</div></div>')
    posts = ""
    for i, (txt, bg) in enumerate((("Fresh brew, 7 AM", "#6B3E26"), ("Weekend 2-for-1", "#E8B04A"), ("Meet our baker", "#2F5D50"))):
        posts += (f'<div id="s04-p{i}" style="width:250px;height:250px;border-radius:18px;background:{bg};color:#fff;padding:20px;display:flex;flex-direction:column;justify-content:flex-end;'
                  f'font:700 26px Inter;box-shadow:0 12px 24px rgba(0,0,0,.18)">{esc(txt)}<div style="font:400 17px \'JetBrains Mono\';opacity:.8;margin-top:6px">your cafe</div></div>')
    card(sc, "pm", tool_head(2, "FREE &middot; GOOGLE LABS &middot; IN INDIA") + url + dna +
         f'<div style="display:flex;gap:20px;margin-top:22px">{posts}</div><div style="margin-top:14px">{ex_tag()}</div>')
    t_w = at("l04", "website")
    sc.js += (f'const s04o={{v:0}};tl.to(s04o,{{v:13,duration:.5,ease:"none",onUpdate:()=>{{const e=document.querySelector("#s04-url");'
              f'if(e)e.textContent="yourcafe.com".slice(0,Math.round(s04o.v));}}}},{t_w - .3:.3f});\n')
    sc.tw("#s04-dna", "{opacity:0,x:-30}", "{opacity:1,x:0,duration:.25}", t_w + .3)
    t_po = at("l04", "posts")
    for i in range(3):
        sc.tw(f"#s04-p{i}", "{opacity:0,y:40,rotation:-6}", "{opacity:1,y:0,rotation:0,duration:.3,ease:'back.out(1.8)'}", t_po - .25 + i * .12)
    tick(sc, cnt)
    return sc


def s05():
    sc = Scene("l05")
    cnt = base(sc, 3)
    prompt = (f'<div style="background:#F4EFE7;border-radius:16px;padding:14px 18px;font:700 26px Inter">'
              f'&ldquo;<span id="s05-typed"></span>&rdquo;</div>')
    rows = "".join(f'<div id="s05-r{i}" style="height:{h}px;border-radius:10px;background:{c};margin-top:10px"></div>'
                   for i, (h, c) in enumerate(((44, "#7C5CFF"), (110, "#EDE7FF"), (34, "#E6DED1"), (34, "#E6DED1"), (56, INK))))
    phone = (f'<div style="width:300px;border:6px solid {INK};border-radius:38px;padding:24px 18px 30px;background:#fff">'
             f'<div style="width:90px;height:8px;border-radius:4px;background:{INK};margin:0 auto 8px"></div>{rows}</div>')
    exp = (f'<div style="display:flex;flex-direction:column;gap:18px">'
           f'<div id="s05-fig" style="display:flex;align-items:center;gap:12px;border:2px solid #E6DED1;border-radius:14px;padding:16px 22px;font:700 28px Inter">{icon2("download", 30, INK)}Figma</div>'
           f'<div id="s05-code" style="display:flex;align-items:center;gap:12px;border:2px solid #E6DED1;border-radius:14px;padding:16px 22px;font:700 28px \'JetBrains Mono\'">&lt;/&gt; HTML/CSS</div></div>')
    card(sc, "st", tool_head(3, "GOOGLE LABS") + prompt +
         f'<div style="display:flex;gap:40px;align-items:center;margin-top:22px">{phone}{exp}</div>', top=520, zoom=1.04)  # tallest card: keep clear of his hair
    p = "a booking app for my salon"
    t_o = at("l05", "designs")
    sc.js += (f'const s05o={{v:0}};tl.to(s05o,{{v:{len(p)},duration:.7,ease:"none",onUpdate:()=>{{const e=document.querySelector("#s05-typed");'
              f'if(e)e.textContent={json.dumps(p)}.slice(0,Math.round(s05o.v));}}}},{t_o - .2:.3f});\n')
    for i in range(5):
        sc.tw(f"#s05-r{i}", "{scaleX:0}", "{scaleX:1,duration:.2,ease:'power2.out',transformOrigin:'0% 50%'}", at("l05", "screen") + i * .1)
    sc.tw("#s05-fig", "{opacity:0,x:40}", "{opacity:1,x:0,duration:.22}", at("l05", "figma") - .1)
    sc.tw("#s05-code", "{opacity:0,x:40}", "{opacity:1,x:0,duration:.22}", at("l05", "code") - .1)
    tick(sc, cnt)
    return sc


def s06():
    sc = Scene("l06")
    cnt = base(sc, 4)
    bar = (f'<div style="display:flex;align-items:center;gap:10px;background:#F4EFE7;border-radius:12px;padding:10px 16px;font:400 22px \'JetBrains Mono\';color:#55504A">'
           f'{icon2("globe", 26, MUTE)}aistudio.google.com</div>')
    model = (f'<div id="s06-model" style="margin-top:18px;display:flex;align-items:center;justify-content:space-between;border:2px solid #E6DED1;border-radius:14px;padding:14px 18px">'
             f'<span style="font:700 26px Inter">Model: <span style="color:#1A73E8">newest Gemini</span></span><span style="font:400 22px Inter;color:{MUTE}">&#9662;</span></div>')
    chat = (f'<div id="s06-q" style="margin-top:16px;margin-left:auto;width:fit-content;background:{INK};color:#fff;font:700 25px Inter;padding:12px 18px;border-radius:16px 16px 4px 16px">Build me an invoice calculator</div>'
            f'<div id="s06-a" style="margin-top:12px;width:fit-content;background:#EEF3FE;font:400 24px Inter;padding:12px 18px;border-radius:16px 16px 16px 4px">Here’s your app &darr;</div>'
            f'<div id="s06-app" style="margin-top:12px;border:2px dashed #1A73E8;border-radius:14px;padding:16px 18px;display:flex;justify-content:space-between;font:700 26px Inter">'
            f'<span>Total</span><span style="color:#1A73E8">&#8377;12,400</span></div>')
    card(sc, "as", tool_head(4, "FREE IN ALL AVAILABLE REGIONS") + bar + model + chat +
         f'<div id="s06-run" style="margin-top:16px;display:inline-block;background:#1A73E8;color:#fff;font:700 24px Inter;padding:10px 26px;border-radius:12px">Run</div>')
    t_n = at("l06", "newest")
    sc.tw("#s06-model", "{opacity:0,y:20}", "{opacity:1,y:0,duration:.22}", t_n - .1)
    sc.tw("#s06-q", "{opacity:0,y:20}", "{opacity:1,y:0,duration:.22}", t_n + .4)
    sc.tw("#s06-run", "{scale:1}", "{scale:.88,duration:.08,yoyo:true,repeat:1}", t_n + .7)
    sc.tw("#s06-a", "{opacity:0,y:20}", "{opacity:1,y:0,duration:.22}", at("l06", "right") - .2)
    sc.tw("#s06-app", "{opacity:0,scale:.9}", "{opacity:1,scale:1,duration:.25,ease:'back.out(2)'}", at("l06", "browser") - .2)
    tick(sc, cnt)
    return sc


def s07():
    sc = Scene("l07")
    cnt = base(sc, 5)
    code = "".join(f'<div style="font:400 21px \'JetBrains Mono\';color:{c};white-space:pre">{esc(l)}</div>' for l, c in (
        ("function bookTable(day) {", "#9CDCFE"), ("  const slot = findFree(day)", "#D4D4D4"), ("  return confirm(slot)", "#D4D4D4"), ("}", "#9CDCFE")))
    editor = (f'<div style="background:#1E1E24;border-radius:16px;padding:18px 20px">{code}</div>')
    agents = ""
    for i, (who, task, w) in enumerate((("Agent 1", "building the UI", 82), ("Agent 2", "writing tests", 64), ("Agent 3", "checking in browser", 48))):
        agents += (f'<div id="s07-g{i}" style="margin-top:14px;display:flex;align-items:center;gap:16px">'
                   f'<div style="width:46px;height:46px;border-radius:50%;background:#0F9D58;color:#fff;display:flex;align-items:center;justify-content:center;font:700 20px Inter">{i + 1}</div>'
                   f'<div style="flex:1"><div style="font:700 24px Inter">{who} <span style="font-weight:400;color:#55504A">&middot; {task}</span></div>'
                   f'<div style="height:12px;border-radius:6px;background:#EEE7DC;margin-top:6px;overflow:hidden"><div id="s07-b{i}" style="height:12px;width:{w}%;background:#0F9D58;transform-origin:0 50%"></div></div></div></div>')
    card(sc, "ag", tool_head(5, "$0 INDIVIDUAL PLAN") + editor + agents)
    t_a = at("l07", "agents")
    for i in range(3):
        sc.tw(f"#s07-g{i}", "{opacity:0,x:-30}", "{opacity:1,x:0,duration:.22}", t_a - .2 + i * .12)
        sc.tw(f"#s07-b{i}", "{scaleX:0}", "{scaleX:1,duration:1.2,ease:'power1.out'}", t_a + i * .12)
    tick(sc, cnt)
    return sc


def s08():
    sc = Scene("l08")
    cnt = base(sc, 6)
    issue = (f'<div style="display:flex;align-items:center;gap:14px;border:2px solid #E6DED1;border-radius:14px;padding:14px 18px">'
             f'{icon2("branch", 34, INK)}<div style="flex:1;font:700 26px Inter">Issue #42 &middot; login button broken</div>'
             f'<span id="s08-lab" style="background:#C2185B;color:#fff;font:700 20px Inter;padding:4px 12px;border-radius:999px">jules</span></div>')
    night = (f'<div id="s08-night" style="margin-top:18px;display:flex;align-items:center;gap:16px;background:#1B1F3A;color:#fff;border-radius:16px;padding:18px 22px">'
             f'{icon2("moon", 40, "#FFD36B")}<div style="font:700 26px Inter">You: asleep <span style="font-weight:400;opacity:.7">&middot; Jules: working</span></div></div>')
    pr = (f'<div id="s08-pr" style="margin-top:16px;display:flex;align-items:center;gap:14px;background:#E5F5EC;border-radius:16px;padding:18px 22px">'
          f'<div style="width:46px;height:46px;border-radius:50%;background:{GREEN};display:flex;align-items:center;justify-content:center">{icon("check", 28)}</div>'
          f'<div style="font:700 26px Inter">Fix ready for review &middot; 7:02 AM</div></div>')
    card(sc, "jl", tool_head(6, "15 TASKS / DAY") + issue + night + pr)
    sc.tw("#s08-lab", "{scale:0}", "{scale:1,duration:.2,ease:'back.out(2.5)'}", at("l08", "jules") - .05)
    sc.tw("#s08-night", "{opacity:0,y:20}", "{opacity:1,y:0,duration:.25}", at("l08", "sleep") - .2)
    sc.tw("#s08-pr", "{opacity:0,y:20}", "{opacity:1,y:0,duration:.25,ease:'back.out(1.8)'}", at("l08", "fifteen") - .3)
    tick(sc, cnt)
    return sc


def s09():
    sc = Scene("l09")
    base(sc, 7)
    tiles = "".join(f'<div id="s09-t{i}">{tile(n, l, c, 84).replace(f"color:{INK}", "color:#E9E5DF")}</div>' for i, (n, l, c) in enumerate(TOOLS))
    sc.el("row", "left:40px;top:560px;width:1000px",
          f'<div style="display:grid;grid-template-columns:repeat(4,1fr);row-gap:30px;justify-items:center">{tiles}</div>')
    t_s = at("l09", "shuts")
    for i in range(7):
        sc.tw(f"#s09-t{i}", "{rotation:0,x:0}", "{rotation:" + ("4" if i % 2 else "-4") + ",x:" + ("6" if i % 2 else "-6") + ",duration:.06,yoyo:true,repeat:7,ease:'sine.inOut'}", t_s + i * .03)
    sc.el("catch", "left:0;top:1000px;width:1080px",
          f'<div style="text-align:center;font-family:\'Playfair Display\';font-style:italic;font-size:120px;color:{RED};text-shadow:0 0 60px rgba(238,68,35,.5)">the catch.</div>')
    sc.pop("@catch", at("l09", "catch") - .1, frm="scale:1.8,opacity:0", ease="power4.out", d=.3)
    return sc


def s10():
    sc = Scene("l10")
    base(sc, 7)
    rows = (("Whisk", "W", "#9C6ADE", "GONE &middot; APR 30, 2026", "whisk"), ("Gemini CLI", "G", "#4C6FFF", "REPLACED &middot; JUN 18, 2026", "gemini"),
            ("Opal", "O", "#00A6A6", "STOPS &middot; NOV 17, 2026", "opal"))
    for i, (n, l, c, when, word) in enumerate(rows):
        r = (f'<div style="width:880px;display:flex;align-items:center;gap:22px;background:#fff;border-radius:22px;padding:20px 26px;box-shadow:0 18px 36px rgba(0,0,0,.2)">'
             f'<div style="width:72px;height:72px;border-radius:18px;background:{c};color:#fff;display:flex;align-items:center;justify-content:center;font:700 36px Inter;filter:grayscale(1)">{l}</div>'
             f'<div style="flex:1"><div id="s10-n{i}" style="position:relative;display:inline-block;font:700 38px Inter;color:{INK}">{n}'
             f'<div id="s10-x{i}" style="position:absolute;left:-6px;right:-6px;top:52%;height:6px;background:{RED};transform-origin:0 50%"></div></div>'
             f'<div style="font:700 22px \'JetBrains Mono\';color:{RED};margin-top:4px">{when}</div></div></div>')
        sc.el(f"r{i}", f"left:100px;top:{560 + i * 150}px", r)
        t = at("l10", word) - .08
        sc.pop(f"@r{i}", t, frm="x:-120,opacity:0", ease="back.out(1.6)")
        sc.tw(f"#s10-x{i}", "{scaleX:0}", "{scaleX:1,duration:.22,ease:'power2.out'}", t + .3)
    return sc


def s11():
    sc = Scene("l11")
    base(sc, 7)
    items = (("Use them while they’re free", "check", GREEN, "use"), ("Export everything you make", "download", INK, "export"))
    for i, (txt, ic, col, word) in enumerate(items):
        c = (f'<div style="{LCARD};width:860px;padding:26px 30px;display:flex;align-items:center;gap:22px">'
             f'<div style="width:66px;height:66px;border-radius:50%;background:{col};display:flex;align-items:center;justify-content:center;flex:none">{icon2(ic, 38)}</div>'
             f'<div style="font:700 36px Inter">{esc(txt)}</div></div>')
        sc.el(f"c{i}", f"left:{110 + i * 20}px;top:{580 + i * 170}px", c)
        sc.pop(f"@c{i}", at("l11", word) - .12, frm="x:-80,opacity:0", ease="back.out(1.6)")
    return sc


def s12():
    sc = Scene("l12")
    base(sc, 7)
    share = (f'<div style="{LCARD};width:840px;padding:24px 28px">'
             f'<div style="display:flex;align-items:center;gap:14px;font:700 30px Inter">{icon("share", 34, INK)}Send to</div>'
             f'<div style="display:flex;gap:22px;margin-top:20px">'
             + "".join(f'<div style="text-align:center;width:120px">{avatar(n[0], c, 84)}<div style="font:400 21px Inter;margin-top:8px;color:#55504A">{n}</div></div>'
                       for n, c in (("Ravi", "#F59E0B"), ("Anu", "#A855F7"), ("Dev", "#10B981"), ("Zoya", "#3B82F6")))
             + f'<div style="flex:1"></div><div id="s12-send" style="align-self:center;background:{RED};color:#fff;font:700 26px Inter;padding:14px 26px;border-radius:14px">Send</div></div></div>')
    sc.el("share", "left:120px;top:560px", share)
    sc.pop("@share", at("l12", "send") - .15, frm="y:60,opacity:0", d=.3)
    sc.tw("#s12-send", "{scale:1}", "{scale:.88,duration:.08,yoyo:true,repeat:1}", at("l12", "pays"))
    links = "".join(f'<div style="font:400 22px \'JetBrains Mono\';color:#55504A;margin-top:6px">{u}</div>' for u in (
        "gemini.google.com", "notebooklm.google", "labs.google.com/pomelli", "stitch.withgoogle.com", "aistudio.google.com", "antigravity.google", "jules.google"))
    cap = (f'<div style="{LCARD};width:600px;padding:22px 26px">{mono("CAPTION &darr;", RED, 22)}{links}</div>')
    sc.el("cap", "left:120px;top:900px", cap)
    sc.pop("@cap", at("l12", "links") - .15, frm="y:60,opacity:0", d=.3)
    sc.el("handle", "left:120px;top:1300px;width:470px",
          f'<div style="font:400 26px \'JetBrains Mono\';color:{MUTE};letter-spacing:2px;line-height:1.5">FOLLOW {HANDLE.upper()}<br>FOR FREE AI TOOLS</div>')
    sc.pop("@handle", ft("l12") + LINES["l12"]["duration"] + .1)
    return sc


SCENES = (s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12)


def sfx_list():
    """(time, name, volume) - kept well under the voice."""
    S = SCENE_START
    s = [(.12, "whoosh-short", .15), (S["l01"] + at("l01", "most"), "ping", .16), (S["l01"] + at("l01", "free") - .05, "pop", .18)]
    s += [(S["l02"] + at("l02", "other") + i * .09, "click-soft", .13) for i in range(6)]
    s += [(S["l02"] + at("l02", "save") - .1, "chime", .14)]
    for lid in ("l03", "l04", "l05", "l06", "l07", "l08"):
        s += [(S[lid] - .05, "whoosh-short", .13), (S[lid] + at(lid, UNLOCK[lid][2]), "pop", .17)]
    s += [(S["l04"] + at("l04", "website") - .3, "typing", .12), (S["l05"] + at("l05", "designs") - .2, "typing", .12),
          (S["l06"] + at("l06", "newest") + .7, "click", .16), (S["l08"] + at("l08", "fifteen") - .3, "notification", .14)]
    s += [(S["l09"] + at("l09", "catch") - .1, "impact-bass-1", .26), (S["l10"], "whoosh", .18)]
    s += [(S["l10"] + at("l10", w) + .22, "impact-bass-1", .16) for w in ("whisk", "gemini", "opal")]
    s += [(S["l11"] + at("l11", w) - .1, "chime", .14) for w in ("use", "export")]
    s += [(S["l12"] + at("l12", "pays"), "click", .16), (S["l12"] + at("l12", "links") - .1, "pop", .16)]
    return s


if __name__ == "__main__":
    build()
