# กระดานภารกิจกิลด์ (Guild Quest Board): ไอคอนประเภทภารกิจ + สถานะ + แท็บเมือง
# บันทึก: GameResources/ui/Icons/ngd/{q_hunt, q_bounty, q_escort, q_gather, q_explore, q_bandit, q_rift,
#         q_done, q_fail, q_open, tab_city_quest}.png
# ใช้: python art16_quests.py [preview]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art2_core import Canvas, hx, diag, sheet
from art2_gear import R, quad
import art2_ui as U

OUT = U.NGD
PREVIEW = r"C:\Users\HOYTUR~1\AppData\Local\Temp\claude\751f25bce76d9adc\15c84f81-ca42-4adf-bc65-d8dc96f7cee3\scratchpad\quests.png"

GOLD = "#f2c040"
PAPER = "#e8d4a0"
INK = (24, 18, 22, 255)


# ======================================================= ตัวช่วย
def blade(cv, C, L, w, ang=-45, steel="#c8d0dc", guard=GOLD, grip="#5a3420", gw=4.0, gl=5):
    """ดาบ/มีดสั้นแนวเฉียง: ใบ + การ์ด + ด้าม + ปุ่มท้าย"""
    m = cv.mask(); quad(m, *C, -gl, -0.5, 1.1, ang=ang); cv.part(m, R(grip))
    px, py = diag(*C, -gl - 1.2, 0, ang)
    m = cv.mask(); m.ell(px - 1.6, py - 1.6, px + 1.6, py + 1.6); cv.part(m, R(guard))
    m = cv.mask(); quad(m, *C, 0, L - 2, w, w * 0.85, ang=ang)
    m.poly([diag(*C, L - 2, -w * 0.85, ang), diag(*C, L + 1.5, 0, ang), diag(*C, L - 2, w * 0.85, ang)])
    rp = R(steel); cv.part(m, rp)
    cv.line([diag(*C, 1, 0, ang), diag(*C, L - 1, 0, ang)], rp[4][:3])
    m = cv.mask(); quad(m, *C, -1.2, 0.6, gw, ang=ang); cv.part(m, R(guard))


def slash(m, x0, y0, x1, y1, w, bend=1.2):
    """รอยกรงเล็บ: เส้นโค้งหัวท้ายแหลม"""
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
    px, py = -dy / L, dx / L
    mx, my = (x0 + x1) / 2 + px * bend, (y0 + y1) / 2 + py * bend
    q1 = (x0 * 0.7 + x1 * 0.3 + px * bend * 0.8, y0 * 0.7 + y1 * 0.3 + py * bend * 0.8)
    q3 = (x0 * 0.3 + x1 * 0.7 + px * bend * 0.8, y0 * 0.3 + y1 * 0.7 + py * bend * 0.8)
    m.poly([(x0, y0), (q1[0] + px * w * 0.8, q1[1] + py * w * 0.8), (mx + px * w, my + py * w),
            (q3[0] + px * w * 0.8, q3[1] + py * w * 0.8), (x1, y1),
            (q3[0] - px * w * 0.8, q3[1] - py * w * 0.8), (mx - px * w, my - py * w),
            (q1[0] - px * w * 0.8, q1[1] - py * w * 0.8)])


def glow_layer(cv, fn, color, strength=70, radius=1):
    """วาดลงชั้นแยกแล้วเรืองเฉพาะชั้นนั้น (ไฟ/ตะเกียง) ไม่ให้ทั้งไอคอนเรือง"""
    sub = Canvas(cv.w, cv.h); fn(sub); sub.glow(color, strength, radius)
    cv.img.alpha_composite(sub.img)


def seal_disc(m, cx, cy, r, n=18, inner=0.88):
    p = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner
        a = math.radians(-90 + i * 180 / n)
        p.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    m.poly(p)


def pin(cv, x, y, col):
    """หมุดหัวกลม 3x3 + ประกาย"""
    m = cv.mask(); m.ell(x - 1.6, y - 1.6, x + 1.6, y + 1.6); cv.part(m, R(col))
    cv.dot(x - 1 if x >= 1 else x, y - 1, (255, 240, 240, 255))


