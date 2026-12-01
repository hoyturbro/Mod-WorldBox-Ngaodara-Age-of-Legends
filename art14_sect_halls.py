# ที่ตั้งสำนัก (สำนักงานใหญ่สำนักยุทธ์) 9 สำนัก — ผืน 34x44 อาคารวางชิดขอบล่าง · ใช้ชุดวาด art12
#   ทุกสำนักมี: ประตู/ซุ้ม + หลังคาโถงชายคางอน (สไตล์ตะวันออก) + สีประจำสำนักเป็นสีเน้น + ธงสำนัก
#   KC (สีอาณาจักร) ใช้เฉพาะขอบธงสำนักเท่านั้น
#   ฝ่ายธรรมะ : เมฆกระบี่ (ฟ้า) · หมัดวัชระ (เหลืองหญ้าฝรั่น) · หุบธารหยก (หยก)
#   ฝ่ายกลาง  : ลูกธนูซ่อนเงา (เขียวมะกอก) · ฝ่ามืออัสนี (เหลือง) · สมาคมพเนจร (น้ำตาล)
#   ฝ่ายมาร   : หุบพิษพันปี (เขียวพิษ) · จันทร์โลหิต (แดงเลือด) · หอเงามือสังหาร (ม่วง)
# ใช้: python art14_sect_halls.py [preview] [out.png]   → เขียน buildings/ngd/sect_<id>/{main,construction,ruin,mini}_0.png
import os, sys, math, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art12_build_kit import *  # noqa
from art12_build_kit import pal, put, hline, vline, frect, darken, mask, paint, pattern, eave_shadow
from art3_buildings import save_frames

W, H = 34, 44
GOLD = pal("GOLD")
LACQ = pal("#b8382a")            # เสาแดงชาด
INK = [(8, 6, 10, 255), (22, 18, 26, 255), (38, 32, 42, 255), (56, 48, 62, 255), (84, 74, 92, 255)]       # ไม้ลงรักดำ
CLOUD = [(110, 132, 176, 255), (176, 196, 230, 255), (220, 232, 250, 255), (240, 246, 255, 255), (255, 255, 255, 255)]
VROCK = [(12, 18, 14, 255), (30, 40, 32, 255), (48, 60, 48, 255), (68, 82, 64, 255), (96, 112, 88, 255)]
VSTONE = [(22, 30, 24, 255), (60, 72, 60, 255), (86, 100, 84, 255), (112, 128, 106, 255), (150, 166, 138, 255)]
POISON = [(20, 50, 10, 255), (50, 112, 20, 255), (104, 196, 40, 255), (154, 255, 74, 255), (224, 255, 176, 255)]
JWATER = [(14, 56, 54, 255), (28, 104, 96, 255), (46, 150, 132, 255), (96, 204, 176, 255), (196, 250, 228, 255)]
SHADE = [(10, 8, 18, 255), (26, 22, 40, 255), (40, 34, 60, 255), (58, 50, 84, 255), (84, 74, 116, 255)]
DARK = (20, 14, 12, 255)

SECTS = {   # id: (ชื่อ, สีสำนัก)
    "cloud_sword": ("Cloud Sword Sect", "#7ab0ff"),
    "vajra_fist": ("Vajra Fist Monastery", "#f0a030"),
    "jade_spring": ("Jade Spring Valley", "#5ad0a0"),
    "hidden_arrow": ("Hidden Arrow Clan", "#9ab04a"),
    "thunder_palm": ("Thunder Palm Hall", "#ffe04a"),
    "wanderer": ("Wanderers' Union", "#a07a4a"),
    "venom_valley": ("Thousand-Year Venom Valley", "#9aff4a"),
    "blood_moon": ("Blood Moon Sect", "#e0283a"),
    "shadow_hall": ("Shadow Assassin Hall", "#8a5ad0"),
}


def base_y(b): return b.h - 3


def seed_of(bid): return zlib.crc32(bid.encode()) & 0xffff


# ====================================================================== ชิ้นส่วนสไตล์ตะวันออก
def eroof(b, x0, x1, eave, ridge, p, pat="tile", up=2, over=3, hip=2, trim=None, curl=True, shadow=True):
    """หลังคาชายคางอน: ขอบล่างโค้งงอนขึ้นที่ปลาย + สันหลังคาปลายม้วน · คืนค่าพิกัดปลายชายคา (ซ้าย, ขวา)"""
    pp = pal(p)
    L, R = x0 - over, x1 + over
    pts = [(L, eave - up - 1), (L + 2, eave - 1), (L + 4, eave), (R - 4, eave), (R - 2, eave - 1), (R, eave - up - 1),
           (R - over - hip, ridge), (L + over + hip, ridge)]
    m, d = mask(b); d.polygon(pts, fill=255)
    f = pattern(b, pat); hh = max(1, eave - ridge)
    grad = lambda lx, ly: (f(lx, ly) if f else 0) + (-1 if ly > hh * 0.7 else 0)
    paint(b, m, pp, grad, "box", top_lit=True)
    mp = m.load()
    tc = pal(trim)[3] if trim else pp[1]
    for x in range(L + 1, R):   # แนวเชิงชาย (สีเน้นของสำนัก)
        for y in range(min(b.h - 1, eave + 1), ridge, -1):
            if 0 <= x < b.w and 0 <= y < b.h and mp[x, y]:
                put(b, x, y - 1, tc); break
    xl, xr = L + over + hip, R - over - hip
    hline(b, xl, xr, ridge, pp[0]); hline(b, xl + 1, xr - 1, ridge + 1, pp[3])
    if curl:   # ปลายสันม้วน
        for s, x in ((-1, xl), (1, xr)):
            put(b, x + s, ridge - 1, pp[0]); put(b, x + 2 * s, ridge - 2, pp[0]); put(b, x + s, ridge - 2, tc)
    if shadow: eave_shadow(b, x0, x1, eave + 1, 2 if shadow is True else int(shadow))
    return (L, eave - up - 1), (R, eave - up - 1)


