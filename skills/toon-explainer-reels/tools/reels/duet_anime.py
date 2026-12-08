"""Anime-style presenter for explainer reels: messy red hair with blue and yellow streaks, big pink-red eyes, blush,
grey hoodie with drawstrings and red backpack straps. Flat cel shading with soft gradients and warm dark line art.

Same rig as tools/reels/duet_host.py, so a reel can swap one for the other:
one 640 x 760 bust frame (head centre x=330, chin y~470, frame bottom = chest), arms reach past the left edge.
  #<p>-head and #<p>-hairback (tilt / nod together, origin 330,450), #<p>-eyes (blink: scaleY, origin 330,290),
  #<p>-look (pupils: x/y), #<p>-brows (raise: y), #<p>-mo (open mouth: scaleY 0..1), #<p>-mc (closed mouth),
  #<p>-body (breathing), #<p>-arm-<pose> for pose in POSES (each starts hidden).
Expressions: swappable face parts (#<p>-<part> for part in PARTS) switched per word by expr_js(p, name, t);
EXPR lists which parts each expression shows. #<p>-facepalm is the hand over the face, #<p>-ghosts holds two faded
copies of the arms for motion-blur shakes (opacity 0 until a shake).
Usage: from duet_anime import host, POSES, EXPR, expr_js; svg = host("h", expr="neutral")
"""

SKIN = dict(base="#FCE3D3", light="#FFF1E8", shade="#F1BFA8", deep="#D98F78", lip="#C9645A")
HAIR = dict(base="#D7362C", light="#F2654B", shade="#A11F22", deep="#6E1418")
BLUE, YELLOW = "#2F6BD8", "#F5C531"
HOOD = dict(base="#E4E7EE", light="#F4F6FA", shade="#B8BECB", deep="#8E95A6")
STRAP = dict(base="#C9302C", shade="#8E1E1E")
LINE = "#3B2424"
POSES = ("point", "aim", "palm", "thumb", "count", "shrug", "cover")
PARTS = ("eyeL", "eyeR", "eyeLshut", "eyeRshut", "eyesWide", "lids", "mc-n", "mc-smile", "mc-smirk", "mc-flat", "mc-wavy",
         "mc-o", "mo-n", "mo-o", "brow-n", "brow-up", "brow-worry", "brow-smirk", "brow-flat", "sweat", "facepalm")
EXPR = {
    "neutral": "eyeL eyeR mc-n mo-n brow-n",
    "happy": "eyeLshut eyeRshut mc-smile mo-n brow-n",
    "wink": "eyeL eyeRshut mc-smirk mo-n brow-smirk",
    "shocked": "eyesWide mc-o mo-o brow-up",
    "worried": "eyeL eyeR mc-wavy mo-n brow-worry sweat",
    "smirk": "eyeL eyeR lids mc-smirk mo-n brow-smirk",
    "facepalm": "eyeL eyeR mc-flat mo-n brow-worry facepalm",
    "deadpan": "eyeL eyeR lids mc-flat mo-n brow-flat",
}


def expr_js(p, name, t):
    """GSAP lines that switch the face to EXPR[name] at time t, with a small entrance for the showy parts."""
    on = EXPR[name].split()
    vis = ",".join(f'"#{p}-{x}"' for x in on)
    hid = ",".join(f'"#{p}-{x}"' for x in PARTS if x not in on)
    js = f'tl.set([{vis}],{{opacity:1}},{t:.3f});tl.set([{hid}],{{opacity:0}},{t:.3f});\n'
    if "sweat" in on:
        js += f'tl.fromTo("#{p}-sweat",{{y:-14,scale:.4}},{{y:10,scale:1,duration:.5,ease:"power2.in",svgOrigin:"478 210",immediateRender:false}},{t:.3f});\n'
    if "facepalm" in on:
        js += f'tl.fromTo("#{p}-facepalm",{{y:380,rotation:-8}},{{y:0,rotation:0,duration:.22,ease:"power3.out",svgOrigin:"200 760",immediateRender:false}},{t:.3f});\n'
    return js


