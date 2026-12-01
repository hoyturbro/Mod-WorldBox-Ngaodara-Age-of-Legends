# ระบบสัตว์เลี้ยง/อัญเชิญ (Companion): หมาป่า หมี วิญญาณไฟ โครงกระดูก มังกร + ไอคอนระบบ
# บันทึก: GameResources/ui/Icons/ngd/{pet_wolf, pet_bear, pet_spirit, pet_skeleton, pet_dragon, companion, pet_dismiss}.png
# ใช้: python art15_companions.py [preview]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art2_core import Canvas, hx, sheet
from art2_gear import R
import art2_ui as U

OUT = U.NGD
PREVIEW = r"C:\Users\HOYTUR~1\AppData\Local\Temp\claude\751f25bce76d9adc\15c84f81-ca42-4adf-bc65-d8dc96f7cee3\scratchpad\companions.png"

GOLD = "#f2c040"
BONE = "#e8e0c8"
INK = (24, 18, 22, 255)


def eye(cv, x, y, iris, hi=(255, 255, 240, 255)):
    """ตา 2x2: ม่านตา + รูม่านตาดำ + จุดประกาย"""
    rp = R(iris)
    cv.dot(x, y, hi); cv.dot(x + 1, y, rp[3])
    cv.dot(x, y + 1, rp[2]); cv.dot(x + 1, y + 1, INK)


def paw(cv, cx, cy, s, col, outline=True):
    """รอยเท้า: แผ่นฝ่าเท้า + นิ้ว 4 นิ้ว (s ~ ครึ่งความกว้าง)"""
    k = s / 7.0
    m = cv.mask()
    m.ell(cx - 4.2 * k, cy - 0.5 * k, cx + 4.2 * k, cy + 6.0 * k)
    m.ell(cx - 5.5 * k, cy + 1.5 * k, cx - 1.0 * k, cy + 5.5 * k)
    m.ell(cx + 1.0 * k, cy + 1.5 * k, cx + 5.5 * k, cy + 5.5 * k)
    cv.part(m, R(col), outline=outline)
    for (tx, ty) in ((-6.0, -3.6), (-2.4, -6.4), (2.4, -6.4), (6.0, -3.6)):
        m = cv.mask(); m.ell(cx + tx * k - 1.75 * k, cy + ty * k - 2.1 * k, cx + tx * k + 1.75 * k, cy + ty * k + 2.1 * k)
        cv.part(m, R(col), outline=outline)


# ======================================================= สัตว์เลี้ยง
def pet_wolf(cv):
    G = "#9aa2ac"
    # อก/คอ
    m = cv.mask(); m.poly([(5, 27), (8, 17), (20, 17), (23, 27)]); cv.part(m, R(G))
    m = cv.mask(); m.poly([(10, 27), (12, 21), (16, 21), (18, 27)]); cv.part(m, R("#d8dce2"), outline=False)
    # ปลอกคอแดง + ป้ายทอง
    m = cv.mask(); m.poly([(6, 19), (22, 19), (22, 22), (14, 23.5), (6, 22)]); cv.part(m, R("#d02a30"))
    m = cv.mask(); m.ell(12, 22, 16, 26); cv.part(m, R(GOLD))
    cv.dot(13, 23, (255, 250, 210, 255))
    # หู
    for pts in (((5, 0), (11, 6), (6, 10)), ((23, 0), (17, 6), (22, 10))):
        m = cv.mask(); m.poly(list(pts)); cv.part(m, R(G))
    for pts in (((6.5, 3), (9, 6.5), (7, 8)), ((21.5, 3), (19, 6.5), (21, 8))):
        m = cv.mask(); m.poly(list(pts)); cv.part(m, R("#5a4a58"), outline=False, flat=True)
    # หัว + ขนแก้ม
    m = cv.mask(); m.ell(6, 4, 22, 17)
    m.poly([(6, 10), (2, 13), (6, 14), (3, 17), (8, 18), (14, 22), (20, 18), (25, 17), (22, 14), (26, 13), (22, 10)])
    cv.part(m, R(G))
    for pts in (((7, 12), (10, 14), (8, 16)), ((21, 12), (18, 14), (20, 16))):
        m = cv.mask(); m.poly(list(pts)); cv.part(m, R("#d8dce2"), outline=False, flat=True)
    # หน้าผากขาว + ปาก
    m = cv.mask(); m.poly([(14, 6), (16, 11), (12, 11)]); cv.part(m, R("#d8dce2"), outline=False, flat=True)
    m = cv.mask(); m.ell(10, 11, 18, 21); cv.part(m, R("#e4e6ea"))
    # จมูก + ปาก
    m = cv.mask(); m.poly([(11.5, 12.5), (16.5, 12.5), (14, 15.5)]); cv.part(m, R("#2a2430"))
    cv.dot(13, 13, (140, 140, 160, 255))
    cv.line([(14, 16), (14, 17)], R("#7a7e88")[0][:3])
    cv.line([(12, 18), (13, 17), (15, 17), (16, 18)], R("#7a7e88")[0][:3])
    # ตาอำพัน + คิ้วเข้ม
    eye(cv, 9, 10, "#f0a020"); eye(cv, 17, 10, "#f0a020")
    cv.line([(8, 9), (10, 9)], R(G)[0][:3]); cv.line([(18, 9), (20, 9)], R(G)[0][:3])


