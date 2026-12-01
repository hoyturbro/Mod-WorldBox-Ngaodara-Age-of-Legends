# สกิน UI ของมอด (หน้าต่าง/แท็บ): กรอบ 9-slice ปุ่ม 5 สี การ์ด แถบหัวข้อ แบนเนอร์ และไอคอนหัวข้อเล็ก 16px
# สไตล์เดียวกับปุ่มของเกม: 1 พิกเซล = 1 หน่วย UI (โค้ดสร้าง sprite ใหม่พร้อม border ตอนรัน ดู NgdUi ใน EditorTabs.cs)
# ใช้: python art13_ui_skin.py [preview out.png]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from art2_core import Canvas, ramp, hx, sheet

ROOT = os.path.dirname(os.path.abspath(__file__))
NGD = os.path.join(ROOT, "NgaodaraPack", "GameResources", "ui", "Icons", "ngd")
OUT = {}


def R(c):
    return ramp(c)


# ================================================================ กรอบ 9-slice
# ปุ่ม 12x12 border 4: แถวบน = ขอบ, ไฮไลต์, ตัว ... เงา, เส้นขอบล่างเข้ม (โครงเดียวกับปุ่มแดงของเกม)
BTN = {
    #          ตัว             ไฮไลต์           ขอบบน           ด้านข้าง         เงา             เส้นขอบล่าง
    "gold":  ((226, 170, 52), (255, 226, 128), (204, 142, 40), (176, 108, 30), (138, 78, 24), (68, 40, 18)),
    "green": ((86, 168, 70), (160, 226, 120), (70, 146, 60), (52, 120, 52), (36, 92, 44), (22, 46, 28)),
    "red":   ((176, 38, 46), (226, 98, 92), (150, 30, 42), (126, 22, 38), (96, 16, 34), (50, 14, 24)),
    "dark":  ((74, 80, 92), (122, 130, 142), (64, 70, 82), (52, 56, 68), (40, 42, 52), (22, 24, 30)),
    "blue":  ((58, 120, 194), (132, 188, 242), (48, 102, 170), (40, 86, 150), (30, 62, 112), (18, 32, 58)),
    "purple": ((120, 76, 178), (184, 140, 236), (102, 62, 156), (86, 50, 136), (64, 36, 104), (34, 20, 56)),
}


def button(tone):
    body, hl, edge, side, shadow, outline = BTN[tone]
    im = Image.new("RGBA", (12, 12), (0, 0, 0, 0)); p = im.load()
    for y in range(12):
        for x in range(12):
            if (x in (0, 11)) and (y in (0, 11)):
                continue
            if y == 11:
                c = outline
            elif y == 10:
                c = shadow
            elif x in (0, 11):
                c = side if y < 9 else shadow
            elif y == 0:
                c = edge
            elif y == 1:
                c = hl
            elif y == 9:
                c = edge
            else:
                c = body
                if x == 1 and y < 9:
                    c = tuple(min(255, v + 10) for v in body)
            p[x, y] = c + (255,)
    # ประกายมุมบนซ้าย (เหมือนปุ่มเกม)
    p[1, 1] = (255, 255, 255, 255)
    return im


def card(fill, top, bottom, side, size=12):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); p = im.load()
    n = size - 1
    for y in range(size):
        for x in range(size):
            if (x in (0, n)) and (y in (0, n)):
                continue
            if y == 0:
                c = top
            elif y == n:
                c = bottom
            elif x in (0, n):
                c = side
            else:
                c = fill
            p[x, y] = c
    return im


def header():
    """แถบหัวข้อ 16x14 border 5/4: พื้นเข้มจาง แถบทองด้านซ้าย เส้นทองบาง ๆ ด้านล่าง"""
    im = Image.new("RGBA", (16, 14), (0, 0, 0, 0)); p = im.load()
    for y in range(14):
        for x in range(16):
            if (x in (0, 15)) and (y in (0, 13)):
                continue
            c = (0, 0, 0, 62)
            if y == 0:
                c = (0, 0, 0, 90)
            if y == 13:
                c = (214, 160, 60, 210)
            elif y == 12:
                c = (90, 64, 20, 120)
            if x in (0, 1) and 0 < y < 12:
                c = (240, 192, 84, 255) if x == 1 else (150, 100, 30, 255)
            p[x, y] = c
    p[1, 1] = (255, 236, 160, 255)
    return im