def _defs(p):
    return f"""<defs>
<radialGradient id="{p}-gFace" cx="45%" cy="40%" r="70%"><stop offset="0" stop-color="{SKIN['light']}"/><stop offset=".7" stop-color="{SKIN['base']}"/><stop offset="1" stop-color="{SKIN['shade']}"/></radialGradient>
<linearGradient id="{p}-gNeck" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKIN['deep']}"/><stop offset=".55" stop-color="{SKIN['shade']}"/><stop offset="1" stop-color="{SKIN['base']}"/></linearGradient>
<linearGradient id="{p}-gHair" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="{HAIR['light']}"/><stop offset=".45" stop-color="{HAIR['base']}"/><stop offset="1" stop-color="{HAIR['shade']}"/></linearGradient>
<linearGradient id="{p}-gHood" x1="0" y1="0" x2="1" y2=".3"><stop offset="0" stop-color="{HOOD['light']}"/><stop offset=".55" stop-color="{HOOD['base']}"/><stop offset="1" stop-color="{HOOD['shade']}"/></linearGradient>
<linearGradient id="{p}-gSleeve" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{HOOD['light']}"/><stop offset=".6" stop-color="{HOOD['base']}"/><stop offset="1" stop-color="{HOOD['shade']}"/></linearGradient>
<linearGradient id="{p}-gIris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E1830"/><stop offset=".55" stop-color="#B8405E"/><stop offset="1" stop-color="#F08DA0"/></linearGradient>
<clipPath id="{p}-moClip"><path d="M316,406 Q330,402 346,406 Q344,428 330,430 Q316,428 316,406Z"/></clipPath>
<clipPath id="{p}-eyeL"><path d="{_eye_shape(EYE_L)}"/></clipPath>
<clipPath id="{p}-eyeR"><path d="{_eye_shape(EYE_R, flip=True)}"/></clipPath>
</defs>"""


EYE_L, EYE_R, EYE_Y, EYE_W, EYE_H = 270, 390, 318, 47, 38  # centres, half-width, half-height


def _eye_shape(cx, flip=False):
    s = -1 if flip else 1
    cy, w, h = EYE_Y, EYE_W, EYE_H
    o, i = cx - w * s, cx + w * s  # outer / inner corner x
    return (f"M{o},{cy + 1} Q{o + 4 * s},{cy - h} {cx},{cy - h} Q{i - 6 * s},{cy - h} {i},{cy - 3} "
            f"Q{i - 6 * s},{cy + h - 2} {cx},{cy + h} Q{o + 6 * s},{cy + h - 2} {o},{cy + 1}Z")


def _eye(p, cx, flip=False):
    """Big anime eye: white, tall gradient iris, pupil, two highlights, heavy upper lash with an outer flick."""
    s = -1 if flip else 1
    cy, w, h = EYE_Y, EYE_W, EYE_H
    o, i = cx - w * s, cx + w * s
    clip = f"{p}-eye{'R' if flip else 'L'}"
    iris = (f'<g id="{p}-pup{"R" if flip else "L"}" clip-path="url(#{clip})">'
            f'<ellipse cx="{cx + 4 * s}" cy="{cy + 3}" rx="28" ry="36" fill="url(#{p}-gIris)" stroke="{LINE}" stroke-width="2.6"/>'
            f'<ellipse cx="{cx + 4 * s}" cy="{cy - 1}" rx="13" ry="18" fill="#3A0E1C"/>'
            f'<ellipse cx="{cx - 7 * s}" cy="{cy - 12}" rx="8.5" ry="11" fill="#fff"/>'
            f'<circle cx="{cx + 14 * s}" cy="{cy + 17}" r="4.2" fill="#fff" opacity=".9"/></g>')
    white = f'<path d="{_eye_shape(cx, flip)}" fill="#FFFDFB"/>'
    # heavy, slightly flat upper lid (the calm, half-lidded look) + outer flick, thin lower lash
    lash = (f'<path d="M{o - 4 * s},{cy + 4} Q{o + 2 * s},{cy - h + 3} {cx},{cy - h + 2} Q{i - 4 * s},{cy - h + 2} {i + 3 * s},{cy - 8}" '
            f'stroke="{LINE}" stroke-width="8" fill="none" stroke-linecap="round"/>'
            f'<path d="M{o - 2 * s},{cy - 4} L{o - 16 * s},{cy - 15}" stroke="{LINE}" stroke-width="5.5" stroke-linecap="round"/>'
            f'<path d="M{o + 8 * s},{cy + h - 9} Q{cx},{cy + h + 6} {i - 8 * s},{cy + h - 11}" stroke="{LINE}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".8"/>'
            f'<path d="M{o + 6 * s},{cy - h + 10} Q{cx},{cy - h + 4} {i - 4 * s},{cy - h + 12}" stroke="{SKIN["deep"]}" stroke-width="3" fill="none" opacity=".35"/>')
    return white + iris + lash