# ======================================================= ประเภทภารกิจ
def q_hunt(cv):
    # รอยกรงเล็บสัตว์ (ด้านหลัง) + ดาบทับด้านหน้า
    for off in (-4.5, 0, 4.5):
        o = off / math.sqrt(2)
        m = cv.mask(); slash(m, 4 - o, 4 + o, 24 - o, 24 + o, 1.4, bend=1.4); cv.part(m, R("#e0302e"))
    blade(cv, (8, 20), 15, 2.4, gw=4.8)


def q_bounty(cv):
    # กระดาษประกาศ (ขอบล่างขาด)
    m = cv.mask()
    m.poly([(3, 2), (22, 2), (22, 23), (20, 25), (18, 23), (15, 26), (12, 23), (9, 26), (6, 23), (3, 25)])
    cv.part(m, R(PAPER))
    # แถบหัวสีแดง "WANTED"
    m = cv.mask(); m.rect(5, 4, 20, 6); cv.part(m, R("#b0302a"), outline=False, flat=True)
    for x in range(6, 20, 2):
        cv.dot(x, 5, (240, 200, 170, 255))
    # หัวกะโหลก
    m = cv.mask(); m.ell(7, 8, 18, 17); m.rect(9.5, 14, 15.5, 19); cv.part(m, R("#f2ece0"))
    for x in (9, 14):
        m = cv.mask(); m.rect(x, 12, x + 2, 14); cv.part(m, R("#2a2028"), outline=False, flat=True)
    cv.dot(12, 15, (60, 50, 56, 255))
    for x in (11, 13):
        cv.dot(x, 18, (110, 100, 100, 255))
    # บรรทัดข้อความ
    cv.line([(6, 21), (14, 21)], (150, 120, 80))
    # ตะปูมุมบน
    cv.dot(4, 3, (90, 80, 90, 255)); cv.dot(21, 3, (90, 80, 90, 255))
    # เหรียญทองรางวัล
    m = cv.mask(); m.ell(16, 16, 27, 27); cv.part(m, R(GOLD))
    m = cv.mask(); m.ell(18.5, 18.5, 24.5, 24.5); m.cut_ell(19.5, 19.5, 23.5, 23.5); cv.part(m, R("#c89020"), outline=False, flat=True)
    cv.line([(21.5, 20), (21.5, 23)], R(GOLD)[0][:3])
    cv.dot(18, 18, (255, 250, 210, 255))


def q_escort(cv):
    # คานลาก
    cv.line([(0, 17), (3, 17)], R("#6a4426")[0][:3]); cv.line([(0, 16), (2, 16)], R("#6a4426")[2][:3])
    # ผ้าคลุมเกวียน (โค้ง)
    m = cv.mask(); m.ell(3, 3, 21, 27); m.cut_rect(0, 15, 28, 28); cv.part(m, R("#ece0c0"))
    for x in (8, 12, 16):
        cv.line([(x, 5 if x == 12 else 6), (x, 14)], (186, 168, 130))
    # ตัวเกวียนไม้
    m = cv.mask(); m.rect(2, 14, 22, 19); cv.part(m, R("#9a6236"))
    cv.line([(4, 16), (20, 16)], R("#9a6236")[1][:3])
    # ล้อ
    for x0 in (3, 13):
        m = cv.mask(); m.ell(x0, 17, x0 + 7, 24); m.cut_ell(x0 + 2, 19, x0 + 5, 22); cv.part(m, R("#6a4426"))
        cv.dot(x0 + 3, 20, R("#c8a060")[2]); cv.dot(x0 + 4, 21, R("#c8a060")[1])
    # โล่คุ้มกัน
    sh = [(16, 11), (26, 11), (26, 19), (21, 26), (16, 19)]
    m = cv.mask(); m.poly(sh); cv.part(m, R(GOLD))
    m = cv.mask(); m.poly([(17.5, 12.5), (24.5, 12.5), (24.5, 18.6), (21, 23.8), (17.5, 18.6)]); cv.part(m, R("#3a6ac8"), outline=False)
    m = cv.mask(); m.rect(20.5, 13.5, 21.5, 21.5); m.rect(18.5, 15.5, 23.5, 16.5); cv.part(m, R("#f2e8cc"), outline=False, flat=True)


