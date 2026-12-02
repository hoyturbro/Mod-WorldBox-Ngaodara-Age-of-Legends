# อาวุธเทพชุดที่ 3 (12 ชิ้น) — สไตล์เดียวกับ art5 (ออร่า ตรา ประกาย) + ภาพในมือแบบ art9 (แนวตั้ง ไม่มีขอบ สีสด ด้ามล่าง)
#   ไอคอน 28px: GameResources/ui/Icons/items/icon_<id>.png · ในมือ: GameResources/items/weapons/w_<id>.png
#   + หมุดกองคาราวานบนแผนที่: GameResources/ui/Icons/ngd/caravan.png (28px เกวียนหันขวา ขอบเข้ม 1px)
# ใช้: python art21_relics3.py [preview]   (preview = ไม่เขียนไฟล์ในเกม แค่ทำภาพตัวอย่าง)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from art2_core import Canvas, ramp, hx, diag
from art2_gear import emblem, quad, ICON_DIR, HAND_DIR, NGD_DIR
from art20_cursed_runes import drip


def R(c, spread=1.0):
    return ramp(c, spread=spread)


def rgb(c):
    return hx(c) if isinstance(c, str) else tuple(c[:3])


def P(C, a, b):
    x, y = diag(*C, a, b); return int(round(x)), int(round(y))


def arc(cv, cx, cy, r, a0, a1, col, w=1):
    c = rgb(col) + ((col[3],) if not isinstance(col, str) and len(col) == 4 else (255,))
    ImageDraw.Draw(cv.img).arc((cx - r, cy - r, cx + r, cy + r), a0, a1, fill=c, width=w)


def bolt(cv, pts, halo=(255, 226, 90), core=(255, 255, 235)):
    """สายฟ้าซิกแซก: เส้นเหลือง จุดหักมุมขาว"""
    cv.line(pts, halo)
    for p in pts[1:-1]:
        cv.dot(int(round(p[0])), int(round(p[1])), core)


def ghost_alpha(cv, a):
    """ทำให้ทั้งภาพโปร่งแสง (ของวิญญาณ)"""
    r, g, b, al = cv.img.split()
    cv.img = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))


# ================================================================ 1 ดาบใหญ่แสงจันทร์
def moonlight(cv):
    emblem(cv, "moon", 6.5, 7.5, 4.4, "#e6f2ff")                                   # จันทร์เสี้ยวใหญ่มุมซ้ายบน
    for x, y in ((12, 3), (3, 15), (15, 7)):
        cv.dot(x, y, (220, 236, 255))
    C = (11, 17); L = 15; w = 3.2
    bl = R("#b4caee")
    m = cv.mask(); quad(m, *C, -1, L - 3, w, w * 0.85); m.poly([diag(*C, L - 3, -w * 0.85), diag(*C, L + 1, 0), diag(*C, L - 3, w * 0.85)])
    cv.part(m, bl)
    cv.line([diag(*C, 1, 0.5), diag(*C, L - 3, 0.5)], (84, 112, 186))               # ร่องเลือดน้ำเงิน
    cv.line([diag(*C, 0.5, -1.7), diag(*C, L - 1.5, -1.2)], bl[4][:3])              # คมสว่าง
    for t in (3, 6.5, 10):
        cv.dot(*P(C, t, 0.5), (200, 236, 255))                                      # อักษรจันทร์เรือง
    # การ์ดรูปจันทร์เสี้ยว (เขาโค้งเข้าหาปลายดาบ)
    outer = [diag(*C, -3.4 + 0.075 * a * a, a) for a in [x * 0.5 for x in range(-13, 14)]]
    inner = [diag(*C, -1.5 + 0.1 * a * a, a) for a in [x * 0.5 for x in range(10, -11, -1)]]
    m = cv.mask(); m.poly(outer + inner); cv.part(m, R("#dfe9fa"))
    gx, gy = diag(*C, -2.2, 0); m = cv.mask(); m.ell(gx - 1.6, gy - 1.6, gx + 1.6, gy + 1.6); cv.part(m, R("#6ad0ff", 0.7))
    cv.dot(int(gx) - 1, int(gy) - 1, (240, 252, 255))
    m = cv.mask(); quad(m, *C, -8.5, -3.2, 1.1); cv.part(m, R("#2c3460"))           # ด้ามน้ำเงินเข้ม
    for t in (-7.5, -5.5):
        cv.dot(*P(C, t, 0), (170, 200, 240))
    px_, py_ = diag(*C, -10, 0); m = cv.mask(); m.ell(px_ - 1.8, py_ - 1.8, px_ + 1.8, py_ + 1.8); cv.part(m, R("#9ad8ff", 0.7))
    cv.glow("#8ac4ff", 75, 1)
    cv.sparkle(23, 22, "#eaf6ff")


