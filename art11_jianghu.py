# ระบบยุทธภพ (Jianghu): ตราสำนัก 9 แห่ง + คัมภีร์วิทยายุทธ 22 เล่ม + ไอคอนระบบ
# บันทึก: GameResources/ui/Icons/ngd/{sect_*, man_*, jianghu, qi, tournament, duel, sect_none, qi_deviation, champion, seclusion}.png
# ใช้: python art11_jianghu.py [preview]
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from art2_core import Canvas, hx, sheet
from art2_gear import emblem, R
import art2_ui as U

OUT = U.NGD
PREVIEW = r"C:\Users\HOYTUR~1\AppData\Local\Temp\claude\751f25bce76d9adc\15c84f81-ca42-4adf-bc65-d8dc96f7cee3\scratchpad\jianghu_art.png"

GOLD = "#f2c040"
STEEL = "#dfe6ee"
WOOD = "#7a4a2a"
PAPER = "#f4ead0"
SKIN = "#f6cfa0"


# ======================================================= รูปทรงพื้นฐาน
def bar(m, p0, p1, w0, w1=None):
    """แท่งระหว่างสองจุด (ครึ่งความกว้าง w0 → w1)"""
    w1 = w0 if w1 is None else w1
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    m.poly([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
            (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)])


def frame(hilt, tip):
    L = math.hypot(tip[0] - hilt[0], tip[1] - hilt[1])
    ux, uy = (tip[0] - hilt[0]) / L, (tip[1] - hilt[1]) / L
    nx, ny = -uy, ux
    return L, (lambda a, b: (hilt[0] + ux * a + nx * b, hilt[1] + uy * a + ny * b))


def sword(cv, hilt, tip, bw=1.3, blade=STEEL, guard=GOLD, grip=WOOD, gw=3.2, glen=3.5, pommel=True, tassel=None):
    """ดาบตรง (เจี้ยน) จากด้ามไปปลาย"""
    L, P = frame(hilt, tip)
    m = cv.mask(); m.poly([P(-glen, -1.0), P(0, -1.0), P(0, 1.0), P(-glen, 1.0)]); cv.part(m, R(grip))
    m = cv.mask(); m.poly([P(0.5, -bw), P(L - bw * 2, -bw), P(L, 0), P(L - bw * 2, bw), P(0.5, bw)]); cv.part(m, R(blade))
    cv.line([P(2, 0), P(L - 2.5, 0)], R(blade)[4][:3])
    m = cv.mask(); m.poly([P(-0.8, -gw), P(1.0, -gw), P(1.0, gw), P(-0.8, gw)]); cv.part(m, R(guard))
    if pommel:
        px, py = P(-glen - 0.8, 0); m = cv.mask(); m.ell(px - 1.4, py - 1.4, px + 1.4, py + 1.4); cv.part(m, R(guard))
    if tassel:
        px, py = P(-glen - 1.5, 0)
        m = cv.mask(); m.poly([(px - 1, py), (px + 1, py), (px + 1.8, py + 4), (px - 1.8, py + 4)]); cv.part(m, R(tassel))


def saber(cv, hilt, tip, w=1.6, blade=STEEL, guard="#3a2a30", grip="#4a2028"):
    """ดาบโค้งใบกว้าง (เต๋า)"""
    L, P = frame(hilt, tip)
    m = cv.mask(); m.poly([P(-4, -1.0), P(0, -1.0), P(0, 1.0), P(-4, 1.0)]); cv.part(m, R(grip))
    m = cv.mask(); m.poly([P(0.5, -w), P(L - 1, -w), P(L, -w * 0.3), P(L - 2.5, w * 1.6), P(L * 0.55, w * 1.4), P(0.5, w)]); cv.part(m, R(blade))
    cv.line([P(1.5, -w + 1), P(L - 2, -w + 1)], R(blade)[4][:3])
    gx, gy = P(0.2, 0); m = cv.mask(); m.ell(gx - 2.2, gy - 2.2, gx + 2.2, gy + 2.2); cv.part(m, R(guard))


def spear(cv, butt, tip, shaft="#8a5a30", head=STEEL, tassel="#e03a3a"):
    L, P = frame(butt, tip)
    m = cv.mask(); bar(m, P(0, 0), P(L - 5, 0), 0.9); cv.part(m, R(shaft))
    m = cv.mask(); m.poly([P(L - 6, -1.8), P(L - 4, -2.0), P(L, 0), P(L - 4, 2.0), P(L - 6, 1.8)]); cv.part(m, R(head))
    m = cv.mask(); m.poly([P(L - 6, -1.5), P(L - 9.5, -2.6), P(L - 9.5, 2.6), P(L - 6, 1.5)]); cv.part(m, R(tassel))


def cloud(cv, cx, cy, s, col="#eef6ff", outline=True):
    m = cv.mask()
    m.ell(cx - s, cy - s * 0.25, cx - s * 0.05, cy + s * 0.55)
    m.ell(cx - s * 0.6, cy - s * 0.8, cx + s * 0.35, cy + s * 0.4)
    m.ell(cx - s * 0.05, cy - s * 0.5, cx + s, cy + s * 0.55)
    m.rect(cx - s * 0.7, cy, cx + s * 0.7, cy + s * 0.55)
    cv.part(m, R(col), outline=outline)


def fist(cv, x0, y0, col=SKIN, cuff=None):
    """กำปั้นหันหน้าเข้าหา ขนาด ~11x12: ข้อนิ้ว 4 ข้อ (เส้นขอบใช้ร่วมกัน) + นิ้วโป้งพาด + ข้อมือ"""
    rp = R(col)
    if cuff:
        m = cv.mask(); m.rect(x0 + 2, y0 + 8, x0 + 9, y0 + 12); cv.part(m, R(cuff))
    for i in range(4):
        top = y0 + (0 if i in (1, 2) else 1)
        m = cv.mask(); m.rect(x0 + 1 + i * 2, top, x0 + 3 + i * 2 + (1 if i == 3 else 0), y0 + 7); cv.part(m, rp)
        cv.dot(x0 + 2 + i * 2, top + 1, rp[4])
    m = cv.mask(); m.rect(x0, y0 + 4, x0 + 6, y0 + 8)
    cv.part(m, rp)
    cv.dot(x0 + 1, y0 + 5, rp[4]); cv.dot(x0 + 2, y0 + 5, rp[3])


