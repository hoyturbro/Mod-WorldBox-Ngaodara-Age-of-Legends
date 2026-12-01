# อาคารร้าน/บริการ/อุตสาหกรรม แยกสถาปัตยกรรมตามยุค (ต่อจาก art7 · ใช้ชุดวาด art12)
#   โครงตัวอาคาร = ตามยุค (กระท่อมกลม / บ้านอิฐโคลน / เรือนยาว / บ้านโครงไม้ / อาคารเวท / แคปซูล)
#   จุดจำของแต่ละชนิด = คงไว้ทุกยุค (ป้ายรูปแก้วเบียร์ เตาอบ ทั่ง สระน้ำ หลุมศพ ฯลฯ) ให้ผู้เล่นรู้ว่าตึกอะไร
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art7_eras import *  # noqa
from art7_eras import ERA_IDS, base_y, seed_of, door_, GOLDPX
from art12_build_kit import pal, put, hline, vline, frect, darken
from art3_buildings import save_frames

# ---------------------------------------------------------------- ป้ายรูป 7x7 (บนกระดานพื้นเข้ม ขอบ 1px → อ่านออกตอนซูมออก)
#   '#'=สีหลัก  'o'=สีรอง/ไฮไลต์  'k'=จุดมืด (ตา/ร่อง)  '.'=พื้นกระดาน
#   พิกัด (x,y) ที่ส่งเข้ามายังเป็นมุมบนซ้ายของช่อง 5x5 แบบเดิม — ป้ายใหม่ขยายออกรอบจุดเดิม 1px ทุกด้าน
ICON = {
    "mug":   [".ooo...", "ooooo..", "#k#k###", "#k#k#.#", "#k#k#.#", "#k#k###", "#####.."],
    "bread": [".......", ".#####.", "#o#o#o#", "#######", "#######", ".#####.", "......."],
    "sword": [".....oo", "....ooo", "...ooo.", "#.ooo..", ".##o...", ".##....", "#..#..."],
    "cross": ["..###..", "..#o#..", "###o###", "#ooooo#", "###o###", "..#o#..", "..###.."],
    "book":  [".##.##.", "#oo#oo#", "#oo#oo#", "#oo#oo#", "#oo#oo#", "###.###", "...#..."],
    "horse": ["...#.#.", "..#####", ".###k##", "#######", "##..###", "....###", "...####"],
    "coin":  ["..###..", ".#ooo#.", "#oo#oo#", "#o###o#", "#oo#oo#", ".#ooo#.", "..###.."],
    "scale": ["...o...", "#######", ".#.#.#.", "###o###", "...#...", "...#...", ".#####."],
    "flask": ["..###..", "..o.o..", "..o.o..", ".o###o.", "o#####o", "o#####o", ".ooooo."],
    "fish":  [".......", "....##.", "#.#####", "##o##k#", "#.#####", "....##.", "......."],
    "pick":  [".#####.", "#..o..#", "...o...", "...o...", "...o...", "...o...", "...o..."],
    "herb":  ["...#...", ".#.#.#.", "##.#.##", ".##o##.", "...o...", "...o...", "..ooo.."],
}
ICOL = {"mug": ("#e0b040", "#fff0c0"), "bread": ("#e09040", "#ffd890"), "sword": ("#8a6a4a", "#e8eef8"), "cross": ("#e03a3a", "#ffe0e0"),
        "book": ("#4a7ad0", "#f0e8d0"), "horse": ("#e8c890", "#c8905a"), "coin": ("#d0a030", "#fff27a"), "scale": ("#e0b850", "#fff0a0"),
        "flask": ("#9ad0e0", "#9aff7a"), "fish": ("#7ab8e0", "#e0f4ff"), "pick": ("#d0d0dc", "#b08050"), "herb": ("#5ac05a", "#b0ff8a")}
BOARD = {"stone": "HIDE", "bronze": "WOOD", "iron": "WOOD", "kingdom": "WOODDK", "magic": "MROOF", "star": "STEEL"}
MAT = {"stone": "COBBLE", "bronze": "MUD", "iron": "COBBLE", "kingdom": "STONEW", "magic": "MSTONE", "star": "ALLOY"}
SIGN = 7   # ขนาดรูปป้าย


def _fit(b, x, y, top=2):
    """ขยับป้ายไม่ให้ล้นขอบภาพ (พิกัดแบบเดิม: มุมบนซ้ายช่อง 5x5)"""
    return max(2, min(b.w - SIGN, x)), max(top, min(b.h - SIGN, y))


