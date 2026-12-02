# ชุดอุปกรณ์ประจำเผ่า 4 เผ่า × 6 ชิ้น (ไอคอน 28px + อาวุธในมือขนาดเท่าของเกม)
#   human "Royal Guard" · elf "Sylvan" · dwarf "Runeforged" · orc "Warborn"
# ใช้: python art19_racial.py [preview]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from art2_core import Canvas, ramp, hx, diag
from art2_gear import emblem, quad, ICON_DIR, HAND_DIR

PIECES = ["weapon", "helmet", "armor", "boots", "ring", "amulet"]


def R(c, spread=1.0):
    return ramp(c, spread=spread)


def rgb(c):
    return hx(c) if isinstance(c, str) else tuple(c[:3])


# ---------------------------------------------------------------- พาเลตต์
# human
STEEL, BLUE, GOLD, SAPH = "#b4c0ce", "#2f56c4", "#f0c040", "#4a86ff"
# elf
SILV, LEAF, DEEPG, MOON = "#b4d8bc", "#5ab46a", "#2e7050", "#7aeeff"
# dwarf
IRON, COPPER, BRONZE, BEARD = "#5a5a66", "#d07636", "#e0b048", "#a8461e"
# orc
CRUDE, BONE, WARRED, LEATH, FUR = "#625a52", "#e8dcb8", "#d8301e", "#6e4a2e", "#8a7658"
DARK = "#120c10"


# ---------------------------------------------------------------- ตัวช่วย
def leaf(cv, x, y, L, ang, w, col, vein=True, outline=True):
    """ใบไม้ปลายแหลม เริ่มที่ (x,y) ยาว L ไปทางมุม ang"""
    rp = R(col)
    m = cv.mask()
    pts = [(0, 0), (0.25, 0.8), (0.6, 1.0), (1.0, 0), (0.6, -1.0), (0.25, -0.8)]
    m.poly([diag(x, y, t * L, s * w, ang) for t, s in pts])
    cv.part(m, rp, outline=outline)
    if vein and L >= 7:
        cv.line([diag(x, y, 1, 0, ang), diag(x, y, L * 0.8, 0, ang)], rp[1][:3])


def crown(cv, cx, cy, s, col=GOLD, gem=SAPH):
    k = s / 6.0
    P = lambda pts: [(cx + x * k, cy + y * k) for x, y in pts]
    m = cv.mask(); m.poly(P([(-6, 4), (-6, -4), (-3, -0.5), (0, -6), (3, -0.5), (6, -4), (6, 4)]))
    cv.part(m, R(col, 0.8))
    g = R(gem)
    cv.dot(int(round(cx)), int(round(cy + 1.5 * k)), g[3])


RUNES = {
    "tiwaz": ["..X..", ".XXX.", "X.X.X", "..X..", "..X.."],
    "thorn": ["X..", "XX.", "X.X", "XX.", "X.."],
    "algiz": ["X.X.X", ".XXX.", "..X..", "..X.."],
    "ing":   [".X.", "X.X", ".X."],
}


def rune(cv, cx, cy, name="tiwaz", core=(255, 214, 110), halo=(255, 112, 30), a=0.5):
    """อักษรรูนเรืองแสงส้ม: เส้นสว่าง + ขอบเรืองผสมบนโลหะ"""
    g = RUNES[name]
    x0 = int(round(cx - len(g[0]) / 2.0)); y0 = int(round(cy - len(g) / 2.0))
    pts = {(x0 + x, y0 + y) for y, row in enumerate(g) for x, ch in enumerate(row) if ch == "X"}
    px = cv.img.load()
    for (x, y) in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q in pts or not (0 <= q[0] < cv.w and 0 <= q[1] < cv.h):
                continue
            c = px[q]
            if c[3]:
                px[q] = tuple(int(c[i] * (1 - a) + halo[i] * a) for i in range(3)) + (255,)
    for p in pts:
        cv.dot(p[0], p[1], core)


def chain(cv, col, thick=False):
    ch = R(col)
    for i in range(0, 11):
        for x0 in (5, 23):
            x = x0 + (14 - x0) * i / 10.0; y = 1 + 10 * i / 10.0 - 3 * math.sin(math.pi * i / 10.0)
            X, Y = int(round(x)), int(round(y))
            cv.dot(X, Y, ch[3] if i % 2 else ch[1])
            if thick:
                cv.dot(X, Y + 1, ch[1] if i % 2 else ch[0])
    return ch


def boot_pair(spots):
    return enumerate(spots)