# ================================================================ 2 ง้าวพายุ
def tempest(cv):
    # สายลมหมุนวนรอบ ๆ (วาดก่อนให้อยู่หลัง)
    arc(cv, 21, 21, 3.2, 180, 450, (170, 255, 214, 230))
    arc(cv, 21, 21, 1.4, 0, 270, (230, 255, 240, 230))
    cv.line([(21, 24), (15, 24)], (170, 255, 214, 200)); cv.line([(13, 26), (9, 26)], (170, 255, 214, 160))
    emblem(cv, "swirl", 5.5, 6, 3.8, "#b8ffe0")
    C = (12, 16)
    m = cv.mask(); quad(m, *C, -12.5, 5, 0.9); cv.part(m, R("#2a8a62"))             # ด้ามเขียว
    for t in (-10, -7.5, -5, -2.5):
        cv.dot(*P(C, t, 0), (232, 255, 244))                                        # ผ้าพันขาว
    m = cv.mask(); m.poly([diag(*C, 6.5, -1.3), diag(*C, 8, -4.4), diag(*C, 9.6, -1.5)]); cv.part(m, R("#3ac88a"))   # หนามหลัง
    pts = [(4.5, -1.2), (10, -1.4), (14, -0.4), (16.5, 1.6), (13.6, 3.8), (10, 5.0), (7, 4.6), (4.5, 2.0)]
    m = cv.mask(); m.poly([diag(*C, a, b) for a, b in pts]); cv.part(m, R("#d4f6e4"))   # ใบง้าวขาวอมเขียว
    cv.line([diag(*C, 5, -0.5), diag(*C, 13, -0.4)], (52, 190, 128))                # สันเขียว
    for a, b in ((7.5, 4.0), (10.5, 4.2), (13.5, 3.0)):
        cv.dot(*P(C, a, b), (255, 255, 255))                                        # คมเงา
    m = cv.mask(); quad(m, *C, 2.8, 4.6, 2.0); cv.part(m, R("#7affc0"))             # ปลอกคอ
    cv.dot(*P(C, 3.7, 0), (240, 255, 248))
    bx, by = diag(*C, -13, 0); m = cv.mask(); m.ell(bx - 1.4, by - 1.4, bx + 1.4, by + 1.4); cv.part(m, R("#7affc0", 0.7))
    cv.glow("#8affc0", 70, 1)
    cv.sparkle(24, 3, "#eafff4")


# ================================================================ 3 ขวานธารน้ำแข็ง
def glacier(cv):
    # ตราผลึกน้ำแข็งสามแท่งมุมซ้ายบน
    for (x, y, h) in ((5, 7, 5), (2.8, 8.5, 3), (7.3, 8.5, 3.2)):
        m = cv.mask(); m.poly([(x - 1.3, y + 1), (x, y - h), (x + 1.3, y + 1), (x, y + 2)]); cv.part(m, R("#8aeeff", 0.8))
    C = (11, 15)
    m = cv.mask(); quad(m, *C, -12, 10, 1.1); cv.part(m, R("#2e4e78"))             # ด้ามน้ำเงินน้ำแข็ง
    for t in (-10, -7.5, -5):
        cv.dot(*P(C, t, 0), (200, 240, 255))
    m = cv.mask(); m.poly([diag(*C, 9.5, -1.1), diag(*C, 14, 0), diag(*C, 9.5, 1.1)]); cv.part(m, R("#c0f6ff"))   # ยอดผลึก
    m = cv.mask()                                                                    # หนามผลึกด้านหลัง
    m.poly([diag(*C, 3.8, -1), diag(*C, 5.2, -5.4), diag(*C, 7, -1)]); m.poly([diag(*C, 7.4, -1), diag(*C, 9.8, -3.8), diag(*C, 9.6, -0.6)])
    cv.part(m, R("#7ae6ff"))
    hd = [(2.5, 1), (0.5, 4.5), (1.6, 7), (0.2, 10), (3.5, 9.6), (5.5, 12), (8, 9.8), (11, 11.2), (11.4, 7.5), (12.8, 4.5), (10, 1)]
    m = cv.mask(); m.poly([diag(*C, a, b) for a, b in hd]); cv.part(m, R("#169cc8"))   # หัวขวานผลึกฟ้าเข้ม
    cx_, cy_ = diag(*C, 6.5, 4.5)
    for a, b in ((0.5, 4.5), (3.5, 9.6), (8, 9.8), (12.8, 4.5), (5.5, 12)):          # เหลี่ยมผลึก
        cv.line([(cx_, cy_), diag(*C, a, b)], (110, 222, 250))
    for a, b in ((2.6, 3.4), (1.8, 6.4), (5.4, 2.2)):
        cv.dot(*P(C, a, b), (232, 255, 255))                                        # แสงสะท้อนผิวน้ำแข็ง
    gx, gy = diag(*C, 6, 0.2); m = cv.mask(); m.ell(gx - 1.6, gy - 1.6, gx + 1.6, gy + 1.6); cv.part(m, R("#e0ffff", 0.6))
    cv.glow("#4adcff", 75, 1)
    cv.sparkle(24, 24, "#dffcff")


# ================================================================ 4 ค้อนภูเขาไฟ
def volcano(cv):
    # ตราภูเขาไฟพ่นลาวามุมซ้ายบน
    m = cv.mask(); m.poly([(1, 11), (4, 5.5), (6.5, 5.5), (9.5, 11)]); cv.part(m, R("#3a2e3c"))
    cv.dot(5, 6, (255, 200, 60)); cv.dot(4, 7, (255, 110, 30)); cv.dot(6, 8, (255, 110, 30))
    for x, y, c in ((5, 4, (255, 120, 30)), (4, 3, (255, 200, 60)), (6, 2, (255, 90, 20)), (7, 3, (255, 200, 60)), (3, 1, (255, 90, 20))):
        cv.dot(x, y, c)
    C = (13, 15)
    m = cv.mask(); quad(m, *C, -12, 4, 1.15); cv.part(m, R("#3a2420"))             # ด้ามดำแดง
    for t in (-9.5, -6.5, -3.5):
        cv.dot(*P(C, t, 0), (255, 120, 40)); cv.dot(*P(C, t + 0.7, 0), (190, 60, 20))
    hd = [(3, -7), (5, -7.6), (6.5, -6.6), (8.5, -7.8), (11, -6.8), (11.4, -2), (10.8, 1), (11.4, 6.6), (9, 7.6),
          (7, 6.8), (5, 7.8), (3, 6.8), (2.6, 2), (3.2, -1)]
    m = cv.mask(); m.poly([diag(*C, a, b) for a, b in hd]); cv.part(m, R("#2e2836"))   # หัวค้อนหินออบซิเดียน
    cv.line([diag(*C, 4, -6.2), diag(*C, 4, 5)], (96, 86, 118))                     # เงามันวาวผิวแก้วดำ
    lava = (255, 104, 26); hot = (255, 214, 80)
    for path in ([(4.3, -5), (6, -3), (5.6, 0), (7, 2), (6.4, 5.2)], [(6, -3), (9, -4.6), (10.2, -5.6)],
                 [(7, 2), (10, 3.2)], [(5.6, 0), (3.6, 1.6)], [(9, -4.6), (9.4, -1.6)]):
        cv.line([diag(*C, a, b) for a, b in path], lava)                           # รอยแตกลาวา
    for a, b in ((6, -3), (7, 2), (9, -4.6)):
        cv.dot(*P(C, a, b), hot)
    gx, gy = diag(*C, 7.2, -0.6); m = cv.mask(); m.ell(gx - 1.7, gy - 1.7, gx + 1.7, gy + 1.7); cv.part(m, R("#ff8a2a", 0.7))
    cv.dot(int(gx), int(gy), (255, 240, 160))
    for a, b, n in ((5, 7.6, 2), (9, 7.4, 3)):                                      # ลาวาหยด
        x, y = P(C, a, b); drip(cv, x, y + 1, n, (230, 80, 20), hot)
    cv.glow("#ff5a1a", 75, 1)
    cv.sparkle(23, 23, "#ffe0a0")