def sign_icon(b, x, y, kind, era):
    pat = ICON[kind]
    x, y = _fit(b, x, y)
    x0, y0 = x - 1, y - 1                       # มุมบนซ้ายของรูป 7x7
    bp = pal(BOARD[era])
    frect(b, x0 - 1, y0 - 1, x0 + SIGN, y0 + SIGN, bp[0])     # กรอบเข้ม
    frect(b, x0, y0, x0 + SIGN - 1, y0 + SIGN - 1, bp[1])     # พื้นกระดานเข้ม (ตัดกับรูปสว่าง)
    hline(b, x0, x0 + SIGN - 1, y0, bp[2])                    # ขอบบนสว่างขึ้นนิด (มีมิติ)
    c1, c2 = ICOL[kind]
    hi = 4 if era in ("magic", "star") else 3
    for j, row in enumerate(pat):
        for i, ch in enumerate(row):
            if ch == "#": put(b, x0 + i, y0 + j, ramp_c(c1, hi))
            elif ch == "o": put(b, x0 + i, y0 + j, ramp_c(c2, 3 if c2 not in ("#ffffff",) else 4))
            elif ch == "k": put(b, x0 + i, y0 + j, (24, 16, 12, 255))
    if era == "magic": put(b, x0 + SIGN, y0 - 1, RUNE[4]); put(b, x0 - 1, y0 + SIGN, RUNE[3])
    if era == "star":
        for i in range(-1, SIGN + 1): put(b, x0 + i, y0 + SIGN, pal("GLASS")[3])
    if era == "kingdom":   # หมุดทองมุมกระดาน
        put(b, x0 - 1, y0 - 1, GOLDPX); put(b, x0 + SIGN, y0 - 1, GOLDPX)


def ramp_c(c, i): return pal(c)[i]


def post_sign(b, x, base, kind, era, h=6):
    """ป้ายบนเสาตั้งพื้น (อ่านง่ายทุกยุค)"""
    pole = {"stone": "LOG", "bronze": "WOOD", "iron": "WOODDK", "kingdom": "WOODDK", "magic": "MROOF", "star": "STEEL"}[era]
    x, _ = _fit(b, x, 0)
    vline(b, x + 2, base - h, base, pal(pole)[1]); vline(b, x + 3, base - h + 1, base, pal(pole)[0])
    sign_icon(b, x, base - h - 6, kind, era)


def hanging_sign(b, x, y, kind, era):
    """ป้ายแขวนจากคานยื่นออกจากผนัง: (x,y)=มุมบนซ้ายของป้าย (ช่อง 5x5 เดิม)"""
    x, y = _fit(b, x, y, 4)
    wp = pal("IRON" if era in ("kingdom", "star") else "WOODDK")
    hline(b, x - 3, x + 5, y - 4, wp[1]); hline(b, x - 3, x + 5, y - 5, wp[3]); put(b, x - 3, y - 3, wp[1])
    put(b, x - 1, y - 3, wp[2]); put(b, x + 5, y - 3, wp[2])
    sign_icon(b, x, y, kind, era)