def q_gather(cv):
    # หูหิ้วตะกร้า (ด้านหลัง)
    m = cv.mask(); m.ell(5, 4, 23, 24); m.cut_ell(7, 6, 21, 22); m.cut_rect(0, 13, 28, 28); cv.part(m, R("#a8743a"), outline=False)
    # สมุนไพร
    for pts, col in ((((5, 14), (3, 6), (8, 11)), "#4ab04a"), (((8, 15), (7, 3), (11, 12)), "#5ac85a"),
                     (((10, 15), (13, 5), (13, 14)), "#3a983e")):
        m = cv.mask(); m.poly(list(pts)); cv.part(m, R(col))
    cv.line([(7, 5), (9, 13)], R("#5ac85a")[4][:3])
    m = cv.mask(); m.ell(4, 6, 8, 9); cv.part(m, R("#e870b0"))  # ดอกเล็ก
    # ก้อนแร่ + ผลึก
    m = cv.mask(); m.poly([(13, 9), (17, 6), (22, 7), (24, 11), (23, 15), (14, 15)]); cv.part(m, R("#8a8a9e"))
    m = cv.mask(); m.poly([(17, 9), (19, 7.5), (20, 11), (18, 12)]); cv.part(m, R("#4ad8e8"), outline=False)
    cv.dot(21, 12, R("#4ad8e8")[3]); cv.dot(18, 9, (230, 255, 255, 255))
    # ตัวตะกร้าสาน
    m = cv.mask(); m.poly([(3, 14), (25, 14), (22, 26), (6, 26)]); cv.part(m, R("#c08a48"))
    bp = R("#c08a48")
    for y in (17, 20, 23):
        cv.line([(5, y), (23, y)], bp[1][:3])
    for y in range(16, 26):
        for x in range(6 + (y % 2) * 2, 23, 4):
            if 0 < x < 27 and cv.img.getpixel((x, y))[3] and cv.img.getpixel((x, y)) != bp[0]:
                cv.dot(x, y, bp[3] if y < 21 else bp[2])
    m = cv.mask(); m.rect(2, 13, 26, 15); cv.part(m, R("#a8743a"))


def q_explore(cv):
    # ภูเขาหิน
    m = cv.mask(); m.poly([(0, 27), (1, 15), (5, 7), (12, 2), (19, 3), (25, 9), (27, 16), (27, 27)]); cv.part(m, R("#86786a"))
    rk = R("#86786a")
    for pts in (((5, 10), (7, 13)), ((20, 6), (22, 9), (21, 11)), ((24, 15), (25, 19)), ((13, 4), (15, 6))):
        cv.line(list(pts), rk[1][:3])
    # ปากถ้ำ
    m = cv.mask(); m.ell(7, 9, 21, 25); m.rect(7, 17, 21, 27); cv.part(m, R("#2a2034"), flat=True)
    m = cv.mask(); m.ell(9.5, 12, 18.5, 24); m.rect(9.5, 18, 18.5, 27); cv.part(m, R("#120c18"), outline=False, flat=True)

    def lantern(c):  # ตะเกียงลึกในถ้ำ
        c.line([(14, 16), (14, 17)], (120, 100, 80))
        m = c.mask(); m.rect(12, 18, 16, 22); c.part(m, R("#ffd860"))
        c.dot(14, 19, (255, 255, 220, 255)); c.dot(14, 20, (255, 240, 170, 255))
        c.line([(12, 17), (16, 17)], (90, 70, 50)); c.line([(12, 23), (16, 23)], (90, 70, 50))
    glow_layer(cv, lantern, "#ffb040", 60, 2)
    # หญ้าโคนถ้ำ
    for x in (2, 4, 23, 25):
        cv.line([(x, 27), (x, 25)], (70, 140, 60)); cv.dot(x + 1, 26, (90, 170, 70, 255))
    # คบเพลิงปักข้างปากถ้ำ
    m = cv.mask(); m.rect(4, 17, 5, 27); cv.part(m, R("#6a4426"))
    m = cv.mask(); m.rect(3, 16, 6, 17); cv.part(m, R("#4a4a52"))

    def flame(c):
        m = c.mask(); m.poly([(4.5, 7), (7, 12), (7, 15), (2, 15), (2, 12), (3.5, 10)]); c.part(m, R("#ff7418"))
        m = c.mask(); m.poly([(4.5, 10), (6, 13), (5.5, 15), (3, 15), (3, 13)]); c.part(m, R("#ffe060"), outline=False, flat=True)
    glow_layer(cv, flame, "#ff9030", 70, 1)


