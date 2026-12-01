# ชุดเครื่องมือวาดอาคารรุ่น 3 (ใช้โดย art7_eras / art8_shops)
#   มุมมอง 3/4 จากด้านบน: ผนังหน้า + ผืนหลังคาที่เห็นจากด้านบน · แสงจากบนซ้าย · ขอบเข้ม 1px สีโทนเดียวกับวัสดุ
#   จานสีทำมือ 5 โทนต่อวัสดุ [ขอบ, มืด, กลาง, สว่าง, ไฮไลต์] · ลายวัสดุอ่านออกที่ 1x (แผ่นไม้ แถวอิฐ แถวกระเบื้อง)
#   KC = สีอาณาจักร (เกมแทนสีให้) ใช้เฉพาะหลังคายุคอาณาจักร / ธง / ผ้า / ขอบตกแต่ง
import math, random
from PIL import Image, ImageDraw
from art3_build_core import B, KROOF, KC   # noqa: F401  (B ใช้ต่อใน art7/art8)
from art2_core import ramp

# ---------------------------------------------------------------- จานสี
PAL = {
    "WOOD":   [(42, 24, 13), (75, 46, 27), (122, 76, 45), (160, 101, 59), (204, 147, 66)],
    "WOODDK": [(28, 16, 10), (52, 32, 20), (78, 50, 30), (104, 68, 40), (138, 96, 58)],
    "WOODLT": [(60, 36, 18), (138, 96, 56), (176, 128, 76), (206, 160, 100), (232, 196, 136)],
    "LOG":    [(40, 26, 16), (82, 56, 34), (118, 84, 52), (150, 112, 72), (186, 150, 100)],
    "STONE":  [(44, 48, 60), (86, 90, 100), (122, 126, 132), (160, 164, 160), (198, 202, 192)],
    "STONEW": [(52, 46, 44), (104, 98, 90), (140, 134, 122), (174, 168, 152), (206, 200, 182)],
    "COBBLE": [(46, 42, 40), (92, 86, 80), (128, 120, 110), (160, 152, 138), (192, 184, 168)],
    "SAND":   [(84, 58, 30), (170, 130, 80), (210, 172, 112), (232, 202, 146), (246, 228, 184)],
    "MUD":    [(76, 44, 24), (146, 94, 56), (186, 132, 84), (212, 164, 110), (234, 198, 150)],
    "MUDRED": [(70, 30, 20), (140, 66, 44), (176, 92, 62), (204, 124, 86), (228, 164, 124)],
    "PLASTER": [(76, 64, 52), (190, 174, 146), (224, 212, 184), (240, 232, 208), (252, 248, 234)],
    "BRICK":  [(56, 24, 18), (118, 50, 36), (156, 74, 52), (186, 102, 72), (214, 146, 108)],
    "THATCH": [(70, 48, 20), (134, 98, 46), (178, 140, 70), (208, 174, 98), (234, 210, 142)],
    "STRAW":  [(70, 52, 22), (142, 112, 52), (186, 154, 82), (214, 186, 112), (238, 220, 160)],
    "TURF":   [(30, 46, 22), (62, 94, 40), (92, 130, 52), (124, 162, 68), (168, 198, 98)],
    "SHINGLE": [(34, 24, 22), (70, 50, 42), (98, 72, 58), (126, 96, 76), (160, 128, 100)],
    "SLATE":  [(24, 28, 40), (46, 52, 70), (68, 76, 98), (94, 104, 128), (128, 138, 162)],
    "TERRA":  [(70, 28, 18), (140, 60, 38), (178, 86, 54), (206, 116, 76), (230, 156, 110)],
    "HIDE":   [(62, 40, 24), (128, 92, 60), (166, 126, 86), (196, 160, 114), (224, 194, 150)],
    "BONE":   [(80, 70, 56), (176, 164, 140), (214, 204, 180), (234, 228, 210), (250, 248, 238)],
    "MSTONE": [(30, 22, 52), (66, 54, 106), (94, 82, 138), (124, 114, 170), (162, 154, 204)],
    "MROOF":  [(16, 14, 40), (34, 30, 80), (50, 46, 112), (72, 70, 146), (106, 106, 186)],
    "MTEAL":  [(14, 40, 48), (28, 84, 96), (40, 120, 130), (66, 160, 164), (120, 206, 200)],
    "ALLOY":  [(62, 70, 94), (150, 160, 184), (204, 212, 226), (230, 236, 246), (252, 254, 255)],
    "STEEL":  [(30, 34, 46), (60, 66, 84), (88, 96, 116), (120, 128, 148), (164, 172, 190)],
    "GLASS":  [(18, 52, 92), (40, 104, 166), (76, 160, 220), (140, 210, 246), (226, 248, 255)],
    "GOLD":   [(86, 56, 10), (168, 116, 28), (218, 166, 46), (244, 208, 86), (255, 244, 176)],
    "LEAF":   [(22, 44, 20), (42, 82, 34), (64, 118, 46), (94, 152, 60), (140, 192, 90)],
    "PINE":   [(14, 34, 24), (28, 62, 40), (40, 88, 52), (60, 114, 64), (96, 150, 88)],
    "WATER":  [(20, 48, 90), (40, 88, 150), (62, 128, 198), (106, 176, 230), (196, 236, 255)],
    "CLAY":   [(70, 34, 20), (146, 72, 42), (184, 102, 60), (210, 134, 86), (232, 172, 124)],
    "IRON":   [(26, 26, 32), (54, 56, 64), (80, 82, 92), (112, 114, 126), (156, 160, 172)],
    "CLOTH":  [(70, 60, 48), (196, 184, 160), (226, 218, 198), (244, 238, 224), (255, 252, 244)],
    "KC":     [(54, 34, 46)] + list(KROOF[1:]),
}
LIT = [(120, 70, 10), (214, 150, 20), (255, 216, 0), (255, 236, 120), (255, 250, 210)]   # หน้าต่างไฟติด (โทนเดียวกับเกม)
RUNE = [(10, 60, 80), (40, 160, 200), (100, 230, 255), (170, 250, 255), (240, 255, 255)]
DARKGLASS = [(16, 20, 32), (34, 44, 66), (56, 72, 104), (100, 124, 160), (170, 196, 220)]
HOLE = (34, 22, 16, 255)