# ================================================================ 5 ธนูสุริยคราส
def eclipse(cv):
    m = cv.mask(); m.ell(1, 1, 31, 31); m.cut_ell(4.6, 4.6, 33, 33); m.cut_poly([(0, 28), (28, 0), (28, 28)]); m.cut_rect(0, 0, 3, 3)
    cv.part(m, R("#e6b440"))                                                        # ขอบทอง
    m = cv.mask(); m.ell(1.9, 1.9, 30.1, 30.1); m.cut_ell(3.8, 3.8, 32.2, 32.2); m.cut_poly([(0, 27), (27, 0), (28, 28)]); m.cut_rect(0, 0, 4, 4)
    cv.part(m, R("#2a2234"), outline=False)                                         # คันดำ
    for x, y, dx, dy in ((4, 21, -1, 2), (21, 4, 2, -1)):                           # ปลายทองแหลม
        m = cv.mask(); m.poly([(x - 1, y - 1), (x + 2, y + 1), (x + dx * 2 + 0.5, y + dy * 2 + 0.5)]); cv.part(m, R("#ffd24a"))
    cv.line([(5, 22), (22, 5)], (255, 222, 130))                                    # สายทอง
    cv.line([(10, 17), (19, 8)], (70, 50, 40)); cv.dot(19, 8, (255, 230, 120)); cv.dot(20, 7, (255, 200, 60))   # ลูกธนู
    cv.dot(9, 18, (255, 200, 60)); cv.dot(10, 18, (255, 200, 60))
    # สุริยคราส: แสงรัศมีทอง + วงแหวน + ดวงดำ
    cx, cy = 8.5, 8.5
    for a in range(0, 360, 45):
        r0, r1 = 4.6, 6.8 if a % 90 == 0 else 6.0
        cv.line([(cx + math.cos(math.radians(a)) * r0, cy + math.sin(math.radians(a)) * r0),
                 (cx + math.cos(math.radians(a)) * r1, cy + math.sin(math.radians(a)) * r1)], (255, 200, 60))
    m = cv.mask(); m.ell(cx - 4.3, cy - 4.3, cx + 4.3, cy + 4.3); cv.part(m, R("#ffcc3a"))
    m = cv.mask(); m.ell(cx - 2.6, cy - 2.6, cx + 3.2, cy + 3.2); cv.part(m, R("#120c1a"), outline=False, flat=True)
    cv.dot(int(cx) - 3, int(cy) - 3, (255, 255, 240)); cv.dot(int(cx) - 2, int(cy) - 3, (255, 245, 200))   # ประกายแหวนเพชร
    cv.glow("#ffb02a", 70, 1)
    cv.sparkle(23, 22, "#fff0b0")


# ================================================================ 6 ไม้เท้าเนบิวลา
def nebula_orb(cv, cx, cy, r):
    stars = {(1, -2), (-2, 1), (2, 2), (-1, -1)}
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x - cx, y - cy; d = math.hypot(dx, dy)
            if d > r:
                continue
            if d > r - 1:
                c = (66, 18, 92)
            elif dx + dy < -r * 0.85 and d > r - 2.3:
                c = (255, 196, 244)
            else:
                n = math.sin(dx * 1.1 + dy * 0.6) + 0.8 * math.sin(dy * 1.3 - dx * 0.5 + 1.0) - (dx + dy) * 0.08
                c = (255, 122, 206) if n > 1.0 else (206, 70, 196) if n > 0.25 else (124, 52, 178) if n > -0.6 else (64, 34, 128)
            if (round(dx), round(dy)) in stars:
                c = (255, 255, 255) if dx > 0 else (190, 220, 255)
            cv.dot(x, y, c)