def pet_bear(cv):
    B = "#8a5630"
    m = cv.mask(); m.poly([(4, 27), (6, 18), (22, 18), (24, 27)]); cv.part(m, R(B))
    # ปลอกคอหนังเขียว + หมุดทอง
    m = cv.mask(); m.poly([(5, 20), (23, 20), (23, 24), (14, 25), (5, 24)]); cv.part(m, R("#3a8a4a"))
    for x in (8, 20):
        cv.dot(x, 22, hx(GOLD) + (255,))
    m = cv.mask(); m.rect(12, 21, 16, 25); m.cut_rect(13, 22, 15, 24); cv.part(m, R(GOLD), outline=False)
    # หูกลม
    for (x0, y0) in ((3, 2), (18, 2)):
        m = cv.mask(); m.ell(x0, y0, x0 + 7, y0 + 7); cv.part(m, R(B))
        m = cv.mask(); m.ell(x0 + 2, y0 + 2, x0 + 5, y0 + 5); cv.part(m, R("#c88a60"), outline=False, flat=True)
    # หัวกลมใหญ่
    m = cv.mask(); m.ell(3, 4, 25, 22); cv.part(m, R(B))
    # ปากสีน้ำตาลอ่อน
    m = cv.mask(); m.ell(8.5, 12, 19.5, 21); cv.part(m, R("#d6a878"))
    m = cv.mask(); m.ell(11, 12, 17, 16.5); cv.part(m, R("#241a1c"))
    cv.dot(12, 13, (150, 130, 140, 255))
    cv.line([(14, 16), (14, 18)], R("#8a5630")[0][:3])
    cv.line([(12, 19), (13, 18), (15, 18), (16, 19)], R("#8a5630")[0][:3])
    # ตาเล็กดำ
    for x in (8, 18):
        cv.dot(x, 10, INK); cv.dot(x + 1, 10, INK); cv.dot(x, 11, INK); cv.dot(x + 1, 11, INK)
        cv.dot(x, 10, (255, 255, 240, 255))


def pet_spirit(cv):
    # เปลวไฟชั้นนอก (ปลายพลิ้วขึ้น)
    m = cv.mask()
    m.ell(5, 11, 23, 27)
    m.poly([(5, 18), (6, 9), (9, 13), (10, 4), (14, 11), (17, 1), (19, 11), (23, 6), (23, 18)])
    cv.part(m, R("#ff7418"))
    # ชั้นกลาง
    m = cv.mask(); m.ell(7.5, 13, 20.5, 25.5); m.poly([(8, 18), (10, 9), (13, 14), (17, 5), (18, 14), (21, 11), (20.5, 18)])
    cv.part(m, R("#ffc030"), outline=False)
    # แกนกลางสว่าง
    m = cv.mask(); m.ell(10, 17, 18, 25); cv.part(m, R("#fff4b0"), outline=False, flat=True)
    # ตาโต + ปากยิ้ม
    for x in (10, 16):
        m = cv.mask(); m.ell(x, 15, x + 2.6, 19.4); cv.part(m, R("#3a1408"), outline=False, flat=True)
        cv.dot(x + 1, 16, (255, 255, 255, 255))
    cv.line([(12, 21), (13, 22), (15, 22), (16, 21)], (150, 50, 10))
    cv.dot(9, 20, (255, 130, 110, 255)); cv.dot(19, 20, (255, 130, 110, 255))
    cv.glow("#ff8a20", 70, 1)
    for (x, y) in ((3, 6), (25, 3), (25, 22)):
        cv.dot(x, y, (255, 200, 80, 255))
    cv.dot(2, 15, (255, 150, 60, 255))