def body(b, era, x0, x1, base, h=8, roofh=10, door=True, floors=None, roof=None):
    """ตัวอาคารตามยุค คืนค่า y ของขอบบนผนังชั้นล่าง (ไว้วางป้าย)"""
    cx = (x0 + x1) // 2
    if era == "stone":
        r = min((x1 - x0) // 2, 11)
        s_hut(b, cx, base, r, max(7, h - 1), roofh + 5, door=door)
        return base - max(7, h - 1) + 3
    if era == "bronze":
        wins = [(x0 + 3, base - h + 4), (x1 - 4, base - h + 4)] if x1 - x0 > 12 else []
        b_block(b, x0, x1, base, h + 2, 4, door=cx if door else None, wins=wins, kc_band=h >= 10)
        return base - h - 1
    if era == "iron":
        n_long(b, x0, x1, base, max(5, h - 2), roofh, roof or "STRAW", shields=1 if x1 - x0 > 16 else 0, door=door)
        return base - max(5, h - 2) + 1
    if era == "kingdom":
        fl = floors or (2 if h >= 10 else 1)
        wx = [x for x in range(x0 + 2, x1 - 2, 5)]
        k_house(b, x0, x1, base, fl, 8, roofh - 1, chim=None, door_x=cx if door else -99, win_xs=wx, roof=roof or "KC")
        return base - 7
    if era == "magic":
        m_hall(b, x0, x1, base, h + 1, roofh, door_x=cx if door else -99, hip=3)
        return base - h
    hover_pad(b, x0 - 1, x1 + 1, base)
    pod(b, x0, x1, base - 1, h + 2, 3, door_x=cx if door else None)
    return base - h - 1


# ---------------------------------------------------------------- ชนิดอาคาร
def tavern(b, era):
    base = base_y(b); W = b.w
    if era == "kingdom":
        k_house(b, 3, 22, base, 2, 8, 9, gable=(12, 5, 7), chim=19, door_x=12, win_xs=(5, 17), flowerboxes=True)
        top = base - 7
    else:
        top = body(b, era, 3, 23, base, 10, 12)
    barrel(b, W - 5, base); barrel(b, W - 9, base) if era != "star" else crate(b, W - 9, base)
    hanging_sign(b, 26, top + 1, "mug", era)   # วาดป้ายหลังของประกอบ ไม่ให้โดนบัง
    if era == "stone": firepit(b, W - 2, base - 6) if False else None


def stall(b, era):
    base = base_y(b); W = b.w
    market_stall(b, era, 4, W - 5, base, 1)
    if era not in ("star", "magic"): sack(b, 0, base); crate(b, W - 4, base)
    else: crystal_cluster(b, 1, base) if era == "magic" else None


def shrine(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":
        ell(b, cx - 8, base - 3, cx + 8, base + 1, "TURF", "turf", "box")
        menhir(b, cx, base - 1, 16, 3)
        banner(b, cx - 1, base - 11, 3, 3)
        firepit(b, cx - 6, base); firepit(b, cx + 6, base)
    elif era == "bronze":
        rect(b, cx - 6, base - 3, cx + 6, base, "SAND", None, "box", top_lit=True)
        obelisk(b, cx, base - 3, 15)
        for x in (cx - 5, cx + 4): pot(b, x - 1, base - 3, "CLAY")
    elif era == "iron":
        rect(b, cx - 5, base - 7, cx + 5, base, "WOODDK", "plank_v", "box")
        roof_band(b, cx - 5, cx + 5, base - 7, base - 14, "SHINGLE", "shingle", over=2, hip=3)
        dragon_cross(b, cx, base - 14)
        door_(b, cx, base, 3, 4, "WOOD", "WOODDK", arch=True, step="COBBLE")
        runestone(b, 2, base, 7); runestone(b, W - 3, base, 7)
    elif era == "kingdom":   # โบสถ์ข้างทาง
        wall(b, cx - 5, base - 9, cx + 5, base, "STONEW", "ashlar")
        roof_band(b, cx - 5, cx + 5, base - 9, base - 15, "KC", "slate", over=1, hip=1)
        gable_front(b, cx, base - 9, 5, 6, "STONEW", "KC", "ashlar")
        g = pal("GOLD")
        vline(b, cx, base - 21, base - 16, g[3]); hline(b, cx - 2, cx + 2, base - 19, g[3])
        door_(b, cx, base, 3, 5, "WOODDK", "STONE", arch=True, step="STONE")
        flowers(b, 1, base, 2); flowers(b, W - 4, base, 2)
    elif era == "magic":
        rect(b, cx - 4, base - 4, cx + 4, base, "MSTONE", "ashlar", "box", top_lit=True)
        float_crystal(b, cx, base - 7, "#ff9aff", 9)
        rune_circle(b, cx, base + 1, 9)
        magic_lamp(b, 2, base); magic_lamp(b, W - 3, base)
    else:
        drum(b, cx, base - 3, base, 6, 2, "ALLOY", "ALLOY", "plain")
        for y in range(base - 17, base - 4): put(b, cx, y, tuple(pal("GLASS")[3][:3]) + (210,)); put(b, cx + 1, y, tuple(pal("GLASS")[2][:3]) + (150,))
        ell(b, cx - 3, base - 22, cx + 4, base - 15, "GOLD", None)
        for x in range(cx - 4, cx + 5, 2): put(b, x, base - 2, RUNE[3])


def bakery(b, era):
    base = base_y(b); W = b.w
    top = body(b, era, 3, 20, base, 8, 10)
    ox = 22
    if era == "star":
        m, d = mask(b); d.rounded_rectangle((ox, base - 8, ox + 8, base), radius=2, fill=255); paint(b, m, "ALLOY", None, "box")
        rect(b, ox + 2, base - 6, ox + 6, base - 2, [(80, 30, 10, 255), (200, 80, 20, 255), (255, 140, 50, 255), (255, 200, 90, 255), (255, 240, 180, 255)], None, "box")
    else:
        col = {"stone": "COBBLE", "bronze": "MUD", "iron": "COBBLE", "kingdom": "BRICK", "magic": "MSTONE"}[era]
        dome(b, ox + 4, base - 3, 5, 6, col, "brick" if era in ("kingdom", "bronze") else "rubble")
        rect(b, ox - 1, base - 3, ox + 9, base, col, "rubble", "box")
        frect(b, ox + 3, base - 5, ox + 5, base - 1, (40, 20, 10, 255))
        put(b, ox + 4, base - 2, (255, 160, 60, 255)); put(b, ox + 3, base - 1, (255, 220, 120, 255)); put(b, ox + 5, base - 1, (240, 110, 40, 255))
        for i, (dx, dy) in enumerate(((4, -11), (5, -13), (4, -15))): put(b, ox + dx, base + dy, (226, 226, 232, 160 - i * 40))
    post_sign(b, 0, base, "bread", era, 5) if era != "kingdom" else hanging_sign(b, 1, top - 3, "bread", era)
    sack(b, W - 4, base) if era != "star" else None


def forge(b, era):
    base = base_y(b); W = b.w
    top = body(b, era, 2, 18, base, 8, 9)
    # ลานตีเหล็กหลังคาเพิง: เตา + ทั่ง + ปล่อง
    fx = W - 6
    col = {"stone": "COBBLE", "bronze": "MUD", "iron": "COBBLE", "kingdom": "BRICK", "magic": "MSTONE", "star": "STEEL"}[era]
    chimney(b, fx - 1, base - 18, base - 7, col, w=4)
    rect(b, fx - 3, base - 7, fx + 4, base, col, "brick" if era != "star" else "panel", "box")
    frect(b, fx - 1, base - 4, fx + 2, base - 1, (50, 20, 10, 255))
    put(b, fx, base - 2, (255, 150, 40, 255)); put(b, fx + 1, base - 2, (255, 220, 110, 255)); put(b, fx, base - 3, (255, 90, 30, 255)); put(b, fx + 1, base - 1, (255, 120, 40, 255))
    if era == "star":
        for x in range(fx - 1, fx + 3): put(b, x, base - 3, RUNE[3])
    ax = 21
    ip = pal("IRON")
    hline(b, ax - 1, ax + 4, base - 4, ip[3]); hline(b, ax, ax + 3, base - 3, ip[2]); put(b, ax - 2, base - 4, ip[2])
    vline(b, ax + 1, base - 2, base, ip[1]); vline(b, ax + 2, base - 2, base, ip[1]); hline(b, ax, ax + 3, base, ip[0])
    rect(b, ax - 1, base - 5, ax, base - 5, "IRON", None, None) if False else None
    sign_icon(b, fx - 1, base - 15, "sword", era)


def healer(b, era):
    base = base_y(b); W = b.w
    top = body(b, era, 3, 19, base, 8, 10)
    kind = "cross" if era in ("kingdom", "star", "magic") else "herb"
    for x in (W - 7, W - 3):   # กระถางสมุนไพร
        pot(b, x - 1, base, "CLAY"); put(b, x, base - 5, pal("LEAF")[3]); put(b, x + 1, base - 6, pal("LEAF")[4]); put(b, x - 1, base - 6, pal("LEAF")[2])
    hanging_sign(b, 22, top + 1, kind, era)   # วาดป้ายหลังกระถาง ไม่ให้โดนบัง


def school(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    top = body(b, era, 3, W - 9, base, 10, 12)
    sx = W - 6
    # หอระฆังเล็ก
    pole = pal("WOODDK" if era not in ("magic", "star") else ("MROOF" if era == "magic" else "STEEL"))
    vline(b, sx - 2, base - 16, base, pole[1]); vline(b, sx + 2, base - 16, base, pole[1])
    hline(b, sx - 3, sx + 3, base - 17, pole[2]); hline(b, sx - 3, sx + 3, base - 18, pole[3])
    ell(b, sx - 1, base - 16, sx + 1, base - 13, "GOLD", None)
    post_sign(b, sx - 2, base, "book", era, 4)


def stable(b, era):
    base = base_y(b); W = b.w
    if era == "kingdom":
        wall(b, 2, base - 8, 17, base, "WOOD", "plank_v")
        roof_band(b, 2, 17, base - 8, base - 17, "KC", "shingle", over=2, hip=1)
        for x in (5, 12):
            rect(b, x - 2, base - 6, x + 2, base - 1, "WOODDK", "plank_v", "box")
            hline(b, x - 2, x + 2, base - 4, pal("WOODLT")[3])
        crate(b, 0, base) if False else None
    else:
        body(b, era, 2, 17, base, 7, 8)
    fence(b, 19, W - 2, base, "WOODLT" if era != "star" else "STEEL")
    hx0 = 24
    if era == "star":   # ม้าหุ่นยนต์
        cols = (pal("ALLOY")[3], pal("STEEL")[2])
    else:
        cols = ((150, 96, 52, 255), (100, 62, 34, 255))
    for dx, dy in ((0, -5), (1, -5), (2, -5), (3, -5), (4, -5), (1, -4), (2, -4), (3, -4), (4, -4), (0, -4)):
        put(b, hx0 + dx, base + dy, cols[0])
    for dx, dy in ((5, -6), (5, -7), (6, -7), (6, -8), (7, -8), (7, -7)): put(b, hx0 + dx, base + dy, cols[0])
    for dx in (0, 1, 3, 4): vline(b, hx0 + dx, base - 3, base, cols[1])
    put(b, hx0 + 5, base - 8, cols[1]); put(b, hx0 - 1, base - 5, cols[1]); put(b, hx0 - 1, base - 4, cols[1])
    if era == "star": put(b, hx0 + 7, base - 8, RUNE[4])
    hay(b, W - 6, base)
    post_sign(b, 18, base, "horse", era, 4)


def bank(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "kingdom":   # ธนาคารหินหน้าจั่วเสาโรมัน
        wall(b, 3, base - 13, W - 4, base, "STONEW", "ashlar")
        roof_band(b, 3, W - 4, base - 13, base - 21, "KC", "slate", over=2, hip=2)
        gable_front(b, cx, base - 13, 9, 7, "PLASTER", "KC", "plain")
        ell(b, cx - 2, base - 19, cx + 2, base - 15, "GOLD", None)
        rect(b, 4, base - 13, W - 5, base - 11, "PLASTER", None, "box", base_tone=3)
        for x in range(6, W - 5, 5): rect(b, x - 1, base - 10, x + 1, base - 1, "PLASTER", None, "round")
        door_(b, cx, base, 3, 6, "WOODDK", "STONE", arch=True, step="STONE")
        hline(b, 3, W - 4, base + 1, pal("STONE")[3]) if False else None
        top = base - 13
    elif era == "bronze":
        top = body(b, era, 3, W - 4, base, 11, 11)
        rect(b, 4, base - 11, W - 5, base - 10, "SAND", None, "box", base_tone=3)
        for x in range(7, W - 5, 6): lotus_column(b, x, base - 9, base)
    else:
        top = body(b, era, 3, W - 4, base, 11, 11)
    sign_icon(b, cx - 2, top - 6 if era in ("kingdom",) else (top + 2 if era not in ("stone",) else base - 21), "coin", era) if era != "kingdom" else None
    for i, x in enumerate((W - 4, W - 2)):   # กองทอง
        put(b, x, base, pal("GOLD")[2]); put(b, x, base - 1 - i, pal("GOLD")[4]); put(b, x - 1, base, pal("GOLD")[3])
    if era == "star":
        ell(b, cx - 4, base - 9, cx + 4, base - 1, "STEEL", None); ell(b, cx - 2, base - 7, cx + 2, base - 3, "STEEL", None, "box", base_tone=3); put(b, cx, base - 5, RUNE[4])


def fountain(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    mat = MAT[era]
    water = "WATER" if era != "magic" else "MTEAL"
    drum(b, cx, base - 3, base, 10, 3, mat, None, "ashlar" if era not in ("star", "bronze") else ("panel" if era == "star" else "brick"), inner=water)
    if era == "stone":
        menhir(b, cx, base - 4, 10, 2)
    else:
        rect(b, cx - 1, base - 11, cx + 1, base - 4, mat, None, "round")
        ell(b, cx - 4, base - 13, cx + 4, base - 10, mat, None, "box", base_tone=3)
    wp = pal("WATER") if era != "magic" else RUNE
    for dx, dy in ((0, -16), (-1, -15), (1, -15), (-3, -13), (3, -13), (-4, -11), (4, -11), (0, -17), (-5, -8), (5, -8)):
        put(b, cx + dx, base + dy, tuple(wp[3][:3]) + (220,))
    if era == "kingdom": put(b, cx, base - 18, KC)
    if era == "magic": float_crystal(b, cx, base - 18, "RUNE", 4)
    if era == "star":
        for x in range(cx - 8, cx + 9, 3): put(b, x, base, RUNE[3])


def cemetery(b, era):
    base = base_y(b); W = b.w
    ell(b, 0, base - 9, W - 1, base + 1, "TURF", "turf", "box") if era not in ("star",) else ell(b, 0, base - 9, W - 1, base + 1, "STEEL", None, "box")
    rows = [(base - 5, range(5, W - 3, 6)), (base, range(3, W - 2, 6))]
    for ri, (y, xs) in enumerate(rows):
        for i, x in enumerate(xs):
            if era == "stone":
                rocks(b, x - 2, y, 2)
                ell(b, x - 1, y - 4, x + 1, y - 2, "COBBLE", None)
                vline(b, x, y - 7, y - 5, pal("LOG")[2]); put(b, x - 1, y - 6, pal("LOG")[2]); put(b, x + 1, y - 6, pal("LOG")[2])
            elif era == "bronze":
                pot(b, x - 2, y, "CLAY" if i % 2 else "TERRA")
            elif era == "iron":
                runestone(b, x, y, 6)
            elif era == "kingdom":
                if (i + ri) % 2: rect(b, x - 2, y - 5, x + 1, y, "STONEW", None, "box", top_lit=True); put(b, x - 1, y - 3, pal("STONEW")[1])
                else:
                    sp = pal("STONE")
                    vline(b, x, y - 6, y, sp[3]); hline(b, x - 2, x + 2, y - 4, sp[3]); vline(b, x + 1, y - 5, y, sp[1])
            elif era == "magic":
                rect(b, x - 2, y - 5, x + 1, y, "MSTONE", None, "box", top_lit=True)
                put(b, x - 1, y - 9, tuple(RUNE[3][:3]) + (200,)); put(b, x, y - 10, tuple(RUNE[2][:3]) + (140,))
            else:
                rect(b, x - 1, y - 6, x + 1, y, "ALLOY", None, "box"); put(b, x, y - 8, RUNE[4]); put(b, x, y - 9, tuple(RUNE[3][:3]) + (150,))
            for dx in (-1, 0, 1): put(b, x + dx, y + 1, (70, 56, 40, 255)) if era != "star" else None
    if era in ("iron", "kingdom"): pine(b, W - 3, base - 2, 10, 3)
    if era == "kingdom":
        sp = pal("IRON")
        hline(b, 0, W - 1, base - 1, sp[2])
        for x in range(0, W, 3): vline(b, x, base - 3, base, sp[1])


def bathhouse(b, era):
    base = base_y(b); W = b.w
    top = body(b, era, 2, 17, base, 9, 10)
    px0 = 19
    drum(b, px0 + 6, base - 2, base, 6, 2, MAT[era], None, "plain", inner="WATER" if era != "magic" else "MTEAL")
    for i, (dx, dy) in enumerate(((3, -6), (5, -8), (7, -7), (8, -10), (6, -12))):
        put(b, px0 + dx, base + dy, (235, 235, 240, 180 - i * 28))
    if era == "kingdom": banner(b, 9, top - 1, 3, 4)


def courthouse(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "kingdom":
        wall(b, 3, base - 15, W - 4, base, "STONEW", "ashlar")
        roof_band(b, 3, W - 4, base - 15, base - 25, "KC", "slate", over=2, hip=2)
        gable_front(b, cx, base - 15, 9, 8, "PLASTER", "KC", "plain")
        sign_icon(b, cx - 2, base - 21, "scale", era)
        rect(b, 4, base - 15, W - 5, base - 13, "PLASTER", None, "box", base_tone=3)
        for x in range(6, W - 5, 4): rect(b, x - 1, base - 12, x, base - 1, "PLASTER", None, "round")
        door_(b, cx, base, 3, 6, "WOODDK", "STONE", arch=True, step="STONE")
        flagpole(b, W - 3, base - 33, 18, 5, 3)
        return
    top = body(b, era, 3, W - 4, base, 12, 13)
    if era in ("bronze", "star"):
        rect(b, 4, base - 12, W - 5, base - 11, "SAND" if era == "bronze" else "ALLOY", None, "box", base_tone=3)
        for x in range(7, W - 5, 6):
            if abs(x - cx) > 2: lotus_column(b, x, base - 10, base, "SAND" if era == "bronze" else "ALLOY")
    sy = {"stone": base - 22, "bronze": top - 5, "iron": base - 13, "magic": top + 2, "star": top + 1}[era]
    sign_icon(b, cx - 2, sy, "scale", era)


def alchemist(b, era):
    base = base_y(b); W = b.w
    if era == "kingdom":   # หอเล็กหลังคากรวย = บ้านนักเล่นแร่
        k_house(b, 3, 15, base, 1, 8, 8, door_x=8, win_xs=(12,), chim=None)
        round_tower(b, 18, base, 3, 16, roof_h=10, slits=False)
        window(b, 17, base - 12, 2, 2, "lit", "STONE", None, arch=True)
        top = base - 7
    else:
        top = body(b, era, 3, 19, base, 9, 12)
    cx = W - 6
    ell(b, cx - 4, base - 5, cx + 4, base, "IRON", None)          # หม้อต้ม
    hline(b, cx - 3, cx + 3, base - 5, pal("#7ad050")[3]); put(b, cx - 1, base - 5, pal("#9aff7a")[4])
    for dx, dy in ((-1, -7), (1, -8), (0, -10), (2, -11)): put(b, cx + dx, base + dy, tuple(pal("#9aff7a")[3][:3]) + (210,))
    put(b, cx - 3, base + 1, (255, 140, 40, 255)); put(b, cx + 3, base + 1, (255, 200, 80, 255)); put(b, cx, base + 1, (255, 170, 60, 255))
    hanging_sign(b, 1, top - 4, "flask", era) if era not in ("stone",) else post_sign(b, 0, base, "flask", era, 4)


def fishery(b, era):
    base = base_y(b); W = b.w
    wp = pal("WATER")
    for x in range(W // 2 - 2, W):   # น้ำ (ขอบตลิ่ง)
        for y in range(base - 4, base + 2):
            if x + (base - y) < W // 2 + 2: continue
            put(b, x, y, wp[2] if (x * 2 + y) % 7 else wp[3])
    for x in range(W // 2 - 1, W): put(b, x, base - 4, wp[3]) if b.get(x, base - 4)[3] else None
    pier = {"stone": "LOG", "bronze": "WOOD", "iron": "WOODDK", "kingdom": "WOOD", "magic": "MSTONE", "star": "STEEL"}[era]
    rect(b, W // 2 - 1, base - 6, W - 2, base - 5, pier, "plank_v" if era not in ("magic", "star") else None, "box", base_tone=3)
    for x in range(W // 2 + 1, W - 1, 4): vline(b, x, base - 4, base + 1, pal(pier)[1])
    body(b, era, 2, W // 2 - 2, base, 7, 8)
    sign_icon(b, W - 8, base - 14, "fish", era)
    hp = "WOOD" if era != "star" else "ALLOY"   # เรือเล็ก
    poly(b, [(W - 11, base - 1), (W - 3, base - 1), (W - 5, base + 1), (W - 9, base + 1)], hp, None, "box")
    for x in range(W // 2, W // 2 + 4): put(b, x, base - 7, pal("STONE")[3]) if x % 2 else None


def mine(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    poly(b, [(0, base), (W - 1, base), (W - 5, base - 11), (cx + 4, base - 18), (cx - 3, base - 17), (6, base - 10)], "COBBLE", "rubble", "box")
    for x, y in ((cx - 7, base - 12), (cx + 6, base - 14), (W - 7, base - 7)):
        put(b, x, y, pal("TURF")[3]); put(b, x + 1, y, pal("TURF")[2])
    frect(b, cx - 4, base - 9, cx + 4, base, (24, 18, 14, 255))
    beam = {"stone": "LOG", "bronze": "WOOD", "iron": "WOODDK", "kingdom": "WOOD", "magic": "MSTONE", "star": "STEEL"}[era]
    bp = pal(beam)
    for x in (cx - 5, cx + 5): vline(b, x, base - 10, base, bp[2]); vline(b, x + (1 if x > cx else -1), base - 10, base, bp[1])
    hline(b, cx - 6, cx + 6, base - 10, bp[3]); hline(b, cx - 6, cx + 6, base - 11, bp[0])
    for x in range(cx - 3, W - 1):   # ราง
        put(b, x, base, pal("IRON")[2]); put(b, x, base - 1, pal("IRON")[1]) if x % 2 == 0 else None
    rect(b, W - 10, base - 5, W - 4, base - 2, "IRON" if era != "star" else "ALLOY", None, "box")
    for x in range(W - 9, W - 4): put(b, x, base - 6, (210, 170, 80, 255) if x % 2 else (160, 200, 220, 255))
    for x in (W - 9, W - 5): put(b, x, base - 1, pal("IRON")[0])
    if era == "magic": float_crystal(b, cx - 9, base - 15, "RUNE", 6); crystal_cluster(b, 3, base)
    if era == "star":
        vline(b, cx + 10, base - 19, base - 12, pal("STEEL")[2]); solar(b, cx + 5, cx + 15, base - 19); antenna(b, cx - 9, base - 21, 5)
    if era in ("kingdom", "iron", "bronze"): sign_icon(b, 1, base - 7, "pick", era)
    if era == "stone": torch(b, cx - 7, base - 6); torch(b, cx + 7, base - 6)
    if era == "kingdom": lantern_post(b, cx - 7, base, 5)


def farm(b, era):
    base = base_y(b); W = b.w
    soil = pal("CLAY" if era != "magic" else "MSTONE")
    crop = pal("LEAF") if era != "magic" else pal("#b07aff")
    for row in range(4):   # แปลงปลูก
        y = base - row * 3
        for x in range(1, W - 1):
            put(b, x, y, soil[2] if (x + row) % 2 else soil[1])
            if x % 2 == 0: put(b, x, y - 1, crop[3] if row % 2 else crop[2]); put(b, x, y - 2, crop[4]) if x % 4 == 0 else None
    top = base - 12
    if era == "stone":
        s_hut(b, 8, top, 5, 6, 10, door=True)
        drying_rack(b, 18, top, 6)
    elif era == "bronze":
        for x in range(1, W - 1): put(b, x, top + 1, pal("WATER")[3]); put(b, x, top + 2, pal("WATER")[1])   # คลองชลประทาน
        dome(b, 8, top - 3, 5, 7, "MUD", "daub"); rect(b, 3, top - 3, 13, top, "MUD", "daub", "box")
        shaduf(b, 20, top)
    elif era == "iron":
        n_long(b, 2, 16, top, 5, 9, "TURF", hip=3, shields=0)
        hay(b, 20, top); hay(b, 24, top - 1)
    elif era == "kingdom":   # กังหันลม
        cx = 9
        poly(b, [(cx - 5, top), (cx - 3, top - 13), (cx + 3, top - 13), (cx + 5, top)], "PLASTER", "speck", "box")
        roof_cone(b, cx, top - 13, 5, 6, "KC", "shingle", curve=1)
        door_(b, cx, top, 3, 4, "WOODDK", "WOOD", arch=True, step=None)
        window(b, cx - 1, top - 10, 2, 2, "lit", "WOODDK", None)
        hx0, hy0 = cx + 1, top - 14
        sp = pal("WOODLT"); cl = pal("CLOTH")
        for dd in range(1, 9):
            for sx, sy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
                put(b, hx0 + sx * dd, hy0 + sy * dd, sp[1])
                if dd > 2: put(b, hx0 + sx * dd + (1 if sx * sy > 0 else -1) * sy, hy0 + sy * dd, cl[2])
        put(b, hx0, hy0, pal("WOODDK")[1])
        hay(b, W - 7, top)
    elif era == "magic":
        float_crystal(b, 8, top - 4, "#9aff7a", 7); float_crystal(b, W - 8, top - 2, "RUNE", 5)
        mushroom_house(b, 15, top, 6, 5, "#7a4ad0")
    else:   # เรือนกระจก
        glass_dome(b, W // 2, top, 11, 10)
        for x in range(W // 2 - 7, W // 2 + 8, 3): vline(b, x, top - 4, top - 1, pal("LEAF")[3])
        antenna(b, W // 2, top - 17, 5)


TYPES = {
    "tavern": (34, 32, tavern), "stall": (24, 22, stall), "shrine": (24, 22, shrine), "bakery": (32, 26, bakery),
    "forge": (34, 26, forge), "healer": (28, 26, healer), "school": (34, 30, school), "stable": (36, 22, stable),
    "bank": (32, 30, bank), "fountain": (24, 22, fountain), "cemetery": (32, 20, cemetery), "bathhouse": (32, 26, bathhouse),
    "courthouse": (34, 32, courthouse), "alchemist": (30, 26, alchemist), "fishery": (28, 22, fishery), "mine": (32, 26, mine),
    "farm": (30, 32, farm),
}


def render(era, t):
    w, h, fn = TYPES[t]
    b = B(w, h, seed=seed_of("%s_%s" % (era, t)))
    fn(b, era)
    return b.img


def build(write=True, only=None):
    prev = []
    for era in ERA_IDS:
        for t in TYPES:
            bid = "%s_%s" % (era, t)
            if only and only not in bid: continue
            img = render(era, t)
            prev.append(img)
            if write: save_frames(bid, img)
    return prev


if __name__ == "__main__":
    prev = build(write="preview" not in sys.argv)
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews", "eras8.png")
    from PIL import Image
    cell = 100; types = list(TYPES)
    img = Image.new("RGBA", (cell * len(types), cell * 6), (74, 112, 52, 255))
    for i, im in enumerate(prev):
        r, c = divmod(i, len(types)); s = min(3, 96 / im.width, 96 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.NEAREST)
        img.alpha_composite(im, (c * cell + (cell - im.width) // 2, r * cell + cell - im.height - 2))
    img.save(out); print("ok", len(prev), out)