def nebula(cv):
    C = (12, 16)
    for x, y in ((4, 5), (8, 2), (2, 11)):
        cv.dot(x, y, (255, 200, 250))
    emblem(cv, "star", 5, 6.5, 3.0, "#ff9aec")
    m = cv.mask(); quad(m, *C, -12.5, 5, 1.0); cv.part(m, R("#40245a"))             # ด้ามม่วงเข้ม
    for t in (-10, -7, -4):
        cv.dot(*P(C, t, 0), (255, 122, 216)); cv.dot(*P(C, t + 0.7, 0), (190, 60, 170))
    ox, oy = diag(*C, 10, 0)
    for s in (-1, 1):                                                               # กรงเล็บถือลูกแก้ว
        m = cv.mask(); m.poly([diag(*C, 3.6, s * 0.8), diag(*C, 6.5, s * 4.2), diag(*C, 8.2, s * 4.6), diag(*C, 6, s * 0.6)]); cv.part(m, R("#e070d0"))
    m = cv.mask(); quad(m, *C, 3.2, 5, 1.6); cv.part(m, R("#ff9ae8"))
    nebula_orb(cv, ox, oy, 5.4)
    arc(cv, ox, oy, 7.2, 110, 160, (255, 170, 240, 220))                            # หมอกวนรอบลูกแก้ว
    arc(cv, ox, oy, 7.2, 290, 340, (190, 150, 255, 220))
    cv.glow("#ff6af0", 75, 1)
    cv.sparkle(int(ox) + 5, int(oy) + 6, "#ffe0ff")


# ================================================================ 7 กระบี่หยกจักรพรรดิ
def jade(cv):
    # ตราเหรียญทองรูสี่เหลี่ยม
    m = cv.mask(); m.ell(2.5, 2.5, 9.5, 9.5); m.cut_rect(5, 5, 7, 7); cv.part(m, R("#f0c040", 0.8))
    C = (12, 15); L = 15; w = 1.9
    bl = R("#36b878")
    m = cv.mask(); quad(m, *C, -1, L - 2, w, w * 0.9); m.poly([diag(*C, L - 2, -w * 0.9), diag(*C, L + 1.5, 0), diag(*C, L - 2, w * 0.9)])
    cv.part(m, bl)
    cv.line([diag(*C, 0, 0), diag(*C, L, 0)], (176, 255, 206))                     # สันกลางกระบี่
    for t in (2, 5):
        cv.dot(*P(C, t, 0), (255, 214, 80))                                        # ลายทองโคนใบ
    gd = [(-3, -4.4), (-1.2, -3.4), (0.4, 0), (-1.2, 3.4), (-3, 4.4), (-2.2, 0)]
    m = cv.mask(); m.poly([diag(*C, a, b) for a, b in gd]); cv.part(m, R("#f0c040"))   # การ์ดทองปีก
    cv.dot(*P(C, -1.4, 0), (255, 60, 60))
    m = cv.mask(); quad(m, *C, -8.4, -2.8, 1.1); cv.part(m, R("#7a1a1e"))           # ด้ามพันแดง
    for t in (-7.4, -5.6, -3.8):
        cv.dot(*P(C, t, 0), (255, 200, 80))
    px_, py_ = diag(*C, -9.8, 0); m = cv.mask(); m.ell(px_ - 1.7, py_ - 1.7, px_ + 1.7, py_ + 1.7); cv.part(m, R("#f0c040"))
    # พู่จักรพรรดิแดงห้อยจากด้าม
    x0, y0 = int(round(px_)), int(round(py_))
    for x, y in ((x0 + 1, y0 + 2), (x0 + 2, y0 + 3)):
        cv.dot(x, y, (200, 30, 40))
    cv.dot(x0 + 3, y0 + 3, (255, 210, 80))
    m = cv.mask(); m.poly([(x0 + 3, y0 + 3), (x0 + 5.5, y0 + 3.2), (x0 + 6.5, y0 + 6), (x0 + 2.5, y0 + 6)]); cv.part(m, R("#e0202e"))
    cv.line([(x0 + 4, y0 + 4), (x0 + 4, y0 + 5)], (255, 110, 110))
    cv.glow("#6affaa", 70, 1)
    cv.sparkle(22, 21, "#e0ffe8")


# ================================================================ 8 ทวนเก้ามังกร
def nine_dragon(cv):
    # ไข่มุกมังกรเพลิง
    m = cv.mask(); m.poly([(2, 9), (3, 4), (5, 6.5), (6, 2), (8, 6), (9.5, 4), (10, 9)]); cv.part(m, R("#ff4a2a"))
    m = cv.mask(); m.ell(3, 5, 9, 11); cv.part(m, R("#fff0c0", 0.7))
    cv.dot(4, 7, (255, 255, 255))
    C = (13, 15)
    m = cv.mask(); quad(m, *C, -13, 4, 0.95); cv.part(m, R("#b81c1c"))             # ด้ามแดง
    # มังกรทองพันรอบด้าม (ช่วงที่วนอ้อมหลังด้ามไม่วาด)
    g = R("#f0b030")
    for i in range(0, 70):
        t = -11.5 + i * 0.22
        ph = t * 1.25
        if math.cos(ph) < -0.35:
            continue
        x, y = P(C, t, 2.0 * math.sin(ph))
        cv.dot(x, y, g[3] if i % 3 else g[1]); cv.dot(x + 1, y, g[2] if i % 3 else g[0])
    for t in (-10, -6.5, -3):                                                       # เกล็ดสว่าง
        x, y = P(C, t, 2.0 * math.sin(t * 1.25)); cv.dot(x, y, (255, 240, 170))
    # หัวมังกร + ใบทวนพุ่งจากปาก
    m = cv.mask(); m.poly([diag(*C, 6.5, -1.6), diag(*C, 9.5, -2.5), diag(*C, 15, 0), diag(*C, 9.5, 2.5), diag(*C, 6.5, 1.6)])
    cv.part(m, R("#fff0c0"))
    cv.line([diag(*C, 7, 0), diag(*C, 14, 0)], (220, 170, 70))
    hd = [(3.2, -2.3), (6.4, -1.7), (7.6, 0), (6.4, 1.7), (3.2, 2.3), (2.6, 0)]
    m = cv.mask(); m.poly([diag(*C, a, b) for a, b in hd]); cv.part(m, g)
    cv.dot(*P(C, 5.2, -1.0), (255, 40, 40))                                         # ตามังกร
    cv.line([diag(*C, 3.4, -2), diag(*C, 1.6, -4.4)], (255, 228, 140))              # เขา
    cv.line([diag(*C, 6.6, 1.6), diag(*C, 5, 4.6)], (255, 60, 50))                   # หนวด
    for b in (-1.8, 0, 1.8):                                                        # พู่แดงใต้หัวทวน
        x, y = P(C, 2.2, b); cv.line([(x, y), (x, y + 3)], (230, 40, 40)); cv.dot(x, y + 4, (255, 110, 90))
    cv.glow("#ffa030", 75, 1)
    cv.sparkle(23, 22, "#fff0c0")