def _eye_shut(cx, flip=False):
    """Closed happy eye (^ arc) with the outer lash flick."""
    s = -1 if flip else 1
    cy, o = EYE_Y + 6, cx - EYE_W * s
    return (f'<path d="M{o},{cy + 4} Q{cx},{cy - 34} {cx + EYE_W * s},{cy + 2}" stroke="{LINE}" stroke-width="8" fill="none" stroke-linecap="round"/>'
            f'<path d="M{o + 2 * s},{cy} L{o - 14 * s},{cy - 9}" stroke="{LINE}" stroke-width="5.5" stroke-linecap="round"/>')


def _eye_wide(p, cx, flip=False):
    """Shocked eye: round white, tiny iris and pupil."""
    s = -1 if flip else 1
    cy = EYE_Y - 2
    cx += 4 * s  # a little toward the nose so the white stays inside the face
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="38" ry="42" fill="#FFFDFB" stroke="{LINE}" stroke-width="5"/>'
            f'<circle cx="{cx + 3 * s}" cy="{cy + 3}" r="15" fill="url(#{p}-gIris)" stroke="{LINE}" stroke-width="2.4"/>'
            f'<circle cx="{cx + 3 * s}" cy="{cy + 3}" r="6.5" fill="#3A0E1C"/><circle cx="{cx - 3 * s}" cy="{cy - 4}" r="4.5" fill="#fff"/>'
            f'<path d="M{cx - 34 * s},{cy - 26} L{cx - 48 * s},{cy - 36}" stroke="{LINE}" stroke-width="5" stroke-linecap="round"/>')


def _lid(p, cx, flip=False):
    """Heavy upper lid over the top half of the eye (deadpan / smirk), clipped to the eye shape."""
    cy = EYE_Y
    return (f'<g clip-path="url(#{p}-eye{"R" if flip else "L"})"><rect x="{cx - 60}" y="{cy - EYE_H - 6}" width="120" height="{EYE_H + 2}" fill="{SKIN["shade"]}"/>'
            f'<path d="M{cx - 60},{cy - 3} L{cx + 60},{cy - 5}" stroke="{LINE}" stroke-width="8"/></g>')


def _sleeve(ln, long=False):
    if long:  # forearm that runs off the bottom of the frame (face-palm)
        return (f'<path d="M-50,10 L50,10 L96,470 L-84,470Z" fill="url(#SLEEVE)" stroke="{ln}" stroke-width="3.6"/>'
                f'<path d="M-52,-6 L52,-6 L54,22 L-54,22Z" fill="{HOOD["shade"]}" stroke="{ln}" stroke-width="3.6"/>')
    return (f'<path d="M-50,10 L50,10 L70,300 L-80,300Z" fill="url(#SLEEVE)" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M-52,-6 L52,-6 L54,22 L-54,22Z" fill="{HOOD["shade"]}" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M-40,2 L-40,14 M-20,2 L-20,14 M0,2 L0,14 M20,2 L20,14 M40,2 L40,14" stroke="{HOOD["deep"]}" stroke-width="2" opacity=".6"/>')


