# ชีวประวัติ (Biography): แท็บหน้าต่างตัวละคร + ไอคอนหัวข้อ "เส้นทางชีวิต" + "กำเนิด"
# บันทึก: GameResources/ui/Icons/ngd/{tab_bio, bio_timeline, bio_birth}.png
# ใช้: python art17_bio.py [preview]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art2_core import Canvas, diag, sheet
from art2_gear import R, quad
import art2_ui as U

OUT = U.NGD
PREVIEW = r"C:\Users\HOYTUR~1\AppData\Local\Temp\claude\751f25bce76d9adc\15c84f81-ca42-4adf-bc65-d8dc96f7cee3\scratchpad\bio_icons.png"

GOLD = "#f2c040"
PAPER = "#f0e2b8"
LEATHER = "#8a4a2a"
INKL = (120, 96, 72)


def glow_layer(cv, fn, color, strength=70, radius=1):
    """วาดลงชั้นแยกแล้วเรืองเฉพาะชั้นนั้น"""
    sub = Canvas(cv.w, cv.h); fn(sub); sub.glow(color, strength, radius)
    cv.img.alpha_composite(sub.img)


def quill(cv, tip, L, ang):
    """ขนนกเขียนหนังสือ: ปลายปากกา tip ชี้ลง แกนตาม ang"""
    m = cv.mask()
    m.poly([diag(*tip, 3, 0, ang), diag(*tip, 6, -2.2, ang), diag(*tip, L - 2, -2.6, ang),
            diag(*tip, L, 0, ang), diag(*tip, L - 3, 1.8, ang), diag(*tip, 6, 1.6, ang)])
    fp = R("#f4f0f4"); cv.part(m, fp)
    cv.line([diag(*tip, 1, 0, ang), diag(*tip, L - 1, 0, ang)], R("#a89cb0")[1][:3])
    # ปลายปากกาจุ่มหมึก
    m = cv.mask(); quad(m, *tip, 0, 3.5, 0.9, 0.9, ang=ang); cv.part(m, R("#3a3048"), outline=False, flat=True)
    cv.dot(round(tip[0]), round(tip[1]), (24, 18, 30, 255))


# ======================================================= แท็บ
def tab_bio(cv):
    # ปกหนังด้านหลัง (กว้างกว่าหน้ากระดาษ)
    m = cv.mask(); m.poly([(1, 7), (13.5, 9), (26, 7), (26, 24), (13.5, 26), (1, 24)]); cv.part(m, R(LEATHER))
    # หน้ากระดาษซ้าย/ขวา
    m = cv.mask(); m.poly([(3, 5), (8, 5), (13, 7), (13, 23), (8, 21), (3, 21)]); cv.part(m, R(PAPER))
    m = cv.mask(); m.poly([(14, 7), (19, 5), (24, 5), (24, 21), (19, 21), (14, 23)]); cv.part(m, R(PAPER))
    # ร่องสันหนังสือ
    cv.line([(13, 8), (13, 23)], R(PAPER)[1][:3]); cv.line([(14, 8), (14, 23)], R(PAPER)[1][:3])
    # มุมปกทองเหลือง
    for x, y in ((1, 23), (26, 23)):
        cv.dot(x, y, R(GOLD)[2]); cv.dot(x, y - 1, R(GOLD)[3])
    # ภาพเหมือนบนหน้าซ้าย: กรอบวงรี + เงาคน
    m = cv.mask(); m.ell(4.5, 7.5, 11.5, 18.5); cv.part(m, R("#c8a870"), outline=False, flat=True)
    m = cv.mask(); m.ell(5.5, 8.5, 10.5, 17.5); cv.part(m, R("#e8d8a8"), outline=False, flat=True)
    m = cv.mask(); m.ell(6.5, 10, 9.5, 13); m.ell(5.5, 13.5, 10.5, 19); m.cut_rect(0, 17.5, 28, 28)
    m.cut_poly([(0, 0), (28, 0), (28, 8), (0, 8)])
    cv.part(m, R("#4a3a52"), outline=False, flat=True)
    # เส้นข้อความใต้ภาพ
    cv.line([(5, 20), (11, 20)], INKL)
    # ข้อความหน้าขวา
    for y, x1 in ((9, 22), (11, 21), (13, 22), (15, 19)):
        cv.line([(16, y), (x1, y)], INKL)
    # ริบบิ้นที่คั่น
    m = cv.mask(); m.poly([(19, 21), (21, 21), (21, 27), (20, 25.5), (19, 27)]); cv.part(m, R("#c0302a"), outline=False)
    # ขนนก
    quill(cv, (17, 19), 12, -62)