# ================================================================ 9 ขวานผ่าสวรรค์
def heaven_axe(cv):
    C = (11, 17)
    m = cv.mask(); quad(m, *C, -11, 12.5, 1.1); cv.part(m, R("#e0a838"))           # ด้ามทอง
    for t in (-9, -6.5, -4):
        cv.dot(*P(C, t, 0), (255, 255, 240))
    pa = [(4, 1), (1.6, 5), (2, 9.6), (7, 11.8), (12, 9.6), (12.4, 5), (10, 1)]
    pb = [(4.4, -1), (2.4, -4.4), (3.2, -8), (7, -9.4), (10.8, -8), (11.6, -4.4), (9.6, -1)]
    m = cv.mask(); m.poly([diag(*C, a, b) for a, b in pa]); m.poly([diag(*C, a, b) for a, b in pb]); cv.part(m, R("#eef2fb"))
    m = cv.mask(); quad(m, *C, 3.6, 10.4, 2.6); cv.part(m, R("#f0c040"))            # แกนทองกลาง
    for a, b in ((7, 11.2), (7, -8.8)):
        m = cv.mask(); m.ell(*(lambda x, y: (x - 0.9, y - 0.9, x + 0.9, y + 0.9))(*diag(*C, a, b))); cv.part(m, R("#fff6c8"), outline=False)
    for path in ([(4, 6), (7, 7.6), (6, 9.8)], [(9.2, 5.6), (10.4, 8.4)], [(5.2, -3.6), (8, -5.6), (6.8, -7.6)]):   # สายฟ้าไหลบนใบ
        bolt(cv, [diag(*C, a, b) for a, b in path], (250, 214, 70), (255, 255, 255))
    gx, gy = diag(*C, 7, 0); m = cv.mask(); m.ell(gx - 1.7, gy - 1.7, gx + 1.7, gy + 1.7); cv.part(m, R("#6ac8ff", 0.7))
    cv.dot(int(gx), int(gy), (240, 252, 255))
    # สายฟ้าแตกปะทุออกนอกใบ
    bolt(cv, [(3, 4), (5, 7), (3, 8), (6, 11)])
    bolt(cv, [(26, 15), (23, 17), (25, 19), (22, 21)])
    bolt(cv, [(15, 27), (17, 24), (15, 23)])
    emblem(cv, "bolt", 23.5, 4.5, 3.4, "#fff27a")
    cv.glow("#fff07a", 80, 1)
    cv.sparkle(4, 21, "#ffffe0")


# ================================================================ 10 ค้อนผนึกขุนเขา
SEAL = ["..X..", "X.X.X", "X.X.X", "XXXXX"]        # อักษร 山 (ภูเขา)


def mountain_seal(cv):
    # ตราประทับแดงแบบจีน มุมซ้ายบน
    m = cv.mask(); m.rect(2, 2, 9, 9); cv.part(m, R("#c8282a"))
    for y, row in enumerate(SEAL):
        for x, ch in enumerate(row):
            if ch == "X":
                cv.dot(3 + x, 4 + y, (255, 226, 200))
    C = (13, 15)
    m = cv.mask(); quad(m, *C, -12, 4, 1.15); cv.part(m, R("#a8723a"))             # ด้ามสำริด
    for t in (-10, -7, -4):
        m = cv.mask(); quad(m, *C, t - 0.5, t + 0.5, 1.6); cv.part(m, R("#d8a048"))
    A0, A1, W = 2.4, 12, 6.6
    m = cv.mask(); quad(m, *C, A0, A1, W); cv.part(m, R("#8e897e"))                 # หัวค้อนหิน
    for s in (-1, 1):                                                               # ปลอกสำริดสองข้าง
        m = cv.mask(); m.poly([diag(*C, A0 - 0.3, s * (W - 1.8)), diag(*C, A1 + 0.3, s * (W - 1.8)),
                                diag(*C, A1 + 0.3, s * (W + 0.4)), diag(*C, A0 - 0.3, s * (W + 0.4))])
        cv.part(m, R("#c8903a"))
        for t in (4.5, 9.8):
            cv.dot(*P(C, t, s * (W - 0.7)), (255, 214, 120))                        # หมุดสำริด
    cx, cy = diag(*C, (A0 + A1) / 2, 0)
    x0, y0 = int(round(cx - 2.5)), int(round(cy - 2))
    m = cv.mask(); m.rect(x0 - 1, y0 - 1, x0 + 5, y0 + 4); cv.part(m, R("#5e5a52"), outline=False, flat=True)   # หลุมแกะสลัก
    for y, row in enumerate(SEAL):
        for x, ch in enumerate(row):
            if ch == "X":
                cv.dot(x0 + x, y0 + y, (255, 204, 84))                              # อักษรผนึกเรืองทอง
    for x, y in ((x0 + 2, y0), (x0, y0 + 3), (x0 + 4, y0 + 3)):
        cv.dot(x, y, (255, 246, 200))
    for a, b in ((3.2, -3), (3.6, 2.5), (11, -1)):
        cv.dot(*P(C, a, b), (70, 66, 60))                                           # รอยบิ่นหิน
    cv.glow("#ffc860", 65, 1)
    cv.sparkle(23, 23, "#fff0c0")