def title():
    """แบนเนอร์หัวหน้า 24x18 border 7/5: เส้นทองคู่บน-ล่าง เพชรทองสองข้าง"""
    im = Image.new("RGBA", (24, 18), (0, 0, 0, 0)); p = im.load()
    gold, dgold, fill = (232, 182, 70, 235), (120, 78, 24, 200), (0, 0, 0, 92)
    for y in range(18):
        for x in range(24):
            if (x in (0, 23)) and (y in (0, 17)):
                continue
            c = fill
            if y in (0, 17):
                c = dgold
            elif y in (1, 16):
                c = gold
            elif y in (2, 15):
                c = (0, 0, 0, 120)
            p[x, y] = c
    # เพชรซ้าย/ขวา (อยู่ในส่วน border ไม่ยืด)
    for cx in (4, 19):
        for dy in range(-3, 4):
            w = 3 - abs(dy)
            for dx in range(-w, w + 1):
                col = (255, 226, 130, 255) if (dx <= 0 and dy <= 0) else (214, 150, 46, 255)
                if abs(dx) == w or abs(dy) == 3:
                    col = (110, 64, 16, 255)
                p[cx + dx, 9 + dy] = col
    return im


def frames():
    for t in BTN:
        OUT["ui_btn_" + t] = button(t)
    OUT["ui_card"] = card((0, 0, 0, 40), (0, 0, 0, 78), (255, 255, 255, 30), (0, 0, 0, 56))
    OUT["ui_card_gold"] = card((255, 200, 80, 22), (255, 216, 112, 170), (120, 76, 20, 150), (236, 180, 80, 110))
    OUT["ui_card_light"] = card((255, 255, 255, 22), (255, 255, 255, 46), (0, 0, 0, 60), (255, 255, 255, 30))
    OUT["ui_header"] = header()
    OUT["ui_title"] = title()


# ================================================================ ไอคอนหัวข้อ 16px
ICONS = {}


def icon(name):
    def deco(fn):
        ICONS[name] = fn
        return fn
    return deco


@icon("ui_i_coin")
def _(cv):
    m = cv.mask(); m.ell(2, 3, 13, 14); cv.part(m, R("#e0a830"))
    m = cv.mask(); m.ell(5, 6, 10, 11); cv.part(m, R("#ffd75a"), outline=False)
    cv.line([(7, 7), (7, 10)], (150, 90, 20)); cv.dot(4, 5, (255, 250, 210))


@icon("ui_i_food")
def _(cv):
    m = cv.mask(); m.ell(4, 2, 14, 11); cv.part(m, R("#c8602c"))
    m = cv.mask(); m.line([(6, 9), (2, 13)], 3); cv.part(m, R("#f0e6cc"))
    m = cv.mask(); m.ell(1, 11, 4, 15); cv.part(m, R("#f0e6cc"))
    cv.dot(7, 4, (255, 190, 140))


@icon("ui_i_people")
def _(cv):
    m = cv.mask(); m.ell(9, 2, 14, 7); m.poly([(8, 15), (8, 10), (10, 8), (13, 8), (15, 10), (15, 15)]); cv.part(m, R("#5a86c8"))
    m = cv.mask(); m.ell(2, 3, 8, 9); m.poly([(1, 15), (1, 12), (3, 10), (7, 10), (9, 12), (9, 15)]); cv.part(m, R("#e0b070"))


@icon("ui_i_user")
def _(cv):
    m = cv.mask(); m.ell(5, 1, 11, 7); cv.part(m, R("#f0c890"))
    m = cv.mask(); m.poly([(2, 15), (2, 11), (5, 8), (11, 8), (14, 11), (14, 15)]); cv.part(m, R("#4a80d0"))


