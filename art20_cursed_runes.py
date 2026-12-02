# ชุดของต้องสาป 8 ชิ้น (ไอคอน 28px + อาวุธในมือ) · หินรูน 8 ธาตุ (28px) · ไอคอนพลังเทพ/หน้าต่าง 4 อัน (32px)
#   ของต้องสาป: ม่วงดำ/กระดูก + แสงเรืองม่วง เขียว หรือแดงเลือด · หยด ตา โซ่ รอยร้าว
# ใช้: python art20_cursed_runes.py [preview]   (preview = ไม่เขียนไฟล์ในเกม แค่ทำภาพตัวอย่าง)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from art2_core import Canvas, ramp, hx, diag
from art2_gear import quad, ICON_DIR, HAND_DIR, NGD_DIR
from art19_racial import crown, chain


def R(c, spread=1.0):
    return ramp(c, spread=spread)


def rgb(c):
    return hx(c) if isinstance(c, str) else tuple(c[:3])


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


# ---------------------------------------------------------------- พาเลตต์ต้องสาป
VOID = "#2c2238"      # ดำอมม่วง
VOID2 = "#3e3150"
BONE = "#e2d8bc"      # กระดูกซีด
BONED = "#c8b890"
HEX = "#b46aff"       # ม่วงคำสาป
HEXL = (236, 206, 255)
SOUL = "#6aff4a"      # ไฟวิญญาณเขียว
SOULL = (214, 255, 160)
BLOOD = "#c01428"
BLOODL = (255, 110, 120)
DARK = (18, 10, 22)
STEELC = "#9a96aa"


def drip(cv, x, y, n, col, tip=None):
    """หยดไหลลงแนวตั้ง n พิกเซล ปลายเป็นหยดสว่าง"""
    c = rgb(col)
    for i in range(n):
        cv.dot(x, y + i, c)
    if tip is not None:
        cv.dot(x, y + n, rgb(tip))


def eye(cv, cx, cy, iris, w=2, slit=True):
    """ตาเล็ก: ขาวซีด + ม่านตาสี + รูม่านตาดำ"""
    m = cv.mask(); m.ell(cx - w, cy - 1.4, cx + w, cy + 1.4); cv.part(m, R("#f0e6d6"))
    ir = R(iris)
    cv.dot(int(cx), int(cy), ir[4] if slit else ir[3])


def links(cv, pts, light="#c8c4d6", dark="#4e4a60"):
    """โซ่เส้นเล็ก: สลับข้อสว่าง/มืดทีละพิกเซลตามเส้นทาง"""
    L, D = rgb(light), rgb(dark)
    seen = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / max(1, n - 1)
            p = (int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)))
            if p not in seen:
                seen.append(p)
    for k, (x, y) in enumerate(seen):
        cv.dot(x, y, L if k % 2 else D)


def ghost(cv, hx_, hy, r, tail, col="#bff5dc"):
    """วิญญาณกรีดร้อง: หัวกลม + หางพลิ้วไปทิศ tail(dx,dy) + ตาดำ ปากอ้า"""
    tx, ty = tail
    L = math.hypot(tx, ty); ux, uy = tx / L, ty / L; px, py = -uy, ux
    m = cv.mask(); m.ell(hx_ - r, hy - r, hx_ + r, hy + r)
    m.poly([(hx_ + px * r, hy + py * r), (hx_ + tx * 0.55 + px * r * 0.6, hy + ty * 0.55 + py * r * 0.6),
            (hx_ + tx, hy + ty), (hx_ + tx * 0.6 - px * r * 0.2, hy + ty * 0.6 - py * r * 0.2), (hx_ - px * r, hy - py * r)])
    cv.part(m, R(col))
    # ตาดำสองข้าง + ปากอ้ากรีดร้อง (มองไปทางตรงข้ามหาง)
    fx, fy = -ux, -uy
    ex, ey = hx_ + fx * r * 0.25, hy + fy * r * 0.25
    for s in (-1, 1):
        cv.dot(int(round(ex + px * s * r * 0.45)), int(round(ey + py * s * r * 0.45 - 0.6)), DARK)
    mx, my = hx_ + fx * r * 0.1 + 0.2, hy + 1.3
    cv.dot(int(round(mx)), int(round(my)), DARK); cv.dot(int(round(mx)), int(round(my)) + 1, (60, 30, 70))