def lattice(b, x0, y0, x1, y1, paper=None, frame=None):
    """หน้าต่างบานลูกฟัก (กระดาษมีไฟ) ตารางทุก 2px"""
    fp = pal(frame or "WOODDK"); pp = pal(paper or "LIT")
    frect(b, x0 - 1, y0 - 1, x1 + 1, y1 + 1, fp[0])
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(b, x, y, fp[1] if ((x - x0) % 2 == 1 or (y - y0) % 2 == 1) else (pp[3] if y < y1 else pp[2]))


def ehall(b, x0, x1, top, bot, wall_p="PLASTER", pil=None, step=4, paper=None, door_x=None, door_w=4, door_p=None,
          wins=True, beam=None):
    """ผนังโถง: เสาเรียงจังหวะ + คานบน + หน้าต่างลูกฟักระหว่างเสา + ประตูบานคู่"""
    wall(b, x0, top, x1, bot, wall_p, "speck")
    pp = pal(pil or LACQ); bp = pal(beam or "WOODDK")
    xs = list(range(x0, x1 - 1, step))
    if xs[-1] != x1 - 1: xs.append(x1 - 1)
    cx = (x0 + x1) // 2 if door_x is None else door_x
    dx0 = cx - door_w // 2; dx1 = dx0 + door_w - 1
    for a, c in zip(xs, xs[1:]):
        wx0, wx1 = a + 3, c - 2
        if wins and wx1 >= wx0 and (wx1 < dx0 - 1 or wx0 > dx1 + 1) and bot - top >= 6:
            lattice(b, wx0, top + 3, wx1, bot - 3, paper)
    for x in xs:
        vline(b, x, top + 1, bot, pp[3]); vline(b, x + 1, top + 1, bot, pp[1])
    hline(b, x0, x1, top, bp[0]); hline(b, x0, x1, top + 1, bp[2])
    if door_x is not False:
        dp = pal(door_p or LACQ)
        frect(b, dx0 - 1, bot - 6, dx1 + 1, bot, bp[0])
        for y in range(bot - 5, bot + 1):
            for x in range(dx0, dx1 + 1):
                put(b, x, y, dp[2] if (x - dx0) % 2 == 0 else dp[1])
        vline(b, dx0 + door_w // 2 - 1, bot - 5, bot, bp[0]) if door_w >= 4 else None
        for y in (bot - 4, bot - 2):
            put(b, dx0, y, GOLD[3]); put(b, dx1, y, GOLD[3])
    return xs


def terrace(b, x0, x1, top, bot, p="STONE", steps=None):
    rect(b, x0, top, x1, bot, p, "ashlar", "box", top_lit=True)
    if steps:
        sx0, sx1 = steps; sp = pal(p)
        for y in range(top, bot + 1):
            hline(b, sx0, sx1, y, sp[3] if (y - top) % 2 == 0 else sp[1])
        vline(b, sx0 - 1, top, bot, sp[0]); vline(b, sx1 + 1, top, bot, sp[0])


def plaque(b, cx, y, col, w=5, h=3, mark=None):
    cp = pal(col)
    frect(b, cx - w // 2 - 1, y - 1, cx + w // 2 + 1, y + h, GOLD[1])
    frect(b, cx - w // 2, y, cx + w // 2, y + h - 1, cp[1])
    hline(b, cx - w // 2 + 1, cx + w // 2 - 1, y + h // 2, cp[4])   # ตัวอักษรสลัก (เส้นสว่าง)
    if mark:
        for dx, dy in mark: put(b, cx + dx, y + dy, cp[4])


def paifang(b, cx, base, hw, h, roof_p, col, post=None, trim=None, up=2):
    """ซุ้มประตูสำนัก (ไผฟาง): เสาคู่ + คานคู่ + ป้ายชื่อสำนัก + หลังคางอน"""
    pp = pal(post or LACQ); sp = pal("STONE")
    for x in (cx - hw, cx + hw - 1):
        vline(b, x, base - h + 3, base, pp[3]); vline(b, x + 1, base - h + 3, base, pp[1])
        hline(b, x - 1, x + 2, base, sp[2]); hline(b, x - 1, x + 2, base - 1, sp[3])
    hline(b, cx - hw - 1, cx + hw + 1, base - h + 4, pp[2]); hline(b, cx - hw - 1, cx + hw + 1, base - h + 5, pp[0])
    hline(b, cx - hw, cx + hw, base - h + 8, pp[1])
    plaque(b, cx, base - h + 4, col, 5, 3)
    eroof(b, cx - hw, cx + hw, base - h + 2, base - h - 1, roof_p, "tile", up=up, over=2, hip=1, trim=trim, shadow=False)


def sect_banner(b, x, top, pole_bot, col, h=9, sym=None, w=4):
    """ธงสำนักแนวตั้งบนเสา: ผ้าสีสำนัก + ขอบบนสีอาณาจักร + สัญลักษณ์ + ปลายหางนกนางแอ่น"""
    wp = pal("WOODDK"); cp = pal(col)
    vline(b, x, top, pole_bot, wp[1]); put(b, x, top - 1, GOLD[4]); put(b, x, top - 2, GOLD[2])
    hline(b, x, x + w, top + 1, wp[2])
    for yy in range(top + 2, top + 2 + h):
        for xx in range(x + 1, x + 1 + w):
            put(b, xx, yy, cp[3] if xx == x + 1 else (cp[1] if xx == x + w else cp[2]))
    for xx in range(x + 1, x + 1 + w):
        if xx in (x + 1, x + w): put(b, xx, top + 2 + h, cp[1])
    hline(b, x + 1, x + w, top + 2, KC)
    if sym:
        for dx, dy in sym: put(b, x + 1 + dx, top + 3 + dy, cp[4])


def hanging_scroll(b, x, top, col, h=8, w=3, sym=None, kc=True):
    """ธงผ้าแขวนตรง (ไม่มีเสา) สำหรับแขวนจากชายคา/หน้าผา"""
    cp = pal(col)
    hline(b, x - 1, x + w, top, pal("WOODDK")[2])
    for yy in range(top + 1, top + 1 + h):
        for xx in range(x, x + w):
            put(b, xx, yy, cp[3] if xx == x else (cp[1] if xx == x + w - 1 else cp[2]))
    put(b, x, top + 1 + h, cp[1]); put(b, x + w - 1, top + 1 + h, cp[1])
    if kc: hline(b, x, x + w - 1, top + 1, KC)
    if sym:
        for dx, dy in sym: put(b, x + dx, top + 2 + dy, cp[4])


def lantern(b, x, y, col, string=1, glow=True):
    """โคมกระดาษกลม: เชือก + ฝา + ตัวโคมสว่าง + พู่"""
    cp = pal(col)
    for i in range(string): put(b, x, y - 1 - i, DARK)
    if glow:
        for dx, dy in ((-2, 1), (2, 1), (-2, 2), (2, 2), (0, 4)):
            if b.get(x + dx, y + dy)[3] == 0: put(b, x + dx, y + dy, tuple(cp[3][:3]) + (90,))
    put(b, x, y, DARK)
    put(b, x - 1, y + 1, cp[4]); put(b, x, y + 1, cp[3]); put(b, x + 1, y + 1, cp[2])
    put(b, x - 1, y + 2, cp[3]); put(b, x, y + 2, cp[2]); put(b, x + 1, y + 2, cp[1])
    put(b, x, y + 3, DARK); put(b, x, y + 4, cp[1])


def cloud(b, x, y, w, alpha=255):
    """เมฆลายมงคล: ก้อนพองต่อกัน + ขดม้วนปลาย"""
    cp = [tuple(c[:3]) + (alpha,) for c in CLOUD]
    n = max(2, w // 4)
    for i in range(n):
        cx = x + i * (w // n) + 2; r = 2 + (i % 2)
        ell(b, cx - r, y - r - 1, cx + r, y + 1, cp, None, "sphere")
    hline(b, x + 1, x + w - 1, y + 1, cp[1])
    put(b, x + w, y, cp[2]); put(b, x + w + 1, y - 1, cp[3]); put(b, x + w, y - 2, cp[2])


def glyph(b, x, y, kind, c):
    """อักษรรูนเล็ก 3x3"""
    pats = [((0, 0), (1, 1), (2, 0), (1, 2)), ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)), ((0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)),
            ((2, 0), (1, 1), (0, 2), (2, 2)), ((0, 0), (0, 1), (0, 2), (1, 1), (2, 2))]
    for dx, dy in pats[kind % len(pats)]: put(b, x + dx, y + dy, c)


def skull(b, x, y, eye=None):
    bp = pal("BONE")
    frect(b, x - 1, y, x + 1, y + 1, bp[3]); put(b, x - 1, y, bp[4]); put(b, x, y + 2, bp[2])
    put(b, x - 1, y + 2, bp[1]); put(b, x + 1, y + 2, bp[1])
    e = eye or (20, 14, 12, 255)
    put(b, x - 1, y + 1, e); put(b, x + 1, y + 1, e)
    put(b, x - 2, y, bp[0]); put(b, x + 2, y, bp[0]); put(b, x - 2, y + 1, bp[0]); put(b, x + 2, y + 1, bp[0]); hline(b, x - 1, x + 1, y - 1, bp[0])


def bamboo(b, x, top, base, p="#5aa040"):
    bp = pal(p)
    for y in range(top, base + 1):
        node = (y - top) % 5 == 4
        put(b, x, y, bp[1] if node else bp[3]); put(b, x + 1, y, bp[0] if node else bp[1])
    for y in range(top + 2, base - 6, 5):   # ใบไผ่
        s = 1 if (y // 5) % 2 else -1
        for i in range(1, 4): put(b, x + (1 if s > 0 else 0) + s * i, y - i // 2, bp[3] if i < 3 else bp[2])


def bolt(b, pts, c=(255, 240, 120, 255), glow=(255, 224, 74)):
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        n = max(abs(xb - xa), abs(yb - ya), 1)
        for i in range(n + 1):
            x = round(xa + (xb - xa) * i / n); y = round(ya + (yb - ya) * i / n)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if b.get(x + dx, y + dy)[3] == 0: put(b, x + dx, y + dy, glow + (70,))
            put(b, x, y, c)


# ====================================================================== 9 สำนัก
def cloud_sword(b, col):
    base = base_y(b); cp = pal(col); roof = pal("#4a80d8")
    cloud(b, 1, 9, 7, 220)
    # กระบี่ยักษ์ปักภูเขา (วาดก่อนภูเขา ให้ภูเขาบังโคนใบ)
    st = pal("STEEL"); al = pal("ALLOY")
    for y in range(12, 37):
        put(b, 27, y, st[0]); put(b, 28, y, al[4]); put(b, 29, y, cp[3] if 15 < y < 30 else al[2]); put(b, 30, y, al[1]); put(b, 31, y, st[0])
    rect(b, 24, 10, 33, 11, "GOLD", None, "box", base_tone=3); put(b, 29, 10, cp[4]); put(b, 29, 11, cp[2])
    for y in range(5, 10):
        put(b, 27, y, st[0]); put(b, 28, y, cp[2] if y % 2 else cp[1]); put(b, 29, y, cp[1] if y % 2 else cp[2]); put(b, 30, y, cp[1]); put(b, 31, y, st[0])
    ell(b, 27, 1, 31, 5, "GOLD", None)
    for i, y in enumerate(range(5, 12)): put(b, 26 - (i % 2), y, cp[3] if i < 5 else cp[2])
    # ภูเขาหิน
    poly(b, [(0, base), (33, base), (33, 35), (30, 32), (26, 30), (21, 29), (8, 29), (4, 31), (1, 34), (0, 37)], "STONE", "rubble", "box")
    for x, y in ((3, 33), (24, 31), (31, 35), (6, 31)): put(b, x, y, pal("PINE")[3]); put(b, x + 1, y, pal("PINE")[2])
    pine(b, 31, 34, 7, 2)
    terrace(b, 5, 23, 27, 29, "STONEW")
    # บันไดไต่เขา
    terrace(b, 11, 16, 30, base, "STONEW", steps=(12, 15))
    # ศาลาสองชั้น
    ehall(b, 6, 22, 19, 26, "PLASTER", step=4, door_x=14, door_w=4)
    eroof(b, 6, 22, 19, 13, roof, "tile", up=3, trim=col)
    ehall(b, 10, 18, 9, 13, "PLASTER", step=4, door_x=False, wins=False)
    lattice(b, 12, 11, 16, 12)
    eroof(b, 10, 18, 9, 4, roof, "tile", up=3, trim=col, shadow=1)
    vline(b, 14, 1, 3, GOLD[3]); put(b, 14, 0, cp[4])
    # ซุ้มประตู + ธง + เมฆหน้า
    paifang(b, 14, base, 6, 10, roof, col)
    sect_banner(b, 2, 22, 34, col, 8, sym=((1, 1), (1, 2), (1, 3), (1, 4), (0, 2), (2, 2), (1, 5)))
    cloud(b, 0, base - 1, 8); cloud(b, 22, base, 9); cloud(b, 22, 25, 4, 200)


def vajra_fist(b, col):
    base = base_y(b); cp = pal(col)
    rect(b, 0, base - 4, 33, base, "COBBLE", "ashlar", "box", top_lit=True)          # ลานฝึกหิน
    for x in range(2, 32, 5): put(b, x, base - 2, pal("COBBLE")[1])
    # หอระฆัง
    rect(b, 24, 34, 33, 36, "STONE", "ashlar", "box", top_lit=True)
    for x in (25, 31):
        vline(b, x, 22, 34, LACQ[3]); vline(b, x + 1, 22, 34, LACQ[1])
    hline(b, 25, 32, 23, pal("WOODDK")[1])
    ell(b, 26, 24, 30, 30, "GOLD", None); hline(b, 26, 30, 30, GOLD[0]); put(b, 28, 31, GOLD[1]); vline(b, 28, 23, 24, DARK)
    hline(b, 27, 29, 27, GOLD[1])
    eroof(b, 25, 32, 22, 18, col, "tile", up=2, over=2, hip=1, trim="GOLD")
    # โถงวัด
    terrace(b, 2, 23, 31, 36, "STONE", steps=(10, 15))
    ehall(b, 4, 21, 21, 30, "#d8b070", step=4, door_x=13)
    eroof(b, 4, 21, 21, 15, col, "tile", up=3, trim="#b8382a")
    ehall(b, 8, 17, 11, 15, "#d8b070", step=3, door_x=False, wins=False)
    lattice(b, 10, 13, 15, 13)
    eroof(b, 8, 17, 11, 6, col, "tile", up=3, trim="#b8382a", shadow=1)
    ell(b, 11, 1, 14, 4, "GOLD", None); put(b, 12, 0, (255, 160, 60, 255))           # ไข่มุกเพลิงบนยอด
    # ธงมนต์ร้อยเชือก
    fc = [(60, 110, 220, 255), (240, 240, 230, 255), (220, 50, 40, 255), (60, 170, 80, 255), (250, 200, 40, 255)]
    x0, y0, x1, y1 = 6, 8, 31, 17
    for i in range(x1 - x0 + 1):
        x = x0 + i; y = y0 + round((y1 - y0) * i / (x1 - x0) + 2.2 * math.sin(math.pi * i / (x1 - x0)))
        put(b, x, y, (90, 70, 50, 255))
        if i % 2 == 0: c = fc[(i // 2) % 5]; put(b, x, y + 1, c); put(b, x, y + 2, c); put(b, x + 1, y + 1, c)
    # หุ่นไม้ฝึก + หินยก
    for x in (24, 30):
        rect(b, x, base - 9, x + 1, base - 1, "WOOD", None, "round")
        hline(b, x - 2, x - 1, base - 7, pal("WOOD")[3]); hline(b, x + 2, x + 3, base - 6, pal("WOOD")[2]); hline(b, x - 2, x - 1, base - 4, pal("WOOD")[2])
    ell(b, 18, base - 3, 21, base, "STONE", None); hline(b, 19, 20, base - 4, pal("IRON")[2])
    paifang(b, 13, base, 6, 10, col, col, trim="#b8382a")
    sect_banner(b, 0, 21, base - 1, col, 9, sym=((1, 1), (2, 2), (1, 3), (2, 4), (1, 5)))


def jade_spring(b, col):
    base = base_y(b); cp = pal(col); roof = pal("#2a9a78")
    for x, t in ((1, 8), (4, 12), (30, 5), (32, 9)): bamboo(b, x, t, base - 6)
    # สระน้ำพุ
    ell(b, 9, base - 8, 33, base + 1, JWATER, None, "box", base_tone=2)
    for x, y in ((14, base - 3), (21, base - 1), (27, base - 4)): hline(b, x, x + 2, y, JWATER[4])
    for x, y in ((12, base - 1), (29, base - 1)):   # ใบบัว
        hline(b, x, x + 2, y, pal("LEAF")[3]); put(b, x + 1, y - 1, (250, 160, 200, 255))
    # ศาลาบนเสาเข็มกลางน้ำ
    for x in (14, 19, 24, 29): vline(b, x, 31, base - 4, pal("WOODDK")[1]); put(b, x, base - 3, JWATER[3])
    ehall(b, 13, 29, 21, 29, "PLASTER", pil="#7a4a2a", step=4, door_x=21, door_w=4, door_p="#2a8a6a", paper="#e8f8d0")
    rect(b, 11, 30, 31, 31, "WOOD", "plank_v", "box", base_tone=3)
    for x in range(12, 31, 2): put(b, x, 29, pal("WOODDK")[2])
    hline(b, 12, 30, 28, pal("WOODDK")[1])
    eroof(b, 13, 29, 21, 14, roof, "tile", up=3, trim=col)
    put(b, 21, 11, cp[4]); vline(b, 21, 12, 13, GOLD[3])
    for x in (16, 26): hanging_scroll(b, x, 21, col, 6, 2, kc=True)
    # กำแพงขาว + ประตูจันทร์ (ประตูวงกลม)
    rect(b, 0, 27, 11, base, "PLASTER", None, "box")
    eroof(b, 0, 11, 27, 24, roof, "tile", up=1, over=1, hip=0, trim=col, curl=False)
    m, d = mask(b); d.ellipse((1, 30, 10, 39), fill=255); paint(b, m, "STONEW", None, "box", base_tone=3)
    m, d = mask(b); d.ellipse((3, 32, 8, 39), fill=255); paint(b, m, pal("LEAF"), "speck", None, outline=False, base_tone=1)
    for y in range(36, base + 1): hline(b, 4, 7, y, pal("SAND")[2] if y % 2 else pal("SAND")[3])
    frect(b, 3, base - 1, 8, base, pal("SAND")[2])
    plaque(b, 6, 28, col, 3, 1)
    # สมุนไพร
    for x, c in ((0, (250, 240, 250, 255)), (9, (250, 120, 160, 255)), (31, (250, 220, 90, 255))):
        put(b, x, base, pal("LEAF")[2]); put(b, x + 1, base, pal("LEAF")[3]); put(b, x + 1, base - 1, pal("LEAF")[4]); put(b, x, base - 1, c)
    pot(b, 26, 29, "CLAY"); put(b, 27, 23, pal("LEAF")[4]); put(b, 28, 24, pal("LEAF")[3]); put(b, 26, 24, pal("LEAF")[3])


def hidden_arrow(b, col):
    base = base_y(b); cp = pal(col); roof = pal("#5a6a2a")
    # หอสังเกตการณ์
    wd = pal("WOODDK")
    for x in (25, 31): vline(b, x, 8, base, wd[2]); vline(b, x + 1, 8, base, wd[0])
    for y0 in (14, 24):
        for i in range(7): put(b, 26 + i * 5 // 6, y0 + i, wd[1]); put(b, 31 - i * 5 // 6, y0 + i, wd[1])
    rect(b, 23, 9, 34, 11, "WOOD", "plank_v", "box", base_tone=3)
    for x in range(23, 34, 2): vline(b, x, 6, 8, wd[2])
    hline(b, 23, 33, 6, wd[3])
    eroof(b, 25, 31, 5, 1, roof, "shingle", up=1, over=2, hip=1, trim=col)
    put(b, 28, 7, (220, 180, 140, 255)); put(b, 28, 8, (90, 80, 60, 255)); vline(b, 29, 5, 8, pal("WOOD")[3])     # พลธนู
    hanging_scroll(b, 26, 11, col, 7, 4, sym=((1, 1), (2, 1), (1, 2), (2, 2)))
    # เรือนตระกูล (ล่างหิน บนไม้)
    wall(b, 2, 20, 23, base - 2, "STONE", "ashlar")
    for x in (5, 11, 16, 21): vline(b, x, 23, 26, DARK); put(b, x, 22, pal("STONE")[3])
    eroof(b, 2, 23, 20, 13, roof, "shingle", up=1, trim=col)
    wall(b, 8, 9, 17, 12, "WOOD", "plank_v")
    lattice(b, 10, 11, 15, 11)
    eroof(b, 8, 17, 9, 5, roof, "shingle", up=1, trim=col, shadow=1)
    # รั้วซุง + ประตูป้อม
    palisade(b, 0, 8, base, 8); palisade(b, 19, 33, base, 8)
    for x in (9, 17): rect(b, x, 30, x + 1, base, "WOODDK", None, "box")
    for y in range(33, base + 1):
        for x in range(11, 17): put(b, x, y, pal("WOOD")[2] if (x - 11) % 3 else pal("WOOD")[1])
    for y in (35, 39): hline(b, 11, 16, y, pal("IRON")[2])
    vline(b, 13, 33, base, DARK)
    eroof(b, 9, 18, 31, 28, roof, "shingle", up=1, over=2, hip=1, trim=col, shadow=False)
    plaque(b, 13, 32, col, 5, 1)
    # เป้าธนู
    for tx, ty in ((4, base - 6), (29, base - 5)):
        vline(b, tx - 2, ty + 2, base, wd[1]); vline(b, tx + 2, ty + 2, base, wd[1])
        ell(b, tx - 3, ty - 3, tx + 3, ty + 3, "STRAW", None, "box", base_tone=3)
        m, d = mask(b); d.ellipse((tx - 2, ty - 2, tx + 2, ty + 2), fill=255); paint(b, m, pal("#d83a2a"), None, None, outline=False, base_tone=2)
        put(b, tx, ty, (250, 240, 220, 255)); put(b, tx - 1, ty, (250, 240, 220, 255)); put(b, tx + 1, ty, (250, 240, 220, 255)); put(b, tx, ty - 1, (250, 240, 220, 255)); put(b, tx, ty + 1, (250, 240, 220, 255))
        put(b, tx, ty, (220, 40, 30, 255))
        for ax, ay in ((1, 0), (-1, -1)):
            for k in range(1, 4): put(b, tx + ax + k, ty + ay - k, pal("WOOD")[3])
            put(b, tx + ax + 4, ty + ay - 4, cp[3]); put(b, tx + ax + 4, ty + ay - 3, cp[2])


def thunder_palm(b, col):
    base = base_y(b); cp = pal(col); roof = pal("#3a4664")
    wallp = pal("#4a5470")
    # สายฟ้าฟาดยอดล่อฟ้า
    bolt(b, [(6, 0), (9, 1), (8, 2), (12, 3), (11, 4), (15, 4)], glow=(255, 224, 74))
    bolt(b, [(29, 0), (25, 2), (26, 3), (21, 4), (22, 5), (18, 5)], glow=(255, 224, 74))
    terrace(b, 3, 30, base - 3, base, "SLATE", steps=(13, 20))
    ehall(b, 5, 28, 29, base - 4, wallp, pil="#2a2e40", step=5, door_x=16, door_w=4, door_p="#2a2e40", wins=False)
    for i, x in enumerate((7, 11, 21, 25)):   # รูนเรืองแสงเหลือง
        frect(b, x - 1, 31, x + 3, 36, (26, 28, 40, 255)); glyph(b, x, 32, i, cp[3]); put(b, x + 1, 35, cp[2])
    eroof(b, 5, 28, 29, 23, roof, "tile", up=2, trim=col)
    ehall(b, 9, 24, 18, 22, wallp, pil="#2a2e40", step=5, door_x=False, wins=False)
    for i, x in enumerate((11, 15, 19)):
        glyph(b, x, 19, i + 2, cp[4])
    eroof(b, 9, 24, 18, 12, roof, "tile", up=3, trim=col, shadow=1)
    wall(b, 13, 9, 20, 12, wallp, "plain"); glyph(b, 15, 10, 1, cp[4])
    eroof(b, 13, 20, 9, 6, roof, "tile", up=2, over=2, hip=1, trim=col, shadow=1)
    ip = pal("IRON")
    vline(b, 16, 1, 6, ip[3]); vline(b, 17, 2, 6, ip[1]); put(b, 16, 0, cp[4])
    for y in (3, 5): hline(b, 15, 18, y, cp[3])
    for dx, dy in ((-2, 0), (2, -1), (-1, 2), (3, 2)): put(b, 16 + dx, 1 + dy, tuple(cp[4][:3]) + (200,))
    paifang(b, 16, base, 7, 11, roof, col, post="#2a2e40", trim=col)
    put(b, 16, base - 7, (40, 30, 10, 255)); put(b, 15, base - 6, (40, 30, 10, 255)); put(b, 17, base - 6, (40, 30, 10, 255))
    sect_banner(b, 0, 13, base, col, 9, sym=((2, 0), (1, 1), (2, 2), (1, 3), (2, 4), (1, 5)))


def wanderer(b, col):
    base = base_y(b); cp = pal(col)
    # เรือนพักต่อเติม (หลังคามุงจาก)
    wall(b, 21, 31, 32, base, "WOOD", "plank_h")
    lattice(b, 27, 33, 30, 35)
    door(b, 24, base + 1, 3, 5, "WOODDK", "WOOD", arch=False, step=None)
    eroof(b, 21, 32, 31, 25, "THATCH", "thatch", up=1, over=2, trim=col)
    # ธงผ้าปะ (บนสันหลังคา)
    vline(b, 27, 14, 26, pal("WOODDK")[1]); put(b, 27, 13, GOLD[3])
    patches = [(160, 110, 60), (200, 160, 80), (70, 110, 170), (180, 60, 50), (90, 140, 70), (140, 100, 160)]
    for j in range(6):
        for i in range(5):
            c = patches[((i // 2) + (j // 2) * 2) % 6]
            sh = 1.15 if i == 0 else (0.8 if i == 4 else 1.0)
            put(b, 28 + i, 15 + j, tuple(min(255, int(v * sh)) for v in c) + (255,))
    hline(b, 28, 32, 15, KC); put(b, 30, 21, patches[3] + (255,)); put(b, 32, 21, patches[0] + (255,))
    # เรือนใหญ่สองชั้น
    wall(b, 2, 30, 18, base, "WOOD", "plank_h")
    lattice(b, 4, 32, 6, 35); lattice(b, 14, 32, 16, 35)
    door(b, 10, base + 1, 4, 6, "WOODDK", "WOOD", arch=False, step=None)
    hline(b, 1, 19, 29, pal("WOODDK")[0])
    wall(b, 1, 21, 19, 28, "PLASTER", "speck")
    for x in (1, 7, 13, 19): vline(b, x, 21, 28, pal("WOODDK")[1])
    lattice(b, 3, 23, 5, 25); lattice(b, 9, 23, 11, 25); lattice(b, 15, 23, 17, 25)
    eroof(b, 1, 19, 21, 13, "SHINGLE", "shingle", up=2, trim=col)
    # ห้องใต้หลังคาเบี้ยว ๆ
    wall(b, 5, 9, 11, 13, "WOOD", "plank_v"); lattice(b, 7, 10, 8, 11)
    eroof(b, 5, 11, 9, 5, "THATCH", "thatch", up=1, over=2, hip=1, trim=col)
    chimney(b, 14, 9, 13, "COBBLE", True, w=2)
    # น้ำเต้าเหล้าแขวน
    gp = pal("#d09040")
    for gx, gy in ((3, 22), (17, 22), (31, 32)):
        vline(b, gx, gy, gy + 1, DARK)
        put(b, gx, gy + 2, gp[3]); put(b, gx + 1, gy + 2, gp[2])
        put(b, gx, gy + 3, (200, 50, 40, 255)); put(b, gx + 1, gy + 3, (200, 50, 40, 255))
        frect(b, gx - 1, gy + 4, gx + 2, gy + 6, gp[2]); put(b, gx - 1, gy + 4, gp[4]); put(b, gx, gy + 4, gp[3]); hline(b, gx - 1, gx + 2, gy + 6, gp[1]); put(b, gx + 2, gy + 5, gp[1])
    # ซุ้มไม้หน้าประตู
    lp = pal("LOG")
    for x in (5, 15): vline(b, x, 28, base, lp[3]); vline(b, x + 1, 28, base, lp[1])
    hline(b, 3, 18, 28, lp[3]); hline(b, 3, 18, 29, lp[1]); put(b, 2, 27, lp[2]); put(b, 19, 27, lp[2]); hline(b, 3, 18, 27, lp[0])
    plaque(b, 10, 30, col, 5, 2, mark=((-1, 0), (1, 0)))
    pot(b, 19, base, "CLAY"); pot(b, 29, base, "TERRA"); barrel(b, 0, base)
    hline(b, 0, 33, base + 1, (70, 52, 34, 200))


def venom_valley(b, col):
    base = base_y(b); cp = POISON
    poly(b, [(0, base), (33, base), (33, 20), (30, 12), (25, 6), (18, 3), (11, 4), (5, 9), (1, 16), (0, 24)], VROCK, "rubble", "box")
    for x in (4, 9, 15, 22, 28, 31):   # เถาวัลย์พิษห้อย
        y0 = 4 + abs(x - 17) // 2
        for k in range(3 + x % 4): put(b, x, y0 + k + 2, pal("#3a7a20")[2 if k % 2 else 3])
    # หน้าวิหารสลักในหิน
    frect(b, 8, 19, 25, base - 3, (8, 14, 10, 255))
    for y in range(26, base - 3):   # แสงพิษเรืองจากภายใน
        for x in range(13, 21):
            k = 1 - abs(x - 16.5) / 5
            put(b, x, y, tuple(int(POISON[2][i] * k * (y - 24) / 16) for i in range(3)) + (255,))
    eroof(b, 8, 25, 19, 13, VSTONE, "tile", up=3, trim=col)
    for x in (8, 13, 19, 24): rect(b, x, 20, x + 1, base - 4, VSTONE, None, "round")
    for x in range(10, 24, 2):
        if x not in (13, 14, 19, 20): put(b, x, 21, pal("BONE")[3]); put(b, x, 22, pal("BONE")[2]) if x % 4 == 0 else None
    plaque(b, 16, 22, col, 5, 2)
    terrace(b, 6, 27, base - 3, base, VSTONE, steps=(13, 20))
    # หลอดกะโหลกห้อย + โคมกะโหลกบนเสา
    for x, tip_y in ((5, 15), (28, 15)): vline(b, x, tip_y, tip_y + 1, DARK); skull(b, x, tip_y + 3, POISON[3])
    for x in (3, 30):
        vline(b, x, base - 11, base - 1, VROCK[1]); vline(b, x + 1, base - 11, base - 1, VROCK[0])
        skull(b, x, base - 14, POISON[4])
        for dx, dy in ((-3, -14), (3, -14), (0, -17), (-2, -16), (2, -16)):
            if b.get(x + dx, base + dy)[3] == 0: put(b, x + dx, base + dy, (154, 255, 74, 90))
    # บ่อพิษ
    for x0, x1 in ((-1, 9), (24, 34)):
        ell(b, x0, base - 4, x1, base + 1, cp, None, "box", base_tone=2)
        for k in range(3):
            bx = x0 + 2 + k * 3; put(b, bx, base - 2 - k % 2, cp[4])
        for k, (dx, dy) in enumerate(((2, -6), (4, -8), (6, -6), (3, -10))):
            put(b, x0 + dx + 1, base + dy, tuple(cp[3][:3]) + (150 - k * 25,))
    # ธงพิษห้อยหน้าผา
    hanging_scroll(b, 3, 17, col, 7, 3, sym=((1, 1), (0, 2), (2, 2), (1, 3)))
    hanging_scroll(b, 28, 19, col, 6, 3, sym=((1, 1), (0, 2), (2, 2), (1, 3)))


def blood_moon(b, col):
    base = base_y(b); cp = pal(col); moon = pal("#d02030")
    # จันทร์แดง
    for r, a in ((13, 40), (12, 70)):
        m, d = mask(b); d.ellipse((17 - r, 15 - r, 17 + r, 15 + r), fill=255); mp = m.load()
        for y in range(b.h):
            for x in range(b.w):
                if mp[x, y] and b.get(x, y)[3] == 0: put(b, x, y, (224, 40, 58, a))
    ell(b, 6, 4, 28, 26, moon, None, "sphere")
    for cx, cy, r in ((12, 10, 2), (21, 18, 3), (14, 20, 1)):
        m, d = mask(b); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255); paint(b, m, moon, None, None, outline=False, base_tone=1)
    sect_banner(b, 0, 21, base, col, 9, sym=((1, 1), (2, 1), (0, 2), (0, 3), (1, 4), (2, 4)))
    # เจดีย์ดำ 4 ชั้น
    terrace(b, 6, 27, base - 3, base, "SLATE", steps=(14, 19))
    tips = []
    tiers = [(8, 25, 31, base - 4, 27, 3), (10, 23, 23, 27, 19, 3), (12, 21, 16, 19, 12, 3), (14, 19, 10, 12, 7, 2)]
    for i, (x0, x1, top, bot, ridge, up) in enumerate(tiers):
        ehall(b, x0, x1, top, bot, INK, pil=cp, step=4 if i < 2 else 3, door_x=16 if i == 0 else False, door_w=4, door_p=INK,
              paper="#ff5a4a", wins=bot - top >= 6, beam=INK)
        if i > 0 and bot - top < 6:
            for x in range(x0 + 2, x1 - 1, 3): put(b, x, top + 2, cp[3]); put(b, x, top + 3, cp[2])
        tips.append(eroof(b, x0, x1, top, ridge, INK, "tile", up=up, trim=col, shadow=2 if i == 0 else 1))
    for y in range(0, 7): put(b, 16, y, INK[3]); put(b, 17, y, INK[1])
    for y in (2, 4): hline(b, 15, 18, y, cp[3])
    put(b, 16, 0, cp[4])
    for (l, r) in tips[:3]:
        lantern(b, l[0] + 1, l[1] + 2, "#ff3a3a"); lantern(b, r[0] - 1, r[1] + 2, "#ff3a3a")
    # โทริอิดำ (ประตูสำนัก)
    for x in (5, 27):
        vline(b, x, base - 9, base, INK[3]); vline(b, x + 1, base - 9, base, INK[1])
    hline(b, 3, 30, base - 10, INK[2]); hline(b, 3, 30, base - 9, INK[0]); put(b, 2, base - 11, INK[2]); put(b, 31, base - 11, INK[2])
    hline(b, 4, 29, base - 11, INK[3])
    hline(b, 4, 29, base - 6, cp[1]); hline(b, 4, 29, base - 7, cp[2])
    plaque(b, 16, base - 9, col, 3, 1) if False else None


def shadow_hall(b, col):
    base = base_y(b); cp = pal(col); roof = SHADE; wallp = pal("#3a3452")
    sect_banner(b, 0, 16, 30, col, 9, sym=((1, 2), (2, 2), (0, 3), (3, 3), (1, 4), (2, 4)))
    # ปีกข้างเตี้ย
    ehall(b, 2, 10, 33, base, wallp, pil=SHADE, step=4, door_x=False, paper="#b88aff", beam=SHADE)
    eroof(b, 2, 10, 33, 28, roof, "tile", up=2, over=2, trim=col)
    # ประตูแคบ (ขวา)
    for x in (25, 31): vline(b, x, 32, base, SHADE[3]); vline(b, x + 1, 32, base, SHADE[1])
    frect(b, 27, 33, 30, base, (6, 4, 12, 255))
    put(b, 28, 36, cp[4]); put(b, 30, 36, cp[4])
    eroof(b, 25, 32, 31, 28, roof, "tile", up=2, over=2, hip=1, trim=col, shadow=False)
    # หอแคบ 4 ชั้น
    tips = []
    floors = [(12, 22, 32, base, 28, 2), (13, 21, 24, 28, 20, 2), (13, 21, 16, 20, 12, 3), (14, 20, 9, 12, 5, 3)]
    for i, (x0, x1, top, bot, ridge, up) in enumerate(floors):
        wall(b, x0, top, x1, bot, wallp, "speck")
        for x in (x0, x1 - 1): vline(b, x, top, bot, SHADE[2]); vline(b, x + 1, top, bot, SHADE[0])
        hline(b, x0, x1, top, SHADE[0])
        if i == 0:
            frect(b, 15, base - 6, 19, base, SHADE[0]); frect(b, 16, base - 5, 18, base, (40, 30, 60, 255)); vline(b, 17, base - 5, base, SHADE[0])
        elif bot - top >= 4:
            for x in (x0 + 3, x1 - 3): vline(b, x, top + 2, bot - 1, (30, 22, 50, 255)); put(b, x, top + 3, cp[3])
        if i in (1, 2):   # ระเบียงลับยื่นสองข้าง
            for s, xb in ((-1, x0 - 1), (1, x1 + 1)):
                frect(b, min(xb, xb + 2 * s), bot - 4, max(xb, xb + 2 * s), bot - 1, (8, 6, 14, 255))
                hline(b, min(xb, xb + 2 * s), max(xb, xb + 2 * s), bot, SHADE[3])
                for xx in range(min(xb, xb + 2 * s), max(xb, xb + 2 * s) + 1): put(b, xx, bot - 1, SHADE[2]) if xx % 2 else None
            ex = x0 - 2 if i == 1 else x1 + 1
            put(b, ex, bot - 3, cp[4]); put(b, ex + 1, bot - 3, cp[4])     # ดวงตาในเงา
        tips.append(eroof(b, x0, x1, top, ridge, roof, "tile", up=up, over=2 if i else 3, hip=1, trim=col, shadow=2 if i == 0 else 1))
    vline(b, 17, 1, 4, SHADE[3]); put(b, 17, 0, cp[4]); put(b, 16, 2, cp[3]); put(b, 18, 2, cp[3])
    for (l, r) in tips[:3]:
        lantern(b, l[0] + 1, l[1] + 2, "#b88aff"); lantern(b, r[0] - 1, r[1] + 2, "#b88aff")
    plaque(b, 17, 30, col, 5, 1)
    for x in range(0, 34):   # หมอกเงาเลียพื้น
        y = base - (x * 7 % 3)
        if b.get(x, y + 1)[3] == 0: put(b, x, y + 1, (60, 40, 90, 70))


DRAW = {"cloud_sword": cloud_sword, "vajra_fist": vajra_fist, "jade_spring": jade_spring, "hidden_arrow": hidden_arrow,
        "thunder_palm": thunder_palm, "wanderer": wanderer, "venom_valley": venom_valley, "blood_moon": blood_moon,
        "shadow_hall": shadow_hall}


def render(sid):
    b = B(W, H, seed=seed_of("sect_" + sid))
    DRAW[sid](b, SECTS[sid][1])
    contact_shadow(b, 0, W - 3, base_y(b), 50)
    return b.img


def build(write=True):
    out = []
    for sid in SECTS:
        img = render(sid)
        kcbad = sum(1 for p in (img.getpixel((x, y)) for y in range(img.height) for x in range(img.width)) if p[3] and p[1] == 0 and p[0] == p[2] and p[0] >= 160)
        out.append((sid, img))
        if write: save_frames("sect_" + sid, img)
        print(sid, "kc_px=%d" % kcbad)
    return out


if __name__ == "__main__":
    from PIL import Image
    imgs = build(write="preview" not in sys.argv)
    args = [a for a in sys.argv[1:] if a != "preview"]
    outp = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews", "sect_halls.png")
    s = 3; cw = W * s + 12
    sheet = Image.new("RGBA", (cw * len(imgs), H * s + 70), (74, 112, 52, 255))
    for i, (sid, im) in enumerate(imgs):
        big = im.resize((W * s, H * s), Image.NEAREST)
        sheet.alpha_composite(big, (i * cw + 6, 6))
        sheet.alpha_composite(im, (i * cw + 6 + (W * s - W) // 2, H * s + 16))
    sheet.save(outp); print("ok", outp)