def palm(cv, x0, y0, col=SKIN):
    """ฝ่ามือแบ ขนาด ~11x14: นิ้ว 4 นิ้วแยกกัน (เส้นขอบร่วม) + นิ้วโป้งกาง"""
    rp = R(col)
    for i, top in enumerate((2, 0, 0, 2)):
        m = cv.mask(); m.rect(x0 + 2 + i * 2, y0 + top, x0 + 4 + i * 2, y0 + 8); cv.part(m, rp)
    m = cv.mask(); m.poly([(x0 + 3, y0 + 9), (x0, y0 + 5), (x0 + 1, y0 + 4), (x0 + 5, y0 + 8)]); cv.part(m, rp)
    m = cv.mask(); m.rect(x0 + 2, y0 + 6, x0 + 10, y0 + 11); m.ell(x0 + 2, y0 + 8, x0 + 10, y0 + 14); cv.part(m, rp)
    cv.dot(x0 + 4, y0 + 8, rp[4]); cv.dot(x0 + 5, y0 + 8, rp[3])
    cv.line([(x0 + 4, y0 + 11), (x0 + 7, y0 + 10)], rp[1][:3])


def bell(cv, cx, cy, s, col=GOLD):
    k = s / 6.0
    m = cv.mask()
    m.ell(cx - 3.5 * k, cy - 5 * k, cx + 3.5 * k, cy + 1 * k)
    m.poly([(cx - 3.5 * k, cy - 2 * k), (cx + 3.5 * k, cy - 2 * k), (cx + 5.5 * k, cy + 3.5 * k), (cx - 5.5 * k, cy + 3.5 * k)])
    m.rect(cx - 6 * k, cy + 3 * k, cx + 6 * k, cy + 4.8 * k)
    m.rect(cx - 1.2 * k, cy - 6.8 * k, cx + 1.2 * k, cy - 4.5 * k)
    cv.part(m, R(col))
    cv.line([(cx - 4.2 * k, cy + 0.5 * k), (cx + 4.2 * k, cy + 0.5 * k)], R(col)[1][:3])
    m = cv.mask(); m.ell(cx - 1.4 * k, cy + 4.3 * k, cx + 1.4 * k, cy + 6.8 * k); cv.part(m, R("#8a5a20"))
    cv.dot(int(cx - 2 * k), int(cy - 3 * k), (255, 255, 240))


def gourd(cv, cx, cy, s, col="#e8a850"):
    k = s / 6.0
    m = cv.mask()
    m.ell(cx - 4 * k, cy - 0.5 * k, cx + 4 * k, cy + 6.5 * k)
    m.ell(cx - 2.6 * k, cy - 5 * k, cx + 2.6 * k, cy + 0.8 * k)
    cv.part(m, R(col))
    m = cv.mask(); m.rect(cx - 0.9 * k, cy - 7 * k, cx + 0.9 * k, cy - 4.6 * k); cv.part(m, R("#6a3a1a"))
    cv.line([(cx - 2.2 * k, cy + 0.2 * k), (cx + 2.2 * k, cy + 0.2 * k)], (200, 40, 40))
    cv.line([(cx + 2 * k, cy + 0.2 * k), (cx + 3 * k, cy + 3 * k)], (220, 60, 50))


def drop(cv, cx, cy, s, col):
    emblem(cv, "drop", cx, cy, s, col)


def leaf(cv, cx, cy, s, col, ang=30):
    """ใบไม้เอียง"""
    k = s / 6.0
    a = math.radians(ang - 90)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    pts = []
    for i in range(13):
        t = i / 12.0
        w = math.sin(math.pi * t) * 3 * k
        pts.append((cx + ux * (t - 0.5) * 12 * k + nx * w, cy + uy * (t - 0.5) * 12 * k + ny * w))
    for i in range(12, -1, -1):
        t = i / 12.0
        w = math.sin(math.pi * t) * 3 * k
        pts.append((cx + ux * (t - 0.5) * 12 * k - nx * w, cy + uy * (t - 0.5) * 12 * k - ny * w))
    m = cv.mask(); m.poly(pts); cv.part(m, R(col))
    cv.line([(cx - ux * 5 * k, cy - uy * 5 * k), (cx + ux * 5 * k, cy + uy * 5 * k)], R(col)[1][:3])


def arrow(cv, tail, tip, shaft="#c89a60", head=STEEL, fletch="#e8e0c8"):
    L, P = frame(tail, tip)
    m = cv.mask(); bar(m, P(0, 0), P(L - 3, 0), 0.7); cv.part(m, R(shaft))
    m = cv.mask(); m.poly([P(L - 4, -2.2), P(L, 0), P(L - 4, 2.2), P(L - 3, 0)]); cv.part(m, R(head))
    m = cv.mask(); m.poly([P(0, 0), P(-1, -2.4), P(3.5, -0.4)]); m.poly([P(0, 0), P(-1, 2.4), P(3.5, 0.4)]); cv.part(m, R(fletch))


def bow(cv, cx, cy, s, wood="#5a3a1a"):
    """คันธนูรูปตัว D (ส่วนโค้งด้านขวา) + สาย"""
    k = s / 6.0
    m = cv.mask(); m.ell(cx - 6 * k, cy - 7 * k, cx + 5 * k, cy + 7 * k)
    m.cut_ell(cx - 6 * k, cy - 5.2 * k, cx + 3.2 * k, cy + 5.2 * k)
    m.cut_rect(cx - 7 * k, cy - 8 * k, cx - 1 * k, cy + 8 * k)
    cv.part(m, R(wood))
    cv.line([(cx - 0.5 * k, cy - 6.5 * k), (cx - 0.5 * k, cy + 6.5 * k)], (240, 236, 220))
    for y in (cy - 7 * k, cy + 6 * k):
        m = cv.mask(); m.ell(cx - 1.8 * k, y - 0.5, cx + 0.8 * k, y + 1.8 * k); cv.part(m, R(GOLD))


def staff(cv, p0, p1, col="#6a4424", knob="#c89a50"):
    m = cv.mask(); bar(m, p0, p1, 1.0); cv.part(m, R(col))
    m = cv.mask(); m.ell(p1[0] - 2, p1[1] - 2, p1[0] + 2, p1[1] + 2); cv.part(m, R(knob))
    for t in (0.35, 0.7):
        x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        cv.dot(int(round(x)), int(round(y)), R(knob)[3])