def _hand_point():
    sk, ln = SKIN, LINE
    return (_sleeve(ln) +
            f'<rect x="-30" y="-152" width="24" height="92" rx="12" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M-36,-6 C-42,-44 -36,-82 -10,-86 L22,-84 C40,-80 44,-48 38,-6Z" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M-2,-68 Q16,-70 36,-62 M0,-48 Q18,-50 38,-42 M2,-28 Q18,-30 38,-24" stroke="{sk["deep"]}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
            f'<path d="M-36,-30 C-52,-40 -52,-64 -32,-68 L-2,-56 C8,-50 6,-38 -4,-36Z" fill="{sk["light"]}" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M24,-8 C34,-30 36,-54 30,-78" stroke="{sk["shade"]}" stroke-width="7" fill="none" opacity=".7"/>')


def _hand_palm(long=False):
    sk, ln = SKIN, LINE
    fingers = "".join(f'<rect x="{x - 10}" y="{top}" width="21" height="82" rx="10.5" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6" '
                      f'transform="rotate({rot} {x} -70)"/>' for x, top, rot in ((-30, -146, -14), (-8, -160, -4), (14, -156, 6), (33, -136, 16)))
    return (_sleeve(ln, long) + fingers +
            f'<path d="M-40,-4 C-46,-40 -40,-80 -6,-84 L26,-82 C46,-76 48,-40 40,-4Z" fill="{sk["light"]}" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M-22,-30 Q0,-16 24,-34" stroke="{sk["shade"]}" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<path d="M-40,-30 C-64,-44 -72,-74 -58,-84 C-46,-74 -34,-62 -22,-56Z" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6"/>')


def _hand_thumb():
    sk, ln = SKIN, LINE
    return (_sleeve(ln) +
            f'<rect x="-34" y="-146" width="29" height="88" rx="14.5" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M-40,-4 C-46,-40 -40,-82 -10,-84 L30,-80 C50,-74 50,-36 42,-4Z" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6"/>'
            + "".join(f'<path d="M-6,{y} Q22,{y - 6} 46,{y + 2}" stroke="{ln}" stroke-width="3" fill="none" stroke-linecap="round"/>' for y in (-62, -42, -22)))


def _hand_count():
    sk, ln = SKIN, LINE
    return (_sleeve(ln) +
            f'<rect x="-34" y="-156" width="24" height="98" rx="12" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6" transform="rotate(-9 -22 -70)"/>'
            f'<rect x="-4" y="-162" width="24" height="102" rx="12" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6" transform="rotate(8 8 -70)"/>'
            f'<path d="M-36,-6 C-42,-44 -36,-84 -10,-88 L22,-86 C40,-82 44,-48 38,-6Z" fill="{sk["base"]}" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M14,-56 Q28,-56 38,-48 M14,-36 Q28,-36 38,-30" stroke="{sk["deep"]}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
            f'<path d="M-36,-30 C-52,-40 -52,-66 -32,-70 L-2,-58 C8,-52 6,-40 -4,-38Z" fill="{sk["light"]}" stroke="{ln}" stroke-width="3.6"/>')


# pose -> one or more (hand, wrist x, wrist y, rotation, mirrored)
ARMS = {
    "point": [(_hand_point, 112, 560, 6, False)],
    "aim":   [(_hand_point, 58, 590, -38, False)],
    "palm":  [(_hand_palm, 108, 610, -16, False)],
    "thumb": [(_hand_thumb, 118, 590, 4, False)],
    "count": [(_hand_count, 112, 570, 2, False)],
    "shrug": [(_hand_palm, 104, 600, -30, False), (_hand_palm, 556, 600, -30, True)],   # both palms out to the sides
    "cover": [(_hand_palm, 322, 548, -4, False)],                                      # hand over the mouth ("oops")
}