# ================================================================ HUMAN — Royal Guard
def human_weapon(cv):
    C = (12, 16); L = 14; w = 2.4
    bl = R(STEEL)
    m = cv.mask(); quad(m, *C, -1, L - 2, w, w * 0.85); m.poly([diag(*C, L - 2, -w * 0.85), diag(*C, L + 2, 0), diag(*C, L - 2, w * 0.85)])
    cv.part(m, bl)
    cv.line([diag(*C, 0, 0), diag(*C, L - 1, 0)], bl[4][:3])
    cv.line([diag(*C, 0, 0.9), diag(*C, 3, 0.9)], hx(GOLD))           # ลายทองโคนดาบ
    m = cv.mask(); quad(m, *C, -2.8, -1, 6)                              # การ์ดกว้าง
    for s in (-1, 1):
        ex, ey = diag(*C, -1.2, s * 6.2); m.ell(ex - 1.6, ey - 1.6, ex + 1.6, ey + 1.6)
    cv.part(m, R(GOLD))
    m = cv.mask(); quad(m, *C, -9, -2.6, 1.15); cv.part(m, R(BLUE))      # ด้ามหุ้มหนังน้ำเงิน
    for t in (-7.5, -5.5, -3.8):
        cv.dot(*map(int, diag(*C, t, 0)), R(GOLD)[3])
    px_, py_ = diag(*C, -10.2, 0); m = cv.mask(); m.ell(px_ - 1.9, py_ - 1.9, px_ + 1.9, py_ + 1.9); cv.part(m, R(GOLD))
    gx, gy = diag(*C, -1.9, 0); cv.dot(int(gx), int(gy), R(SAPH)[3]); cv.dot(int(gx) + 1, int(gy), R(SAPH)[2])
    crown(cv, 6, 6, 3.6)
    cv.glow("#ffe27a", 40, 1)


def human_helmet(cv):
    m = cv.mask(); m.poly([(15, 6), (19, 2), (25, 1), (27, 5), (26, 10), (24, 14), (23, 8), (20, 6)]); cv.part(m, R(BLUE))   # พู่
    m = cv.mask(); m.ell(6, 5, 22, 20); m.rect(6, 12, 22, 23); cv.part(m, R(STEEL))
    m = cv.mask(); m.rect(8, 14, 20, 15); cv.part(m, R(DARK), outline=False, flat=True)          # ช่องตา
    for x, y in ((17, 18), (19, 18), (17, 20), (19, 20)): cv.dot(x, y, R(DARK)[2])               # รูหายใจ
    cv.line([(14, 11), (14, 13)], R(GOLD)[3][:3]); cv.line([(14, 16), (14, 21)], R(GOLD)[2][:3])
    m = cv.mask(); m.rect(5, 22, 23, 25); cv.part(m, R(GOLD))                                    # ขอบทอง
    crown(cv, 14, 6, 5.2)
    cv.dot(9, 9, (255, 255, 255))


def human_armor(cv):
    m = cv.mask(); m.poly([(7, 6), (11, 4), (17, 4), (21, 6), (22, 14), (20, 16), (20, 25), (8, 25), (8, 16), (6, 14)]); cv.part(m, R(STEEL))
    m = cv.mask(); m.poly([(11, 4), (14, 7), (17, 4)]); cv.part(m, R(DARK), outline=False, flat=True)
    m = cv.mask(); m.poly([(10, 8), (18, 8), (18, 23), (14, 27), (10, 23)]); cv.part(m, R(BLUE))     # ผ้าคลุมน้ำเงิน
    g = R(GOLD)
    cv.line([(10, 9), (10, 23)], g[2][:3]); cv.line([(18, 9), (18, 23)], g[2][:3])
    m = cv.mask(); m.rect(8, 19, 20, 20); cv.part(m, R(GOLD), outline=False)
    crown(cv, 14, 13.5, 3.6)
    for side in (-1, 1):  # บ่า ขอบทอง
        sx = 14 + side * 8
        m = cv.mask(); m.pie((sx - 6, 3, sx + 6, 15), 180, 360); m.rect(sx - 6, 8, sx + 6, 9); cv.part(m, R(GOLD))
        m = cv.mask(); m.pie((sx - 5, 8, sx + 5, 16), 180, 360); cv.part(m, R(STEEL))
    cv.dot(9, 7, (255, 255, 255))


def human_boots(cv):
    for i, (x0, y0) in enumerate(((13, 3), (5, 7))):
        st = R(STEEL, 0.85) if i == 0 else R(STEEL)
        m = cv.mask(); m.rect(x0 + 1, y0, x0 + 7, y0 + 13); m.poly([(x0 + 1, y0 + 13), (x0 + 11, y0 + 13), (x0 + 12, y0 + 18), (x0, y0 + 18)])
        cv.part(m, st)
        m = cv.mask(); m.rect(x0, y0, x0 + 8, y0 + 3); cv.part(m, R(BLUE))
        cv.line([(x0 + 1, y0 + 4), (x0 + 7, y0 + 4)], R(GOLD)[3][:3])
        m = cv.mask(); m.ell(x0 + 2, y0 + 6, x0 + 6, y0 + 10); cv.part(m, R(GOLD))          # สนับเข่าทอง
        cv.line([(x0 + 6, y0 + 15), (x0 + 10, y0 + 15)], st[1][:3])
        m = cv.mask(); m.rect(x0, y0 + 17, x0 + 12, y0 + 19); cv.part(m, R("#2a1c18"), outline=False)
        cv.dot(x0 + 11, y0 + 17, R(GOLD)[3])


