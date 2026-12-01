# สงครามสำนัก (Sect War): ไอคอนสงคราม / ล้อมสำนัก / สงบศึก / ชัยชนะ + หมุดแผนที่
# บันทึก: GameResources/ui/Icons/ngd/{sect_war, sect_siege, sect_peace, sect_victory, war_marker}.png
# ใช้: python art18_sectwar.py [preview]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art2_core import Canvas, hx, diag, sheet
from art2_gear import R, quad
import art2_ui as U

OUT = U.NGD
PREVIEW = r"C:\Users\HOYTUR~1\AppData\Local\Temp\claude\751f25bce76d9adc\15c84f81-ca42-4adf-bc65-d8dc96f7cee3\scratchpad\sectwar_icons.png"

GOLD = "#f2c040"
INK = (24, 18, 22, 255)


# ======================================================= ตัวช่วย
def blade(cv, C, L, w, ang=-45, steel="#c8d0dc", guard=GOLD, grip="#5a3420", gw=4.0, gl=5):
    """ดาบแนวเฉียง: ใบ + การ์ด + ด้าม + ปุ่มท้าย (เหมือน art16)"""
    m = cv.mask(); quad(m, *C, -gl, -0.5, 1.1, ang=ang); cv.part(m, R(grip))
    px, py = diag(*C, -gl - 1.2, 0, ang)
    m = cv.mask(); m.ell(px - 1.6, py - 1.6, px + 1.6, py + 1.6); cv.part(m, R(guard))
    m = cv.mask(); quad(m, *C, 0, L - 2, w, w * 0.85, ang=ang)
    m.poly([diag(*C, L - 2, -w * 0.85, ang), diag(*C, L + 1.5, 0, ang), diag(*C, L - 2, w * 0.85, ang)])
    rp = R(steel); cv.part(m, rp)
    cv.line([diag(*C, 1, 0, ang), diag(*C, L - 1, 0, ang)], rp[4][:3])
    m = cv.mask(); quad(m, *C, -1.2, 0.6, gw, ang=ang); cv.part(m, R(guard))


def glow_layer(cv, fn, color, strength=70, radius=1):
    sub = Canvas(cv.w, cv.h); fn(sub); sub.glow(color, strength, radius)
    cv.img.alpha_composite(sub.img)


def star_pts(cx, cy, r, inner=0.45, n=5, rot=-90):
    p = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner
        a = math.radians(rot + i * 180 / n)
        p.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return p


def spark(c, x, y, col=(255, 240, 150)):
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        c.dot(x + dx, y + dy, (255, 255, 230, 255) if (dx, dy) == (0, 0) else col + (255,))


def pole(cv, x, y0, y1, col="#7a4a26"):
    m = cv.mask(); m.rect(x, y0, x + 1, y1); cv.part(m, R(col))


def flame_part(c, pts_out, pts_in):
    m = c.mask(); m.poly(pts_out); c.part(m, R("#ff6a18"))
    m = c.mask(); m.poly(pts_in); c.part(m, R("#ffe060"), outline=False, flat=True)


# ======================================================= ไอคอน
def sect_war(cv):
    # ธงซ้าย (ทอง/ขาว) ปลิวเข้าหากลาง
    pole(cv, 1, 1, 27)
    m = cv.mask(); m.poly([(3, 2), (13, 3), (11, 7), (13, 11), (3, 12)]); cv.part(m, R(GOLD))
    m = cv.mask(); m.rect(4, 6, 9, 7); cv.part(m, R("#f4f0e4"), outline=False, flat=True)
    cv.dot(1, 0, R(GOLD)[3]); cv.dot(2, 0, R(GOLD)[2])
    # ธงขวา (แดงเข้ม/ม่วง)
    pole(cv, 25, 1, 27, "#4a3048")
    m = cv.mask(); m.poly([(24, 2), (14, 3), (16, 7), (14, 11), (24, 12)]); cv.part(m, R("#a01e3a"))
    m = cv.mask(); m.rect(18, 6, 23, 7); cv.part(m, R("#6a2a8a"), outline=False, flat=True)
    cv.dot(26, 0, R("#8a50b0")[3]); cv.dot(25, 0, R("#8a50b0")[2])
    # ดาบไขว้
    blade(cv, (6, 24), 17, 2.0, ang=-45, gw=4.2)
    blade(cv, (21, 24), 17, 2.0, ang=-135, steel="#d0c8dc", guard="#b05ad0", grip="#3a2030", gw=4.2)

    def sparks(c):
        spark(c, 13, 13); spark(c, 9, 15, (255, 200, 90)); spark(c, 18, 15, (255, 200, 90))
        c.dot(11, 11, (255, 230, 120, 255)); c.dot(16, 11, (255, 230, 120, 255)); c.dot(13, 9, (255, 250, 200, 255))
    glow_layer(cv, sparks, "#ffb030", 60, 1)