@icon("ui_i_child")
def _(cv):
    m = cv.mask(); m.ell(4, 2, 12, 9); cv.part(m, R("#f0c890"))
    m = cv.mask(); m.poly([(3, 15), (4, 11), (6, 9), (10, 9), (12, 11), (13, 15)]); cv.part(m, R("#f08ab0"))
    cv.dot(6, 5, (60, 40, 30)); cv.dot(9, 5, (60, 40, 30))


@icon("ui_i_warn")
def _(cv):
    m = cv.mask(); m.poly([(8, 1), (15, 14), (1, 14)]); cv.part(m, R("#f0b030"))
    m = cv.mask(); m.rect(7, 5, 8, 10); m.rect(7, 12, 8, 12); cv.part(m, R("#3a2010"), outline=False, flat=True)


@icon("ui_i_heart")
def _(cv):
    m = cv.mask(); m.ell(1, 2, 8, 9); m.ell(7, 2, 14, 9); m.poly([(1, 6), (14, 6), (8, 14)]); cv.part(m, R("#e0404a"))
    cv.dot(4, 4, (255, 210, 210))


@icon("ui_i_sword")
def _(cv):
    m = cv.mask(); m.line([(3, 12), (13, 2)], 2); cv.part(m, R("#d0d8e8"))
    m = cv.mask(); m.line([(2, 9), (6, 13)], 2); cv.part(m, R("#c89030"))
    m = cv.mask(); m.line([(1, 14), (3, 12)], 2); cv.part(m, R("#7a4a2a"))


@icon("ui_i_hourglass")
def _(cv):
    m = cv.mask(); m.rect(3, 1, 12, 2); m.rect(3, 13, 12, 14); cv.part(m, R("#8a5a30"))
    m = cv.mask(); m.poly([(4, 3), (11, 3), (8, 8), (11, 12), (4, 12), (7, 8)]); cv.part(m, R("#cfe8f0"))
    m = cv.mask(); m.poly([(5, 10), (10, 10), (11, 12), (4, 12)]); m.rect(7, 7, 8, 9); cv.part(m, R("#f0c860"), outline=False)


@icon("ui_i_skull")
def _(cv):
    m = cv.mask(); m.ell(2, 1, 13, 11); m.rect(5, 9, 10, 14); cv.part(m, R("#e8e4d8"))
    m = cv.mask(); m.ell(4, 5, 6, 8); m.ell(9, 5, 11, 8); m.rect(7, 9, 8, 10); cv.part(m, R("#2a1a20"), outline=False, flat=True)
    cv.line([(6, 12), (6, 14)], (120, 110, 100)); cv.line([(9, 12), (9, 14)], (120, 110, 100))


@icon("ui_i_gem")
def _(cv):
    m = cv.mask(); m.poly([(4, 2), (12, 2), (15, 6), (8, 15), (1, 6)]); cv.part(m, R("#40c8e8"))
    cv.line([(1, 6), (15, 6)], (30, 110, 150)); cv.line([(6, 2), (5, 6), (8, 14)], (150, 230, 250)); cv.dot(5, 4, (255, 255, 255))


@icon("ui_i_ore")
def _(cv):
    m = cv.mask(); m.poly([(1, 14), (2, 8), (6, 4), (11, 5), (15, 10), (14, 14)]); cv.part(m, R("#7a7268"))
    m = cv.mask(); m.rect(5, 8, 7, 10); m.rect(10, 9, 11, 11); cv.part(m, R("#e0a040"), outline=False)


@icon("ui_i_anvil")
def _(cv):
    m = cv.mask(); m.poly([(1, 5), (14, 5), (14, 8), (11, 9), (10, 11), (12, 14), (4, 14), (6, 11), (5, 9), (1, 7)]); cv.part(m, R("#6a7280"))
    cv.line([(2, 5), (13, 5)], (170, 180, 195)); cv.sparkle(12, 2, "#ffd75a")


@icon("ui_i_book")
def _(cv):
    m = cv.mask(); m.rect(3, 1, 13, 14); cv.part(m, R("#a03838"))
    m = cv.mask(); m.rect(4, 12, 13, 14); cv.part(m, R("#f2e8cc"), outline=False)
    m = cv.mask(); m.rect(6, 4, 11, 6); cv.part(m, R("#f0c860"), outline=False)