def scorpion(cv, cx, cy, s, col="#9aff4a"):
    """แมงป่องมุมบน: ก้ามคู่ด้านบน ลำตัวปล้อง หางม้วนเป็นตะขอด้านขวา (วาดทีละปล้องให้เห็นข้อ)"""
    k = s / 6.0
    rp = R(col)
    leg = rp[3][:3]
    for side in (-1, 1):                                             # ขา 3 คู่
        for j, dy in enumerate((-1.5, 0.5, 2.5)):
            x0 = cx + side * 2.5 * k
            cv.line([(x0, cy + dy * k), (x0 + side * 2.5 * k, cy + (dy - 0.8) * k), (x0 + side * 3.6 * k, cy + (dy + 1.2) * k)], leg)
    tail = [(5.6, 4.0), (6.4, 6.6), (5.0, 8.8), (2.6, 9.4), (0.6, 7.6), (0, 5.2)]
    for i, (dx, dy) in enumerate(tail):                              # หาง: ปลายก่อน → โคน
        r = (1.3 + i * 0.12) * k
        m = cv.mask(); m.ell(cx + dx * k - r, cy + dy * k - r, cx + dx * k + r, cy + dy * k + r); cv.part(m, rp)
    m = cv.mask(); m.poly([(cx + 4.6 * k, cy + 4.6 * k), (cx + 6.6 * k, cy + 4 * k), (cx + 5.2 * k, cy + 1.2 * k)]); cv.part(m, R("#ff4a5a"))
    m = cv.mask(); m.ell(cx - 2.6 * k, cy - 1.5 * k, cx + 2.6 * k, cy + 4.5 * k); cv.part(m, rp)       # ท้อง
    m = cv.mask(); m.ell(cx - 2.2 * k, cy - 4 * k, cx + 2.2 * k, cy + 0 * k); cv.part(m, rp)          # หัว
    for side in (-1, 1):                                             # แขน + ก้าม
        m = cv.mask(); bar(m, (cx + side * 1.4 * k, cy - 3 * k), (cx + side * 4.2 * k, cy - 5 * k), 0.8 * k); cv.part(m, rp)
        px = cx + side * 4.6 * k
        m = cv.mask(); m.ell(px - 2.2 * k, cy - 9 * k, px + 2.2 * k, cy - 4.4 * k)
        m.cut_poly([(px - side * 0.2 * k, cy - 9.5 * k), (px + side * 0.3 * k, cy - 6.5 * k), (px - side * 0.9 * k, cy - 9.5 * k)])
        cv.part(m, rp)
    cv.dot(int(cx - 1 * k), int(cy - 3 * k), (255, 255, 255))
    cv.line([(cx - 2 * k, cy + 1.5 * k), (cx + 2 * k, cy + 1.5 * k)], rp[1][:3])


def skull(cv, cx, cy, s, col="#efe6d0", eyes="#1a1012"):
    k = s / 6.0
    m = cv.mask(); m.ell(cx - 5 * k, cy - 5.5 * k, cx + 5 * k, cy + 3 * k); m.rect(cx - 3 * k, cy + 1 * k, cx + 3 * k, cy + 5.5 * k)
    cv.part(m, R(col))
    for dx in (-2.2, 2.2):
        m = cv.mask(); m.ell(cx + (dx - 1.6) * k, cy - 2.4 * k, cx + (dx + 1.6) * k, cy + 1 * k); cv.part(m, R(eyes), outline=False, flat=True)
    cv.line([(cx - 1 * k, cy + 3.8 * k), (cx - 1 * k, cy + 5.3 * k)], R(col)[0][:3])
    cv.line([(cx + 1 * k, cy + 3.8 * k), (cx + 1 * k, cy + 5.3 * k)], R(col)[0][:3])


def eye(cv, cx, cy, s, col):
    emblem(cv, "eye", cx, cy, s, col)


def footprints(cv, cx, cy, s, col):
    k = s / 6.0
    for (dx, dy, a) in ((-2.6, 2.2, 1.0), (2.6, -2.6, 1.0)):
        x, y = cx + dx * k, cy + dy * k
        m = cv.mask(); m.ell(x - 1.8 * k, y - 1.5 * k, x + 1.8 * k, y + 3.5 * k); m.ell(x - 1.4 * k, y + 3.2 * k, x + 1.4 * k, y + 5.2 * k)
        cv.part(m, R(col))
        for tx in (-1.6, 0, 1.6):
            m = cv.mask(); m.ell(x + tx * k - 0.9 * k, y - 3.5 * k, x + tx * k + 0.9 * k, y - 1.6 * k); cv.part(m, R(col))


def scythe(cv, cx, cy, s, blade="#b8a0f0", pole="#2a2030"):
    k = s / 6.0
    p0, p1 = (cx - 5 * k, cy + 6.5 * k), (cx + 3.5 * k, cy - 6.5 * k)
    m = cv.mask(); bar(m, p0, p1, 0.9); cv.part(m, R(pole))
    m = cv.mask()
    x, y = p1
    m.ell(x - 10 * k, y - 1 * k, x + 1 * k, y + 8 * k); m.cut_ell(x - 10 * k, y + 1.2 * k, x + 0.5 * k, y + 11 * k)
    m.cut_rect(x + 0.2 * k, y - 2 * k, x + 4 * k, y + 9 * k)
    cv.part(m, R(blade))


def crown(cv, cx, cy, s, col=GOLD, gems=True):
    k = s / 6.0
    m = cv.mask()
    m.poly([(cx - 6 * k, cy + 3 * k), (cx - 6 * k, cy - 3.5 * k), (cx - 3 * k, cy - 0.5 * k), (cx, cy - 5 * k),
            (cx + 3 * k, cy - 0.5 * k), (cx + 6 * k, cy - 3.5 * k), (cx + 6 * k, cy + 3 * k)])
    cv.part(m, R(col))
    m = cv.mask(); m.rect(cx - 6 * k, cy + 1.5 * k, cx + 6 * k, cy + 3 * k); cv.part(m, R(col), outline=False)
    cv.line([(cx - 5 * k, cy + 1.2 * k), (cx + 5 * k, cy + 1.2 * k)], R(col)[1][:3])
    if gems:
        for dx, c in ((-3.5, "#ff4a5a"), (0, "#4ab0ff"), (3.5, "#4ae07a")):
            cv.dot(int(round(cx + dx * k)), int(round(cy - 0 * k)), R(c)[3])
    for dx, dy in ((-6, -3.5), (0, -5), (6, -3.5)):
        cv.dot(int(round(cx + dx * k)), int(round(cy + dy * k)), (255, 250, 220))