def sect_siege(cv):
    # ผนังหอใหญ่ + เสาแดง + ประตู
    m = cv.mask(); m.rect(6, 17, 21, 26); cv.part(m, R("#b8443a"))
    for x in (6, 20):
        m = cv.mask(); m.rect(x, 17, x + 1, 26); cv.part(m, R("#7a2a26"))
    m = cv.mask(); m.rect(11, 20, 16, 26); cv.part(m, R("#3a2420"), flat=True)
    cv.line([(13.5, 21), (13.5, 26)], (90, 60, 50))
    # ฐานหิน
    m = cv.mask(); m.rect(3, 25, 24, 27); cv.part(m, R("#8a8a96"))
    # หลังคาชั้นล่าง (ชายคางอน)
    m = cv.mask(); m.poly([(0, 14), (3, 18), (24, 18), (27, 14), (22, 15), (19, 11), (8, 11), (5, 15)]); cv.part(m, R("#3a5a8a"))
    cv.line([(4, 16), (23, 16)], R("#3a5a8a")[1][:3])
    # ชั้นบน
    m = cv.mask(); m.rect(9, 9, 18, 12); cv.part(m, R("#b8443a"))
    m = cv.mask(); m.poly([(4, 6), (7, 10), (20, 10), (23, 6), (19, 7), (16, 4), (11, 4), (8, 7)]); cv.part(m, R("#3a5a8a"))
    m = cv.mask(); m.rect(13, 1, 14, 4); cv.part(m, R(GOLD))
    # ลูกศรปักหลังคา

    def flames(c):
        flame_part(c, [(3, 8), (6, 11), (7, 15), (1, 15), (1, 11)], [(3, 11), (5, 13), (5, 15), (2, 15)])
        flame_part(c, [(21, 9), (25, 12), (25, 15), (18, 15), (19, 12)], [(21, 12), (23, 13), (23, 15), (19, 15)])
        flame_part(c, [(11, 2), (13, 5), (13, 9), (9, 9), (9, 5)], [(11, 5), (12, 7), (12, 9), (10, 9)])
    glow_layer(cv, flames, "#ff8a20", 60, 1)
    cv.dot(16, 3, (255, 200, 90, 255)); cv.dot(7, 5, (255, 170, 60, 255))
    # ลูกศรปักหลังคา (วาดทับไฟให้เห็นชัด)
    m = cv.mask(); quad(m, 17, 9, 0, 10, 0.8, ang=-50); cv.part(m, R("#a06a34"))
    m = cv.mask(); quad(m, 17, 9, 7, 11, 1.8, 0.6, ang=-50); cv.part(m, R("#e83a30"))