# ================================================================ ของต้องสาป (ไอคอน 28)
def bloodthirst(cv):
    C = (11, 17); L = 17; w = 2.7
    bl = R("#d01c34")
    m = cv.mask(); quad(m, *C, -1, L - 3, w, w * 0.8); m.poly([diag(*C, L - 3, -w * 0.8), diag(*C, L + 1.5, 0), diag(*C, L - 3, w * 0.8)])
    m.poly([diag(*C, 5, w - 0.2), diag(*C, 6.5, w + 1.4), diag(*C, 7.5, w - 0.2)])          # หนามเดียวด้านล่าง
    cv.part(m, bl)
    cv.line([diag(*C, 0.5, -1.6), diag(*C, L - 1.5, -1.0)], bl[4][:3])                     # คมสว่างด้านบนซ้าย
    vein = (96, 8, 34)
    pts = [diag(*C, t, 0.6 + 0.8 * math.sin(t * 0.9)) for t in [x * 0.5 for x in range(2, 2 * L - 5)]]
    for x, y in pts:                                                                        # เส้นเลือดปูดกลางใบ
        cv.dot(int(round(x)), int(round(y)), vein)
    for t, a in ((3.5, -1.8), (8, 2.0), (11, -1.6)):                                        # แขนงเส้นเลือด
        x, y = diag(*C, t, 0.6 + 0.8 * math.sin(t * 0.9)); x2, y2 = diag(*C, t + 1.4, a)
        cv.line([(round(x), round(y)), (round(x2), round(y2))], vein)
    m = cv.mask(); quad(m, *C, -3.0, -1, 5.0); cv.part(m, R(VOID))                          # การ์ดดำ
    for sg in (-1, 1):                                                                      # เขากระดูกโค้งขึ้น
        m = cv.mask(); m.poly([diag(*C, -2.8, sg * 4.2), diag(*C, 1.8, sg * 7.0), diag(*C, -1.0, sg * 5.2)]); cv.part(m, R(BONE))
    gx, gy = diag(*C, -2.0, 0)
    m = cv.mask(); m.ell(gx - 3.2, gy - 3.2, gx + 3.2, gy + 3.2); cv.part(m, R(VOID2))
    m = cv.mask(); m.ell(gx - 2.2, gy - 1.6, gx + 2.2, gy + 1.6); cv.part(m, R("#f0e6d6"), outline=False)   # ตาบนการ์ด
    cv.dot(int(round(gx)), int(round(gy)), (255, 40, 54)); cv.dot(int(round(gx)) + 1, int(round(gy)), (150, 10, 30))
    cv.dot(int(round(gx)) - 1, int(round(gy)) - 1, (255, 255, 255))
    m = cv.mask(); quad(m, *C, -9.5, -3, 1.2); cv.part(m, R("#4a1a3a"))                     # ด้ามพันผ้าเลือดหมู
    for t in (-8, -6, -4.2):
        cv.dot(*map(int, diag(*C, t, 0)), R(BONE)[3])
    px_, py_ = diag(*C, -10.8, 0); m = cv.mask(); m.ell(px_ - 1.8, py_ - 1.8, px_ + 1.8, py_ + 1.8); cv.part(m, R(BONE))
    cv.dot(int(px_), int(py_), DARK)
    for t, n in ((3, 3), (10, 2)):                                                          # เลือดหยด
        x, y = diag(*C, t, w + 0.4); drip(cv, int(round(x)), int(round(y)) + 1, n, bl[1], BLOODL)
    cv.glow("#ff2a3a", 45, 1)


def soulreaver(cv):
    C = (11, 16)
    # วิญญาณกรีดร้องลอยออกจากคมขวาน (วาดก่อน ให้อยู่หลัง)
    ghost(cv, 6, 6, 3.4, (9, 4))
    ghost(cv, 4.5, 16, 2.4, (7, -4), "#a8f0d0")
    m = cv.mask(); quad(m, *C, -13, 12.5, 1.2); cv.part(m, R("#3a2a34"))     # ด้ามดำ
    for t in (-11, -9, -7):
        cv.dot(*map(int, diag(*C, t, 0)), R(BONE)[2])
    m = cv.mask()                                                            # หัวขวานดำ คมพระจันทร์
    m.poly([diag(*C, 4.5, 0.5), diag(*C, 1.5, 5.5), diag(*C, 2.2, 10), diag(*C, 7.5, 11.2), diag(*C, 12.8, 9.6),
            diag(*C, 13.5, 5), diag(*C, 11, 0.5)])
    m.poly([diag(*C, 6.5, -0.5), diag(*C, 8.5, -4.6), diag(*C, 10, -0.5)])      # หนามหลัง
    cv.part(m, R(VOID2))
    edge = (200, 255, 226)
    for t in [x * 0.5 for x in range(5, 26)]:                                # คมเรืองวิญญาณ
        a = 10.2 - 0.09 * (t - 7.5) ** 2
        x, y = diag(*C, t, a); cv.dot(int(round(x)), int(round(y)), edge)
    for a, b in (((5, 2.5), (7, 5)), ((7, 5), (5.5, 8)), ((7, 5), (10.5, 6.5))):   # รอยร้าวม่วง
        cv.line([diag(*C, *a), diag(*C, *b)], rgb(HEX))
    cv.dot(*map(int, diag(*C, 7, 5)), HEXL)
    m = cv.mask(); x, y = diag(*C, 7.5, 0); m.ell(x - 1.6, y - 1.6, x + 1.6, y + 1.6); cv.part(m, R(BONE))   # หมุดกระดูก
    cv.glow("#7affc0", 40, 1)