def seal(cv, x0, y0, sz=8, col="#a01424"):
    """ตราประทับต้องห้าม: สี่เหลี่ยมแดงเข้ม + หัวกะโหลก"""
    m = cv.mask(); m.rect(x0, y0, x0 + sz, y0 + sz); cv.part(m, R(col))
    cx, cy = x0 + sz / 2.0, y0 + sz / 2.0
    m = cv.mask(); m.ell(cx - 2.5, cy - 2.8, cx + 2.5, cy + 1.6); m.rect(cx - 1.5, cy + 0.5, cx + 1.5, cy + 2.8)
    cv.part(m, R("#f4e0c8"), outline=False, flat=True)
    cv.dot(int(cx - 1.2), int(cy - 0.6), (60, 0, 10)); cv.dot(int(cx + 1.2), int(cy - 0.6), (60, 0, 10))


def translucent(cv, draw, alpha=170):
    """วาดลงเลเยอร์แยก แล้วซ้อนแบบโปร่งแสง"""
    tmp = Canvas(cv.w, cv.h)
    draw(tmp)
    a = tmp.img.split()[3].point(lambda v: v * alpha // 255)
    tmp.img.putalpha(a)
    cv.img.alpha_composite(tmp.img)


# ======================================================= ตราสำนัก
ALIGN = {
    "righteous": ("#f2c040", "#fff6d8"),
    "neutral": ("#b07e34", "#3ab8a8"),
    "unorthodox": ("#7a1a2a", "#8a3ab0"),
}


def octagon(cx, cy, r):
    return [(cx + math.cos(math.radians(22.5 + i * 45)) * r, cy + math.sin(math.radians(22.5 + i * 45)) * r) for i in range(8)]


def crest(cv, align, field, trim2=None):
    trim, acc = ALIGN[align]
    if trim2: acc = trim2
    if align == "righteous":
        # วงกลมทอง + ไข่มุกขาวสี่ทิศ
        m = cv.mask(); m.ell(1, 1, 26, 26); cv.part(m, R(trim))
        m = cv.mask(); m.ell(4, 4, 23, 23); cv.part(m, R(field))
        for (x, y) in ((13.5, 1.5), (13.5, 25.5), (1.5, 13.5), (25.5, 13.5)):
            m = cv.mask(); m.ell(x - 1.6, y - 1.6, x + 1.6, y + 1.6); cv.part(m, R(acc))
    elif align == "neutral":
        # แปดเหลี่ยมสำริด + ขอบในเขียวหยก
        m = cv.mask(); m.poly(octagon(13.5, 13.5, 14)); cv.part(m, R(trim))
        m = cv.mask(); m.poly(octagon(13.5, 13.5, 11)); cv.part(m, R(acc), outline=False, flat=True)
        m = cv.mask(); m.poly(octagon(13.5, 13.5, 10)); cv.part(m, R(field))
    else:
        # โล่หนามสามแฉก ขอบเลือดเข้ม/ดำ
        m = cv.mask(); m.poly([(2, 2), (8, 5), (13.5, 0), (19, 5), (25, 2), (25, 15), (13.5, 27), (2, 15)]); cv.part(m, R(trim))
        m = cv.mask(); m.poly([(4.5, 6), (8.5, 7.5), (13.5, 3.5), (18.5, 7.5), (22.5, 6), (22.5, 14.5), (13.5, 24), (4.5, 14.5)])
        cv.part(m, R(field))
        for (x, y) in ((2, 2), (25, 2), (13.5, 0.5)):
            cv.dot(int(x), int(y), R(acc)[3])


def sect_cloud_sword(cv):
    crest(cv, "righteous", "#4a88e0")
    cloud(cv, 9, 20, 4.5); cloud(cv, 18.5, 20.5, 4.2)
    sword(cv, (13.5, 18.5), (13.5, 4), bw=1.5, gw=4.0, glen=3.5, pommel=False)
    cloud(cv, 13.5, 21.5, 3.6)
    cv.sparkle(19, 8)


def sect_vajra_fist(cv):
    crest(cv, "righteous", "#e08a20")
    # วงลูกประคำ
    for i in range(16):
        a = math.radians(i * 360 / 16)
        x, y = 13.5 + math.cos(a) * 8.0, 13.5 + math.sin(a) * 8.0
        m = cv.mask(); m.ell(x - 1.2, y - 1.2, x + 1.2, y + 1.2); cv.part(m, R("#6a2010"), outline=False)
        cv.dot(int(x - 0.5), int(y - 0.5), R("#6a2010")[4])
    fist(cv, 8, 7, "#ffe2b8", cuff="#a02818")


def sect_jade_spring(cv):
    crest(cv, "righteous", "#2a9a74")
    leaf(cv, 9, 14, 4.2, "#9af07a", ang=-35)
    leaf(cv, 18, 14, 4.2, "#9af07a", ang=35)
    drop(cv, 13.5, 13, 5.5, "#c8f8ff")
    cv.dot(12, 13, (255, 255, 255))


def sect_hidden_arrow(cv):
    crest(cv, "neutral", "#7a9038")
    bow(cv, 13, 13.5, 5.2, "#4a2a14")
    arrow(cv, (5, 13.5), (23, 13.5), fletch="#e04848")


def sect_thunder_palm(cv):
    crest(cv, "neutral", "#2e2e78")
    emblem(cv, "bolt", 15, 13.5, 6.2, "#dff0ff")
    palm(cv, 7, 6, "#ffe04a")


def sect_wanderer(cv):
    crest(cv, "neutral", "#a07a4a")
    staff(cv, (6, 21), (20, 6), "#4a2a14", "#e0c080")
    cv.line([(15, 10), (16, 11)], (200, 40, 40))
    gourd(cv, 16, 15.5, 6.0, "#f8d070")


def sect_venom_valley(cv):
    crest(cv, "unorthodox", "#16220e", trim2="#9aff4a")
    scorpion(cv, 12, 13, 4.6, "#9aff4a")


def sect_blood_moon(cv):
    crest(cv, "unorthodox", "#2a0810", trim2="#ff3a4a")
    m = cv.mask(); m.ell(7, 6, 20, 19); cv.part(m, R("#e0283a"))
    m = cv.mask(); m.ell(9, 8, 13, 11); cv.part(m, R("#ff7a80"), outline=False, flat=True)
    saber(cv, (7.5, 21), (21, 7.5), w=1.3, blade="#e8eef6", guard="#5a1018", grip="#2a0a10")


def sect_shadow_hall(cv):
    crest(cv, "unorthodox", "#0e0818", trim2="#b07aff")
    sword(cv, (13.5, 5.5), (13.5, 23), bw=1.6, blade="#c8c0e0", guard="#5a3a8a", grip="#2a1a3a", gw=3.0, glen=2.5)
    eye(cv, 13.5, 12, 4.6, "#a86af0")


SECTS = [
    ("cloud_sword", sect_cloud_sword), ("vajra_fist", sect_vajra_fist), ("jade_spring", sect_jade_spring),
    ("hidden_arrow", sect_hidden_arrow), ("thunder_palm", sect_thunder_palm), ("wanderer", sect_wanderer),
    ("venom_valley", sect_venom_valley), ("blood_moon", sect_blood_moon), ("shadow_hall", sect_shadow_hall),
]


def sect_none(cv):
    m = cv.mask(); m.ell(1, 1, 26, 26); cv.part(m, R("#8a8e98"))
    m = cv.mask(); m.ell(4, 4, 23, 23); cv.part(m, R("#4a4e58"))
    for i in range(0, 12):
        if i % 2: continue
        a = math.radians(i * 30)
        cv.dot(int(13.5 + math.cos(a) * 5), int(13.5 + math.sin(a) * 5), (110, 114, 124))


# ======================================================= คัมภีร์
def thread_book(cv, cover, label=PAPER):
    """คัมภีร์เย็บเล่มแบบจีน: ปก + สันเย็บด้าย + ป้ายชื่อ"""
    m = cv.mask(); m.rect(6, 4, 21, 25); cv.part(m, R("#e8dab0"))
    for y in range(7, 25, 3): cv.dot(21, y, R("#e8dab0")[1])
    m = cv.mask(); m.rect(4, 2, 19, 23); cv.part(m, R(cover))
    rp = R(cover)
    cv.line([(7, 3), (7, 22)], rp[1][:3])
    for y in (5, 9, 13, 17, 21):
        cv.line([(4, y), (6, y)], (240, 230, 200))
    m = cv.mask(); m.rect(13, 4, 17, 13); cv.part(m, R(label))
    for (x, y) in ((15, 6), (14, 8), (15, 8), (16, 8), (15, 10), (14, 11), (16, 11)):
        cv.dot(x, y, (60, 40, 30))


def hanging_scroll(cv, mount):
    """ม้วนคัมภีร์แขวน: ไม้ม้วนบน-ล่าง + ผ้าไหมสีสำนัก + กระดาษ"""
    cv.line([(8, 3), (13, 0), (14, 0), (19, 3)], (90, 60, 40))
    m = cv.mask(); m.rect(6, 3, 21, 24); cv.part(m, R(mount))
    m = cv.mask(); m.rect(8, 6, 19, 21); cv.part(m, R(PAPER))
    m = cv.mask(); m.rect(4, 2, 23, 4); m.rect(4, 23, 23, 25); cv.part(m, R("#6a3a1a"))
    for x in (4, 23):
        for y in (3, 24):
            m = cv.mask(); m.ell(x - 1.5, y - 1.5, x + 1.5, y + 1.5); cv.part(m, R(GOLD))


def legendary_book(cv):
    U.book(cv, 14, 21, 6.2, "#f2c040", True)


def manual(kind, cover, motif, forbidden=False, glow=None, spark=None):
    def f(cv):
        if kind == "book":
            thread_book(cv, cover)
            motif(cv)
        elif kind == "scroll":
            hanging_scroll(cv, cover)
            motif(cv)
        else:
            legendary_book(cv)
            motif(cv)
        if forbidden:
            seal(cv, 16, 16, 9)
        if glow:
            cv.glow(glow, 50 if kind != "legend" else 70, 1)
        if spark:
            for (x, y) in spark: cv.sparkle(x, y)
    return f


# ลายบนคัมภีร์ (ตำแหน่ง: เล่ม = มุมขวาล่าง, ม้วน = กลางกระดาษ)
BK = (19, 19)
SC = (13.5, 13.5)


def mo_sword_cloud(cv):
    cloud(cv, 18.5, 22, 5)
    sword(cv, (13, 25), (24, 13), bw=1.2, gw=2.8, glen=2.5, pommel=False)


def mo_nine_heavens(cv):
    sword(cv, (13.5, 19.5), (13.5, 6.5), bw=1.3, gw=3.0, glen=0, pommel=False)
    cloud(cv, 13.5, 18.5, 4.2, "#a8ccff")
    for (x, y) in ((10, 8), (17, 9), (10, 12)):
        cv.dot(x, y, R("#4a88e0")[2]); cv.dot(x + 1, y, R("#4a88e0")[3])


def mo_vajra_palm(cv):
    palm(cv, 13, 12, "#ffcc4a")
    for (x, y) in ((25, 12), (26, 17), (11, 26)):
        cv.dot(x, y, (255, 220, 110))


def mo_golden_bell(cv):
    bell(cv, 13.5, 13, 4.4, GOLD)


def mo_jade_needle(cv):
    for i, (a, b) in enumerate((((14, 26), (25, 12)), ((12, 24), (22, 11)), ((16, 27), (26, 16)))):
        cv.line([a, b], (90, 100, 110)); cv.line([(a[0] + 1, a[1]), (b[0] + 1, b[1])], (230, 240, 250))
    for (x, y) in ((25, 12), (22, 11), (26, 16)):
        m = cv.mask(); m.ell(x - 1.5, y - 1.5, x + 1.5, y + 1.5); cv.part(m, R("#5ad0a0"))


def mo_spring_heart(cv):
    U.heart(cv, 13.5, 12.5, 4.6, "#5ad0a0")
    drop(cv, 16.5, 16.5, 2.6, "#9ae8ff")
    cv.dot(11, 10, (255, 255, 255))


def mo_shadow_arrow(cv):
    arrow(cv, (11, 26), (26, 12), shaft="#5a4a2a", head="#4a5a2a", fletch="#2a2a1a")
    cv.dot(10, 22, (160, 176, 100)); cv.dot(12, 19, (160, 176, 100))


def px_arrow(cv, x, y, L, shaft=(96, 60, 28), head=(60, 70, 92), fl=(122, 154, 42)):
    """ลูกธนูพิกเซลเฉียงขึ้นขวา: หาง (x,y) ยาว L"""
    for i in range(L):
        cv.dot(x + i, y - i, shaft)
    tx, ty = x + L, y - L
    for (dx, dy) in ((0, 0), (-1, 0), (-2, 0), (0, 1), (0, 2), (-1, 1)):
        cv.dot(tx + dx, ty + dy, head)
    cv.dot(tx - 1, ty, (200, 210, 225))
    for (dx, dy) in ((-1, 0), (-2, 0), (0, 1), (0, 2), (-1, 1)):
        cv.dot(x + dx, y + dy, fl)


def mo_seven_star(cv):
    # ลูกธนูสามดอกพุ่งเฉียง + ดาวทอง
    px_arrow(cv, 10, 13, 6)
    px_arrow(cv, 10, 18, 8)
    px_arrow(cv, 14, 19, 5)
    for (x, y) in ((10, 8), (17, 17)):
        cv.dot(x, y, (230, 170, 30))
        for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.dot(x + dx, y + dy, (250, 210, 90))


def mo_thunder_palm(cv):
    palm(cv, 12, 12, "#e8f4ff")
    emblem(cv, "bolt", 22.5, 20, 4.0, "#ffe04a")


def mo_heaven_thunder(cv):
    cloud(cv, 13.5, 9.5, 5, "#8a90c0")
    emblem(cv, "bolt", 13.5, 15.5, 4.0, "#ffe04a")


def mo_wander_staff(cv):
    staff(cv, (11, 27), (25, 12), "#5a3414", "#e0c080")
    m = cv.mask(); m.poly([(24, 14), (27, 16), (25, 18)]); cv.part(m, R("#c84a3a"))


def mo_drunk_gourd(cv):
    gourd(cv, 13.5, 13.5, 5.0, "#e8a850")
    cv.dot(18, 7, (150, 200, 255)); cv.dot(18, 9, (150, 200, 255))


def slash(cv, p0, p1, col, w=1.4):
    mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0)
    m = cv.mask(); bar(m, p0, mid, 0.3, w); bar(m, mid, p1, w, 0.3); cv.part(m, R(col))