def human_ring(cv):
    m = cv.mask(); m.ell(5, 10, 23, 27); m.cut_ell(9, 14, 19, 23); cv.part(m, R(GOLD))
    m = cv.mask(); m.poly([(8, 11), (14, 14), (20, 11), (14, 8)]); cv.part(m, R(GOLD))
    m = cv.mask(); m.poly([(14, 1), (19, 6), (14, 11), (9, 6)]); cv.part(m, R(SAPH, 0.8))
    s = R(SAPH)
    cv.line([(11, 6), (14, 3)], s[4][:3]); cv.dot(12, 4, (255, 255, 255))
    for x, y in ((9, 6), (19, 6), (14, 1)): cv.dot(x, y, R(GOLD)[3])
    cv.sparkle(20, 3)
    cv.glow("#8ab8ff", 40, 1)


def human_amulet(cv):
    chain(cv, "#e0c060")
    m = cv.mask(); m.poly([(7, 10), (21, 10), (21, 17), (14, 26), (7, 17)]); cv.part(m, R(GOLD))
    m = cv.mask(); m.poly([(9, 12), (19, 12), (19, 17), (14, 23), (9, 17)]); cv.part(m, R(BLUE), outline=False)
    crown(cv, 14, 16, 3.4)
    cv.sparkle(20, 9)
    cv.glow("#ffe27a", 40, 1)


# ================================================================ ELF — Sylvan
def elf_weapon(cv):
    m = cv.mask(); m.ell(1.5, 1.5, 30, 30); m.cut_ell(4.4, 4.4, 32, 32)
    m.cut_poly([(0, 27), (27, 0), (28, 28)]); cv.part(m, R(SILV))
    cv.line([(5, 22), (22, 5)], (225, 245, 240))
    leaf(cv, 22, 5, 6, -20, 2, LEAF)                                   # ปลายคันเป็นใบไม้
    leaf(cv, 5, 22, 6, 110, 2, LEAF)
    leaf(cv, 5, 6, 5, -115, 1.7, LEAF); leaf(cv, 6, 5, 5, -155, 1.7, LEAF)
    m = cv.mask(); m.ell(4, 4, 9, 9); cv.part(m, R(DEEPG))
    mc = R(MOON); cv.dot(6, 6, mc[4]); cv.dot(7, 7, mc[2]); cv.dot(6, 7, mc[3]); cv.dot(7, 6, mc[3])
    cv.line([(9, 18), (17, 10)], (210, 220, 200))                      # ลูกธนู
    m = cv.mask(); m.poly([(16, 9), (21, 6), (18, 11)]); cv.part(m, mc)
    for x, y in ((8, 18), (9, 19), (7, 19), (8, 20)): cv.dot(x, y, R(LEAF)[3] if (x + y) % 2 else R(LEAF)[2])
    cv.glow(MOON, 40, 1)


def elf_helmet(cv):
    leaf(cv, 7, 15, 9, -140, 2.6, LEAF); leaf(cv, 21, 15, 9, -40, 2.6, LEAF)
    leaf(cv, 9, 13, 6, -112, 2, LEAF); leaf(cv, 19, 13, 6, -68, 2, LEAF)
    m = cv.mask(); m.poly([(3, 16), (8, 13), (14, 12), (20, 13), (25, 16), (25, 19), (20, 16), (14, 15), (8, 16), (3, 19)])
    cv.part(m, R(SILV))
    leaf(cv, 14, 15, 14, -90, 4.2, SILV)
    m = cv.mask(); m.ell(11, 6, 17, 12); cv.part(m, R(MOON, 0.8))
    cv.dot(13, 8, (255, 255, 255))
    m = cv.mask(); m.poly([(14, 15), (16, 19), (14, 23), (12, 19)]); cv.part(m, R(MOON, 0.8))
    cv.dot(13, 18, R(MOON)[4])
    cv.glow(MOON, 30, 1)