def hexbow(cv):
    # วงเวทคำสาปลอยหลังสาย
    cx, cy, r = 21, 21, 4.6
    m = cv.mask(); m.ell(cx - r, cy - r, cx + r, cy + r); m.cut_ell(cx - r + 1.3, cy - r + 1.3, cx + r - 1.3, cy + r - 1.3)
    cv.part(m, R(HEX), outline=False, flat=True)
    tri = [(cx + math.cos(math.radians(-90 + 120 * i)) * (r - 1.2), cy + math.sin(math.radians(-90 + 120 * i)) * (r - 1.2)) for i in range(3)]
    tri2 = [(cx + math.cos(math.radians(90 + 120 * i)) * (r - 1.2), cy + math.sin(math.radians(90 + 120 * i)) * (r - 1.2)) for i in range(3)]
    cv.line(tri + [tri[0]], (200, 150, 255))
    cv.dot(int(cx), int(cy), HEXL)
    # คันธนูกระดูกสันหลัง
    m = cv.mask(); m.ell(1.5, 1.5, 30, 30); m.cut_ell(4.6, 4.6, 32, 32); m.cut_poly([(0, 27), (27, 0), (28, 28)])
    cv.part(m, R(BONE))
    b = R(BONE)
    for ang in range(150, 300, 12):                                         # ข้อกระดูก
        x, y = 15.75 + math.cos(math.radians(ang)) * 12.8, 15.75 + math.sin(math.radians(ang)) * 12.8
        x2, y2 = 15.75 + math.cos(math.radians(ang)) * 14.2, 15.75 + math.sin(math.radians(ang)) * 14.2
        cv.line([(round(x), round(y)), (round(x2), round(y2))], b[1][:3])
    for ang in (165, 196, 254, 285):                                         # อักษรคำสาปเรืองม่วง
        x, y = 15.75 + math.cos(math.radians(ang)) * 13.4, 15.75 + math.sin(math.radians(ang)) * 13.4
        cv.dot(int(round(x)), int(round(y)), HEXL)
        x, y = 15.75 + math.cos(math.radians(ang + 3)) * 13.4, 15.75 + math.sin(math.radians(ang + 3)) * 13.4
        cv.dot(int(round(x)), int(round(y)), rgb(HEX))
    m = cv.mask(); quad(m, 6.4, 6.4, -2.4, 2.4, 2.1); cv.part(m, R("#3a2050"))   # ด้ามจับพันผ้าดำ
    cv.dot(6, 6, rgb(HEX)); cv.dot(7, 5, rgb(HEX))
    for x, y, dx, dy in ((4, 21, -1, 2), (21, 4, 2, -1)):                     # ปลายเขี้ยว
        m = cv.mask(); m.poly([(x - 1, y - 1), (x + 2, y + 1), (x + dx * 2 + 0.5, y + dy * 2 + 0.5)]); cv.part(m, R(BONE))
    cv.line([(5, 22), (22, 5)], (26, 14, 34))                                # สายดำ
    cv.dot(13, 14, rgb(HEX))
    cv.glow("#b46aff", 45, 1)


def lichstaff(cv):
    # ไฟวิญญาณเขียวลุกหลังหัวกะโหลก
    m = cv.mask(); m.poly([(12, 13), (12.5, 6), (14.5, 8), (16, 0.5), (18.5, 5), (20.5, 2), (21.5, 7), (25, 3.5), (25, 13)])
    cv.part(m, R(SOUL))
    m = cv.mask(); m.poly([(14, 11), (15, 7), (16.5, 9), (18, 3.5), (19.5, 8), (21, 6), (23, 11)]); cv.part(m, R("#c8ff7a"), outline=False, flat=True)
    # คันกระดูกมีปุ่มข้อ
    m = cv.mask(); m.line([(3, 26), (16, 17)], 2)
    for t in (0.2, 0.45, 0.7):
        x, y = 3 + 13 * t, 26 - 9 * t; m.ell(x - 1.5, y - 1.5, x + 1.5, y + 1.5)
    cv.part(m, R(BONED))
    for x, y in ((12, 21), (13, 20), (13, 21), (14, 20)):                   # ผ้าพันม่วง
        cv.dot(x, y, (122, 58, 160))
    cv.line([(12, 22), (11, 25)], (90, 40, 120)); cv.dot(10, 26, (90, 40, 120))
    # หัวกะโหลก
    m = cv.mask(); m.ell(13, 7, 24, 17); m.rect(15, 14, 22, 19); cv.part(m, R(BONE))
    for ex in (14.5, 19.5):
        m = cv.mask(); m.ell(ex, 10.5, ex + 3, 13.5); cv.part(m, R("#1a1020"), outline=False, flat=True)
        cv.dot(int(ex) + 1, 12, (170, 255, 110)); cv.dot(int(ex) + 2, 12, (90, 220, 60))
    cv.dot(18, 14, DARK); cv.dot(19, 14, DARK)
    for x in (16, 18, 20):
        cv.line([(x, 17), (x, 18)], R(BONE)[1][:3])
    cv.line([(17, 13), (18, 15)], (60, 40, 50))                              # รอยร้าวกะโหลก
    cv.dot(15, 8, (255, 255, 255))
    cv.glow("#6aff3a", 50, 1)
    cv.sparkle(5, 6, "#c8ff9a")