def mo_venom_claw(cv):
    for i in range(3):
        slash(cv, (18 + i * 3.5, 11), (12 + i * 3.5, 26), "#9aff4a", 1.2)
    cv.dot(16, 27, (154, 255, 74)); cv.dot(22, 27, (154, 255, 74))


def mo_thousand_poison(cv):
    scorpion(cv, 12.5, 11.5, 3.4, "#4ab81a")


def mo_blood_blade(cv):
    saber(cv, (11, 27), (26, 11), w=1.8, blade="#d8303e", guard="#2a0a10", grip="#2a0a10")
    cv.dot(20, 21, (220, 40, 60)); cv.dot(20, 22, (160, 20, 40))


def mo_blood_devour(cv):
    # วังวนกลืนเลือด: เกลียวแดงดูดหยดเลือดเข้าหาศูนย์กลาง
    m = cv.mask()
    for i in range(60):
        t = i / 59.0
        a = math.radians(-90 + t * 520)
        r = 0.8 + t * 5.0
        w = 0.7 + t * 1.0
        x, y = 13.5 + math.cos(a) * r, 13 + math.sin(a) * r
        m.ell(x - w, y - w, x + w, y + w)
    cv.part(m, R("#c01828"))
    cv.dot(13, 13, (30, 0, 8))
    for (x, y) in ((9.5, 7.5), (18, 9)):
        drop(cv, x, y, 1.4, "#e0283a")