# ================================================================ 11 ธนูยาวภูตพราย
def phantom(cv):
    bow = Canvas(28, 28)
    cx, cy, r = 26.9, 26.9, 25
    m = bow.mask(); m.ell(cx - r, cy - r, cx + r, cy + r); m.cut_ell(cx - r + 2.6, cy - r + 2.6, cx + r + 2.6, cy + r + 2.6)
    m.cut_poly([(0, 27.5), (27.5, 0), (28, 28)])
    bow.part(m, R("#bfeaff"))
    for x, y in ((12, 4), (4, 12)):                                                 # ลายวิญญาณบนคัน
        bow.dot(x, y, (120, 230, 255)); bow.dot(x + 1 if x < y else x - 1, y - 1 if x < y else y + 1, (230, 252, 255))
    m = bow.mask(); m.ell(8, 8, 12, 12); bow.part(m, R("#4a7ab8"))                    # ด้ามจับ
    ghost_alpha(bow, 0.78)
    # ควันวิญญาณไหลจากปลายคัน
    for pts in ([(2, 25), (1, 22), (3, 20), (2, 17)], [(25, 2), (22, 1), (20, 3), (17, 2)]):
        cv.line(pts, (150, 230, 255, 150))
    cv.img.alpha_composite(bow.img)
    cv.line([(3, 24), (24, 3)], (220, 246, 255, 140))                               # สายจาง
    cv.line([(9, 18), (20, 7)], (130, 232, 255))                                    # ลูกธนูวิญญาณ
    m = cv.mask(); m.poly([(19, 6), (23, 4), (21, 8)]); cv.part(m, R("#8af0ff", 0.7))
    cv.dot(8, 19, (200, 250, 255)); cv.dot(7, 19, (120, 210, 255)); cv.dot(8, 20, (120, 210, 255))
    # ดวงวิญญาณลอยมุมขวาล่าง
    for (x, y, s) in ((21, 20, 2.4), (25, 25, 1.4)):
        m = cv.mask(); m.ell(x - s, y - s, x + s, y + s); m.poly([(x - s, y), (x + s * 0.6, y - s * 3.0), (x + s, y)]); cv.part(m, R("#a8ecff"))
        cv.dot(int(x - s / 2), int(y - s / 2), (255, 255, 255))
    cv.glow("#a8e4ff", 60, 1)
    cv.sparkle(4, 4, "#e8f8ff")


# ================================================================ 12 ไม้เท้าสังสารวัฏ
def samsara(cv):
    # ตราดอกบัวชมพู มุมซ้ายบน
    for pts in ([(0.5, 6.5), (4.5, 8.5), (2, 9.5)], [(9.5, 6.5), (8, 9.5), (5.5, 8.5)],
                [(2, 4), (5.5, 8.5), (3, 9)], [(8, 4), (7, 9), (4.5, 8.5)], [(5, 1.5), (7, 6), (5, 9.5), (3, 6)]):
        m = cv.mask(); m.poly(pts); cv.part(m, R("#ff9ac8", 0.8))
    cv.dot(5, 5, (255, 230, 240))
    m = cv.mask(); m.ell(1, 9, 9, 11.5); cv.part(m, R("#4ab85a"))
    C = (12, 16)
    m = cv.mask(); quad(m, *C, -12.5, 5.5, 1.0); cv.part(m, R("#8a5a2e"))           # ด้ามไม้
    for t in (-10, -6.5, -3, 3):
        m = cv.mask(); quad(m, *C, t - 0.5, t + 0.5, 1.5); cv.part(m, R("#f0c040"))  # ปลอกทอง
    wx, wy = diag(*C, 10, 0); r = 5.4
    arc(cv, wx, wy, r + 2.1, 195, 255, (255, 232, 150, 230))                        # วงแสงหมุน
    arc(cv, wx, wy, r + 2.1, 15, 75, (255, 232, 150, 230))
    for k in range(8):                                                              # ปุ่มรอบล้อ
        a = math.radians(k * 45 + 22.5)
        cv.dot(int(round(wx + math.cos(a) * (r + 0.6))), int(round(wy + math.sin(a) * (r + 0.6))), (255, 214, 90))
    m = cv.mask(); m.ell(wx - r, wy - r, wx + r, wy + r); m.cut_ell(wx - r + 1.7, wy - r + 1.7, wx + r - 1.7, wy + r - 1.7)
    cv.part(m, R("#f0c040"))                                                        # ขอบล้อธรรมจักร
    for k in range(8):                                                              # ซี่ล้อ 8
        a = math.radians(k * 45 + 22.5)
        cv.line([(wx, wy), (wx + math.cos(a) * (r - 1.4), wy + math.sin(a) * (r - 1.4))], (214, 150, 40))
    m = cv.mask(); m.ell(wx - 1.5, wy - 1.5, wx + 1.5, wy + 1.5); cv.part(m, R("#e03a3a"))   # ดุมทับทิม
    cv.dot(int(wx) - 1, int(wy) - 1, (255, 200, 200))
    cv.glow("#ffd86a", 72, 1)
    cv.sparkle(int(wx) + 4, int(wy) + 8, "#fff6d0")


RELICS3 = [
    ("ngd_moonlight_greatsword", moonlight), ("ngd_tempest_glaive", tempest), ("ngd_glacier_axe", glacier),
    ("ngd_volcano_hammer", volcano), ("ngd_eclipse_bow", eclipse), ("ngd_nebula_staff", nebula),
    ("ngd_jade_emperor_sword", jade), ("ngd_nine_dragon_spear", nine_dragon), ("ngd_heaven_splitter_axe", heaven_axe),
    ("ngd_mountain_seal_hammer", mountain_seal), ("ngd_phantom_longbow", phantom), ("ngd_samsara_staff", samsara),
]