def host(p, expr="neutral"):
    sk, hr, ln = SKIN, HAIR, LINE
    on = set(EXPR[expr].split())

    def part(name, inner):
        return f'<g id="{p}-{name}" opacity="{1 if name in on else 0}">{inner}</g>'
    # spiky mass behind the head, down past the neck
    back_hair = (f'<path d="M330,62 C250,60 196,104 180,170 L160,200 L184,226 L166,280 L196,290 L184,354 L214,356 L200,430 L248,404 L262,452 '
                 f'L398,452 L412,404 L460,430 L446,356 L476,354 L464,290 L494,280 L476,226 L500,200 L480,170 C464,104 410,60 330,62Z" '
                 f'fill="{hr["shade"]}" stroke="{ln}" stroke-width="3.6" stroke-linejoin="round"/>')
    neck = (f'<path d="M298,430 L362,430 L368,548 Q330,562 292,548Z" fill="url(#{p}-gNeck)" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M298,462 Q330,494 362,462 L362,486 Q330,510 298,486Z" fill="{sk["deep"]}" opacity=".35"/>')
    straps = ""
    for x0, x1, x2, x3 in ((148, 214, 196, 128), (512, 446, 464, 532)):
        straps += (f'<path d="M{x0},596 C{(x0 + x1) / 2},584 {x1},588 {x1},600 L{x2},770 L{x3},770Z" fill="{STRAP["base"]}" stroke="{ln}" stroke-width="3.6" stroke-linejoin="round"/>'
                   f'<path d="M{x0 + (8 if x0 < 330 else -8)},606 L{x3 + (10 if x0 < 330 else -10)},770" stroke="{STRAP["shade"]}" stroke-width="5" opacity=".55"/>'
                   f'<rect x="{min(x2, x3) + 8}" y="690" width="{abs(x2 - x3) - 12}" height="22" rx="4" fill="#2B2B33" stroke="{ln}" stroke-width="3"/>')
    body = (f'<g id="{p}-body">'
            f'<path d="M14,770 C24,650 96,590 214,566 L446,566 C564,590 636,650 646,770Z" fill="url(#{p}-gHood)" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M120,650 Q140,710 136,770 M540,650 Q520,710 524,770" stroke="{HOOD["shade"]}" stroke-width="5" fill="none" opacity=".8"/>'
            # neck opening and the hood folded around it
            f'<path d="M282,548 Q330,600 378,548 L370,600 Q330,628 290,600Z" fill="#5B6070" stroke="{ln}" stroke-width="3.2"/>'
            f'<path d="M196,580 C222,530 276,514 330,514 C384,514 438,530 464,580 C440,604 418,612 398,606 C380,560 358,548 330,548 '
            f'C302,548 280,560 262,606 C242,612 220,604 196,580Z" fill="url(#{p}-gHood)" stroke="{ln}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M220,580 C246,546 284,534 330,534 C376,534 414,546 440,580" stroke="{HOOD["shade"]}" stroke-width="4" fill="none" opacity=".8"/>'
            # drawstrings with aglets
            f'<path d="M306,606 C304,640 300,670 298,700" stroke="#F7F8FB" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<path d="M306,606 C304,640 300,670 298,700" stroke="{ln}" stroke-width="1.6" fill="none" opacity=".5"/>'
            f'<path d="M354,606 C356,640 360,670 362,700" stroke="#F7F8FB" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<path d="M354,606 C356,640 360,670 362,700" stroke="{ln}" stroke-width="1.6" fill="none" opacity=".5"/>'
            f'<rect x="292" y="698" width="12" height="22" rx="4" fill="#4A4F5C"/><rect x="356" y="698" width="12" height="22" rx="4" fill="#4A4F5C"/>'
            + straps + '</g>')
    face = (f'<path d="M204,258 C200,338 232,402 288,448 Q330,474 372,448 C428,402 460,338 456,258 C452,160 398,122 330,122 '
            f'C262,122 208,160 204,258Z" fill="url(#{p}-gFace)" stroke="{ln}" stroke-width="3.6"/>'
            f'<path d="M232,270 C236,330 258,390 298,432 Q262,404 244,356 Q234,320 232,270Z" fill="{sk["shade"]}" opacity=".45"/>'
            # blush with little hatch strokes
            f'<ellipse cx="250" cy="384" rx="31" ry="14" fill="#F48C94" opacity=".55"/><ellipse cx="410" cy="384" rx="31" ry="14" fill="#F48C94" opacity=".55"/>'
            + "".join(f'<path d="M{x},{378} l-7,12" stroke="#E0606E" stroke-width="2.6" stroke-linecap="round" opacity=".7"/>'
                      for x in (240, 252, 264, 400, 412, 424)) +
            f'<path d="M332,360 L327,372 L335,374" stroke="{sk["deep"]}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    eyes = (f'<g id="{p}-eyes"><g id="{p}-look">' + part("eyeL", _eye(p, EYE_L)) + part("eyeR", _eye(p, EYE_R, flip=True))
            + part("lids", _lid(p, EYE_L) + _lid(p, EYE_R, flip=True))
            + part("eyeLshut", _eye_shut(EYE_L)) + part("eyeRshut", _eye_shut(EYE_R, flip=True))
            + part("eyesWide", _eye_wide(p, EYE_L) + _eye_wide(p, EYE_R, flip=True)) + '</g></g>')
    brows = (f'<g id="{p}-brows">' + part("brow-n", f'<path d="M246,262 Q272,252 300,258" stroke="{hr["deep"]}" stroke-width="5" fill="none" stroke-linecap="round"/>'
             f'<path d="M414,262 Q388,252 360,258" stroke="{hr["deep"]}" stroke-width="5" fill="none" stroke-linecap="round"/>') + '</g>')
    # expression brows sit over the bangs (anime style) so they read through the hair
    bw = lambda d: f'<path d="{d}" stroke="{ln}" stroke-width="6.5" fill="none" stroke-linecap="round"/>'
    browsx = (part("brow-up", bw("M244,244 Q272,224 302,236") + bw("M416,244 Q388,224 358,236"))
              + part("brow-worry", bw("M246,268 Q274,262 302,244") + bw("M414,268 Q386,262 358,244"))
              + part("brow-smirk", bw("M246,264 Q272,256 300,262") + bw("M416,246 Q388,228 358,244"))
              + part("brow-flat", bw("M248,264 L302,262") + bw("M412,264 L358,262")))
    ml = lambda d, w=3.4: f'<path d="{d}" stroke="#9A4A44" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
    mouth = (f'<g id="{p}-mc">' + part("mc-n", ml("M320,410 Q330,415 341,409")) + part("mc-smile", ml("M312,406 Q330,424 350,404", 4))
             + part("mc-smirk", ml("M318,414 Q334,416 348,402", 3.8) + ml("M347,397 Q352,402 350,407", 2.6))
             + part("mc-flat", ml("M317,412 L345,411", 3.8)) + part("mc-wavy", ml("M312,414 q6,-7 12,0 t12,0 t12,0", 3.6))
             + part("mc-o", f'<ellipse cx="331" cy="413" rx="7" ry="8.5" fill="#7A2430" stroke="{ln}" stroke-width="2.6"/>') + '</g>'
             f'<g id="{p}-mo" opacity="0">' + part("mo-n", f'<path d="M316,406 Q330,402 346,406 Q344,428 330,430 Q316,428 316,406Z" fill="#7A2430" stroke="{ln}" stroke-width="3"/>'
             f'<g clip-path="url(#{p}-moClip)"><rect x="312" y="402" width="38" height="7" fill="#FFFFFF"/>'
             f'<ellipse cx="331" cy="430" rx="11" ry="7" fill="#E77683"/></g>')
             + part("mo-o", f'<ellipse cx="331" cy="420" rx="16" ry="21" fill="#7A2430" stroke="{ln}" stroke-width="3"/>'
                            f'<ellipse cx="331" cy="432" rx="10" ry="6" fill="#E77683"/>') + '</g>')
    sweat = part("sweat", f'<path d="M478,186 C490,206 496,218 496,228 A18,18 0 0 1 460,228 C460,218 466,206 478,186Z" fill="#9BD9FF" stroke="{ln}" stroke-width="3"/>'
                          f'<path d="M470,222 Q470,232 478,236" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>')
    # side locks falling past the cheeks
    sides = (f'<path d="M212,200 C196,250 192,310 198,370 L186,404 L210,392 L214,428 L228,396 C224,340 224,280 236,226Z" fill="url(#{p}-gHair)" stroke="{ln}" stroke-width="3.6" stroke-linejoin="round"/>'
             f'<path d="M448,200 C464,250 468,310 462,370 L474,404 L450,392 L446,428 L432,396 C436,340 436,280 424,226Z" fill="url(#{p}-gHair)" stroke="{ln}" stroke-width="3.6" stroke-linejoin="round"/>')
    # spiky bangs over the forehead down to the brows
    bangs = (f'<path d="M206,276 C194,160 254,78 330,76 C406,78 466,160 454,276 L440,284 L426,244 L406,278 L388,236 L368,280 L348,232 '
             f'L326,276 L304,234 L286,280 L266,240 L246,284 L230,250Z" fill="url(#{p}-gHair)" stroke="{ln}" stroke-width="3.6" stroke-linejoin="round"/>'
             # coloured streaks
             f'<path d="M258,118 C242,168 238,214 246,262 L266,240 C258,196 262,154 280,112Z" fill="{BLUE}" stroke="{ln}" stroke-width="2.6" stroke-linejoin="round"/>'
             f'<path d="M346,92 C360,150 360,200 352,236 L368,280 L372,236 C378,186 372,136 360,94Z" fill="{YELLOW}" stroke="{ln}" stroke-width="2.6" stroke-linejoin="round"/>'
             # top spikes sticking up
             f'<path d="M276,96 L268,60 L306,84 L322,50 L346,82 L386,60 L384,98 C360,82 300,82 276,96Z" fill="url(#{p}-gHair)" stroke="{ln}" stroke-width="3.6" stroke-linejoin="round"/>'
             # strand lines + shine
             f'<path d="M300,100 C286,150 280,200 284,240 M392,104 C402,150 404,200 398,236 M240,160 C230,200 230,240 236,262" stroke="{hr["shade"]}" stroke-width="3" fill="none" opacity=".8" stroke-linecap="round"/>'
             f'<path d="M296,112 Q330,98 362,110" stroke="#FFB49E" stroke-width="7" fill="none" opacity=".55" stroke-linecap="round"/>')
    head = f'<g id="{p}-head">{face}{eyes}{brows}{mouth}{sides}{bangs}{browsx}{sweat}</g>'
    sl = lambda svg: svg.replace("url(#SLEEVE)", f"url(#{p}-gSleeve)")
    arms = ""
    for pose in POSES:
        arms += f'<g id="{p}-arm-{pose}" opacity="0">'
        for draw, x, y, rot, flip in ARMS[pose]:
            arms += f'<g transform="translate({x},{y}){" scale(-1,1)" if flip else ""} rotate({rot})">{sl(draw())}</g>'
        arms += '</g>'
    facepalm = part("facepalm", f'<g transform="translate(262,394) rotate(14)">{sl(_hand_palm(long=True))}</g>')
    # faded copies of every arm for motion-blur shakes (the <use> clones follow the live arms)
    ghosts = (f'<g id="{p}-ghosts" opacity="0">' + "".join(
        f'<g id="{p}-ghost{i}" opacity="{op}">' + "".join(f'<use href="#{p}-arm-{pose}"/>' for pose in POSES) + '</g>'
        for i, op in ((0, .32), (1, .16))) + '</g>')
    return (f'<svg viewBox="0 0 640 760" width="640" height="760" xmlns="http://www.w3.org/2000/svg" overflow="visible">'
            f'{_defs(p)}<g id="{p}-hairback">{back_hair}</g>{neck}{body}{head}{ghosts}{arms}{facepalm}</svg>')