def elf_armor(cv):
    m = cv.mask(); m.poly([(8, 6), (11, 4), (17, 4), (20, 6), (21, 13), (19, 17), (20, 23), (8, 23), (9, 17), (7, 13)]); cv.part(m, R(SILV))
    m = cv.mask(); m.poly([(11, 4), (14, 8), (17, 4)]); cv.part(m, R(DARK), outline=False, flat=True)
    for x in (9, 13, 17):                                               # ชายเสื้อเป็นใบไม้
        leaf(cv, x + 1, 21, 6, 90, 1.8, LEAF)
    leaf(cv, 14, 18, 12, -90, 3.4, LEAF)
    m = cv.mask(); m.rect(9, 19, 19, 20); cv.part(m, R(DEEPG), outline=False)
    mc = R(MOON)
    cv.dot(14, 11, mc[4]); cv.dot(13, 11, mc[3]); cv.dot(13, 12, mc[2]); cv.dot(14, 12, mc[3])
    cv.dot(14, 19, mc[4])
    for side in (-1, 1):                                                # บ่าใบไม้ซ้อน
        sx = 14 + side * 3
        leaf(cv, sx, 6, 10, 22 if side > 0 else 158, 3.0, SILV)
        leaf(cv, sx, 5, 7, -20 if side > 0 else -160, 2.0, LEAF)
    cv.dot(10, 7, (255, 255, 255))


def elf_boots(cv):
    for i, (x0, y0) in enumerate(((13, 3), (5, 7))):
        lt = R(DEEPG, 0.85) if i == 0 else R(DEEPG)
        m = cv.mask(); m.rect(x0 + 2, y0 + 1, x0 + 7, y0 + 14)
        m.poly([(x0 + 2, y0 + 13), (x0 + 9, y0 + 14), (x0 + 13, y0 + 16), (x0 + 11, y0 + 18), (x0 + 2, y0 + 18)])
        cv.part(m, lt)
        m = cv.mask(); m.rect(x0 + 2, y0 + 4, x0 + 5, y0 + 13); cv.part(m, R(SILV))
        cv.dot(x0 + 3, y0 + 8, R(MOON)[4])
        leaf(cv, x0 + 3, y0 + 3, 5, -125, 1.6, LEAF); leaf(cv, x0 + 6, y0 + 3, 5, -55, 1.6, LEAF)
        cv.dot(x0 + 13, y0 + 15, R(SILV)[3])
        cv.line([(x0 + 3, y0 + 18), (x0 + 10, y0 + 18)], R(SILV)[1][:3])


def elf_ring(cv):
    m = cv.mask(); m.ell(5, 10, 23, 27); m.cut_ell(9, 14, 19, 23); cv.part(m, R(SILV))
    leaf(cv, 12, 10, 7, 160, 2.2, LEAF); leaf(cv, 16, 10, 7, 20, 2.2, LEAF)
    m = cv.mask(); m.ell(9, 1, 19, 11); cv.part(m, R(MOON, 0.8))
    cv.dot(12, 4, (255, 255, 255)); cv.dot(13, 4, R(MOON)[4]); cv.dot(12, 5, R(MOON)[4])
    cv.sparkle(20, 3)
    cv.glow(MOON, 40, 1)


def elf_amulet(cv):
    chain(cv, "#d0e4d8")
    leaf(cv, 14, 8, 19, 90, 5.6, SILV)
    leaf(cv, 14, 11, 14, 90, 3.4, LEAF, vein=False, outline=False)
    m = cv.mask(); m.ell(11, 13, 17, 20); cv.part(m, R(MOON, 0.8))
    cv.dot(13, 15, (255, 255, 255))
    cv.sparkle(20, 9)
    cv.glow(MOON, 40, 1)


# ================================================================ DWARF — Runeforged
def dwarf_weapon(cv):
    C = (13, 15)
    m = cv.mask(); quad(m, *C, -12, 6, 1.3); cv.part(m, R("#4a3020"))
    m = cv.mask(); quad(m, *C, -10, -8.8, 1.9); quad(m, *C, -5, -3.8, 1.9); cv.part(m, R(COPPER))
    m = cv.mask(); quad(m, *C, -13.6, -11.4, 2.1); cv.part(m, R(COPPER))
    m = cv.mask(); m.poly([diag(*C, 10.5, -1.6), diag(*C, 14.5, 0), diag(*C, 10.5, 1.6)]); cv.part(m, R(IRON))     # หนามบน
    m = cv.mask(); quad(m, *C, 4.2, 10.8, 5.6); cv.part(m, R(IRON))
    m = cv.mask()
    for s in (-1, 1):
        m.poly([diag(*C, 3.4, s * 5), diag(*C, 11.6, s * 5), diag(*C, 11.6, s * 8.6), diag(*C, 3.4, s * 8.6)])
    cv.part(m, R(COPPER))
    for s in (-1, 1):
        cv.dot(*map(int, diag(*C, 5, s * 6.8)), R(BRONZE)[4])
    rune(cv, *diag(*C, 7.5, 0), "tiwaz")
    cv.glow("#ff8a2a", 40, 1)