def mask_icon(cv):
    m = cv.mask(); m.ell(3, 1, 25, 22); m.poly([(3, 12), (25, 12), (27, 27), (1, 27)]); cv.part(m, R("#2e2438"))   # ผ้าคลุมดำ
    m = cv.mask(); m.poly([(5, 26), (8, 22), (10, 27)]); m.poly([(18, 27), (21, 22), (24, 26)]); cv.part(m, R("#1e1628"), outline=False, flat=True)
    m = cv.mask(); m.ell(7, 3, 21, 20); m.poly([(7.5, 13), (20.5, 13), (17, 23.5), (14, 25.5), (11, 23.5)]); cv.part(m, R("#ece8f2"))  # หน้ากากไร้หน้า
    for pts in ([(9, 10), (13, 12), (13, 13), (9, 12)], [(15, 12), (19, 10), (19, 12), (15, 13)]):   # ช่องตาม่วง
        m = cv.mask(); m.poly(pts); cv.part(m, R("#7a2ad0"), outline=False, flat=True)
    cv.dot(11, 11, HEXL); cv.dot(12, 12, (220, 160, 255)); cv.dot(17, 11, HEXL); cv.dot(16, 12, (220, 160, 255))
    crack = [(15, 3), (14, 5), (16, 7), (15, 9), (17, 11)]                      # รอยร้าวดำ
    cv.line(crack, DARK); cv.line([(16, 13), (17, 15), (16, 17), (17, 19), (16, 21)], DARK)
    cv.dot(16, 7, (120, 110, 130)); cv.dot(13, 5, (40, 30, 50))
    drip(cv, 11, 13, 3, (150, 70, 220), HEXL)                                  # น้ำตาม่วงไหล
    drip(cv, 17, 13, 1, (150, 70, 220))
    cv.dot(9, 6, (255, 255, 255))
    cv.glow("#b46aff", 40, 1)


def shroud(cv):
    m = cv.mask(); m.poly([(7, 6), (11, 4), (17, 4), (21, 6), (22, 14), (20, 16), (21, 26), (7, 26), (8, 16), (6, 14)])
    for x in (9, 13, 17):                                                       # ชายขาดรุ่งริ่ง
        m.cut_poly([(x, 27), (x + 1.5, 23.5), (x + 3, 27)])
    cv.part(m, R("#2a2234"))
    m = cv.mask(); m.poly([(11, 4), (14, 7), (17, 4)]); cv.part(m, R("#120a16"), outline=False, flat=True)
    for side in (-1, 1):                                                        # บ่าดำ + หนามกระดูก
        sx = 14 + side * 8
        m = cv.mask(); m.poly([(sx - 1.5, 5), (sx + side * 3, 0), (sx + 1.5, 5)]); cv.part(m, R(BONE))
        m = cv.mask(); m.ell(sx - 5.5, 3.5, sx + 5.5, 13); m.cut_rect(sx - 6, 10, sx + 6, 14); cv.part(m, R(VOID2))
        cv.dot(sx, 7, R(VOID2)[3])
    links(cv, [(7, 10), (14, 15), (21, 21)])                                    # โซ่พันไขว้
    links(cv, [(21, 10), (14, 15), (7, 21)])
    links(cv, [(8, 19), (20, 19)], "#aaa6b8", "#3e3a4e")
    m = cv.mask(); m.ell(10.5, 11.5, 17.5, 18.5); cv.part(m, R("#9a4ae8"))    # แกนม่วงเรือง
    cv.dot(13, 14, (255, 240, 255)); cv.dot(14, 14, HEXL); cv.dot(13, 15, HEXL)
    for a, b in (((10, 13), (8, 12)), ((18, 16), (20, 17)), ((14, 11), (15, 9)), ((13, 18), (12, 20))):  # รอยร้าวเรือง
        cv.line([a, b], (190, 120, 255))
    cv.dot(9, 7, (150, 140, 170))
    cv.glow("#b46aff", 45, 1)