def boot(cv, x0, y0, col):
    """รองเท้านินจาด้านข้าง (นิ้วแยก)"""
    m = cv.mask(); m.poly([(x0, y0), (x0 + 5, y0), (x0 + 5, y0 + 7), (x0 + 10, y0 + 8.5), (x0 + 10, y0 + 12), (x0, y0 + 12)]); cv.part(m, R(col))
    m = cv.mask(); m.rect(x0, y0 + 11, x0 + 10, y0 + 13); cv.part(m, R("#2a1a3a"))
    m = cv.mask(); m.rect(x0, y0, x0 + 5, y0 + 2); cv.part(m, R("#8a5ad0"))
    cv.line([(x0 + 8, y0 + 9), (x0 + 8, y0 + 11)], R(col)[1][:3])


def mo_shadow_step(cv):
    for (y, x0, x1) in ((15, 9, 14), (18, 7, 14), (21, 10, 14)):
        cv.line([(x0, y), (x1, y)], (226, 210, 255))
    boot(cv, 15, 12, "#d0b4ff")


def mo_soul_reaping(cv):
    m = cv.mask(); bar(m, (17, 21), (13, 6), 0.9); cv.part(m, R("#3a2a40"))
    m = cv.mask(); m.ell(5, 5, 21, 15); m.cut_ell(5, 8, 19, 19); m.cut_rect(14, 0, 28, 28); cv.part(m, R("#a080e8"))
    m = cv.mask(); m.ell(13.5, 11, 18.5, 17); m.poly([(14, 13), (18, 13), (17, 8)]); cv.part(m, R("#9af0e0"))
    cv.dot(15, 14, (20, 40, 40)); cv.dot(17, 14, (20, 40, 40))


# ---- ตำนาน: ลอยเหนือคัมภีร์ทองที่เปิดอยู่
def mo_heaven_earth(cv):
    emblem(cv, "sun", 17.5, 6.5, 5.2, "#ffb03a")
    emblem(cv, "mountain", 12.5, 12, 4.8, "#4aa070")
    m = cv.mask(); m.poly([(12, 8), (11, 10), (12.5, 9.5), (14, 11), (14, 9)]); cv.part(m, R("#eef6ff"), outline=False, flat=True)


def mo_void_sword(cv):
    for (a0, a1) in ((200, 300), (20, 120)):
        m = cv.mask(); m.pie((4, 2, 24, 16), a0, a1); m.cut_ell(6, 4, 22, 14); cv.part(m, R("#6a2aa0"), outline=False)
    translucent(cv, lambda c: sword(c, (14, 16), (14, 0), bw=2.0, blade="#c080ff", guard="#9a5ad0", grip="#3a1a5a", gw=4.5, glen=0, pommel=False), 200)
    cv.line([(14, 2), (14, 14)], (250, 235, 255))
    for (x, y) in ((6, 9), (22, 7), (20, 14), (7, 3)):
        cv.dot(x, y, (230, 190, 255))