def dwarf_helmet(cv):
    m = cv.mask(); m.poly([(6, 15), (22, 15), (23, 20), (21, 24), (18, 27), (16, 25), (14, 27), (12, 25), (10, 27), (7, 24), (5, 20)])
    cv.part(m, R(BEARD))                                                # เครายาว
    b = R(BEARD)
    cv.line([(9, 18), (13, 17)], b[1][:3]); cv.line([(15, 17), (19, 18)], b[1][:3])
    cv.line([(11, 20), (11, 24)], b[1][:3]); cv.line([(17, 20), (17, 24)], b[1][:3])
    for x in (11, 17):
        cv.dot(x, 22, R(BRONZE)[3]); cv.dot(x, 23, R(BRONZE)[2])
    m = cv.mask(); m.ell(5, 2, 23, 22); m.cut_rect(0, 12, 28, 28)
    m.poly([(5, 11), (9, 11), (9, 17), (6, 18)]); m.poly([(19, 11), (23, 11), (22, 18), (19, 17)])
    cv.part(m, R(IRON))
    m = cv.mask(); m.rect(10, 13, 18, 15); cv.part(m, R(DARK), outline=False, flat=True)
    m = cv.mask(); m.rect(4, 10, 24, 13); cv.part(m, R(COPPER))
    m = cv.mask(); m.poly([(13, 12), (15, 12), (15, 18), (14, 19), (13, 18)]); cv.part(m, R(COPPER))
    for x in (6, 22): cv.dot(x, 11, R(BRONZE)[4])
    for x in (11, 17): cv.dot(x, 14, (255, 150, 60))                    # ตาเรือง
    rune(cv, 14, 6.5, "tiwaz")
    cv.dot(9, 5, (255, 255, 255))


def dwarf_armor(cv):
    m = cv.mask(); m.poly([(5, 7), (9, 5), (19, 5), (23, 7), (23, 15), (21, 17), (21, 25), (7, 25), (7, 17), (5, 15)]); cv.part(m, R(IRON))
    m = cv.mask(); m.poly([(11, 5), (14, 8), (17, 5)]); cv.part(m, R(DARK), outline=False, flat=True)
    m = cv.mask(); m.ell(8, 7, 20, 19); cv.part(m, R(COPPER))
    m = cv.mask(); m.ell(10, 9, 18, 17); cv.part(m, R("#3e3e48"), outline=False)
    rune(cv, 14, 13, "tiwaz")
    m = cv.mask(); m.rect(7, 19, 21, 21); cv.part(m, R(COPPER))
    m = cv.mask(); m.rect(12, 18, 16, 22); cv.part(m, R(BRONZE))
    cv.dot(14, 20, (255, 214, 110))
    cv.line([(8, 23), (20, 23)], R(IRON)[1][:3])
    for side in (-1, 1):                                                # บ่าหนาซ้อนชั้น
        sx = 14 + side * 9
        m = cv.mask(); m.rect(sx - 5, 3, sx + 5, 9); cv.part(m, R(COPPER))
        m = cv.mask(); m.rect(sx - 4, 7, sx + 4, 12); cv.part(m, R(IRON))
        for x in (sx - 3, sx + 3): cv.dot(x, 5, R(BRONZE)[4]); cv.dot(x, 10, R(BRONZE)[3])
    cv.dot(8, 13, (230, 230, 240))


def dwarf_boots(cv):
    for i, (x0, y0) in enumerate(((14, 3), (3, 7))):
        ir = R(IRON, 0.85) if i == 0 else R(IRON)
        m = cv.mask(); m.rect(x0, y0 + 1, x0 + 8, y0 + 13)
        m.poly([(x0, y0 + 12), (x0 + 11, y0 + 12), (x0 + 12, y0 + 14), (x0 + 12, y0 + 18), (x0, y0 + 18)])
        cv.part(m, ir)
        m = cv.mask(); m.rect(x0 + 8, y0 + 13, x0 + 12, y0 + 18); cv.part(m, R(COPPER))
        m = cv.mask(); m.rect(x0 - 1, y0, x0 + 9, y0 + 3); cv.part(m, R(COPPER))
        for x in (x0 + 1, x0 + 7): cv.dot(x, y0 + 1, R(BRONZE)[4])
        m = cv.mask(); m.rect(x0, y0 + 18, x0 + 12, y0 + 19); cv.part(m, R("#2a1c18"), outline=False)
        if i == 1:
            rune(cv, x0 + 4, y0 + 8, "thorn")
        else:
            rune(cv, x0 + 4, y0 + 7.5, "ing")