def cursed_ring(cv):
    m = cv.mask(); m.ell(5, 10, 23, 27); m.cut_ell(9, 14, 19, 23); cv.part(m, R(VOID))
    pts = []
    for i in range(48):                                                          # โซ่เล็กรัดรอบวง
        a = math.radians(i * 7.5)
        p = (int(round(14 + math.cos(a) * 7.0)), int(round(18.5 + math.sin(a) * 6.6)))
        if p not in pts: pts.append(p)
    for k, (x, y) in enumerate(pts):
        if not (8 <= x <= 20 and y < 13):
            cv.dot(x, y, (200, 196, 214) if k % 2 else (84, 80, 100))
    m = cv.mask(); m.poly([(7, 12), (10, 8), (14, 13), (18, 8), (21, 12), (14, 15)]); cv.part(m, R(BONE))   # กรงเล็บกระดูก
    m = cv.mask(); m.poly([(8, 6), (11, 2.5), (17, 2.5), (20, 6), (17, 9.5), (11, 9.5)]); cv.part(m, R("#d01830"))  # อัญมณีตา
    cv.line([(14, 3), (14, 9)], (30, 4, 10)); cv.dot(13, 6, (40, 6, 14))
    cv.dot(11, 4, (255, 200, 200)); cv.dot(12, 4, (255, 140, 150))
    drip(cv, 9, 22, 2, (150, 10, 30), BLOODL)
    cv.glow("#ff2a3a", 45, 1)


def idol(cv):
    links(cv, [(10, 0), (14, 6)], "#b8b4c8", "#4e4a60"); links(cv, [(18, 0), (14, 6)], "#b8b4c8", "#4e4a60")
    m = cv.mask(); m.ell(12, 5, 16, 9); m.cut_ell(13.2, 6.2, 14.8, 7.8); cv.part(m, R(STEELC))        # ห่วง
    m = cv.mask()                                                                             # เขาแพะโค้งขึ้น
    m.poly([(10.5, 12), (6.5, 10), (4, 5), (4.5, 2), (6.5, 6), (9, 8.5), (12, 9.5)])
    m.poly([(17.5, 12), (21.5, 10), (24, 5), (23.5, 2), (21.5, 6), (19, 8.5), (16, 9.5)])
    cv.part(m, R(BONE))
    m = cv.mask(); m.poly([(8.5, 17), (19.5, 17), (22.5, 25), (20, 27.5), (8, 27.5), (5.5, 25)]); cv.part(m, R("#5a4c6e"))   # ตัวรูปปั้น
    m = cv.mask(); m.ell(9, 8, 19, 18); cv.part(m, R("#66587c"))                                 # หัว
    m = cv.mask(); m.poly([(10, 12), (13.5, 12.5), (13.5, 14), (10.5, 13.5)]); m.poly([(18, 12), (14.5, 12.5), (14.5, 14), (17.5, 13.5)])
    cv.part(m, R("#1a1020"), outline=False, flat=True)
    for x in (11, 12, 16, 17):                                                                # ตาเขียวเรือง
        cv.dot(x, 13, (190, 255, 120) if x in (12, 16) else (90, 220, 60))
    cv.line([(12, 16), (16, 16)], DARK); cv.dot(12, 17, (230, 220, 200)); cv.dot(16, 17, (230, 220, 200))   # ปากเขี้ยว
    a = R("#5a4c6e")
    cv.line([(8, 19), (9, 23), (11, 24)], a[0][:3]); cv.line([(20, 19), (19, 23), (17, 24)], a[0][:3])  # แขนโอบลูกแก้ว
    m = cv.mask(); m.ell(11, 20, 17, 26); cv.part(m, R("#3ad83a"))                             # ลูกแก้ววิญญาณ
    cv.dot(13, 22, SOULL); cv.dot(12, 22, (255, 255, 255))
    cv.dot(11, 10, (160, 150, 185))
    cv.glow("#6aff3a", 45, 1)


CURSED = [("ngd_cursed_bloodthirst", bloodthirst), ("ngd_cursed_soulreaver", soulreaver), ("ngd_cursed_hexbow", hexbow),
          ("ngd_cursed_lichstaff", lichstaff), ("ngd_cursed_mask", mask_icon), ("ngd_cursed_shroud", shroud),
          ("ngd_cursed_ring", cursed_ring), ("ngd_cursed_idol", idol)]