def mo_sun_moon(cv):
    m = cv.mask(); m.ell(6, 2, 22, 18); cv.part(m, R("#ffd04a"))
    m = cv.mask(); m.ell(7, 3, 21, 17); m.cut_rect(0, 0, 14, 20); cv.part(m, R("#c8d8ff"), outline=False)
    cv.line([(14, 3), (14, 17)], (60, 50, 90))
    m = cv.mask(); m.ell(15, 5, 20, 12); m.cut_ell(17, 4, 23, 11); cv.part(m, R("#6070b0"), outline=False, flat=True)
    for a in range(90, 271, 45):
        x = 14 + math.cos(math.radians(a)) * 10; y = 10 + math.sin(math.radians(a)) * 10
        cv.dot(int(x), int(y), (255, 200, 70))


def mo_star_shatter(cv):
    U.star(cv, 17.5, 8.5, 8.5, "#fff0a0", 0.45)
    for pts in (((12, 9), (15, 8), (14, 4)), ((15, 8), (19, 10), (22, 8)), ((15, 8), (17, 14))):
        cv.line(list(pts), (190, 100, 20))
    for (x, y, c) in ((25, 1, "#fff0a0"), (26, 9, "#ffd24a"), (24, 15, "#fff0a0"), (20, 0, "#ffd24a")):
        m = cv.mask(); m.poly([(x, y), (x + 2.5, y + 1), (x + 1, y + 2.5)]); cv.part(m, R(c), outline=False)
    fist(cv, 2, 5, SKIN)
    for y in (6, 9, 12):
        cv.dot(0, y, (255, 230, 150))


MANUALS = [
    ("cloud_sword_art", "book", "#7ab0ff", mo_sword_cloud, False),
    ("nine_heavens_sword", "scroll", "#7ab0ff", mo_nine_heavens, False),
    ("vajra_palm", "book", "#f0a030", mo_vajra_palm, False),
    ("golden_bell", "scroll", "#f0a030", mo_golden_bell, False),
    ("jade_needle", "book", "#5ad0a0", mo_jade_needle, False),
    ("spring_heart", "scroll", "#5ad0a0", mo_spring_heart, False),
    ("shadow_arrow", "book", "#9ab04a", mo_shadow_arrow, False),
    ("seven_star_volley", "scroll", "#9ab04a", mo_seven_star, False),
    ("thunder_palm", "book", "#e8c838", mo_thunder_palm, False),
    ("heaven_thunder", "scroll", "#e8c838", mo_heaven_thunder, False),
    ("wandering_staff", "book", "#a07a4a", mo_wander_staff, False),
    ("drunken_fist", "scroll", "#a07a4a", mo_drunk_gourd, False),
    ("venom_claw", "book", "#3a5a20", mo_venom_claw, False),
    ("thousand_poison", "scroll", "#3a5a20", mo_thousand_poison, True),
    ("blood_blade", "book", "#a01828", mo_blood_blade, False),
    ("blood_devour", "scroll", "#a01828", mo_blood_devour, True),
    ("shadow_step", "book", "#5a3a9a", mo_shadow_step, False),
    ("soul_reaping", "scroll", "#5a3a9a", mo_soul_reaping, False),
]
LEGENDS = [
    ("heaven_earth_sutra", mo_heaven_earth, "#ffd24a", ((4, 4), (24, 13))),
    ("void_sword", mo_void_sword, "#b070ff", ((22, 4), (5, 14))),
    ("sun_moon_sutra", mo_sun_moon, "#ffe08a", ((4, 5), (24, 15))),
    ("star_shatter_fist", mo_star_shatter, "#ffd24a", ((4, 4),)),
]


# ======================================================= ไอคอนระบบ
def ic_jianghu(cv):  # 32: ภูเขาหมอก + ดาบปักยอดเขา + ธงสำนัก
    m = cv.mask(); m.poly([(0, 31), (8, 16), (12, 20), (19, 9), (31, 31)]); cv.part(m, R("#5a7a9a"))
    sword(cv, (19, 4), (19, 15), bw=1.8, gw=4.5, glen=3.5, pommel=True, tassel="#e03a3a")
    m = cv.mask(); m.poly([(19, 11), (15, 16), (17, 15.5), (19, 17), (21, 15), (23, 16.5)]); m.rect(17.5, 11, 20.5, 13)
    cv.part(m, R("#eef4ff"), outline=False)
    m = cv.mask(); m.poly([(8, 16), (5.5, 21), (8, 19.5), (10, 21)]); cv.part(m, R("#eef4ff"), outline=False)
    for (x0, y0, x1) in ((0, 23, 13), (17, 26, 31), (5, 28, 21)):
        m = cv.mask(); m.ell(x0, y0, x1, y0 + 3); cv.part(m, R("#dfe8f2"), outline=False)
    cv.line([(8, 4), (8, 16)], (110, 70, 40))
    m = cv.mask(); m.poly([(9, 4), (16, 5), (14, 7.5), (16, 10), (9, 10)]); cv.part(m, R("#e03a3a"))
    cv.dot(11, 6, R(GOLD)[3]); cv.dot(12, 7, R(GOLD)[2]); cv.dot(11, 8, R(GOLD)[2]); cv.dot(10, 7, R(GOLD)[2])
    cv.sparkle(27, 4)


def ic_qi(cv):
    rp = R("#3ad8c0")
    m = cv.mask(); m.ell(5, 2, 23, 26); cv.part(m, R("#a8f4e8"), outline=False, flat=True)       # รัศมีปราณ
    for (a0, a1, r0, r1) in ((195, 335, 13.5, 11.5), (15, 155, 13.5, 11.5)):
        m = cv.mask(); m.pie((14 - r0, 14 - r0, 14 + r0, 14 + r0), a0, a1); m.cut_ell(14 - r1, 14 - r1, 14 + r1, 14 + r1)
        cv.part(m, rp)
    body = R("#1e7a70")
    m = cv.mask(); m.ell(5, 18, 23, 24); cv.part(m, body)                                  # ขาขัดสมาธิ
    m = cv.mask(); m.poly([(9, 11), (19, 11), (21, 20), (7, 20)]); cv.part(m, body)        # ลำตัว + แขน
    m = cv.mask(); m.ell(11, 4, 17, 10); cv.part(m, body)                                   # ศีรษะ
    m = cv.mask(); m.ell(11.5, 15, 16.5, 20); cv.part(m, R("#ffd84a"), outline=False)      # ตันเถียน
    cv.dot(13, 16, (255, 255, 255))
    for (x, y) in ((3, 4), (24, 23), (24, 4)):
        cv.dot(x, y, (180, 255, 240))
    cv.glow("#5af0e0", 50, 1)