def sect_peace(cv):
    # ธงขาวด้านหลัง
    pole(cv, 5, 1, 27)
    m = cv.mask(); m.ell(4.5, 0, 7.5, 3); cv.part(m, R(GOLD))
    m = cv.mask(); m.poly([(7, 2), (16, 1), (25, 3), (25, 12), (16, 10), (7, 12)]); cv.part(m, R("#f2f2f8"))
    cv.line([(9, 6), (15, 5)], (200, 200, 216)); cv.line([(17, 6), (23, 7)], (200, 200, 216))
    # แขนเสื้อซ้าย (ฟ้า) และขวา (แดง)
    m = cv.mask(); m.poly([(0, 27), (0, 20), (8, 15), (11, 21), (4, 27)]); cv.part(m, R("#3a6ac8"))
    m = cv.mask(); m.poly([(27, 27), (27, 20), (19, 15), (16, 21), (23, 27)]); cv.part(m, R("#b83a3a"))
    # ข้อมือ/ขอบแขนเสื้อ
    m = cv.mask(); m.poly([(7, 15), (10, 14), (12, 21), (9, 23)]); cv.part(m, R("#f2e8cc"))
    m = cv.mask(); m.poly([(20, 15), (17, 14), (15, 21), (18, 23)]); cv.part(m, R("#e8c060"))
    # มือซ้าย (ล่าง) + มือขวากำทับจากขวา
    sl, sr = R("#f0bc8c"), R("#d8986a")
    m = cv.mask(); m.ell(9, 15, 18, 23); cv.part(m, sl)
    m = cv.mask(); m.poly([(19, 15), (12, 14), (9.5, 17), (10, 21), (13, 21), (19, 21)]); cv.part(m, sr)
    for x in (12, 14, 16):
        cv.line([(x, 16), (x, 20)], sr[0][:3])
    # นิ้วโป้งมือซ้ายพาดด้านบน
    m = cv.mask(); m.poly([(10, 15), (15, 12), (17, 13), (13, 17)]); cv.part(m, sl)
    cv.dot(14, 13, sl[4])


def sect_victory(cv):
    # ช่อลอเรลโค้งล้อมด้านล่าง
    leaf = "#4aa040"
    for side in (-1, 1):
        cx, cy, rr = 14, 14, 11.5
        cv.line([(cx + side * math.cos(math.radians(a)) * rr, cy + math.sin(math.radians(a)) * rr)
                 for a in range(5, 100, 8)], R("#2a6a2a")[1][:3])
        for a in (15, 38, 61, 84):
            ra = math.radians(a)
            x, y = cx + side * math.cos(ra) * rr, cy + math.sin(ra) * rr
            m = cv.mask(); m.ell(x - 2.2, y - 1.4, x + 2.2, y + 1.4); cv.part(m, R(leaf))
    # เสาธง + ยอด
    pole(cv, 13, 2, 27)
    m = cv.mask(); m.poly([(13.5, -1), (16, 2), (13.5, 4), (11, 2)]); cv.part(m, R(GOLD))
    # คานขวาง
    m = cv.mask(); m.rect(6, 4, 21, 5); cv.part(m, R("#7a4a26"))
    # ผืนธงทอง หางนกนางแอ่น
    m = cv.mask(); m.poly([(7, 6), (20, 6), (20, 21), (13.5, 17), (7, 21)]); cv.part(m, R(GOLD))
    m = cv.mask(); m.rect(8, 7, 19, 8); cv.part(m, R("#c03030"), outline=False, flat=True)
    # ดาว
    m = cv.mask(); m.poly(star_pts(13.5, 12.5, 5.2, 0.45)); cv.part(m, R("#c03030"))
    cv.dot(13, 10, (255, 200, 190, 255))
    cv.sparkle(23, 3, "#fff6c0"); cv.sparkle(4, 8, "#fff6c0")


def war_marker(cv):
    # ขอบดำหนา + โล่กลมแดง
    m = cv.mask(); m.ell(0, 0, 27, 27); cv.part(m, [INK] * 5, flat=True)
    m = cv.mask(); m.ell(1.5, 1.5, 25.5, 25.5); cv.part(m, R("#d42a2a"))
    m = cv.mask(); m.ell(4, 4, 23, 23); m.cut_ell(5, 5, 22, 22); cv.part(m, R("#a01818"), outline=False, flat=True)
    # ดาบไขว้ขาวหนา
    blade(cv, (8, 20), 14, 1.9, ang=-45, steel="#f4f6fa", guard=GOLD, grip="#3a2416", gw=3.4, gl=3)
    blade(cv, (19, 20), 14, 1.9, ang=-135, steel="#f4f6fa", guard=GOLD, grip="#3a2416", gw=3.4, gl=3)


ITEMS = [
    ("sect_war", sect_war), ("sect_siege", sect_siege), ("sect_peace", sect_peace),
    ("sect_victory", sect_victory), ("war_marker", war_marker),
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
    sheet(imgs, PREVIEW, scale=4, cols=5)
    print("ok", len(imgs), PREVIEW)
    print(" ".join(names))