# ---------------------------------------------------------------- อาวุธในมือ (แนวตั้ง ไม่มีขอบ สีสด ด้ามล่าง)
HAND = {
    "ngd_cursed_bloodthirst": (["..A..", ".rRA.", ".rR..", "drRv.", ".rR..", ".rRv.", "drR..", "PPEPP", "..G..", "..g..", "..B.."],
                               {"A": "#ff7a86", "R": "#e0203a", "r": "#a8102a", "v": "#5a0820", "d": "#ff4a5a", "P": "#4a3260",
                                "E": "#fff2e8", "G": "#6a2a5a", "g": "#4a1a40", "B": "#efe4c8"}),
    "ngd_cursed_soulreaver": (["WK..w", "KKG.w", "KkGw.", "KKG..", "WKG..", "..G..", "..G..", "..b..", "..G..", "..g.."],
                              {"K": "#5a4672", "k": "#c07aff", "W": "#d0ffe8", "w": "#8affc8", "G": "#3e2e3a", "g": "#2a1e28", "b": "#e8dcc0"}),
    "ngd_cursed_hexbow": (["SM..", "S.H.", "S..M", "S..m", "S..P", "S..m", "S..M", "S.H.", "SM.."],
                          {"S": "#2a1a3a", "M": "#f2e8cc", "m": "#c8bc98", "H": "#c07aff", "P": "#7a3aa0"}),
    "ngd_cursed_lichstaff": ([".f.", "fFf", "BBB", "EBE", ".b.", ".P.", ".S.", ".s.", ".S.", ".s.", ".S.", ".s."],
                             {"f": "#c8ff7a", "F": "#5aff3a", "B": "#f2e8cc", "E": "#6aff3a", "b": "#c8bc98", "P": "#8a3ad0",
                              "S": "#e0d4b0", "s": "#b0a480"}),
}


def hand(iid):
    rows, pal = HAND[iid]
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0)); px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = hx(pal[ch]) + (255,)
    return im


# ================================================================ หินรูน 8 ธาตุ
RUNE_COL = {"fire": "#ff6a3a", "ice": "#8fd8ff", "thunder": "#ffe45a", "wind": "#9affc8",
            "earth": "#c8964a", "holy": "#fff2a8", "dark": "#b48cff", "poison": "#9aff5a"}
GLYPH = {
    "fire":    ["...X...", "...XX..", "..X.X..", ".X..X..", ".X.X.X.", "X..X..X", "X.X.X.X", ".X...X.", "..XXX.."],
    "ice":     ["...X...", "X..X..X", ".X.X.X.", "..XXX..", "XXX.XXX", "..XXX..", ".X.X.X.", "X..X..X", "...X..."],
    "thunder": ["....XX.", "...XX..", "..XX...", ".XXXXX.", "...XX..", "..XX...", ".XX....", ".X.....", "X......"],
    "wind":    [".XXXXX.", "X.....X", "X.XXX.X", "X.X.X.X", "X.X..X.", "X..XX..", ".X.....", "..XXXXX", "......."],
    "earth":   [".......", "...X...", "..X.X..", ".X...X.", ".X.X..X", "X.X.X.X", "X.....X", "XXXXXXX", "......."],
    "holy":    ["..XXX..", ".X...X.", ".X...X.", "..XXX..", "...X...", "XXXXXXX", "...X...", "...X...", "...X..."],
    "dark":    ["...X...", "..XXX..", ".X...X.", "X.XXX.X", ".X...X.", "..XXX..", "...X...", "..X.X..", ".X...X."],
    "poison":  ["...X...", "...X...", "..X.X..", ".X...X.", "X.....X", "X.X.X.X", "X..X..X", ".X.X.X.", "..XXX.."],
}


def rune_stone(cv, el):
    col = RUNE_COL[el]
    stone = mix("#5a5868", col, 0.16)
    m = cv.mask(); m.poly([(7, 8), (11, 3), (18, 3.5), (21.5, 8), (22, 21), (19, 25.5), (9, 26), (6, 21)]); cv.part(m, R("#%02x%02x%02x" % stone))
    s = R("#%02x%02x%02x" % stone)
    m = cv.mask(); m.poly([(9, 8), (12, 5.5), (17, 6), (19.5, 9), (19.5, 21), (17.5, 23.5), (10.5, 23.5), (8.5, 21)])  # หน้าแกะสลักบุ๋ม
    cv.part(m, [s[1], s[1], mix(s[1], s[2], 0.5) + (255,), s[2], s[2]], outline=False)
    for x, y in ((20, 13), (21, 17), (8, 19), (7, 15)):                       # ร่องหิน
        cv.dot(x, y, s[1])
    cv.dot(10, 5, s[4]); cv.dot(11, 4, s[4]); cv.dot(8, 8, s[3])
    g = GLYPH[el]
    x0, y0 = 11, 10
    pts = {(x0 + x, y0 + y) for y, row in enumerate(g) for x, ch in enumerate(row) if ch == "X"}
    px = cv.img.load()
    halo = rgb(col)
    for (x, y) in pts:                                                          # แสงซึมรอบร่องอักษร
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q in pts:
                continue
            c = px[q]
            if c[3]:
                px[q] = mix(c, halo, 0.45) + (255,)
    core = mix(col, (255, 255, 255), 0.45)
    for (x, y) in pts:
        cv.dot(x, y, core)
    cv.glow(col, 55, 1)
    for x, y in ((4, 5), (24, 4), (25, 18)):                                    # ประกายลอย
        cv.dot(x, y, rgb(col) + (230,))