def ic_tournament(cv):
    sword(cv, (5, 24), (24, 3), bw=1.1, gw=2.6, glen=3)
    sword(cv, (23, 24), (4, 3), bw=1.1, gw=2.6, glen=3)
    m = cv.mask(); m.ell(7, 3, 21, 17); m.cut_rect(0, 0, 28, 6); m.rect(7, 4, 21, 7); cv.part(m, R(GOLD))
    m = cv.mask(); m.ell(3, 6, 10, 13); m.cut_ell(5, 8, 8, 11); m.ell(18, 6, 25, 13); m.cut_ell(20, 8, 23, 11); cv.part(m, R(GOLD))
    m = cv.mask(); m.rect(12, 15, 16, 20); m.rect(9, 20, 19, 24); cv.part(m, R(GOLD))
    m = cv.mask(); m.rect(8, 22, 20, 25); cv.part(m, R("#a01828"))
    U.star(cv, 14, 10, 3.2, "#ff5a5a", 0.5)
    cv.sparkle(22, 3)


def ic_duel(cv):
    sword(cv, (5, 23), (23, 5), bw=1.3, gw=3.0, glen=3, blade="#e8eef6", guard="#4a88e0")
    saber(cv, (23, 23), (5, 5), w=1.4, blade="#d0d4dc", guard="#a01828", grip="#3a1a10")
    U.star(cv, 14, 14, 5, "#fff27a", 0.35, 4, -45)
    for (x, y) in ((9, 11), (19, 10), (12, 19), (18, 18)):
        cv.dot(x, y, (255, 230, 120))
    cv.glow("#ffd24a", 40, 1)


def ic_qi_deviation(cv):
    # เกลียวลมปราณสีแดงที่แตกร้าว
    m = cv.mask()
    for i in range(80):
        t = i / 79.0
        a = math.radians(-90 + t * 560)
        r = 1.5 + t * 10.5
        w = 0.9 + t * 1.7
        x, y = 14 + math.cos(a) * r, 14 + math.sin(a) * r
        m.ell(x - w, y - w, x + w, y + w)
    for pts in (((14, 0), (15, 4), (13, 7), (15, 10)), ((27, 17), (22, 15), (20, 17)), ((2, 21), (6, 18), (5, 15))):
        m.d.line(list(pts), fill=0, width=2)
    cv.part(m, R("#e0283a"))
    for (x, y) in ((24, 3), (2, 5), (24, 24)):
        m = cv.mask(); m.poly([(x, y), (x + 3, y + 1), (x + 1, y + 3)]); cv.part(m, R("#ff5a5a"))
    cv.dot(14, 14, (40, 0, 20))
    cv.glow("#5a0a30", 80, 1)


def ic_champion(cv):
    sword(cv, (14, 10), (14, 27), bw=1.5, gw=4.5, glen=0.1, pommel=False)
    crown(cv, 14, 6, 5.6, GOLD)
    cv.glow("#ffe27a", 50, 1)
    cv.sparkle(3, 4); cv.sparkle(24, 16)


def ic_seclusion(cv):
    m = cv.mask(); m.poly([(0, 27), (2, 14), (7, 6), (14, 3), (21, 6), (26, 13), (27, 27)]); cv.part(m, R("#7a7068"))
    for (x, y) in ((6, 12), (20, 9), (23, 18), (4, 22)):
        cv.dot(x, y, R("#7a7068")[1]); cv.dot(x + 1, y, R("#7a7068")[3])
    m = cv.mask(); m.ell(7, 10, 21, 24); m.rect(7, 17, 21, 27); cv.part(m, R("#1a1420"))
    m = cv.mask(); m.ell(9, 13, 19, 27); cv.part(m, R("#2a6070"), outline=False, flat=True)
    m = cv.mask(); m.ell(10.5, 14, 17.5, 26); cv.part(m, R("#3ab0a8"), outline=False, flat=True)
    m = cv.mask(); m.ell(12.5, 15, 15.5, 18); m.poly([(11.5, 19), (16.5, 19), (17, 23), (11, 23)]); m.ell(9.5, 22, 18.5, 26)
    cv.part(m, R("#fff0a0"), outline=False)
    cv.dot(14, 23, (255, 255, 255))
    cv.sparkle(22, 3, "#c8fff0")


SYSTEM = [
    ("jianghu", ic_jianghu, 32), ("qi", ic_qi, 28), ("tournament", ic_tournament, 28), ("duel", ic_duel, 28),
    ("sect_none", sect_none, 28), ("qi_deviation", ic_qi_deviation, 28), ("champion", ic_champion, 28),
    ("seclusion", ic_seclusion, 28),
]


# ======================================================= สร้างทั้งหมด
def build(write=True):
    os.makedirs(OUT, exist_ok=True)
    items = []
    for sid, fn in SECTS:
        items.append(("sect_" + sid, fn, 28))
    for mid, kind, col, mo, forb in MANUALS:
        glow = "#5a0010" if forb else None
        items.append(("man_" + mid, manual(kind, col, mo, forb, glow), 28))
    for mid, mo, g, sp in LEGENDS:
        items.append(("man_" + mid, manual("legend", GOLD, mo, False, g, sp), 28))
    for name, fn, size in SYSTEM:
        items.append((name, fn, size))
    imgs, names = [], []
    for name, fn, size in items:
        cv = Canvas(size, size); fn(cv)
        imgs.append(cv.img); names.append(name)
        if write: cv.save(os.path.join(OUT, name + ".png"))
    return imgs, names


if __name__ == "__main__":
    imgs, names = build(write="preview" not in sys.argv)
    sheet(imgs, PREVIEW, scale=4, cols=9)
    print("ok", len(imgs), PREVIEW)
    print(" ".join(names))