def dwarf_ring(cv):
    m = cv.mask(); m.ell(4, 10, 24, 27); m.cut_ell(9, 15, 19, 22); cv.part(m, R(COPPER))
    m = cv.mask(); m.rect(7, 2, 21, 13); cv.part(m, R(COPPER))
    m = cv.mask(); m.rect(9, 4, 19, 11); cv.part(m, R(IRON), outline=False)
    for x, y in ((8, 3), (20, 3), (8, 12), (20, 12)): cv.dot(x, y, R(BRONZE)[4])
    rune(cv, 14, 7.5, "algiz")
    cv.glow("#ff8a2a", 40, 1)


def dwarf_amulet(cv):
    chain(cv, BRONZE, thick=True)
    m = cv.mask(); m.poly([(14 + 7.5 * math.cos(math.radians(-90 + 60 * i)), 18 + 7.5 * math.sin(math.radians(-90 + 60 * i))) for i in range(6)])
    cv.part(m, R(COPPER))
    m = cv.mask(); m.poly([(14 + 5.2 * math.cos(math.radians(-90 + 60 * i)), 18 + 5.2 * math.sin(math.radians(-90 + 60 * i))) for i in range(6)])
    cv.part(m, R(IRON), outline=False)
    rune(cv, 14, 18, "tiwaz")
    m = cv.mask(); m.rect(13, 9, 15, 11); cv.part(m, R(BRONZE))
    cv.glow("#ff8a2a", 40, 1)


# ================================================================ ORC — Warborn
def orc_weapon(cv):
    C = (13, 15)
    m = cv.mask(); quad(m, *C, -12, 9.5, 1.25); cv.part(m, R("#4a3222"))
    m = cv.mask(); quad(m, *C, -9, -7.6, 1.8); quad(m, *C, -4, -2.6, 1.8); cv.part(m, R(BONE))
    m = cv.mask(); m.poly([diag(*C, -12, -1.2), diag(*C, -15, 0), diag(*C, -12, 1.2)]); cv.part(m, R(BONE))   # หนามท้ายด้าม
    m = cv.mask()
    m.poly([diag(*C, *p) for p in ((3, -1.5), (1, -5), (-1.5, -9), (1, -11.8), (5, -12.8), (9, -12.2), (12.5, -10), (13.5, -6), (11, -3), (10, -1.5))])
    m.cut_poly([diag(*C, 3, -13.5), diag(*C, 4.2, -11), diag(*C, 5.6, -13.5)])
    m.cut_poly([diag(*C, 9.4, -13), diag(*C, 10.2, -10.6), diag(*C, 11.4, -12.4)])
    m.poly([diag(*C, 5, 1.2), diag(*C, 7, 5.5), diag(*C, 9, 1.2)])                      # หนามหลัง
    m.poly([diag(*C, 9.5, -1), diag(*C, 13.5, 0), diag(*C, 9.5, 1)])
    cv.part(m, R("#7e746a"))
    rd = R(WARRED)
    for t in (4.6, 8.0):
        cv.line([diag(*C, t, -3), diag(*C, t, -11)], rd[3][:3]); cv.line([diag(*C, t + 0.7, -3), diag(*C, t + 0.7, -11)], rd[2][:3])
    cv.dot(*map(int, diag(*C, 2, -9)), R(LEATH)[3])                    # สนิม
    cv.dot(*map(int, diag(*C, 11, -6)), R(LEATH)[2])
    cv.glow("#ff4a2a", 35, 1)


def orc_helmet(cv):
    for x in (9, 14, 19):
        m = cv.mask(); m.poly([(x - 2, 7), (x, 0 if x == 14 else 2), (x + 2, 7)]); cv.part(m, R(CRUDE))
    m = cv.mask(); m.poly([(6, 8), (9, 4), (19, 4), (22, 8), (23, 20), (20, 23), (8, 23), (5, 20)]); cv.part(m, R(CRUDE))
    m = cv.mask(); m.rect(13, 5, 15, 9); cv.part(m, R(WARRED), outline=False)                   # สีศึก
    m = cv.mask(); m.rect(8, 10, 12, 12); m.rect(16, 10, 20, 12); cv.part(m, R(DARK), outline=False, flat=True)
    for x in (10, 18): cv.dot(x, 11, (255, 70, 40)); cv.dot(x + 1, 11, (190, 30, 20))
    rd = R(WARRED)[2][:3]
    for x, y1 in ((9, 15), (11, 14), (17, 14), (19, 15)): cv.line([(x, 13), (x, y1)], rd)
    m = cv.mask(); m.rect(9, 16, 19, 19); cv.part(m, R(DARK), outline=False, flat=True)
    bn = R(BONE)
    for x in (10, 12, 14, 16, 18): cv.dot(x, 16, bn[3]); cv.dot(x, 17, bn[2])
    for x in (11, 13, 15, 17): cv.dot(x, 19, bn[2])
    for x, y in ((7, 9), (21, 9), (7, 19), (21, 19)): cv.dot(x, y, bn[3])
    for s in (-1, 1):                                                   # เขี้ยวงอขึ้น
        P = [(9, 23), (6, 23), (3, 18), (2, 12), (5, 16), (8, 20)]
        m = cv.mask(); m.poly([(14 + s * (x - 14), y) for x, y in P]); cv.part(m, bn)