def q_bandit(cv):
    # ฮู้ด
    m = cv.mask(); m.ell(6, 0, 22, 19); m.poly([(6, 11), (4, 21), (24, 21), (22, 11)]); cv.part(m, R("#4a3e4e"))
    # หน้า
    m = cv.mask(); m.ell(9, 4, 19, 17); cv.part(m, R("#e0a878"))
    # ผ้าปิดหน้าแดง + ปมผ้า
    m = cv.mask(); m.poly([(20, 11), (25, 9), (24, 13), (26, 15), (20, 14)]); cv.part(m, R("#c0302a"))
    m = cv.mask(); m.poly([(8, 11), (20, 11), (20, 15), (14, 20), (8, 15)]); cv.part(m, R("#c0302a"))
    mk = R("#c0302a")
    cv.line([(10, 14), (13, 16)], mk[1][:3]); cv.line([(18, 14), (15, 16)], mk[1][:3])
    # ตาเหี้ยม + คิ้ว
    cv.dot(10, 9, (255, 250, 235, 255)); cv.dot(11, 9, INK)
    cv.dot(16, 9, INK); cv.dot(17, 9, (255, 250, 235, 255))
    cv.line([(9, 7), (12, 8)], INK[:3]); cv.line([(19, 7), (16, 8)], INK[:3])
    # มีดสั้นไขว้ใต้คาง
    for ang in (-30, -150):
        blade(cv, (14, 22), 11, 1.8, ang=ang, steel="#c8d0dc", guard="#9a9aa8", grip="#4a2c1c", gw=3.0, gl=4)


def q_rift(cv):
    # รอยแตกของมิติ
    for pts in (((6, 8), (4, 6), (4, 4), (1, 2)), ((22, 7), (24, 5), (24, 3), (27, 1)),
                ((5, 20), (3, 21), (2, 24), (0, 25)), ((22, 21), (25, 22), (25, 25), (27, 27)),
                ((14, 4), (13, 1)), ((4, 14), (1, 13))):
        cv.line(list(pts), (236, 150, 255))
    # วงพอร์ทัล
    m = cv.mask(); m.ell(4, 4, 24, 24); cv.part(m, R("#5a2a90"))
    m = cv.mask(); m.ell(6.5, 6.5, 21.5, 21.5); cv.part(m, R("#8a40d8"), outline=False)
    # แขนเกลียว
    cx, cy = 14, 14
    for ph, col in ((0, (240, 190, 255)), (math.pi, (240, 190, 255)), (math.pi / 2, (60, 20, 100)), (math.pi * 1.5, (60, 20, 100))):
        pts = []
        for i in range(0, 26):
            t = i * 0.26
            r = 1.0 + t * 1.0
            if r > 8: break
            pts.append((cx + math.cos(t + ph) * r, cy + math.sin(t + ph) * r))
        cv.line(pts, col)
    m = cv.mask(); m.ell(12, 12, 16, 16); cv.part(m, R("#ffc8ff"), outline=False, flat=True)
    cv.dot(14, 14, (255, 255, 255, 255))
    cv.glow("#b05aff", 60, 1)
    cv.dot(3, 10, (255, 200, 255, 255)); cv.dot(25, 14, (255, 200, 255, 255)); cv.dot(18, 1, (220, 160, 255, 255))


# ======================================================= สถานะ
def q_done(cv):
    for pts in (((8, 19), (12, 20), (11, 27), (9, 25), (7, 27)), ((16, 20), (20, 19), (21, 27), (19, 25), (17, 27))):
        m = cv.mask(); m.poly(list(pts)); cv.part(m, R("#2a8040"))
    m = cv.mask(); seal_disc(m, 14, 12.5, 11.5); cv.part(m, R("#3aa04a"))
    m = cv.mask(); m.ell(5.5, 4, 22.5, 21); m.cut_ell(6.5, 5, 21.5, 20); cv.part(m, R("#2a8040"), outline=False, flat=True)
    m = cv.mask(); m.poly([(5, 12), (8, 9), (12, 13), (20, 4), (23, 7), (12, 19)]); cv.part(m, R(GOLD))