# ======================================================= หัวข้อ
def bio_timeline(cv):
    # ตัวม้วน
    m = cv.mask(); m.rect(5, 4, 18, 23); cv.part(m, R(PAPER))
    # แกนม้วนบน/ล่าง
    for y in (2, 22):
        m = cv.mask(); m.rect(3, y, 20, y + 3); cv.part(m, R("#9a6236"))
        for x in (2, 21):
            m = cv.mask(); m.rect(x - 0.5, y + 0.5, x + 1, y + 2.5); cv.part(m, R(GOLD))
    # เส้นเวลา + จุด 3 จุด
    cv.line([(9, 8), (9, 19)], (140, 110, 80))
    for y, col in ((8, "#3aa04a"), (13.5, "#3a6ac8"), (19, "#c0302a")):
        m = cv.mask(); m.ell(7, y - 2, 11, y + 2); cv.part(m, R(col))
        cv.dot(8, int(y) - 1, (255, 250, 235, 255))
    for y, x1 in ((8, 16), (13, 15), (19, 16)):
        cv.line([(12, y), (x1, y)], INKL)
    # นาฬิกาทราย
    for y in (15, 25):
        m = cv.mask(); m.rect(18, y, 26, y + 1.5); cv.part(m, R("#9a6236"))
    for x in (18.5, 25):
        cv.line([(x, 17), (x, 24)], R("#6a4426")[1][:3])
    m = cv.mask(); m.poly([(19.5, 16.5), (24.5, 16.5), (22.5, 20.5), (24.5, 24.5), (19.5, 24.5), (21.5, 20.5)])
    cv.part(m, R("#b8e0f0"))
    m = cv.mask(); m.poly([(20.5, 18), (23.5, 18), (22, 20)]); cv.part(m, R("#e8b850"), outline=False, flat=True)
    m = cv.mask(); m.poly([(22, 22), (24, 24), (20, 24)]); cv.part(m, R("#e8b850"), outline=False, flat=True)
    cv.dot(22, 21, R("#e8b850")[2])
    cv.dot(20, 17, (255, 255, 255, 255))


def bio_birth(cv):
    # แสงอาทิตย์รุ่งอรุณ (รัศมี + ดวง)
    def sun(c):
        cx, cy = 14, 18
        for i in range(7):
            a = math.radians(180 + i * 30)
            c.line([(cx + math.cos(a) * 10.5, cy + math.sin(a) * 10.5), (cx + math.cos(a) * 13, cy + math.sin(a) * 13)],
                   (255, 200, 90))
        m = c.mask(); m.ell(5, 9, 23, 27); m.cut_rect(0, 19, 28, 28); c.part(m, R("#ffb030"))
        m = c.mask(); m.ell(8, 12, 20, 24); m.cut_rect(0, 19, 28, 28); c.part(m, R("#ffd860"), outline=False, flat=True)
    glow_layer(cv, sun, "#ffa040", 55, 1)
    # เนินดิน
    m = cv.mask(); m.ell(1, 18, 27, 33); cv.part(m, R("#7a5232"))
    m = cv.mask(); m.ell(1, 18, 27, 33); m.cut_rect(0, 21, 28, 28); cv.part(m, R("#4ab04a"), outline=False)
    for x in (5, 9, 19, 23):
        cv.dot(x, 24, R("#7a5232")[1]); cv.dot(x + 1, 25, R("#7a5232")[3])
    # ต้นอ่อน: ลำต้น + ใบคู่
    cv.line([(14, 20), (14, 12)], R("#3a983e")[1][:3]); cv.line([(15, 20), (15, 13)], R("#5ac85a")[2][:3])
    m = cv.mask(); m.poly([(14, 14), (10, 10), (6, 10), (8, 13), (11, 15)]); cv.part(m, R("#5ac85a"))
    m = cv.mask(); m.poly([(15, 12), (18, 7), (23, 6), (22, 10), (18, 13)]); cv.part(m, R("#4ab04a"))
    cv.line([(13, 14), (9, 11)], R("#5ac85a")[1][:3]); cv.line([(16, 12), (21, 8)], R("#4ab04a")[1][:3])
    cv.sparkle(24, 3, "#fff6c0")


ITEMS = [("tab_bio", tab_bio), ("bio_timeline", bio_timeline), ("bio_birth", bio_birth)]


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
    sheet(imgs, PREVIEW, scale=4, cols=3)
    print("ok", len(imgs), PREVIEW)
    print(" ".join(names))