# ---------------------------------------------------------------- อาวุธในมือ (แนวตั้ง ไม่มีขอบ สีสด ด้ามล่าง)
# ขนาด: ดาบ 5x11 · หอก 3x12 · ขวาน 5x10 · ค้อน 5x8 · ธนู 4x9 · ไม้เท้า 3x12
SIZE = {"sword": (5, 11), "spear": (3, 12), "axe": (5, 10), "hammer": (5, 8), "bow": (4, 9), "staff": (3, 12)}
HAND = {
    "ngd_moonlight_greatsword": ("sword", ["..A..", ".lWs.", ".lWs.", ".lWs.", ".lWs.", ".lWs.", "ClWsC", ".CEC.", "..G..", "..g..", "..P.."],
                                 {"A": "#e8f6ff", "l": "#ffffff", "W": "#b8d0ff", "s": "#7894d8", "C": "#a8dcff", "E": "#4ac0ff",
                                  "G": "#2a3a6a", "g": "#3a4c88", "P": "#cfeaff"}),
    "ngd_tempest_glaive": ("spear", [".W.", "WWg", "WWg", "wW.", ".Wg", ".T.", ".E.", ".S.", ".s.", ".S.", ".s.", ".S."],
                           {"W": "#e8fff4", "w": "#9affc8", "g": "#3ac88a", "T": "#9affc8", "E": "#5affb0", "S": "#2a9a6a", "s": "#e0fff0"}),
    "ngd_glacier_axe": ("axe", ["c.I..", "CCI..", "CWG.c", "CCGc.", "cCG..", "..G..", "..g..", "..G..", "..g..", "..G.."],
                        {"C": "#18b8e0", "W": "#e8ffff", "c": "#9af4ff", "I": "#c8faff", "G": "#2e5a88", "g": "#8ad8ff"}),
    "ngd_volcano_hammer": ("hammer", ["KKLKK", "KOKOK", "kKOKk", ".oG..", "..G..", "..O..", "..G..", "..g.."],
                           {"K": "#2a2430", "k": "#4a3a50", "O": "#ff7a1a", "L": "#ffd04a", "o": "#ff5a1a", "G": "#3a2420", "g": "#ff7a1a"}),
    "ngd_eclipse_bow": ("bow", ["SY..", "S.K.", "S..K", "S.YY", "S.YK", "S.YY", "S..K", "S.K.", "SY.."],
                        {"S": "#ffe08a", "Y": "#ffc83a", "K": "#2a2030"}),
    "ngd_nebula_staff": ("staff", ["pPb", "PWP", "bPp", ".T.", ".S.", ".s.", ".S.", ".S.", ".s.", ".S.", ".S.", ".s."],
                         {"p": "#ff7ad8", "P": "#c04ae0", "b": "#6a6aff", "W": "#ffffff", "T": "#ff9ae8", "S": "#4a2a6a", "s": "#ff7ad8"}),
    "ngd_jade_emperor_sword": ("sword", ["..L..", "..J..", ".jJ..", ".jJ..", ".jJ..", ".jJ..", ".jJ..", "YYEYY", "..R..", "..Yr.", "...r."],
                               {"L": "#c8ffe0", "J": "#5ae09a", "j": "#2a9a62", "Y": "#ffcc3a", "E": "#ff3a3a", "R": "#8a1a1a", "r": "#ff3a3a"}),
    "ngd_nine_dragon_spear": ("spear", [".W.", "WYW", ".Y.", "HDH", "rHr", ".R.", ".Rh", "hR.", ".Rh", "hR.", ".R.", ".h."],
                              {"W": "#fff6c8", "Y": "#ffcc3a", "H": "#ffb020", "D": "#ff2a2a", "r": "#ff3a3a", "R": "#c01a1a", "h": "#ffd24a"}),
    "ngd_heaven_splitter_axe": ("axe", ["Wb.bW", "WYGYW", "WWGWW", "WYGYW", "W.G.W", "..G..", "..g..", "..G..", "..g..", "..G.."],
                                {"W": "#f4f6ff", "b": "#fff27a", "Y": "#ffd24a", "G": "#e6b440", "g": "#fff0b0"}),
    "ngd_mountain_seal_hammer": ("hammer", ["BSSSB", "BsYsB", "BSSSB", "..B..", "..G..", "..G..", "..B..", "..G.."],
                                 {"B": "#d0903a", "S": "#9a9488", "s": "#6a645c", "Y": "#ffc84a", "G": "#7a5030"}),
    "ngd_phantom_longbow": ("bow", ["wP..", "S.P.", "S..P", "S..p", "S..E", "S..p", "S..P", "S.P.", "wP.."],
                            {"P": (200, 240, 255, 210), "p": (150, 210, 255, 200), "S": (220, 245, 255, 130),
                             "E": (110, 230, 255, 240), "w": (160, 230, 255, 150)}),
    "ngd_samsara_staff": ("staff", ["YyY", "yRy", "YyY", ".T.", ".W.", ".W.", ".Y.", ".W.", ".W.", ".Y.", ".W.", ".w."],
                          {"Y": "#ffd24a", "y": "#b8801e", "R": "#ff3a3a", "T": "#ffd24a", "W": "#a8703a", "w": "#7a4a2a"}),
}


def hand(iid):
    kind, rows, pal = HAND[iid]
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0)); px = im.load()
    assert im.size == SIZE[kind], (iid, im.size)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                c = pal[ch]
                px[x, y] = hx(c) + (255,) if isinstance(c, str) else c
    return im