def q_fail(cv):
    zig = [(15, 0), (12, 6), (16, 11), (12, 16), (16, 21), (13, 28)]
    col = "#8a7c78"
    m = cv.mask(); seal_disc(m, 13.5, 14, 11.5); m.cut_poly(zig + [(28, 28), (28, 0)]); cv.part(m, R(col))
    m = cv.mask(); seal_disc(m, 14.5, 14.5, 11.5); m.cut_poly([(x + 1, y) for x, y in zig] + [(0, 28), (0, 0)]); cv.part(m, R(col))
    m = cv.mask(); m.ell(5, 5.5, 22.5, 23); m.cut_ell(6, 6.5, 21.5, 22); m.cut_poly([(x, y) for x, y in zig] + [(x + 2, y) for x, y in zig[::-1]])
    cv.part(m, R(col)[1:] + [R(col)[4]], outline=False, flat=True)
    m = cv.mask()
    quad(m, 14, 14, -9, 9, 2.2, ang=-45); quad(m, 14, 14, -9, 9, 2.2, ang=45)
    cv.part(m, R("#e83030"))


def q_open(cv):
    m = cv.mask(); m.poly([(5, 5), (23, 4), (24, 20), (19, 26), (6, 26)]); cv.part(m, R("#f2e6c4"))
    # มุมพับ
    m = cv.mask(); m.poly([(24, 20), (19, 21), (19, 26)]); cv.part(m, R("#c8b890"))
    for i, y in enumerate((11, 14, 17, 20)):
        cv.line([(8, y), (21 if i < 3 else 16, y - (1 if i < 2 else 0))], (150, 130, 100))
    # เงาหมุด + หมุดแดง
    cv.dot(16, 7, (180, 160, 120, 255)); cv.dot(16, 8, (180, 160, 120, 255))
    m = cv.mask(); m.ell(11, 1, 17, 7); cv.part(m, R("#e0302e"))
    cv.dot(13, 2, (255, 230, 220, 255))


def tab_city_quest(cv):
    wood = "#8a5a30"
    # เสา
    for x in (4, 21):
        m = cv.mask(); m.rect(x, 6, x + 2, 27); cv.part(m, R("#6a4426"))
    # หลังคา
    m = cv.mask(); m.poly([(1, 7), (14, 1), (26, 7), (26, 9), (1, 9)]); cv.part(m, R("#a8402a"))
    cv.line([(4, 7), (24, 7)], R("#a8402a")[1][:3])
    # กรอบกระดาน + แผ่นไม้ก๊อก
    m = cv.mask(); m.rect(2, 9, 25, 22); cv.part(m, R(wood))
    m = cv.mask(); m.rect(4, 11, 23, 20); cv.part(m, R("#c89a60"), outline=False)
    # ประกาศ
    for (x0, y0, x1, y1), pc, pn in (((5, 12, 10, 19), "#f2e8cc", "#e0302e"), ((11, 11, 16, 17), "#f8f0a8", "#3a6ac8"),
                                    ((17, 13, 22, 19), "#e8f0f8", "#3aa04a")):
        m = cv.mask(); m.rect(x0, y0, x1, y1); cv.part(m, R(pc))
        for y in range(y0 + 3, y1 - 0, 2):
            cv.line([(x0 + 1, y), (x1 - 1, y)], (150, 130, 100))
        cv.dot((x0 + x1) // 2, y0 + 1, R(pn)[2]); cv.dot((x0 + x1) // 2 + 1, y0 + 1, R(pn)[0])
    # ป้ายเล็กบนหลังคา (เครื่องหมาย !)
    cv.line([(14, 3), (14, 5)], (255, 220, 90)); cv.dot(14, 7, (255, 220, 90, 255))


ITEMS = [
    ("q_hunt", q_hunt), ("q_bounty", q_bounty), ("q_escort", q_escort), ("q_gather", q_gather),
    ("q_explore", q_explore), ("q_bandit", q_bandit), ("q_rift", q_rift), ("q_done", q_done),
    ("q_fail", q_fail), ("q_open", q_open), ("tab_city_quest", tab_city_quest),
]


def build(write=True):
    os.makedirs(OUT, exist_ok=True)
    imgs, names = [], []
    for name, fn in ITEMS:
        cv = Canvas(28, 28); fn(cv)
        imgs.append(cv.img); names.append(name)
        if write: cv.save(os.path.join(OUT, name + ".png"))
    return imgs, names


if __name__ == "__main__":
    imgs, names = build(write="preview" not in sys.argv)
    sheet(imgs, PREVIEW, scale=4, cols=6)
    print("ok", len(imgs), PREVIEW)
    print(" ".join(names))