def pal(p):
    if isinstance(p, (list, tuple)) and p and isinstance(p[0], tuple): return list(p)
    if p in PAL: return PAL[p]
    if p == "LIT": return LIT
    if p == "RUNE": return RUNE
    return ramp(p)


def is_kc(c):
    return c[3] > 0 and c[1] == 0 and c[0] == c[2] and c[0] >= 160


def put(b, x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < b.w and 0 <= y < b.h:
        b.px[x, y] = c if len(c) == 4 else tuple(c) + (255,)


def hline(b, x0, x1, y, c):
    for x in range(int(x0), int(x1) + 1): put(b, x, y, c)


def vline(b, x, y0, y1, c):
    for y in range(int(y0), int(y1) + 1): put(b, x, y, c)


def frect(b, x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1): put(b, x, y, c)


def darken(b, x0, x1, y, k=0.72, skip_kc=True):
    """ทำให้พิกเซลที่มีอยู่มืดลง (เงาชายคา) — ไม่แตะสีอาณาจักร"""
    for x in range(int(x0), int(x1) + 1):
        c = b.get(x, y)
        if c[3] == 0 or (skip_kc and is_kc(c)): continue
        put(b, x, y, (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3]))


def tint(c, k):
    return (min(255, int(c[0] * k)), min(255, int(c[1] * k)), min(255, int(c[2] * k)), 255)


def mask(b):
    m = Image.new("L", (b.w, b.h), 0)
    return m, ImageDraw.Draw(m)


# ---------------------------------------------------------------- ลายวัสดุ (คืนค่าออฟเซ็ตโทน -1/0/+1 จากพิกัดสัมพัทธ์)
def P_plain(rnd): return lambda lx, ly: 0


def P_speck(rnd, p=0.06):
    return lambda lx, ly: (-1 if rnd.random() < p else 0)


def P_plank_v(rnd, bw=3):
    tone = {}
    def f(lx, ly):
        if lx % bw == 0: return -1
        k = lx // bw
        if k not in tone: tone[k] = rnd.choice((0, 0, 0, 1))
        return tone[k] + (-1 if (ly * 7 + k * 5) % 11 == 0 else 0)
    return f


def P_plank_h(rnd, bh=3):
    tone = {}
    def f(lx, ly):
        if ly % bh == 0: return -1
        k = ly // bh
        if k not in tone: tone[k] = (rnd.choice((0, 0, 1)), rnd.randint(4, 12))
        t, j = tone[k]
        return -1 if lx % 13 == j else t
    return f


def P_log(rnd):   # ซุงวางนอน: สว่างบน มืดล่าง
    return lambda lx, ly: (1, 0, -1)[ly % 3] if ly % 3 != 2 else -1