# ================================================================ ไอคอนพลัง/หน้าต่าง (32)
def p_guild(cv):
    C = (16, 16)
    m = cv.mask(); quad(m, *C, -8, 14, 2.6, 2.2); m.poly([diag(*C, 14, -2.2), diag(*C, 17.5, 0), diag(*C, 14, 2.2)]); cv.part(m, R("#c8d0e8"))
    cv.line([diag(*C, -6, -0.8), diag(*C, 16, -0.6)], (244, 248, 255))
    m = cv.mask(); quad(m, *C, -10, -8.6, 4.2); cv.part(m, R("#f2c040"))
    m = cv.mask(); quad(m, *C, -14, -10, 1.2); cv.part(m, R("#7a3a2a"))
    px_, py_ = diag(*C, -15, 0); m = cv.mask(); m.ell(px_ - 2, py_ - 2, px_ + 2, py_ + 2); cv.part(m, R("#f2c040"))
    m = cv.mask(); m.poly([(6, 8), (26, 8), (26, 18), (16, 29), (6, 18)]); cv.part(m, R("#f2c040"))   # โล่ขอบทอง
    m = cv.mask(); m.poly([(8.5, 10.5), (23.5, 10.5), (23.5, 17.5), (16, 26), (8.5, 17.5)]); cv.part(m, R("#3a62d8"), outline=False)
    m = cv.mask(); m.poly([(10, 16), (16, 11), (22, 16)]); cv.part(m, R("#d83a3a"))          # หอกิลด์
    m = cv.mask(); m.rect(11.5, 16, 20.5, 22); cv.part(m, R("#f2e8cc"))
    m = cv.mask(); m.rect(15, 18.5, 17, 22); cv.part(m, R("#4a2a1c"), outline=False, flat=True)
    cv.dot(13, 18, (90, 140, 230)); cv.dot(19, 18, (90, 140, 230))
    cv.glow("#ffe27a", 60, 1)
    cv.sparkle(27, 4); cv.sparkle(4, 6, "#fff2b0")


def p_quest(cv):
    m = cv.mask(); m.rect(7, 6, 25, 25); cv.part(m, R("#f4dc98"))               # กระดาษ
    for y, x1 in ((10, 22), (13, 20), (16, 22), (19, 15)):
        cv.line([(10, y), (x1, y)], (170, 130, 70))
    for y in (3, 24):                                                            # ม้วนหัวท้าย
        m = cv.mask(); m.rect(5, y, 27, y + 4); cv.part(m, R("#c8903a"))
        m = cv.mask(); m.rect(3, y + 0.5, 5, y + 3.5); m.rect(27, y + 0.5, 29, y + 3.5); cv.part(m, R("#8a4a24"))
    m = cv.mask(); m.poly([(19, 24), (17, 31), (20, 29), (21, 25)]); m.poly([(24, 24), (26, 31), (23, 29), (22, 25)]); cv.part(m, R("#c02a3a"))  # ริบบิ้น
    m = cv.mask(); m.ell(16, 14, 27, 25); cv.part(m, R("#d0303a"))             # ตราครั่ง
    from art2_ui import star
    star(cv, 21.5, 19.5, 4.4, "#ffd84a", 0.45)
    cv.glow("#ffe080", 70, 1)
    cv.sparkle(4, 13); cv.sparkle(28, 11, "#fff2b0")