def orc_armor(cv):
    m = cv.mask(); m.poly([(7, 7), (11, 5), (17, 5), (21, 7), (22, 15), (20, 17), (21, 25), (7, 25), (8, 17), (6, 15)]); cv.part(m, R(LEATH))
    m = cv.mask(); m.poly([(9, 8), (19, 7), (20, 16), (15, 18), (10, 17)]); cv.part(m, R(CRUDE))
    rd = R(WARRED)[2][:3]
    for dx in (0, 2, 4): cv.line([(11 + dx, 9), (13 + dx, 15)], rd)    # รอยกรงเล็บสีแดง
    m = cv.mask(); m.rect(7, 19, 21, 21); cv.part(m, R("#4a3020"))
    m = cv.mask(); m.rect(12, 18, 16, 22); cv.part(m, R(BONE))
    cv.dot(13, 20, R(DARK)[2]); cv.dot(15, 20, R(DARK)[2])
    m = cv.mask(); m.pie((15, 3, 27, 15), 180, 360); m.rect(15, 8, 27, 10); cv.part(m, R(FUR))     # บ่าขวา: กะโหลก
    emblem(cv, "skull", 21.5, 7, 3.2, BONE)
    m = cv.mask(); m.pie((0, 2, 14, 16), 180, 360); m.rect(0, 8, 14, 11); cv.part(m, R(CRUDE))     # บ่าซ้าย: หนามกระดูก
    cv.line([(2, 8), (12, 8)], rd)
    for bx, by, tx, ty in ((2, 6, -1, 0), (6, 4, 4, -2), (10, 4, 11, -1)):
        m = cv.mask(); m.poly([(bx - 1.6, by + 1), (tx, ty), (bx + 1.6, by + 1)]); cv.part(m, R(BONE))


def orc_boots(cv):
    for i, (x0, y0) in enumerate(((13, 4), (4, 8))):
        lt = R(LEATH, 0.85) if i == 0 else R(LEATH)
        m = cv.mask(); m.rect(x0 + 1, y0, x0 + 7, y0 + 12); m.poly([(x0 + 1, y0 + 12), (x0 + 10, y0 + 12), (x0 + 11, y0 + 17), (x0, y0 + 17)])
        cv.part(m, lt)
        m = cv.mask(); m.poly([(x0 + 6, y0 + 12), (x0 + 10, y0 + 12), (x0 + 11, y0 + 17), (x0 + 6, y0 + 17)]); cv.part(m, R(CRUDE))
        m = cv.mask(); m.poly([(x0 + 9, y0 + 13), (x0 + 14, y0 + 13), (x0 + 10, y0 + 16)]); cv.part(m, R(BONE))
        rd = R(WARRED)[2][:3]
        cv.line([(x0 + 2, y0 + 7), (x0 + 6, y0 + 7)], rd); cv.line([(x0 + 2, y0 + 9), (x0 + 6, y0 + 9)], rd)
        m = cv.mask(); m.poly([(x0 - 1, y0 + 3), (x0, y0 - 1), (x0 + 2, y0 + 1), (x0 + 4, y0 - 2), (x0 + 6, y0 + 1), (x0 + 8, y0 - 1),
                               (x0 + 9, y0 + 3), (x0 + 7, y0 + 5), (x0 + 4, y0 + 4), (x0 + 1, y0 + 5)])
        cv.part(m, R(FUR))
        m = cv.mask(); m.rect(x0, y0 + 17, x0 + 11, y0 + 18); cv.part(m, R("#2a1c18"), outline=False)


def orc_ring(cv):
    m = cv.mask(); m.ell(5, 11, 23, 27); m.cut_ell(9, 15, 19, 23); cv.part(m, R(CRUDE))
    m = cv.mask(); m.poly([(10, 13), (17, 13), (18, 9), (16, 4), (12, 0), (13, 5), (11, 9)]); cv.part(m, R(BONE))
    m = cv.mask(); m.rect(9, 12, 19, 15); cv.part(m, R(LEATH))
    rd = R(WARRED)[2][:3]
    cv.line([(12, 8), (17, 8)], rd)
    cv.dot(7, 22, rd); cv.dot(21, 22, rd)
    cv.glow("#ff4a2a", 35, 1)