@icon("ui_i_scroll")
def _(cv):
    m = cv.mask(); m.rect(3, 3, 12, 13); cv.part(m, R("#efe0b8"))
    m = cv.mask(); m.ell(1, 1, 5, 5); m.ell(10, 11, 14, 15); cv.part(m, R("#c8a060"))
    for y in (6, 8, 10):
        cv.line([(5, y), (10, y)], (150, 120, 80))


@icon("ui_i_flag")
def _(cv):
    m = cv.mask(); m.rect(2, 1, 3, 15); cv.part(m, R("#7a4a2a"))
    m = cv.mask(); m.poly([(4, 2), (14, 3), (11, 6), (14, 9), (4, 9)]); cv.part(m, R("#d84040"))
    cv.dot(2, 1, (255, 220, 120))


@icon("ui_i_globe")
def _(cv):
    m = cv.mask(); m.ell(1, 1, 14, 14); cv.part(m, R("#3a78c8"))
    m = cv.mask(); m.poly([(4, 4), (8, 3), (9, 7), (6, 10), (3, 8)]); m.poly([(10, 9), (13, 8), (12, 12), (9, 12)]); cv.part(m, R("#58b048"), outline=False)
    cv.dot(4, 3, (210, 240, 255))


@icon("ui_i_grid")
def _(cv):
    for gx in (1, 9):
        for gy in (1, 9):
            m = cv.mask(); m.rect(gx, gy, gx + 5, gy + 5); cv.part(m, R("#c89a40" if (gx, gy) == (1, 1) else "#5a6a80"))


@icon("ui_i_drop")
def _(cv):
    m = cv.mask(); m.poly([(8, 1), (13, 9), (3, 9)]); m.ell(3, 5, 13, 15); cv.part(m, R("#3a8ae8"))
    cv.dot(6, 9, (200, 230, 255))


@icon("ui_i_bolt")
def _(cv):
    m = cv.mask(); m.poly([(9, 0), (3, 9), (7, 9), (5, 15), (13, 6), (9, 6), (11, 0)]); cv.part(m, R("#ffd040"))


@icon("ui_i_cog")
def _(cv):
    m = cv.mask(); m.ell(3, 3, 12, 12)
    for k in range(8):
        a = k * math.pi / 4
        cx, cy = 7.5 + math.cos(a) * 5.6, 7.5 + math.sin(a) * 5.6
        m.rect(cx - 1, cy - 1, cx + 1, cy + 1)
    m.cut_ell(6, 6, 9, 9); cv.part(m, R("#9aa4b4"))


@icon("ui_i_crown")
def _(cv):
    m = cv.mask(); m.poly([(1, 5), (5, 9), (8, 2), (11, 9), (15, 5), (13, 13), (3, 13)]); cv.part(m, R("#f0c040"))
    cv.dot(8, 4, (255, 90, 90)); cv.dot(4, 11, (90, 160, 255)); cv.dot(11, 11, (90, 160, 255))


@icon("ui_i_info")
def _(cv):
    m = cv.mask(); m.ell(1, 1, 14, 14); cv.part(m, R("#4a90d8"))
    m = cv.mask(); m.rect(7, 7, 8, 12); m.rect(7, 4, 8, 5); cv.part(m, R("#ffffff"), outline=False, flat=True)


@icon("ui_i_target")
def _(cv):
    m = cv.mask(); m.ell(1, 1, 14, 14); m.cut_ell(3, 3, 12, 12); m.ell(5, 5, 10, 10); m.cut_ell(6, 6, 9, 9); cv.part(m, R("#e04848"))


def build():
    frames()
    for name, fn in ICONS.items():
        cv = Canvas(16, 16); fn(cv); OUT[name] = cv.img
    os.makedirs(NGD, exist_ok=True)
    for name, im in OUT.items():
        im.save(os.path.join(NGD, name + ".png"))
    print("wrote", len(OUT), "ui skin images ->", NGD)


if __name__ == "__main__":
    build()
    if len(sys.argv) > 2 and sys.argv[1] == "preview":
        sheet(list(OUT.values()), sys.argv[2], scale=6, cols=8)