def P_brick(rnd, bh=3, bl=5):
    tone = {}
    def f(lx, ly):
        if ly % bh == 0: return -1
        off = (ly // bh) % 2 * (bl // 2 + 1)
        if (lx + off) % bl == 0: return -1
        k = ((lx + off) // bl, ly // bh)
        if k not in tone: tone[k] = rnd.choice((0, 0, 0, 1))
        return tone[k]
    return f


def P_ashlar(rnd, bh=4):
    joints, tone = {}, {}
    def f(lx, ly):
        r = ly // bh
        if ly % bh == 0: return -1
        if r not in joints:
            xs, x0 = set(), rnd.randint(1, 4)
            while x0 < 200: xs.add(x0); x0 += rnd.randint(4, 7)
            joints[r] = xs
        if lx in joints[r]: return -1
        k = (r, sum(1 for j in joints[r] if j < lx))
        if k not in tone: tone[k] = rnd.choice((0, 0, 0, 1))
        return tone[k]
    return f


def P_rubble(rnd):   # หินกองไม่เป็นระเบียบ
    joints, tone = {}, {}
    def f(lx, ly):
        r = (ly + 1) // 3
        if (ly + 1) % 3 == 0: return -1 if (lx + r) % 5 else 0
        if r not in joints:
            xs, x0 = set(), rnd.randint(0, 3)
            while x0 < 200: xs.add(x0); x0 += rnd.randint(3, 5)
            joints[r] = xs
        if lx in joints[r]: return -1
        k = (r, sum(1 for j in joints[r] if j < lx))
        if k not in tone: tone[k] = rnd.choice((0, 1, 0, -1, 1))
        return tone[k]
    return f


def P_wattle(rnd):   # ไม้สาน
    return lambda lx, ly: (1 if (lx + ly * 2) % 4 == 0 else (-1 if (lx + ly * 2) % 4 == 2 else 0)) if ly % 2 else (0 if lx % 4 else -1)


def P_daub(rnd):   # ดินฉาบ
    return lambda lx, ly: (-1 if rnd.random() < 0.07 else (1 if rnd.random() < 0.05 else 0))


def P_tile(rnd):   # กระเบื้องดินเผา แถวละ 3px
    def f(lx, ly):
        r = ly % 3
        if r == 2: return -1
        if (lx + (ly // 3) % 2 * 2) % 4 == 0: return -1 if r == 1 else 0
        return 1 if r == 0 else 0
    return f


def P_shingle(rnd):
    tone = {}
    def f(lx, ly):
        if ly % 2 == 1: return -1
        k = ((lx + (ly // 2) % 2 * 2) // 3, ly // 2)
        if (lx + (ly // 2) % 2 * 2) % 3 == 0: return -1
        if k not in tone: tone[k] = rnd.choice((0, 0, 1))
        return tone[k]
    return f


def P_slate(rnd):
    tone = {}
    def f(lx, ly):
        if ly % 2 == 1: return -1
        k = ((lx + (ly // 2) % 2 * 2) // 4, ly // 2)
        if k not in tone: tone[k] = rnd.choice((0, 0, 0, 1))
        return tone[k]
    return f


def P_thatch(rnd):
    col = {}
    def f(lx, ly):
        if lx not in col: col[lx] = rnd.choice((0, 0, 1, -1, 0))
        tier = ly % 4
        if tier == 3 and (lx * 3 + ly) % 5 < 3: return -1
        if tier == 0: return 1 if col[lx] >= 0 else 0
        return col[lx] if (lx + ly) % 3 else 0
    return f


def P_turf(rnd):
    return lambda lx, ly: rnd.choice((0, 0, 0, 1, -1, 0, 1))


def P_panel(rnd, pw=6, ph=5):   # แผงโลหะ
    return lambda lx, ly: -1 if (lx % pw == 0 and ly % ph != 0) or (ly % ph == 0 and lx % 3 == 1) else 0


PAT = {"plain": P_plain, "speck": P_speck, "plank_v": P_plank_v, "plank_h": P_plank_h, "log": P_log, "brick": P_brick,
       "ashlar": P_ashlar, "rubble": P_rubble, "wattle": P_wattle, "daub": P_daub, "tile": P_tile, "shingle": P_shingle,
       "slate": P_slate, "thatch": P_thatch, "turf": P_turf, "panel": P_panel}


def pattern(b, name):
    if name is None: return None
    if callable(name): return name
    return PAT[name](b.rnd)


# ---------------------------------------------------------------- ระบายสี mask
def paint(b, m, p, pat=None, shade="box", outline=True, cx=None, cy=None, r=None, base_tone=2, top_lit=False, bottom_dark=False):
    """ระบายพื้นที่ mask: ขอบ=โทน0 · ภายใน base_tone + แรเงา + ลาย"""
    p = pal(p); f = pattern(b, pat); mp = m.load()
    bb = m.getbbox()
    if not bb: return
    x0, y0, x1, y1 = bb
    W, H = b.w, b.h
    ins = lambda x, y: 0 <= x < W and 0 <= y < H and mp[x, y] > 0
    if cx is None: cx = (x0 + x1 - 1) / 2
    if cy is None: cy = (y0 + y1 - 1) / 2
    if r is None: r = max(1, (x1 - x0) / 2)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not mp[x, y]: continue
            if outline and not (ins(x - 1, y) and ins(x + 1, y) and ins(x, y - 1) and ins(x, y + 1)):
                put(b, x, y, p[0]); continue
            t = base_tone
            if shade == "box":
                if not ins(x - 2, y): t += 1
                elif not ins(x + 2, y): t -= 1
            elif shade == "round":
                u = (x - cx) / r
                if u < -0.5: t += 1
                elif u > 0.45: t -= 1
                if u > 0.8: t -= 0
            elif shade == "sphere":
                d = math.hypot((x - (cx - r * 0.35)) / r, (y - (cy - r * 0.35)) / r)
                t += 2 if d < 0.22 else (1 if d < 0.6 else (0 if d < 1.0 else -1))
            if top_lit and not ins(x, y - 2): t += 1
            if bottom_dark and not ins(x, y + 2): t -= 1
            if f: t += f(x - x0, y - y0)
            put(b, x, y, p[max(1, min(4, t))])


def rect(b, x0, y0, x1, y1, p, pat=None, shade="box", outline=True, **kw):
    m, d = mask(b); d.rectangle((x0, y0, x1, y1), fill=255); paint(b, m, p, pat, shade, outline, **kw)


def poly(b, pts, p, pat=None, shade="box", outline=True, **kw):
    m, d = mask(b); d.polygon(pts, fill=255); paint(b, m, p, pat, shade, outline, **kw)


def ell(b, x0, y0, x1, y1, p, pat=None, shade="sphere", outline=True, **kw):
    m, d = mask(b); d.ellipse((x0, y0, x1, y1), fill=255)
    paint(b, m, p, pat, shade, outline, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, r=max(1, (x1 - x0) / 2), **kw)


# ---------------------------------------------------------------- ผนัง/ฐาน
def wall(b, x0, top, x1, base, p, pat="plain", outline=True):
    rect(b, x0, top, x1, base, p, pat, "box", outline, bottom_dark=True)


def plinth(b, x0, x1, base, p="COBBLE", h=2, pat="rubble"):
    rect(b, x0 - 1, base - h + 1, x1 + 1, base, p, pat, "box")


def contact_shadow(b, x0, x1, base, a=70):
    for x in range(int(x0), int(x1) + 3):
        if b.get(x, base + 1)[3] == 0: put(b, x, base + 1, (20, 30, 16, a))


def eave_shadow(b, x0, x1, y, rows=1):
    for i in range(rows): darken(b, x0, x1, y + i, 0.62 if i == 0 else 0.8)


def cylinder(b, cx, top, base, r, p, pat="plain", curve=1):
    m, d = mask(b)
    d.rectangle((cx - r, top, cx + r, base - curve), fill=255)
    d.ellipse((cx - r, base - curve * 2, cx + r, base), fill=255)
    paint(b, m, p, pat, "round", cx=cx, r=r)


def drum(b, cx, top, base, rx, ry, p, top_p=None, pat="plain", inner=None):
    """ทรงกระบอกตั้ง มุม 3/4: ลำตัวโค้งล่าง + ฝาบนรูปวงรีที่เห็นจากด้านบน (inner=สีของช่องด้านใน เช่น น้ำในบ่อ)"""
    m, d = mask(b)
    d.rectangle((cx - rx, top, cx + rx, base - ry), fill=255)
    d.ellipse((cx - rx, base - 2 * ry, cx + rx, base), fill=255)
    paint(b, m, p, pat, "round", cx=cx, r=rx)
    tp = pal(top_p or p)
    ell(b, cx - rx, top - ry, cx + rx, top + ry, tp, None, "box", base_tone=3)
    if inner:
        ip = pal(inner)
        m, d = mask(b); d.ellipse((cx - rx + 2, top - ry + 1, cx + rx - 2, top + ry - 1), fill=255)
        paint(b, m, ip, None, None, outline=False, base_tone=2)
        hline(b, cx - rx + 3, cx + rx - 3, top - ry + 1, ip[1])


# ---------------------------------------------------------------- หลังคา
def roof_band(b, x0, x1, eave, ridge, p, pat="tile", over=2, hip=1, cap=True, fringe=False, sag=0):
    """หลังคาจั่ว/ปั้นหยา ผืนหน้าที่เห็นจากด้านบน: ชายคา (eave) ล่าง สันหลังคา (ridge) บน"""
    pp = pal(p)
    L, Rr = x0 - over, x1 + over
    m, d = mask(b)
    if sag:
        mid = (L + Rr) / 2
        top = [(Rr - hip, ridge), (mid, ridge + sag), (L + hip, ridge)]
    else:
        top = [(Rr - hip, ridge), (L + hip, ridge)]
    d.polygon([(L, eave), (Rr, eave)] + top, fill=255)
    f = pattern(b, pat); hh = max(1, eave - ridge)
    grad = lambda lx, ly: (f(lx, ly) if f else 0) + (-1 if ly > hh * 0.68 else 0)   # ผืนหลังคาเข้มลงใกล้ชายคา
    paint(b, m, pp, grad, "box", top_lit=cap)
    # แนวชายคา: ขอบหน้าหนา 1px โทนมืด
    for x in range(L + 1, Rr):
        if b.get(x, eave - 1)[3]: put(b, x, eave - 1, pp[1])
    if fringe:   # ชายหญ้าหลุดลุ่ย
        for x in range(L + 1, Rr):
            if b.rnd.random() < 0.45: put(b, x, eave + 1, pp[1])
    eave_shadow(b, x0, x1, eave + 1, 2)


def gable_front(b, cx, base, hw, h, wall_p, roof_p, wall_pat="plain", rake=2, finial=None, timber=None):
    """จั่วหน้า (ยื่นจากหลังคา): ปั้นลมหนาสองข้าง (สีหลังคา) + สามเหลี่ยมผนังด้านใน"""
    rp = pal(roof_p)
    m, d = mask(b)
    d.polygon([(cx - hw - 2, base), (cx, base - h - 2), (cx + hw + 2, base)], fill=255)
    paint(b, m, rp, None, "round", cx=cx, r=hw)
    hline(b, cx - hw - 1, cx + hw + 1, base, rp[0])
    poly(b, [(cx - hw + 1, base), (cx, base - h + 1), (cx + hw - 1, base)], wall_p, wall_pat, "box")
    if timber:
        tp = pal(timber)
        vline(b, cx, base - h + 3, base, tp[1])
        hline(b, cx - hw + 2, cx + hw - 2, base, tp[1])
    if finial: put(b, cx, base - h - 3, finial)


def roof_cone(b, cx, eave, hw, h, p, pat="thatch", curve=2, bend=0, tip=0):
    """หลังคากรวย (กระท่อม/หอคอย): ฐานโค้งรี bend=ยอดเอียง (หมวกแม่มด)"""
    pts = [(cx + bend, eave - h)]
    if bend:
        pts = [(cx + bend, eave - h), (cx + bend * 0.5 + hw * 0.18, eave - h * 0.55), (cx + hw * 0.35, eave - h * 0.25)]
    n = 12
    arc = [(cx + hw * math.cos(math.pi * i / n), eave + curve * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts = pts + arc
    if bend:
        pts += [(cx - hw * 0.35, eave - h * 0.3), (cx + bend * 0.5 - hw * 0.2, eave - h * 0.6)]
    m, d = mask(b); d.polygon(pts, fill=255)
    paint(b, m, p, pat, "round", cx=cx + bend * 0.3, r=hw)
    eave_shadow(b, cx - hw + 2, cx + hw - 2, eave + curve + 1, 1)


def roof_flat(b, x0, x1, front, depth, p, rim=True):
    """หลังคาแบน (เห็นพื้นผิวด้านบน) + ขอบกันตก"""
    pp = pal(p)
    rect(b, x0, front - depth, x1, front, pp, None, "box", base_tone=3)
    if rim and depth >= 4:
        hline(b, x0 + 1, x1 - 1, front - depth + 1, pp[4])
        hline(b, x0 + 2, x1 - 2, front - depth + 2, pp[2])


def dome(b, cx, base, rx, ry, p, pat=None, finial=None):
    m, d = mask(b); d.pieslice((cx - rx, base - ry, cx + rx, base + ry), 180, 360, fill=255)
    d.rectangle((cx - rx, base - 1, cx + rx, base), fill=255)
    paint(b, m, p, pat, "sphere", cx=cx, cy=base - ry * 0.3, r=rx)
    if finial:
        fp = pal(finial)
        vline(b, cx, base - ry - 3, base - ry, fp[2]); put(b, cx, base - ry - 4, fp[4])


def battlements(b, x0, x1, y, p, step=3, mw=2):
    """ใบเสมา: ทางเดินบนกำแพง + เสมาเป็นก้อนมีด้านบนสว่าง"""
    pp = pal(p)
    rect(b, x0, y - 1, x1, y + 1, pp, None, "box", base_tone=3)
    for x in range(x0, x1 - mw + 2, step):
        rect(b, x, y - 4, x + mw, y - 1, pp, None, "box", base_tone=2, top_lit=True)


# ---------------------------------------------------------------- ประตู/หน้าต่าง
def door(b, cx, base, w=3, h=5, p="WOODDK", frame="WOOD", arch=True, step="STONE", kind="plank"):
    """ประตู: ขอบวงกบ + บานไม้ + ลูกบิด + ขั้นบันได (ก้นประตูอยู่ที่ base-1)"""
    dp, fp = pal(p), pal(frame)
    x0 = cx - w // 2; x1 = x0 + w - 1; y1 = base - 1; y0 = y1 - h + 1
    frect(b, x0 - 1, y0 - 1, x1 + 1, y1, fp[0])
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if kind == "plank": c = dp[2] if (x - x0) % 2 == 0 else dp[1]
            elif kind == "hole": c = HOLE
            elif kind == "glass": c = pal("GLASS")[1] if (x + y) % 3 else pal("GLASS")[3]
            else: c = pal(kind)[2] if (x - x0) % 2 == 0 else pal(kind)[1]
            put(b, x, y, c)
    if kind == "plank": hline(b, x0, x1, y0, dp[1]); hline(b, x0, x1, (y0 + y1) // 2, dp[1])
    if arch and w >= 3:
        put(b, x0 - 1, y0 - 1, b.get(x0 - 2, y0 - 1)); put(b, x1 + 1, y0 - 1, b.get(x1 + 2, y0 - 1))
        put(b, x0, y0, fp[0]); put(b, x1, y0, fp[0])
    if kind == "plank": put(b, x1 if w > 2 else x0, (y0 + y1) // 2 + 1, (236, 200, 90, 255))
    if step:
        sp = pal(step)
        hline(b, x0 - 1, x1 + 1, base, sp[3]); put(b, x1 + 1, base, sp[2])


def window(b, x, y, w=2, h=2, kind="lit", frame="WOODDK", sill="PLASTER", shutters=None, mull=False, arch=False):
    """หน้าต่าง: (x,y)=มุมกระจกบนซ้าย · กรอบ 1px รอบ"""
    fp = pal(frame)
    frect(b, x - 1, y - 1, x + w, y + h, fp[0] if kind != "rune" else (26, 20, 44, 255))
    g = {"lit": LIT, "dark": DARKGLASS, "rune": RUNE, "glass": pal("GLASS"), "hole": None}.get(kind, LIT)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if g is None: c = HOLE
            else:
                c = g[2]
                if yy == y + h - 1 and h > 1: c = g[1]
                if xx == x and yy == y: c = g[4] if kind != "lit" else g[3]
            put(b, xx, yy, c)
    if mull and w >= 3:
        vline(b, x + w // 2, y, y + h - 1, fp[1])
        if h >= 3: hline(b, x, x + w - 1, y + h // 2, fp[1])
    if arch:
        put(b, x - 1, y - 1, b.get(x - 2, y - 1)); put(b, x + w, y - 1, b.get(x + w + 1, y - 1))
        hline(b, x, x + w - 1, y - 2, fp[0])
    if sill:
        sp = pal(sill); hline(b, x - 1, x + w, y + h, sp[3])
    if shutters:
        sh = pal(shutters)
        vline(b, x - 2, y - 1, y + h - 1, sh[2]); vline(b, x + w + 1, y - 1, y + h - 1, sh[1])


def chimney(b, x, top, bottom, p="BRICK", smoke=True, w=3):
    rect(b, x, top, x + w - 1, bottom, p, "brick", "box")
    rect(b, x - 1, top - 1, x + w, top, p, None, "box", base_tone=3)
    if smoke:
        for i, (dx, dy) in enumerate(((1, -3), (2, -5), (1, -7), (3, -8))):
            put(b, x + dx, top + dy, (226, 226, 232, 170 - i * 35))


# ---------------------------------------------------------------- ธง ผ้า
def flagpole(b, x, top, h, w=5, fh=3, pole="WOODDK", cloth="KC", wave=True):
    pp = pal(pole); cp = pal(cloth)
    vline(b, x, top, top + h, pp[1]); put(b, x, top - 1, (236, 200, 90, 255))
    for j in range(fh):
        for i in range(1, w + 1):
            if wave and j == fh - 1 and i % 3 == 0: continue
            put(b, x + i, top + j, cp[2] if j < fh - 1 or i < 2 else cp[1])
    put(b, x + 1, top, cp[3])


def banner(b, x, y, w=3, h=5, cloth="KC", rod="WOODDK", trim=None):
    cp = pal(cloth); rp = pal(rod)
    hline(b, x - 1, x + w, y - 1, rp[2])
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(b, xx, yy, cp[3] if xx == x else (cp[1] if xx == x + w - 1 else cp[2]))
    for xx in range(x, x + w):
        if (xx - x) % 2 == 0: put(b, xx, y + h, cp[1])
    if trim:
        tp = pal(trim); put(b, x + w // 2, y + h // 2, tp[3])


def awning(b, x0, x1, y, depth=3, cloth="KC", stripes=True, poles=0, pole="WOOD"):
    """กันสาดผ้า (มองจากบน) ลายทาง สีอาณาจักรสลับขาว"""
    cp = pal(cloth); wp = pal("CLOTH")
    for j in range(depth):
        for x in range(x0 - (j // 2), x1 + 1 + (j // 2)):
            alt = stripes and ((x - x0) // 2) % 2 == 1
            c = (wp if alt else cp)[3 if j == 0 else 2]
            put(b, x, y + j, c)
    for x in range(x0 - depth // 2, x1 + 1 + depth // 2):   # ระบาย
        if x % 2 == 0: put(b, x, y + depth, ((wp if (((x - x0) // 2) % 2) else cp))[1])
    if poles:
        pp = pal(pole)
        for x in (x0 - depth // 2, x1 + depth // 2):
            vline(b, x, y + depth, y + depth + poles, pp[1])


# ---------------------------------------------------------------- ของประกอบ
def barrel(b, x, base):
    ell(b, x, base - 4, x + 3, base, "WOOD", None, "round")
    hline(b, x + 1, x + 2, base - 3, pal("IRON")[3]); hline(b, x + 1, x + 2, base - 1, pal("IRON")[2])


def crate(b, x, base, s=4):
    rect(b, x, base - s + 1, x + s - 1, base, "WOODLT", None, "box")
    put(b, x + 1, base - s + 2, pal("WOODLT")[1]); put(b, x + s - 2, base - 1, pal("WOODLT")[1])


def sack(b, x, base):
    ell(b, x, base - 3, x + 3, base, "CLOTH", None)
    put(b, x + 1, base - 4, pal("CLOTH")[1])


def pot(b, x, base, p="CLAY"):
    ell(b, x, base - 4, x + 3, base, p, None)
    hline(b, x + 1, x + 2, base - 5, pal(p)[0]); put(b, x + 1, base - 3, pal(p)[4])


def bush(b, x, base, w=5, h=4, p="LEAF"):
    ell(b, x, base - h, x + w - 1, base, p, "speck")


def flowers(b, x, base, n=3, cols=((236, 90, 110), (250, 216, 90), (200, 130, 240))):
    for i in range(n):
        put(b, x + i * 2, base, pal("LEAF")[2]); put(b, x + i * 2, base - 1, cols[(i + x) % len(cols)])


def flowerbox(b, x0, x1, y):
    hline(b, x0, x1, y, pal("WOOD")[1])
    for x in range(x0, x1 + 1):
        put(b, x, y - 1, pal("LEAF")[3] if x % 2 else ((236, 90, 110, 255) if x % 4 == 0 else (250, 216, 90, 255)))


def tree(b, cx, base, r=4, trunk=3, p="LEAF"):
    vline(b, cx, base - trunk - r, base, pal("WOOD")[1]); put(b, cx + 1, base, pal("WOOD")[0])
    ell(b, cx - r, base - trunk - 2 * r, cx + r, base - trunk, p, "speck")


def pine(b, cx, base, h=10, w=4):
    vline(b, cx, base - 2, base, pal("WOOD")[1])
    poly(b, [(cx - w, base - 2), (cx, base - h), (cx + w, base - 2)], "PINE", "speck", "round")


def palm(b, x, base, h=11, p="LEAF"):
    lp = pal(p); tp = pal("WOOD")
    for i in range(h):
        xx = x + (1 if i > h * 0.6 else 0)
        put(b, xx, base - i, tp[2] if i % 2 else tp[1]); put(b, xx + 1, base - i, tp[1] if i % 3 else tp[0])
    tx, ty = x + 1, base - h
    for dx, dy, t in ((-5, 2, 1), (-4, 1, 2), (-3, 0, 3), (-2, -1, 3), (-1, -1, 3), (0, -2, 4), (1, -1, 3), (2, -1, 2), (3, 0, 2), (4, 1, 1), (5, 2, 1),
                      (-2, 1, 1), (2, 1, 1), (-1, 2, 1), (1, 2, 2), (0, -1, 3), (0, 0, 2)):
        put(b, tx + dx, ty + dy, lp[t])
    put(b, tx, ty + 1, (120, 80, 40, 255))


def rocks(b, x, base, n=2, p="COBBLE"):
    for i in range(n):
        ell(b, x + i * 3, base - 2, x + i * 3 + 2 + (i % 2), base, p, None)


def firepit(b, x, base):
    for dx in (-2, 2): put(b, x + dx, base, pal("COBBLE")[2]); put(b, x + dx, base - 1, pal("COBBLE")[3])
    hline(b, x - 1, x + 1, base, pal("COBBLE")[1])
    put(b, x - 1, base - 1, (230, 90, 30, 255)); put(b, x, base - 1, (255, 170, 50, 255)); put(b, x + 1, base - 1, (240, 120, 40, 255))
    put(b, x, base - 2, (255, 220, 110, 255)); put(b, x - 1, base - 2, (255, 150, 40, 255)); put(b, x, base - 3, (255, 240, 170, 255))


def torch(b, x, y):
    vline(b, x, y, y + 2, pal("WOODDK")[2])
    put(b, x, y - 1, (255, 160, 50, 255)); put(b, x, y - 2, (255, 236, 150, 255))


def lantern_post(b, x, base, h=7, light=LIT):
    vline(b, x, base - h, base, pal("IRON")[1])
    frect(b, x - 1, base - h - 2, x + 1, base - h, pal("IRON")[0]); put(b, x, base - h - 1, light[3])


def fence(b, x0, x1, base, p="WOOD", h=3):
    fp = pal(p)
    hline(b, x0, x1, base - h + 1, fp[3]); hline(b, x0, x1, base - 1, fp[2])
    for x in range(x0, x1 + 1, 2):
        vline(b, x, base - h, base, fp[1]); put(b, x, base - h, fp[3])


def wattle_fence(b, x0, x1, base, h=3):
    fp = pal("LOG")
    for y in range(base - h + 1, base + 1):
        for x in range(x0, x1 + 1): put(b, x, y, fp[3] if (x + y) % 2 else fp[1])
    for x in range(x0, x1 + 1, 3): vline(b, x, base - h - 1, base, fp[0])


def palisade(b, x0, x1, base, h, p="LOG", gap=0):
    """รั้วซุงปลายแหลม ต้นละ 2px"""
    lp = pal(p)
    for i, x in enumerate(range(x0, x1 + 1, 2 + gap)):
        hh = h - (1 if i % 3 == 1 else 0)
        for y in range(base - hh + 1, base + 1):
            put(b, x, y, lp[3] if y > base - hh + 1 else lp[4]); put(b, x + 1, y, lp[1] if y % 4 else lp[0])
        put(b, x, base - hh, lp[0]); put(b, x + 1, base - hh + 1, lp[0])
    hline(b, x0, x1 + 1, base - h // 2, lp[0])


def hay(b, x, base):
    ell(b, x, base - 3, x + 4, base, "STRAW", "thatch")


def woodpile(b, x, base, n=3):
    for j in range(2):
        for i in range(n - j):
            xx = x + i * 2 + j
            put(b, xx, base - j * 2, pal("LOG")[2]); put(b, xx + 1, base - j * 2, pal("LOG")[1])
            put(b, xx, base - j * 2 - 1, pal("LOG")[4]); put(b, xx + 1, base - j * 2 - 1, pal("LOG")[3])


def glow_halo(b, color, strength=55):
    """แสงเรืองรอบรูป (บาง ๆ 1px ไม่ทับสีอาณาจักร)"""
    src = b.img.copy(); ap = src.load()
    g = Image.new("RGBA", src.size, (0, 0, 0, 0)); gp = g.load()
    for y in range(b.h):
        for x in range(b.w):
            if ap[x, y][3]: continue
            n = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < b.w and 0 <= yy < b.h and ap[xx, yy][3] > 200: n += 1
            if n: gp[x, y] = tuple(color[:3]) + (min(255, strength + n * 6),)
    g.alpha_composite(src); b.img = g; b.px = b.img.load()