def orc_amulet(cv):
    ch = chain(cv, LEATH)
    bn = R(BONE)
    for i in (2, 4, 6, 8):                                             # ลูกปัดกระดูกบนเชือก
        for x0 in (5, 23):
            x = x0 + (14 - x0) * i / 10.0; y = 1 + 10 * i / 10.0 - 3 * math.sin(math.pi * i / 10.0)
            cv.dot(int(round(x)), int(round(y)), bn[3])
    emblem(cv, "skull", 14, 18, 5.6, BONE)
    cv.line([(14, 12), (14, 15)], R(WARRED)[3][:3]); cv.line([(13, 13), (13, 14)], R(WARRED)[2][:3])
    cv.glow("#ff4a2a", 30, 1)


DRAW = {
    "human": [human_weapon, human_helmet, human_armor, human_boots, human_ring, human_amulet],
    "elf":   [elf_weapon, elf_helmet, elf_armor, elf_boots, elf_ring, elf_amulet],
    "dwarf": [dwarf_weapon, dwarf_helmet, dwarf_armor, dwarf_boots, dwarf_ring, dwarf_amulet],
    "orc":   [orc_weapon, orc_helmet, orc_armor, orc_boots, orc_ring, orc_amulet],
}

# ---------------------------------------------------------------- อาวุธในมือ (แนวตั้ง ไม่มีขอบ สีสด ด้ามล่าง)
HAND = {
    "human": (["..W..", ".sWl.", ".sW..", ".sW..", ".sW..", ".sW..", ".sW..", "YYBYY", "..b..", "..b..", "..Y.."],
              {"W": "#f2f6fc", "l": "#ffffff", "s": "#a8b6c8", "Y": "#ffc83a", "B": "#5a9aff", "b": "#2f56c4"}),
    "elf":   (["SL..", "S.M.", "S..M", "S..m", "S..C", "S..m", "S..M", "S.M.", "SL.."],
              {"S": "#e8fff6", "L": "#6ad87a", "M": "#c8f0d4", "m": "#8ac8a0", "C": "#7aeeff"}),
    "dwarf": (["CMOMC", "CmmmC", "..c..", "..G..", "..c..", "..G..", "..G..", "..c.."],
              {"C": "#ff9a4a", "c": "#d07636", "M": "#9a9aa8", "m": "#6a6a78", "O": "#ffd060", "G": "#6a4428"}),
    "orc":   ([".m.B.", "MMGs.", "MRG..", "MMG..", ".mG..", "..G..", "..b..", "..G..", "..G..", "..b.."],
              {"M": "#9a9086", "m": "#6e655c", "R": "#ff3a24", "G": "#6a4428", "b": "#efe4c4", "B": "#efe4c4", "s": "#c8bca0"}),
}


def hand(race):
    rows, pal = HAND[race]
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0)); px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = hx(pal[ch]) + (255,)
    return im


def build(write=True):
    os.makedirs(ICON_DIR, exist_ok=True); os.makedirs(HAND_DIR, exist_ok=True)
    icons, hands = [], []
    for race, fns in DRAW.items():
        for piece, fn in zip(PIECES, fns):
            cv = Canvas(28, 28); fn(cv); icons.append(cv.img)
            if write: cv.save(os.path.join(ICON_DIR, "icon_ngd_race_%s_%s.png" % (race, piece)))
        im = hand(race); hands.append(im)
        if write: im.save(os.path.join(HAND_DIR, "w_ngd_race_%s_weapon.png" % race))
    return icons, hands


def preview(icons, hands, out, sc=7):
    cols = 6; cell = 31 * sc
    # แถวเปรียบเทียบ: เซ็ตธาตุเดิมที่สีใกล้เคียง
    ref = []
    for n in ("titan_weapon", "dragon_helmet", "fire_armor", "nature_boots", "moon_ring", "plague_amulet"):
        p = os.path.join(ICON_DIR, "icon_ngd_set_%s.png" % n)
        if os.path.exists(p): ref.append(Image.open(p).convert("RGBA"))
    rows = 4 + (1 if ref else 0)
    S = Image.new("RGBA", (cols * cell + 4 * 14 * sc, rows * cell), (56, 66, 58, 255))
    for k, im in enumerate(icons + ref):
        S.alpha_composite(im.resize((28 * sc, 28 * sc), Image.NEAREST), ((k % cols) * cell, (k // cols) * cell))
    hs = sc + 3
    for k, im in enumerate(hands):
        S.alpha_composite(im.resize((im.width * hs, im.height * hs), Image.NEAREST), (cols * cell + 10 + (k % 2) * 7 * hs, (k // 2) * 13 * hs + 10))
    S.save(out)


if __name__ == "__main__":
    icons, hands = build(write="preview" not in sys.argv)
    out = os.path.join(os.environ.get("TEMP", "."), "racial_preview.png")
    preview(icons, hands, out)
    print("ok", len(icons), len(hands), out)