def p_city_era(cv):
    m = cv.mask(); m.rect(8, 9, 14, 27); cv.part(m, R("#c8c2d4"))              # หอคอย
    m = cv.mask(); m.poly([(6.5, 10), (11, 1), (15.5, 10)]); cv.part(m, R("#4a7ae0"))
    cv.dot(10, 13, (255, 220, 110)); cv.dot(12, 13, (255, 220, 110)); cv.dot(10, 18, (60, 50, 70)); cv.dot(12, 18, (60, 50, 70))
    for x0, x1, top in ((2, 8, 18), (14, 21, 16)):                               # บ้าน
        m = cv.mask(); m.rect(x0 + 1, top + 4, x1 - 1, 27); cv.part(m, R("#e8dcc0"))
        m = cv.mask(); m.poly([(x0, top + 5), ((x0 + x1) / 2, top - 1), (x1, top + 5)]); cv.part(m, R("#d04a3a"))
        cv.dot((x0 + x1) // 2, top + 7, (255, 220, 110))
    m = cv.mask(); m.rect(1, 27, 23, 29); cv.part(m, R("#6a8a4a"))
    m = cv.mask(); m.poly([(26, 1), (31, 8), (28, 8), (28, 25), (24, 25), (24, 8), (21, 8)]); cv.part(m, R("#ffcc3a"))   # ลูกศรทอง
    cv.line([(25, 9), (25, 23)], (255, 246, 190))
    cv.glow("#ffe27a", 60, 1)
    cv.sparkle(19, 5)


def realm(cv):
    m = cv.mask(); m.rect(8, 11, 24, 22); m.ell(8, 5, 24, 18); cv.part(m, R("#e8b438"))   # พนักทอง
    m = cv.mask(); m.rect(11, 12, 21, 21); m.ell(11, 8, 21, 16); cv.part(m, R("#b0203a"), outline=False)  # กำมะหยี่แดง
    m = cv.mask(); m.rect(4.5, 16, 8, 23); m.rect(24, 16, 27.5, 23); cv.part(m, R("#e8b438"))   # ที่วางแขน
    m = cv.mask(); m.rect(6, 21, 26, 24); cv.part(m, R("#b0203a"))             # เบาะ
    m = cv.mask(); m.rect(5, 24, 27, 26); cv.part(m, R("#e8b438"))
    m = cv.mask(); m.rect(6, 26, 9, 30); m.rect(23, 26, 26, 30); cv.part(m, R("#a87428"))
    crown(cv, 16, 6.5, 5.6, "#ffd24a", "#ff3a5a")                               # มงกุฎลอยเหนือบัลลังก์
    cv.dot(12, 7, R("#4a86ff")[3]); cv.dot(20, 7, R("#4a86ff")[3])
    cv.dot(16, 15, (255, 220, 120)); cv.dot(16, 14, (255, 200, 90)); cv.dot(15, 15, (255, 200, 90)); cv.dot(17, 15, (255, 200, 90)); cv.dot(16, 16, (255, 200, 90))
    cv.glow("#ffe27a", 60, 1)
    cv.sparkle(27, 4); cv.sparkle(4, 9, "#fff2b0")


POWERS = [("p_guild", p_guild), ("p_quest", p_quest), ("p_city_era", p_city_era), ("realm", realm)]


# ================================================================ build + preview
def build(write=True):
    icons, hands, runes, powers = [], [], [], []
    for iid, fn in CURSED:
        cv = Canvas(28, 28); fn(cv); icons.append(cv.img)
        if write: cv.save(os.path.join(ICON_DIR, "icon_%s.png" % iid))
        if iid in HAND:
            im = hand(iid); hands.append(im)
            if write: im.save(os.path.join(HAND_DIR, "w_%s.png" % iid))
    for el in RUNE_COL:
        cv = Canvas(28, 28); rune_stone(cv, el); runes.append(cv.img)
        if write: cv.save(os.path.join(NGD_DIR, "rune_%s.png" % el))
    for name, fn in POWERS:
        cv = Canvas(32, 32); fn(cv); powers.append(cv.img)
        if write: cv.save(os.path.join(NGD_DIR, name + ".png"))
    return icons, hands, runes, powers


def preview(icons, hands, runes, powers, out, sc=7):
    cell = 34 * sc
    ref = [Image.open(os.path.join(ICON_DIR, "icon_ngd_set_%s_weapon.png" % n)).convert("RGBA") for n in ("dark", "blood", "plague")]
    ref += [Image.open(os.path.join(NGD_DIR, n + ".png")).convert("RGBA") for n in ("p_relic", "p_starfall", "p_rift")]
    S = Image.new("RGBA", (8 * cell, 4 * cell + 90), (56, 66, 58, 255))

    def put(im, x, y, s=sc):
        S.alpha_composite(im.resize((im.width * s, im.height * s), Image.NEAREST), (x, y))
    for k, im in enumerate(icons): put(im, k * cell, 0)
    for k, im in enumerate(runes): put(im, k * cell, cell)
    for k, im in enumerate(powers): put(im, k * cell, 2 * cell)
    for k, im in enumerate(hands): put(im, 4 * cell + 20 + k * 8 * 12, 2 * cell, 12)
    for k, im in enumerate(ref): put(im, k * cell + (cell if k >= 3 else 0), 3 * cell)   # ของเดิมไว้เทียบ
    for k, im in enumerate(icons + runes + powers): put(im, 10 + k * 34, 4 * cell + 10, 1)   # ขนาดจริง
    for k, im in enumerate(hands): put(im, 10 + k * 14, 4 * cell + 55, 2)
    S.save(out)


if __name__ == "__main__":
    icons, hands, runes, powers = build(write="preview" not in sys.argv)
    out = os.path.join(os.environ.get("TEMP", "."), "cursed_runes_preview.png")
    preview(icons, hands, runes, powers, out)
    print("ok", len(icons), len(hands), len(runes), len(powers), out)