def pet_skeleton(cv):
    IRON = "#7c848e"
    # กะโหลก
    m = cv.mask(); m.ell(5, 3, 23, 20); m.rect(8, 15, 20, 22); cv.part(m, R(BONE))
    # กราม + ฟัน
    m = cv.mask(); m.poly([(8, 20), (20, 20), (19, 25), (16, 26), (12, 26), (9, 25)]); cv.part(m, R(BONE))
    for x in (11, 13, 15, 17):
        cv.line([(x, 20), (x, 23)], R(BONE)[0][:3])
    cv.line([(9, 21), (19, 21)], R(BONE)[0][:3])
    # หมวกเหล็กครึ่งหัว (นักรบ) + หมุด + ขอบ
    m = cv.mask(); m.ell(4, 1, 24, 19); m.cut_rect(0, 9, 28, 28); m.rect(3, 8, 25, 10); cv.part(m, R(IRON))
    for x in (6, 14, 22):
        cv.dot(x, 9, R(IRON)[4])
    m = cv.mask(); m.poly([(13, 1), (15, 1), (15, 8), (13, 8)]); cv.part(m, R("#a04030"))
    # เบ้าตาเรืองเขียว
    for x0 in (7, 15):
        m = cv.mask(); m.ell(x0, 11, x0 + 6, 16.5); cv.part(m, R("#1a1a1e"), outline=False, flat=True)
        cv.dot(x0 + 2, 13, (120, 255, 120, 255)); cv.dot(x0 + 3, 13, (210, 255, 200, 255))
        cv.dot(x0 + 2, 14, (60, 200, 80, 255)); cv.dot(x0 + 3, 14, (120, 255, 120, 255))
    # จมูก
    m = cv.mask(); m.poly([(12.5, 17), (15.5, 17), (14, 19.5)]); cv.part(m, R("#1a1a1e"), outline=False, flat=True)
    # รอยร้าว
    cv.line([(20, 11), (21, 13), (20, 15)], R(BONE)[1][:3])
    cv.glow("#40e060", 60, 1)
    for (x, y) in ((3, 14), (25, 13), (5, 25)):
        cv.dot(x, y, (120, 255, 140, 255))


def pet_dragon(cv):
    GR = "#3aa04a"
    # คอ
    m = cv.mask(); m.poly([(2, 27), (4, 17), (10, 13), (15, 18), (13, 27)]); cv.part(m, R(GR))
    m = cv.mask(); m.poly([(9, 27), (12, 18), (14, 19), (13, 27)]); cv.part(m, R("#e8c050"), outline=False)
    for y in (21, 24):
        cv.line([(10, y), (13, y)], R("#e8c050")[1][:3])
    # หนามหลังคอ
    for (x, y) in ((3, 19), (2, 23)):
        m = cv.mask(); m.poly([(x + 1, y - 2), (x - 2, y), (x + 1, y + 2)]); cv.part(m, R(GOLD))
    # เขาทอง (คู่หลังก่อน)
    m = cv.mask(); m.poly([(4, 12), (7, 9), (1, 5), (0, 7)]); cv.part(m, R("#c89830"))
    m = cv.mask(); m.poly([(7, 8), (12, 6), (5, 0), (2, 0), (4, 2)]); cv.part(m, R(GOLD))
    for (x, y) in ((14, 5), (17, 6)):
        m = cv.mask(); m.poly([(x - 1, y + 2), (x + 1, y - 2), (x + 2, y + 2)]); cv.part(m, R(GOLD))
    # กรามล่าง
    m = cv.mask(); m.poly([(11, 17), (20, 17), (23, 19), (20, 21), (13, 21)]); cv.part(m, R("#d8b048"))
    # หัว
    m = cv.mask(); m.poly([(4, 13), (7, 7), (14, 5), (19, 8), (23, 10), (25, 13), (24, 17), (19, 17), (12, 19), (6, 18)])
    cv.part(m, R(GR))
    # เขี้ยว
    for x in (18, 21):
        m = cv.mask(); m.poly([(x, 17), (x + 2, 17), (x + 1, 19.5)]); cv.part(m, R("#f4f0e0"), outline=False)
    # คิ้ว + ตาทอง
    cv.line([(13, 8), (19, 9)], R(GR)[0][:3])
    cv.dot(15, 10, (255, 230, 90, 255)); cv.dot(16, 10, (255, 200, 40, 255)); cv.dot(17, 10, INK)
    cv.dot(15, 11, (230, 160, 30, 255)); cv.dot(16, 11, INK)
    # รูจมูก + เกล็ด
    cv.dot(23, 12, INK)
    for (x, y) in ((8, 13), (10, 15), (6, 15), (11, 12)):
        cv.dot(x, y, R(GR)[1])
    # ครีบแก้มทอง
    m = cv.mask(); m.poly([(6, 14), (10, 16), (3, 18)]); cv.part(m, R(GOLD))
    cv.glow("#ffd24a", 55, 1)
    cv.sparkle(22, 4, "#fff6c0"); cv.dot(26, 24, (255, 230, 120, 255))


# ======================================================= ไอคอนระบบ
def ic_companion(cv):
    U.heart(cv, 14, 12, 12, "#e8405a")
    paw(cv, 14, 14, 6.0, "#fff0f2")
    cv.sparkle(23, 5)


def ic_dismiss(cv):
    paw(cv, 11, 12, 7.5, "#c89868")
    m = cv.mask(); m.poly([(27, 21), (22, 15.5), (22, 18.5), (15, 18.5), (15, 23.5), (22, 23.5), (22, 26.5)])
    cv.part(m, R("#e05040"))


ITEMS = [
    ("pet_wolf", pet_wolf), ("pet_bear", pet_bear), ("pet_spirit", pet_spirit), ("pet_skeleton", pet_skeleton),
    ("pet_dragon", pet_dragon), ("companion", ic_companion), ("pet_dismiss", ic_dismiss),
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
    sheet(imgs, PREVIEW, scale=4, cols=7)
    print("ok", len(imgs), PREVIEW)
    print(" ".join(names))