# ================================================================ หมุดคาราวานบนแผนที่ (เกวียนหันขวา + วัวลาก)
def dark_edge(cv, col=(46, 26, 16)):
    """ขอบเข้ม 1px: เปลี่ยนสีพิกเซลขอบนอกสุดของภาพทั้งหมด"""
    a = cv.img.split()[3].load(); px = cv.img.load(); W, H = cv.w, cv.h
    edge = [(x, y) for y in range(H) for x in range(W) if a[x, y] and any(
        not (0 <= x + dx < W and 0 <= y + dy < H) or a[x + dx, y + dy] == 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in edge:
        px[p] = col + (255,)


def caravan(cv):
    ox = R("#9a5e30")
    m = cv.mask(); m.line([(17, 12), (15, 15)]); cv.part(m, ox, outline=False)       # หางวัว
    m = cv.mask(); m.rect(19, 18, 20, 23); m.rect(23, 18, 24, 23); cv.part(m, R("#6e4024"), outline=False)   # ขาหลัง/หน้า
    m = cv.mask(); m.ell(16.5, 11.5, 25, 19.5); cv.part(m, ox)                       # ตัววัว
    m = cv.mask(); m.ell(22, 10.5, 26.6, 16); cv.part(m, ox)                         # หัว
    m = cv.mask(); m.rect(24, 14, 26, 16); cv.part(m, R("#d8a070"), outline=False)    # จมูก
    cv.dot(24, 12, (30, 16, 10))                                                     # ตา
    for x, y in ((22, 9), (23, 10), (26, 9), (25, 10)):
        cv.dot(x, y, (246, 232, 200))                                                # เขา
    m = cv.mask(); m.rect(21, 10.5, 22, 18); cv.part(m, R("#c0402a"), outline=False)  # แอกแดง
    cv.line([(15, 17), (20, 15)], (120, 74, 40))                                     # คานลาก
    # ตัวเกวียน
    m = cv.mask(); m.ell(1.5, 4, 16.5, 26); m.cut_rect(0, 16, 28, 28); cv.part(m, R("#f2e2b8"))   # ผ้าใบโค้ง
    cr = R("#f2e2b8")
    for x in (5, 9, 13):
        cv.line([(x, 6 if x == 9 else 7), (x, 15)], cr[1][:3])                       # โครงผ้าใบ
    m = cv.mask(); m.ell(13, 8, 17, 18); m.cut_rect(0, 16, 28, 28); m.cut_rect(0, 0, 14.5, 28); cv.part(m, R("#6a4a30"), outline=False)  # ช่องหน้า
    cv.line([(8, 3), (8, 5)], (110, 70, 40)); m = cv.mask(); m.poly([(9, 3), (12, 4), (9, 5)]); cv.part(m, R("#e03a2a"), outline=False)   # ธงแดง
    m = cv.mask(); m.rect(1, 15, 17, 18); cv.part(m, R("#b0743a"))                   # กระบะไม้
    cv.line([(2, 16), (16, 16)], (214, 150, 80))
    for x, y in ((3, 13), (4, 14)):
        cv.dot(x, y, (255, 214, 90))                                                 # ถุงทองโผล่ท้าย
    for wx in (5.5, 13.5):                                                           # ล้อ
        m = cv.mask(); m.ell(wx - 3.6, 16.6, wx + 3.6, 23.8); m.cut_ell(wx - 2.0, 18.2, wx + 2.0, 22.2); cv.part(m, R("#7a4a26"))
        cv.line([(wx - 2, 20.2), (wx + 2, 20.2)], (140, 92, 50)); cv.line([(wx, 18.2), (wx, 22.2)], (140, 92, 50))
        cv.dot(int(wx), 20, (230, 180, 90))
    dark_edge(cv)


# ================================================================ build + preview
def build(write=True):
    for d in (ICON_DIR, HAND_DIR, NGD_DIR):
        os.makedirs(d, exist_ok=True)
    icons, hands = [], []
    for iid, fn in RELICS3:
        cv = Canvas(28, 28); fn(cv); icons.append(cv.img)
        im = hand(iid); hands.append(im)
        if write:
            cv.save(os.path.join(ICON_DIR, "icon_%s.png" % iid))
            im.save(os.path.join(HAND_DIR, "w_%s.png" % iid))
    cv = Canvas(28, 28); caravan(cv)
    if write: cv.save(os.path.join(NGD_DIR, "caravan.png"))
    return icons, hands, cv.img


def preview(icons, hands, car, out, sc=6):
    cell = 30 * sc
    ref = [Image.open(os.path.join(ICON_DIR, "icon_%s.png" % n)).convert("RGBA")
           for n in ("ngd_phoenix_blade", "ngd_soul_reaper", "ngd_crescent_bow", "ngd_galaxy_scepter")]
    S = Image.new("RGBA", (6 * cell + 10, 3 * cell + 16 * 10 + 80), (56, 66, 58, 255))

    def put(im, x, y, s=sc):
        S.alpha_composite(im.resize((im.width * s, im.height * s), Image.NEAREST), (x, y))
    for k, im in enumerate(icons): put(im, (k % 6) * cell, (k // 6) * cell)
    put(car, 0, 2 * cell)
    for k, im in enumerate(ref): put(im, (k + 2) * cell, 2 * cell)                  # ของเดิมไว้เทียบ
    for k, im in enumerate(hands): put(im, 10 + k * 70, 3 * cell + 10, 10)
    hy = 3 * cell + 16 * 10 + 10
    for k, im in enumerate(icons + [car] + ref): put(im, 10 + k * 34, hy, 1)        # ขนาดจริง
    for k, im in enumerate(hands): put(im, 10 + k * 14, hy + 34, 2)
    S.save(out)


if __name__ == "__main__":
    icons, hands, car = build(write="preview" not in sys.argv)
    out = os.path.join(os.environ.get("TEMP", "."), "relics3_preview.png")
    preview(icons, hands, car, out)
    print("ok", len(icons), len(hands), out)
