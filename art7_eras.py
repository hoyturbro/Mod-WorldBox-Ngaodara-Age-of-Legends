# อาคารเมืองรุ่น 3: แต่ละยุคมี "สถาปัตยกรรม" (รูปทรง/โครงสร้าง/วัสดุ) ของตัวเอง ไม่ใช่แค่เปลี่ยนสี
#   หิน     กระท่อมกลมผนังดินฉาบ หลังคากรวยหญ้าซ้อนชั้น รั้วซุงแหลม โทเท็ม กองไฟ
#   สำริด   บ้านอิฐโคลนหลังคาแบน (เห็นดาดฟ้า) ปลายคานโผล่ กันสาดผ้า ซิกกูรัต ประตูไพลอน เสาดอกบัว ปาล์ม
#   เหล็ก   เรือนยาวนอร์สผนังไม้ตั้ง หลังคาฟาง/หญ้าทรงปั้นหยาสันแอ่น ไม้ไขว้หัวมังกร โล่กลม โบสถ์ไม้ซ้อนชั้น
#   อาณาจักร บ้านโครงไม้ 1–2 ชั้นชั้นบนยื่น หลังคากระเบื้องสีอาณาจักรมีจั่วหน้า ปราสาทหินหอกลมหลังคากรวย
#   เวทมนตร์ หอหินม่วงทรงกลม หลังคาหมวกแม่มดยอดงอ ขอบทอง หน้าต่างรูนเรืองแสง คริสตัลลอย บ้านเห็ด
#   ดวงดาว  เปลือกโลหะขาวมน แถบกระจก โดมแก้ว จานบินบนเสา เสาอากาศ แผงโซลาร์ ฐานลอยไฟฟ้า
# KC (สีอาณาจักร) = หลังคาเต็มผืนเฉพาะยุคอาณาจักร · ยุคอื่นใช้เฉพาะธง ผ้า กันสาด ขอบตกแต่ง
# ใช้: python art7_eras.py [preview out.png]
import os, sys, math, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art12_build_kit import *  # noqa
from art12_build_kit import pal, put, hline, vline, frect, darken
from art3_buildings import save_frames
from art2_core import sheet

ERA_IDS = ["stone", "bronze", "iron", "kingdom", "magic", "star"]
GOLDPX = (240, 204, 80, 255)


def base_y(b): return b.h - 3


def seed_of(bid): return zlib.crc32(bid.encode()) & 0xffff


# ====================================================================== ยุคหิน
def s_hut(b, cx, base, r, wall_h, roof_h, door=True, wall_p="MUD", kc=True, poles=True, tiers=False):
    """กระท่อมกลม: ผนังดินฉาบทรงกระบอก + หลังคากรวยหญ้า (ชายคาโค้งรี)"""
    top = base - wall_h + 1
    cylinder(b, cx, top, base, r, wall_p, "daub", curve=1)
    eave = top + 1
    if door:
        dw = 3 if r < 8 else 4
        x0 = cx - dw // 2 - 1
        frect(b, x0, base - 4, x0 + dw - 1, base - 1, HOLE)
        hline(b, x0, x0 + dw - 1, base - 5, pal("HIDE")[3])          # ผ้าหนังม้วนเหนือประตู
        for y in range(base - 5, base): put(b, x0 - 1, y, pal("LOG")[1]); put(b, x0 + dw, y, pal("LOG")[1])
        if kc: put(b, x0 + dw // 2, base - 5, KC)
    roof_cone(b, cx, eave, r + 2, roof_h, "THATCH", "thatch", curve=2)
    if tiers:   # ชั้นหลังคาซ้อนช่วงล่าง
        pp = pal("THATCH")
        for i in range(-r, r + 1):
            y = eave - roof_h // 3 + int(1.5 * math.sqrt(max(0, 1 - (i / (r + 0.5)) ** 2)))
            put(b, cx + i, y, pp[1]); put(b, cx + i, y - 1, pp[3] if i < 0 else pp[2])
    if kc:   # เชือกผูกหลังคาย้อมสี
        y = eave - roof_h + 4
        for i in (-1, 0, 1): put(b, cx + i, y, KC)
    if poles:
        tp = pal("LOG")
        for k in range(1, 4):
            put(b, cx - k, eave - roof_h - k + 1, tp[1]); put(b, cx + k, eave - roof_h - k + 1, tp[2])


def s_tent(b, cx, base, hw, h, kc=True):
    """เพิงหนังสัตว์ทรงกรวย (ทีปี)"""
    poly(b, [(cx - hw, base), (cx, base - h), (cx + hw, base)], "HIDE", "daub", "round")
    hp = pal("HIDE")
    for i in range(1, h - 2, 3):   # ตะเข็บ
        put(b, cx - i * hw // h, base - h + i + 1, hp[1])
    poly(b, [(cx - 2, base), (cx, base - 5), (cx + 2, base)], [HOLE] * 5, None, None)
    tp = pal("LOG")
    for k in range(1, 4):
        put(b, cx - k, base - h - k + 1, tp[1]); put(b, cx + k, base - h - k + 1, tp[2])
    if kc:
        for i in range(-2, 3):
            put(b, cx + i, base - h + 6 + abs(i) // 2, KC)


def totem(b, x, base, h, kc=True):
    faces = ["WOOD", "TERRA", "SAND", "MTEAL"]
    n = max(2, h // 4)
    for i in range(n):
        y1 = base - i * 4; y0 = y1 - 3
        rect(b, x - 1, y0, x + 1, y1, faces[i % 4], None, "box")
        put(b, x - 1, y0 + 1, (20, 14, 10, 255)); put(b, x + 1, y0 + 1, (20, 14, 10, 255))
    ty = base - n * 4
    hline(b, x - 3, x + 3, ty, pal("WOOD")[1]); hline(b, x - 3, x + 3, ty - 1, pal("WOOD")[3])
    if kc:
        put(b, x - 3, ty + 1, KC); put(b, x + 3, ty + 1, KC); put(b, x - 3, ty + 2, KC); put(b, x + 3, ty + 2, KC)


def menhir(b, x, base, h, w=2, p="STONEW"):
    poly(b, [(x - w, base), (x - w, base - h + 2), (x - w + 1, base - h), (x + w - 1, base - h), (x + w, base - h + 2), (x + w, base)], p, "rubble", "box")


def drying_rack(b, x, base, w=6):
    lp = pal("LOG")
    vline(b, x, base - 6, base, lp[1]); vline(b, x + w, base - 6, base, lp[1])
    hline(b, x - 1, x + w + 1, base - 6, lp[2])
    rect(b, x + 1, base - 5, x + w - 1, base - 2, "HIDE", None, "box")


def skull(b, x, y):
    bp = pal("BONE")
    hline(b, x, x + 2, y, bp[3]); hline(b, x, x + 2, y + 1, bp[2]); put(b, x, y + 1, (20, 14, 10, 255)); put(b, x + 2, y + 1, (20, 14, 10, 255))
    put(b, x - 1, y - 1, bp[3]); put(b, x + 3, y - 1, bp[3]); put(b, x - 2, y - 2, bp[2]); put(b, x + 4, y - 2, bp[2])


def spear_rack(b, x, base, n=3):
    for i in range(n):
        vline(b, x + i * 2, base - 9, base, pal("LOG")[2]); put(b, x + i * 2, base - 10, pal("STONE")[4]); put(b, x + i * 2, base - 11, pal("STONE")[2])
    hline(b, x - 1, x + n * 2 - 1, base - 4, pal("LOG")[1])


# ====================================================================== ยุคสำริด
def b_block(b, x0, x1, base, wall_h, depth=4, p="MUD", door=None, wins=(), vigas=True, kc_band=False, cornice=False):
    """บ้านอิฐโคลนหลังคาแบน: ดาดฟ้า (เห็นจากบน) + ผนังฉาบ + ปลายคาน + บัวผนัง"""
    pp = pal(p)
    ft = base - wall_h + 1
    roof_flat(b, x0, x1, ft, depth, p)
    wall(b, x0, ft, x1, base, p, "daub")
    if cornice:
        hline(b, x0 + 1, x1 - 1, ft + 1, pp[4]); hline(b, x0 + 1, x1 - 1, ft + 2, pp[1])
    if kc_band:
        for x in range(x0 + 1, x1): put(b, x, ft + 3, KC if (x // 2) % 2 else pal("GOLD")[3])
    if vigas:
        for x in range(x0 + 2, x1 - 1, 3):
            put(b, x, ft + (4 if kc_band else 3), pal("WOOD")[1]); put(b, x, ft + (5 if kc_band else 4), (40, 24, 14, 90))
    for (wx, wy) in wins:
        window(b, wx, wy, 2, 2, "hole", "WOOD", sill=None)
        hline(b, wx - 1, wx + 2, wy - 2, pal("WOOD")[2])     # ทับหลังไม้
    if door is not None:
        door_(b, door, base, 3, 6, "WOOD", "WOOD", arch=False, step="SAND", kind="hole")
        hline(b, door - 2, door + 2, base - 7, pal("WOOD")[3])
        for y in range(base - 5, base): put(b, door - 1, y, KC if y < base - 3 else HOLE)
    contact_shadow(b, x0, x1, base)
    return ft - depth


door_ = door   # อ้างประตูจาก kit (ชื่อ door ถูกใช้เป็นพารามิเตอร์)


def stairs_side(b, x_start, base, n, p="MUD", dir=1):
    """บันไดทอดข้างผนังขึ้นดาดฟ้า"""
    pp = pal(p)
    for i in range(n):
        x = x_start + dir * i; y = base - i
        frect(b, x, y, x + dir * 0, base, pp[1])
        put(b, x, y, pp[4]); put(b, x, y + 1, pp[2])


def canopy(b, x0, x1, y, h=5, cloth="KC"):
    """ผ้าบังแดดบนดาดฟ้า (เสา 2 ต้น)"""
    for x in (x0, x1): vline(b, x, y - h, y, pal("WOOD")[1])
    awning(b, x0, x1, y - h - 1, 2, cloth, True)


def lotus_column(b, x, top, base, p="SAND"):
    pp = pal(p)
    rect(b, x - 1, top + 2, x + 1, base - 1, pp, None, "round")
    for y in range(top + 4, base - 1, 3): put(b, x, y, pp[1])
    rect(b, x - 2, top, x + 2, top + 2, "MTEAL", None, "box")      # หัวเสาดอกบัว
    put(b, x - 2, top, pp[4]); put(b, x + 2, top, pp[4])
    hline(b, x - 2, x + 2, base, pp[1]); hline(b, x - 2, x + 2, base - 1, pp[3])


def obelisk(b, x, base, h, p="SAND"):
    poly(b, [(x - 2, base), (x - 1, base - h + 2), (x, base - h), (x + 1, base - h + 2), (x + 2, base)], p, None, "box")
    put(b, x, base - h, pal("GOLD")[4]); put(b, x, base - h + 1, pal("GOLD")[3])
    for y in range(base - h + 5, base - 1, 3): put(b, x, y, pal(p)[1])


def ziggurat(b, cx, base, levels, w0, step, h, p="MUD", depth=3, stair=True):
    """ซิกกูรัตขั้นบันได: แต่ละชั้นเห็นลานด้านบน · บันไดกลาง"""
    y = base
    tops = []
    for i in range(levels):
        w = w0 - i * step
        ft = y - h + 1
        roof_flat(b, cx - w, cx + w, ft, depth, p, rim=False)
        wall(b, cx - w, ft, cx + w, y, p, "brick")
        hline(b, cx - w + 1, cx + w - 1, ft + 1, pal(p)[4])
        tops.append((ft - depth, w))
        y = ft - depth + 1
    if stair:
        sp = pal("SAND")
        for yy in range(y, base + 1):
            k = (base - yy)
            ww = 2 + (1 if k < h else 0)
            hline(b, cx - ww, cx + ww, yy, sp[3] if yy % 2 else sp[2])
            put(b, cx - ww - 1, yy, sp[0]); put(b, cx + ww + 1, yy, sp[0])
    return y, tops


def pylon(b, x0, x1, base, h, p="SAND"):
    """หอประตูไพลอนอียิปต์: ทรงสี่เหลี่ยมคางหมู + บัวคว่ำ"""
    poly(b, [(x0, base), (x0 + 2, base - h), (x1 - 2, base - h), (x1, base)], p, "daub", "box")
    pp = pal(p)
    hline(b, x0 + 1, x1 - 1, base - h, pp[4]); hline(b, x0 + 1, x1 - 1, base - h + 1, pp[1])
    rect(b, x0 + 1, base - h - 2, x1 - 1, base - h, p, None, "box", base_tone=3)
    for y in range(base - h + 4, base - 2, 4):   # ภาพสลัก
        for x in range(x0 + 3, x1 - 2, 2):
            if (x + y) % 4 == 0: put(b, x, y, pp[1])


def shaduf(b, x, base):
    wp = pal("WOOD")
    vline(b, x, base - 9, base, wp[1]); vline(b, x + 1, base - 9, base, wp[2])
    for i in range(-5, 7):
        put(b, x + i, base - 9 - i // 3, wp[2] if i < 0 else wp[3])
    rect(b, x - 7, base - 7, x - 5, base - 5, "STONE", None, "box")
    vline(b, x + 6, base - 10, base - 6, (60, 50, 40, 255)); rect(b, x + 5, base - 6, x + 7, base - 4, "CLAY", None, "box")


# ====================================================================== ยุคเหล็ก (นอร์ส)
def n_long(b, x0, x1, base, wall_h, roof_h, roof="STRAW", hip=None, door=True, shields=0, heads=True, smoke=True, porch=False):
    """เรือนยาว: ผนังไม้ตั้งเตี้ย บนฐานหิน หลังคาใหญ่ทรงปั้นหยาสันแอ่น + ไม้ไขว้หัวมังกร"""
    top = base - wall_h + 1
    wall(b, x0, top, x1, base, "WOODDK", "plank_v")
    hline(b, x0, x1, base, pal("COBBLE")[1]); hline(b, x0 + 1, x1 - 1, base - 1, pal("COBBLE")[2])
    eave = top
    ridge = eave - roof_h
    hip = hip if hip is not None else max(2, roof_h // 2)
    pat = "turf" if roof == "TURF" else "thatch"
    roof_band(b, x0, x1, eave, ridge, roof, pat, over=3, hip=hip, sag=1, fringe=True)
    if roof == "TURF":   # ดอกไม้ป่าบนหลังคาหญ้า
        for i in range(4):
            put(b, b.rnd.randint(x0 + hip, x1 - hip), b.rnd.randint(ridge + 2, eave - 3), (236, 226, 120, 255) if i % 2 else (230, 140, 170, 255))
    cx = (x0 + x1) // 2
    if heads:
        wp = pal("WOODDK")
        for ex, sd in ((x0 - 3 + hip, -1), (x1 + 3 - hip, 1)):
            for k in range(4):
                put(b, ex + sd * (k - 1), ridge - k, wp[2]); put(b, ex - sd * (k - 1), ridge - k, wp[1])
            put(b, ex + sd * 3, ridge - 4, wp[2]); put(b, ex + sd * 4, ridge - 3, wp[2])     # หัวมังกรม้วน
    if smoke:
        hline(b, cx - 1, cx + 1, ridge + 1, (40, 28, 18, 255))
        for i, (dx, dy) in enumerate(((0, -1), (1, -3), (0, -5), (2, -6))): put(b, cx + dx, ridge + dy, (226, 226, 232, 160 - i * 35))
    if shields:
        xs = [x0 + 3 + i * (x1 - x0 - 6) // max(1, shields - 1) for i in range(shields)] if shields > 1 else [x0 + 3]
        for sx in xs:
            if door and abs(sx - cx) < 4: continue
            ell(b, sx - 1, top + 2, sx + 1, top + 4, "KC", None, None)
            put(b, sx, top + 3, pal("IRON")[3])
    if door:
        if porch:
            rect(b, cx - 3, base - 7, cx + 3, base, "WOODDK", "plank_v", "box")
            gable_front(b, cx, base - 6, 5, 5, "WOODDK", roof, "plank_v")
        door_(b, cx, base, 3, 4 if wall_h <= 6 else 5, "WOOD", "WOODDK", arch=False, step="COBBLE")
        put(b, cx - 2, base - 6 if wall_h > 6 else base - 5, KC); put(b, cx + 2, base - 6 if wall_h > 6 else base - 5, KC)
    contact_shadow(b, x0, x1, base)
    return ridge


def dragon_cross(b, x, y):
    wp = pal("WOODDK")
    for k in range(4): put(b, x - k + 1, y - k, wp[2]); put(b, x + k - 1, y - k, wp[1])
    put(b, x - 3, y - 4, wp[2]); put(b, x + 3, y - 4, wp[1])


def stave_tiers(b, cx, base, w, tier_h, tiers, wall_p="WOODDK"):
    """โบสถ์ไม้ซ้อนชั้น: ผนังไม้ + หลังคาไม้แผ่นซ้อนลดหลั่น + ยอดแหลม"""
    y = base
    for i in range(tiers):
        ww = w - i * 3
        wt = y - tier_h // 2
        wall(b, cx - ww + 2, wt, cx + ww - 2, y, wall_p, "plank_v")
        eave = wt
        ridge = eave - tier_h + 1
        roof_band(b, cx - ww + 2, cx + ww - 2, eave, ridge, "SHINGLE", "shingle", over=2, hip=3)
        dragon_cross(b, cx - ww + 3, ridge); dragon_cross(b, cx + ww - 3, ridge)
        y = ridge + 1
    sp_h = tier_h + 4
    poly(b, [(cx - 3, y + 1), (cx, y - sp_h), (cx + 3, y + 1)], "SHINGLE", "shingle", "round")
    vline(b, cx, y - sp_h - 3, y - sp_h, pal("GOLD")[3]); hline(b, cx - 1, cx + 1, y - sp_h - 2, pal("GOLD")[3])
    return y - sp_h - 3


def runestone(b, x, base, h=7):
    poly(b, [(x - 2, base), (x - 2, base - h + 2), (x, base - h), (x + 2, base - h + 2), (x + 2, base)], "STONE", None, "box")
    for y in range(base - h + 2, base - 1, 2): put(b, x, y, KC if y % 4 else pal("STONE")[0])


# ====================================================================== ยุคอาณาจักร
def timber_frame(b, x0, y0, x1, y1, step=5, tp="WOODDK", braces=True):
    t = pal(tp)
    vline(b, x0, y0, y1, t[0]); vline(b, x1, y0, y1, t[0])
    hline(b, x0, x1, y0, t[1]); hline(b, x0, x1, y1, t[1])
    for x in range(x0 + step, x1 - 1, step): vline(b, x, y0, y1, t[2])
    if braces:
        hh = y1 - y0
        for k in range(1, min(step, hh)):
            put(b, x0 + k, y1 - k, t[2]); put(b, x1 - k, y1 - k, t[2])


def k_house(b, x0, x1, base, floors=1, fh=8, roof_h=9, gable=None, chim=None, stone_ground=True, door_x=None,
            win_xs=(), roof="KC", rpat="tile", jetty=1, upper="timber", shutters=None, hip=1, flowerboxes=False, door_w=3):
    """บ้านยุคอาณาจักร: ชั้นล่างหิน/ปูน ชั้นบนโครงไม้ยื่น + หลังคาสีอาณาจักร + จั่วหน้า + ปล่องไฟ"""
    gtop = base - fh + 1
    if stone_ground:
        wall(b, x0, gtop, x1, base, "STONEW", "ashlar")
    else:
        wall(b, x0, gtop, x1, base, "PLASTER", "speck"); timber_frame(b, x0, gtop, x1, base - 1)
    hline(b, x0 - 1, x1 + 1, base, pal("COBBLE")[1])
    floor_tops = [gtop]
    y = gtop; ox = 0
    for f in range(1, floors):
        ox += jetty
        ft = y - fh
        if upper == "timber":
            wall(b, x0 - ox, ft, x1 + ox, y - 1, "PLASTER", "speck")
            timber_frame(b, x0 - ox, ft, x1 + ox, y - 1)
        else:
            wall(b, x0 - ox, ft, x1 + ox, y - 1, "STONEW", "ashlar")
        hline(b, x0 - ox, x1 + ox, y - 1, pal("WOODDK")[1])
        darken(b, x0 - ox + 1, x1 + ox - 1, y, 0.6)
        floor_tops.append(ft)
        y = ft
    eave = y
    ridge = eave - roof_h
    if chim is not None:   # ปล่องไฟอยู่ผืนหลัง: วาดก่อนหลังคา
        chimney(b, chim, ridge - 4, ridge + 2, "BRICK")
    roof_band(b, x0 - ox, x1 + ox, eave, ridge, roof, rpat, over=2, hip=hip)
    if gable:
        gx, ghw, gh = gable
        gable_front(b, gx, eave, ghw, gh, "PLASTER", roof, "speck", timber="WOODDK")
        window(b, gx - 1, eave - gh // 2 - 1, 2, 2, "lit", "WOODDK", sill=None)
    # หน้าต่าง/ประตู (ตรงแนวกันทุกชั้น)
    cx = (x0 + x1) // 2
    dx = cx if door_x is None else door_x
    for i, ft in enumerate(floor_tops):
        for wx in win_xs:
            if i == 0 and abs(wx + 1 - dx) < 4: continue
            window(b, wx, ft + 2, 2, 3 if fh >= 8 else 2, "lit", "WOODDK", "PLASTER", shutters=shutters if i > 0 or not stone_ground else shutters)
            if flowerboxes and i > 0: flowerbox(b, wx - 1, wx + 2, ft + 6)
    door_(b, dx, base, door_w, min(6, fh - 2), "WOODDK", "STONEW", arch=True, step="STONE")
    contact_shadow(b, x0, x1, base)
    return ridge


def round_tower(b, cx, base, r, h, roof="KC", roof_h=None, wall_p="STONEW", slits=True, crenel=False, rpat="slate", finial=True):
    """หอกลมหิน + หลังคากรวย (หรือใบเสมา)"""
    top = base - h + 1
    cylinder(b, cx, top, base, r, wall_p, "ashlar", curve=1)
    if slits:
        for y in range(top + 4, base - 4, 7):
            vline(b, cx, y, y + 2, (30, 26, 30, 255)); put(b, cx - 1, y + 1, pal(wall_p)[3])
    if crenel:
        battlements(b, cx - r - 1, cx + r + 1, top, wall_p, 3, 1)
        return top - 4
    rh = roof_h or int(r * 2.2)
    roof_cone(b, cx, top + 1, r + 2, rh, roof, rpat, curve=2)
    if finial:
        vline(b, cx, top + 1 - rh - 3, top + 1 - rh, pal("GOLD")[2]); put(b, cx, top - rh - 3, pal("GOLD")[4])
    return top - rh - 2


def keep(b, x0, x1, base, h, wall_p="STONEW", crenel=True, wins=True):
    top = base - h + 1
    wall(b, x0, top, x1, base, wall_p, "ashlar")
    pp = pal(wall_p)
    vline(b, x0 + 1, top + 1, base - 1, pp[4]); vline(b, x1 - 1, top + 1, base - 1, pp[1])   # มุมหินมุม
    if crenel: battlements(b, x0 - 1, x1 + 1, top, wall_p)
    if wins:
        cx = (x0 + x1) // 2
        for y in range(top + 4, base - 6, 7):
            for wx in ((cx - 1,) if x1 - x0 < 12 else (x0 + 3, x1 - 4)):
                window(b, wx, y, 2, 3, "lit", "STONE", None, arch=True)
    return top


def gatehouse(b, cx, base, w, h, wall_p="STONEW"):
    top = keep(b, cx - w, cx + w, base, h, wall_p, True, False)
    gw = max(3, w - 2)
    frect(b, cx - gw // 2 - 1, base - h // 2, cx + gw // 2 + 1, base, pal(wall_p)[0])
    for y in range(base - h // 2 + 1, base + 1):
        for x in range(cx - gw // 2, cx + gw // 2 + 1):
            put(b, x, y, (40, 32, 30, 255) if (x + y) % 2 else pal("IRON")[2])   # ประตูซี่เหล็ก
    hline(b, cx - gw // 2, cx + gw // 2, base - h // 2, pal(wall_p)[0])
    put(b, cx - gw // 2, base - h // 2 + 1, pal(wall_p)[0]); put(b, cx + gw // 2, base - h // 2 + 1, pal(wall_p)[0])
    return top


# ====================================================================== ยุคเวทมนตร์
def m_tower(b, cx, base, r, h, roof_h, bend=2, roof="MROOF", wall_p="MSTONE", door=True, wins=True, trim=True, finial="star"):
    """หอคอยเวท: ผนังหินม่วงทรงกลม + หลังคาหมวกแม่มดยอดงอ + ขอบสีอาณาจักร + หน้าต่างรูน"""
    top = base - h + 1
    cylinder(b, cx, top, base, r, wall_p, "ashlar", curve=1)
    if wins:
        for y in range(top + 3, base - 5, 6):
            window(b, cx - 1 if r < 6 else cx - 3, y, 2, 2, "rune", "MSTONE", None, arch=True)
            if r >= 6: window(b, cx + 2, y, 2, 2, "rune", "MSTONE", None, arch=True)
    if door:
        door_(b, cx, base, 3, 5, "MTEAL", "MROOF", arch=True, step="MSTONE", kind="plank")
    eave = top + 1
    roof_cone(b, cx, eave, r + 2, roof_h, roof, "slate", curve=2, bend=bend)
    if trim:
        for i in range(-(r + 1), r + 2):
            y = eave + int(round(2 * math.sqrt(max(0, 1 - (i / (r + 2.0)) ** 2))))
            put(b, cx + i, y, KC if i % 3 else GOLDPX)
    tip = (cx + bend, eave - roof_h)
    if finial == "star":
        put(b, tip[0], tip[1] - 1, GOLDPX); put(b, tip[0], tip[1] - 2, (255, 246, 190, 255))
        put(b, tip[0] - 1, tip[1] - 2, GOLDPX); put(b, tip[0] + 1, tip[1] - 2, GOLDPX); put(b, tip[0], tip[1] - 3, GOLDPX)
    elif finial == "orb":
        put(b, tip[0], tip[1] - 1, RUNE[3]); put(b, tip[0], tip[1] - 2, RUNE[4])
    return top


def m_hall(b, x0, x1, base, wall_h, roof_h, door_x=None, roof="MROOF", wins=True, hip=None):
    """อาคารเวทผังสี่เหลี่ยม: หลังคาสูงชันปั้นหยา + ขอบทอง"""
    top = base - wall_h + 1
    wall(b, x0, top, x1, base, "MSTONE", "ashlar")
    roof_band(b, x0, x1, top, top - roof_h, roof, "slate", over=2, hip=hip if hip is not None else roof_h // 2)
    for x in range(x0 - 1, x1 + 2):
        put(b, x, top, KC if (x - x0) % 3 else GOLDPX)
    cx = (x0 + x1) // 2 if door_x is None else door_x
    if wins:
        for wx in range(x0 + 2, x1 - 2, 5):
            if abs(wx + 1 - cx) < 4: continue
            window(b, wx, top + 3, 2, 3, "rune", "MSTONE", None, arch=True)
    door_(b, cx, base, 3, min(5, wall_h - 2), "MTEAL", "MROOF", arch=True, step="MSTONE")
    contact_shadow(b, x0, x1, base)
    return top - roof_h


def float_crystal(b, x, y, p="RUNE", h=6):
    poly(b, [(x, y), (x + 2, y - h // 2), (x, y - h), (x - 2, y - h // 2)], p, None, "box")
    put(b, x - 1, y - h // 2, pal(p)[4]); put(b, x, y - h + 1, pal(p)[4])
    put(b, x, y + 2, tuple(pal(p)[2][:3]) + (110,)); put(b, x, y + 3, tuple(pal(p)[2][:3]) + (60,))


def crystal_cluster(b, x, base, p="RUNE"):
    for dx, h in ((-2, 4), (0, 7), (2, 5)):
        poly(b, [(x + dx - 1, base), (x + dx, base - h), (x + dx + 1, base)], p, None, "box")
    put(b, x, base - 5, pal(p)[4])


def mushroom_house(b, cx, base, r, stalk_h, cap="#c03a6a"):
    rect(b, cx - r + 3, base - stalk_h + 1, cx + r - 3, base, "BONE", "speck", "round")
    door_(b, cx, base, 3, 4, "WOOD", "WOODDK", arch=True, step="MSTONE")
    window(b, cx + 2, base - stalk_h + 3, 2, 2, "rune", "WOODDK", None, arch=True) if r > 6 else None
    cy = base - stalk_h + 1
    m, d = mask(b); d.pieslice((cx - r, cy - r, cx + r, cy + r // 2 + 2), 180, 360, fill=255)
    d.ellipse((cx - r, cy - 3, cx + r, cy + 2), fill=255)
    paint(b, m, cap, None, "sphere", cx=cx, cy=cy - r // 2, r=r)
    for dx, dy in ((-r // 2, -r // 2), (r // 3, -r + 2), (r // 2 + 1, -2), (-r + 3, -1), (0, -r // 3)):
        put(b, cx + dx, cy + dy, (255, 244, 230, 255)); put(b, cx + dx + 1, cy + dy, (230, 214, 200, 255))
    hline(b, cx - r + 2, cx + r - 2, cy + 2, pal(cap)[1])


def magic_lamp(b, x, base, h=6):
    vline(b, x, base - h, base, pal("MROOF")[2])
    put(b, x, base - h - 1, RUNE[3]); put(b, x, base - h - 2, RUNE[4]); put(b, x - 1, base - h - 1, tuple(RUNE[2][:3]) + (140,)); put(b, x + 1, base - h - 1, tuple(RUNE[2][:3]) + (140,))


def rune_circle(b, cx, base, rx, ry=2):
    for i in range(0, 360, 20):
        a = math.radians(i)
        put(b, cx + int(round(rx * math.cos(a))), base + int(round(ry * math.sin(a))) - 1, tuple(RUNE[2][:3]) + (200,))


# ====================================================================== ยุคดวงดาว
def pod(b, x0, x1, base, h, top_d=3, glass_band=True, door_x=None, kc_strip=True, rad=3):
    """แคปซูลโลหะขาวมน: ผนังหน้า + พื้นผิวบน (เห็นจากบน) + แถบกระจก + แถบไฟสีอาณาจักร"""
    top = base - h + 1
    m, d = mask(b)
    d.rounded_rectangle((x0, top - top_d, x1, base), radius=rad, fill=255)
    paint(b, m, "ALLOY", "panel", "box", bottom_dark=True)
    ap = pal("ALLOY")
    m, d = mask(b); d.rounded_rectangle((x0 + 1, top - top_d + 1, x1 - 1, top + 1), radius=max(1, rad - 1), fill=255)
    paint(b, m, ap, None, None, outline=False, base_tone=4)
    hline(b, x0 + 2, x1 - 2, top + 2, ap[1])
    if glass_band:
        gp = pal("GLASS")
        for y in (top + 4, top + 5):
            for x in range(x0 + 2, x1 - 1):
                put(b, x, y, gp[3] if (x - y) % 7 in (0, 1) else (gp[2] if y == top + 4 else gp[1]))
        hline(b, x0 + 2, x1 - 2, top + 6, ap[1])
    if kc_strip:
        for x in range(x0 + 2, x1 - 1): put(b, x, base - 1, KC)
    if door_x is not None:
        frect(b, door_x - 2, base - 6, door_x + 2, base - 1, pal("STEEL")[0])
        frect(b, door_x - 1, base - 5, door_x + 1, base - 2, pal("GLASS")[1])
        put(b, door_x - 1, base - 5, pal("GLASS")[4]); vline(b, door_x, base - 5, base - 2, pal("STEEL")[2])
    return top - top_d


def glass_dome(b, cx, base, rx, ry=None, frame=True):
    ry = ry or rx
    m, d = mask(b); d.pieslice((cx - rx, base - ry, cx + rx, base + ry), 180, 360, fill=255)
    paint(b, m, "GLASS", None, "sphere", cx=cx, cy=base - ry * 0.4, r=rx)
    gp = pal("GLASS")
    for i in range(max(2, rx // 2)):   # แสงสะท้อนโค้ง
        put(b, cx - rx // 2 + i // 2, base - ry + 2 + i, gp[4])
    if frame:
        for k in (-rx // 2, rx // 2):
            for y in range(base - int(ry * math.sqrt(max(0, 1 - (k / rx) ** 2))) + 1, base):
                put(b, cx + k, y, pal("ALLOY")[2])
    hline(b, cx - rx, cx + rx, base, pal("ALLOY")[1])


def antenna(b, x, top, h):
    sp = pal("STEEL")
    vline(b, x, top, top + h, sp[3]); put(b, x, top - 1, (255, 70, 70, 255))
    hline(b, x - 1, x + 1, top + 2, sp[3]); hline(b, x - 2, x + 2, top + 4, sp[2])


def dish(b, x, base):
    sp = pal("STEEL")
    vline(b, x, base - 3, base, sp[2])
    for i in range(-3, 4): put(b, x + i, base - 4 - (abs(i) == 3) - (abs(i) >= 2), pal("ALLOY")[3 if i < 0 else 2])
    put(b, x + 1, base - 6, sp[3]); put(b, x + 2, base - 7, (255, 70, 70, 255))


def solar(b, x0, x1, y):
    poly(b, [(x0, y), (x1, y), (x1 - 2, y - 3), (x0 + 2, y - 3)], [(20, 26, 50, 255), (30, 50, 110, 255), (44, 74, 150, 255), (90, 130, 210, 255), (160, 200, 250, 255)], None, "box")
    for x in range(x0 + 3, x1 - 2, 3): vline(b, x, y - 2, y - 1, (20, 30, 70, 255))


def hover_pad(b, x0, x1, base, lights=True):
    ell(b, x0, base - 2, x1, base + 2, "STEEL", None, "box")
    if lights:
        for x in range(x0 + 2, x1 - 1, 3): put(b, x, base + 1, RUNE[3])


def spire(b, cx, base, h, w=2):
    poly(b, [(cx - w, base), (cx, base - h), (cx + w, base)], "ALLOY", None, "round")
    put(b, cx, base - h - 1, (255, 70, 70, 255))


def holo_tree(b, x, base):
    vline(b, x, base - 3, base, pal("STEEL")[2])
    ell(b, x - 3, base - 9, x + 3, base - 3, "#5ad0a0", None)


# ====================================================================== บ้าน
def house(b, era, size):
    """size: 0 เล็ก · 1 กลาง · 2 สองชั้น · 3 มีสวน"""
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":
        if size == 0:
            s_hut(b, cx, base, 7, 7, 12)
            woodpile(b, W - 5, base)
        elif size == 1:
            s_hut(b, cx - 2, base, 8, 8, 14)
            firepit(b, W - 4, base); pot(b, 1, base, "CLAY")
        elif size == 2:
            s_hut(b, cx, base, 8, 9, 19, tiers=True)
            drying_rack(b, 0, base, 5); pot(b, W - 5, base, "CLAY")
        else:
            wattle_fence(b, 17, W - 1, base, 3)
            for x in range(19, W - 2, 3): put(b, x, base - 4, pal("LEAF")[3]); put(b, x, base - 5, pal("LEAF")[4])
            s_hut(b, 10, base, 8, 8, 14)
            drying_rack(b, 22, base - 4, 6)
        return
    if era == "bronze":
        if size == 0:
            b_block(b, 3, 20, base, 10, 5, door=7, wins=[(13, base - 6)], kc_band=False)
            pot(b, W - 4, base)
            canopy(b, 12, 18, base - 14, 3)
        elif size == 1:
            b_block(b, 3, 22, base, 10, 5, door=8, wins=[(15, base - 6)])
            b_block(b, 3, 12, base - 14, 6, 4, door=None, wins=[(6, base - 18)], vigas=False)
            stairs_side(b, 23, base, 6, "MUD", -1)
            awning(b, 14, 21, base - 10, 2, "KC")
            pot(b, W - 4, base)
        elif size == 2:
            b_block(b, 3, 22, base, 10, 4, door=12, wins=[(5, base - 6), (17, base - 6)], kc_band=True)
            b_block(b, 5, 20, base - 14, 9, 4, wins=[(8, base - 20), (15, base - 20)])
            canopy(b, 8, 18, base - 27, 3)
        else:
            palm(b, 23, base - 4, 13)
            b_block(b, 2, 17, base, 11, 5, door=7, wins=[(12, base - 7)])
            rect(b, 17, base - 4, W - 2, base, "MUD", "daub", "box")      # กำแพงลาน
            hline(b, 18, W - 3, base - 3, pal("MUD")[4])
            pot(b, 20, base - 5); pot(b, 25, base - 5, "TERRA")
            awning(b, 4, 11, base - 9, 2, "KC")
        return
    if era == "iron":
        if size == 0:
            n_long(b, 4, 19, base, 5, 10, "TURF", hip=4, shields=0)
            woodpile(b, W - 4, base)
        elif size == 1:
            n_long(b, 3, 24, base, 6, 12, "STRAW", shields=2)
            barrel(b, 0, base)
        elif size == 2:   # บ้านสองชั้นแบบยุ้งลอยฟ้า (loft) ชั้นบนยื่นมีระเบียง
            top = base - 9
            wall(b, 6, top, 19, base, "LOG", "log")
            hline(b, 5, 20, base, pal("COBBLE")[1])
            door_(b, 12, base, 3, 5, "WOOD", "WOODDK", arch=False, step="COBBLE")
            window(b, 16, top + 3, 2, 2, "lit", "WOODDK", None)
            ut = top - 7
            wall(b, 4, ut, 21, top - 1, "WOODDK", "plank_v")
            hline(b, 4, 21, top - 1, pal("WOOD")[1]); darken(b, 6, 19, top, 0.6)
            for x in range(5, 21, 2): vline(b, x, top - 4, top - 2, pal("WOOD")[3])      # ราวระเบียง
            hline(b, 4, 21, top - 4, pal("WOOD")[3])
            window(b, 8, ut + 2, 2, 2, "lit", "WOODDK", None); window(b, 16, ut + 2, 2, 2, "lit", "WOODDK", None)
            roof_band(b, 4, 21, ut, ut - 12, "SHINGLE", "shingle", over=2, hip=4, sag=1)
            dragon_cross(b, 4 + 2, ut - 12); dragon_cross(b, 21 - 2, ut - 12)
            contact_shadow(b, 6, 19, base)
        else:
            wattle_fence(b, 20, W - 1, base, 3)
            n_long(b, 2, 19, base, 6, 11, "TURF", shields=1)
            woodpile(b, 22, base - 4); hay(b, 26, base - 1)
        return
    if era == "kingdom":
        if size == 0:
            k_house(b, 5, 18, base, 1, 8, 9, chim=14, door_x=8, win_xs=(13,), shutters="WOOD")
            barrel(b, 19, base)
        elif size == 1:
            k_house(b, 4, 23, base, 1, 9, 10, gable=(13, 5, 8), chim=19, door_x=13, win_xs=(6, 18), shutters="WOOD")
            flowers(b, 1, base, 2); flowers(b, W - 4, base, 2)
        elif size == 2:
            k_house(b, 5, 20, base, 2, 8, 9, gable=None, chim=17, door_x=12, win_xs=(7, 16), flowerboxes=True)
        else:
            fence(b, 20, W - 1, base, "WOODLT")
            tree(b, 27, base - 3, 3, 3)
            k_house(b, 3, 18, base, 1, 8, 9, gable=(10, 4, 7), chim=15, door_x=10, win_xs=(5, 14), shutters="WOOD")
            flowers(b, 21, base, 4)
        return
    if era == "magic":
        if size == 0:
            m_tower(b, cx, base, 6, 9, 13, bend=3)
            crystal_cluster(b, W - 3, base)
        elif size == 1:
            m_hall(b, 2, 16, base, 8, 8, door_x=9)
            m_tower(b, 21, base, 5, 14, 13, bend=3, door=False)
            magic_lamp(b, 0, base)
        elif size == 2:
            m_tower(b, cx, base, 7, 16, 14, bend=-3, wins=True)
            pp = pal("MROOF")
            hline(b, cx - 9, cx + 9, base - 8, pp[3]); hline(b, cx - 9, cx + 9, base - 7, pp[1])   # ระเบียงวงแหวน
            for x in range(cx - 9, cx + 10, 2): put(b, x, base - 9, pp[2])
            float_crystal(b, W - 2, base - 18, "RUNE", 5)
        else:
            mushroom_house(b, 11, base, 9, 8)
            crystal_cluster(b, 24, base); magic_lamp(b, 28, base, 7)
            for x in (20, 30): put(b, x, base, pal("LEAF")[3]); put(b, x, base - 1, (200, 130, 240, 255))
            mushroom_house(b, 25, base - 9, 3, 2, "#7a5ad0") if False else None
        return
    if era == "star":
        if size == 0:
            hover_pad(b, 3, W - 4, base)
            pod(b, 5, W - 6, base - 1, 8, 3, door_x=cx)
            glass_dome(b, cx, base - 12, 4)
            antenna(b, W - 7, base - 18, 6)
        elif size == 1:
            hover_pad(b, 2, W - 3, base)
            pod(b, 3, W - 4, base - 1, 9, 4, door_x=9)
            glass_dome(b, 17, base - 14, 5)
            solar(b, 4, 11, base - 13); antenna(b, W - 6, base - 20, 6)
        elif size == 2:   # จานบินบนเสา
            rect(b, cx - 2, base - 12, cx + 2, base, "ALLOY", None, "round")
            frect(b, cx - 1, base - 5, cx + 1, base - 1, pal("GLASS")[1]); put(b, cx - 1, base - 5, pal("GLASS")[4])
            hover_pad(b, cx - 6, cx + 6, base)
            ell(b, 1, base - 20, W - 2, base - 10, "ALLOY", "panel", "box")
            gp = pal("GLASS")
            for x in range(4, W - 4): put(b, x, base - 15, gp[3] if x % 5 == 0 else gp[2]); put(b, x, base - 14, gp[1])
            for x in range(3, W - 3, 3): put(b, x, base - 12, KC)
            glass_dome(b, cx, base - 18, 7)
            antenna(b, cx, base - 31, 5)
        else:
            hover_pad(b, 1, 20, base)
            pod(b, 2, 19, base - 1, 9, 3, door_x=8)
            glass_dome(b, 25, base, 6, 7)
            for x, h in ((23, 4), (26, 5)): vline(b, x, base - h, base - 1, pal("LEAF")[3]); put(b, x, base - h - 1, pal("LEAF")[4])
            antenna(b, 16, base - 17, 5)
        return


def shack(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":
        s_tent(b, cx - 1, base, 7, 13); firepit(b, W - 3, base)
    elif era == "bronze":
        b_block(b, 3, 15, base, 7, 3, door=7, vigas=False, cornice=False)
        for x in (15, 18): vline(b, x, base - 6, base, pal("WOOD")[1])
        hline(b, 14, 19, base - 7, pal("STRAW")[3]); hline(b, 14, 19, base - 6, pal("STRAW")[1])
    elif era == "iron":
        n_long(b, 4, 15, base, 4, 7, "TURF", hip=3, shields=0, heads=False, smoke=False)
    elif era == "kingdom":
        wall(b, 4, base - 5, 15, base, "WOOD", "plank_v")
        roof_band(b, 4, 15, base - 5, base - 12, "STRAW", "thatch", over=2, hip=1, fringe=True)
        door_(b, 8, base, 3, 4, "WOODDK", "WOOD", arch=False, step=None)
        crate(b, W - 4, base)
    elif era == "magic":
        mushroom_house(b, cx - 1, base, 7, 6, "#7a4ad0")
        put(b, W - 2, base - 1, RUNE[3])
    else:
        hover_pad(b, 2, W - 3, base)
        pod(b, 4, W - 5, base - 1, 7, 3, glass_band=False, door_x=cx)
        dish(b, W - 5, base - 9)


def rowhouse(b, era):
    base = base_y(b); W = b.w
    if era == "kingdom":
        k_house(b, 27, 38, base, 2, 7, 8, gable=(32, 5, 7), chim=None, door_x=31, win_xs=(29, 34), roof="KC")
        k_house(b, 2, 13, base, 2, 7, 8, gable=(7, 5, 7), chim=None, door_x=6, win_xs=(4, 9), roof="KC", stone_ground=False)
        k_house(b, 14, 26, base, 2, 8, 8, gable=(20, 5, 7), chim=24, door_x=20, win_xs=(16, 22), roof="KC")
        return
    if era == "bronze":
        b_block(b, 2, 37, base, 10, 4, door=None, wins=[(5, base - 6), (34, base - 6)])
        for dx in (10, 20, 30): door_(b, dx, base, 3, 6, "WOOD", "WOOD", arch=False, step="SAND", kind="hole")
        b_block(b, 12, 27, base - 13, 7, 3, wins=[(15, base - 18), (23, base - 18)], vigas=False)
        awning(b, 6, 13, base - 9, 2, "KC"); awning(b, 26, 33, base - 9, 2, "KC")
        return
    if era == "iron":
        n_long(b, 3, 36, base, 6, 13, "STRAW", shields=3)
        for x in (10, 29): door_(b, x, base, 3, 4, "WOOD", "WOODDK", arch=False, step="COBBLE")
        return
    if era == "magic":
        for i, (x0, x1) in enumerate(((2, 13), (14, 25), (26, 37))):
            m_hall(b, x0, x1, base, 9 + (i == 1) * 3, 10 + (i == 1) * 2, hip=3)
        return
    if era == "star":
        hover_pad(b, 1, W - 2, base)
        pod(b, 2, W - 3, base - 1, 10, 3, door_x=None)
        for dx in (9, 20, 31):
            frect(b, dx - 2, base - 7, dx + 2, base - 2, pal("STEEL")[0]); frect(b, dx - 1, base - 6, dx + 1, base - 3, pal("GLASS")[1]); put(b, dx - 1, base - 6, pal("GLASS")[4])
        for dx in (9, 20, 31): glass_dome(b, dx, base - 14, 4)
        antenna(b, W - 5, base - 22, 6)
        return
    s_hut(b, 8, base, 6, 7, 11); s_hut(b, 31, base, 6, 7, 11, kc=False); s_hut(b, 20, base, 7, 8, 14)


def mansion(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":
        palisade(b, 0, W - 1, base - 6, 6)
        s_hut(b, cx, base, 11, 9, 18, tiers=True)
        skull(b, cx - 1, base - 9)
        totem(b, 3, base, 14); totem(b, W - 4, base, 14)
        return
    if era == "bronze":
        b_block(b, 2, W - 3, base, 12, 4, door=None, kc_band=True)
        b_block(b, 7, W - 8, base - 16, 8, 4, wins=[(10, base - 21), (W - 12, base - 21)])
        canopy(b, 12, W - 13, base - 28, 3)
        # ซุ้มเสาหน้าบ้าน
        rect(b, 5, base - 11, W - 6, base - 9, "SAND", None, "box", base_tone=3)
        for x in range(7, W - 6, 5): lotus_column(b, x, base - 8, base)
        frect(b, cx - 2, base - 6, cx + 2, base - 1, HOLE); hline(b, cx - 3, cx + 3, base, pal("SAND")[3])
        palm(b, 0, base, 14); palm(b, W - 3, base, 13)
        return
    if era == "iron":
        n_long(b, 2, W - 3, base, 8, 15, "STRAW", shields=4, porch=True)
        flagpole(b, W - 3, base - 26, 12)
        return
    if era == "kingdom":
        # คฤหาสน์หิน 2 ชั้น หลังคาปั้นหยากว้าง + จั่วกลาง + มุขเสาหน้า + ปล่องไฟคู่
        top = base - 16
        ridge = top - 11
        chimney(b, 6, ridge - 3, ridge + 3); chimney(b, W - 9, ridge - 3, ridge + 3)
        wall(b, 3, top, W - 4, base, "STONEW", "ashlar")
        sp = pal("STONEW")
        for qx in (4, W - 5): vline(b, qx, top + 1, base - 1, sp[4])      # หินมุม
        hline(b, 3, W - 4, base - 8, sp[1]); hline(b, 3, W - 4, base - 9, sp[4])
        roof_band(b, 3, W - 4, top, ridge, "KC", "tile", over=2, hip=5)
        gable_front(b, cx, top, 7, 9, "STONEW", "KC", "ashlar")
        window(b, cx - 1, top - 5, 2, 2, "lit", "STONE", None, arch=True)
        for wx in (6, 11, W - 13, W - 8):
            window(b, wx, top + 2, 2, 3, "lit", "STONE", "STONEW", arch=True)
            window(b, wx, base - 6, 2, 3, "lit", "STONE", "STONEW", arch=True)
        window(b, cx - 1, top + 2, 2, 3, "lit", "STONE", "STONEW", arch=True)
        # มุขหน้า: เสาคู่ + ชายคาเล็ก
        rect(b, cx - 5, base - 8, cx + 5, base - 7, "STONEW", None, "box", base_tone=3)
        for px_ in (cx - 4, cx + 4): rect(b, px_ - 1, base - 6, px_, base, "PLASTER", None, "box")
        door_(b, cx, base, 4, 5, "WOODDK", "STONE", arch=True, step="STONE")
        banner(b, cx - 6, top + 2, 2, 5); banner(b, cx + 5, top + 2, 2, 5)
        hline(b, cx - 4, cx + 4, base + 1, pal("STONE")[3])
        bush(b, 0, base, 3, 4); bush(b, W - 3, base, 3, 4)
        contact_shadow(b, 3, W - 4, base)
        return
    if era == "magic":
        m_tower(b, 6, base, 5, 18, 13, bend=-2, door=False)
        m_tower(b, W - 7, base, 5, 18, 13, bend=2, door=False)
        m_hall(b, 10, W - 11, base, 11, 9, hip=4)
        m_tower(b, cx, base - 11, 5, 9, 14, bend=3, door=False, wins=True)
        float_crystal(b, cx + 9, base - 26, "#ff9aff", 6)
        return
    hover_pad(b, 1, W - 2, base)
    pod(b, 2, W - 3, base - 1, 11, 3, door_x=cx)
    pod(b, 8, W - 9, base - 15, 8, 3, kc_strip=False)
    glass_dome(b, cx, base - 26, 6)
    solar(b, 3, 10, base - 15); solar(b, W - 11, W - 4, base - 15)
    antenna(b, W - 6, base - 30, 7)


# ====================================================================== ศาลากลาง
def hall(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":
        palisade(b, 0, W - 1, base - 8, 7)
        s_hut(b, cx, base, 13, 10, 22, tiers=True)
        skull(b, cx - 1, base - 11)
        totem(b, 3, base, 17); totem(b, W - 4, base, 17)
        firepit(b, 9, base); firepit(b, W - 10, base)
        return
    if era == "bronze":   # ตำหนักขั้นบันได + ซุ้มเสา
        y, tops = ziggurat(b, cx, base, 3, 17, 4, 8, "MUD", 3, stair=True)
        b_block(b, cx - 5, cx + 5, y + 1, 6, 3, wins=[], vigas=False, kc_band=True)
        banner(b, cx - 1, y - 3, 3, 4)
        palm(b, 0, base, 14); palm(b, W - 3, base, 14)
        return
    if era == "iron":   # หอดื่มใหญ่ (mead hall)
        n_long(b, 3, W - 4, base, 8, 17, "STRAW", shields=4, porch=True)
        totem(b, 1, base, 12, kc=True)
        flagpole(b, W - 3, base - 28, 14)
        return
    if era == "kingdom":   # ศาลากลาง + หอนาฬิกา
        top = base - 15
        wall(b, 3, top, W - 4, base, "STONEW", "ashlar")
        for ax in range(6, W - 5, 6):   # ทางเดินโค้งชั้นล่าง
            frect(b, ax - 1, base - 5, ax + 2, base - 1, (60, 50, 46, 255)); put(b, ax - 1, base - 5, pal("STONEW")[2]); put(b, ax + 2, base - 5, pal("STONEW")[2])
        hline(b, 3, W - 4, base - 7, pal("STONEW")[1])
        wall(b, 2, top, W - 3, base - 8, "PLASTER", "speck"); timber_frame(b, 2, top, W - 3, base - 8, 6)
        for wx in range(5, W - 5, 6): window(b, wx, top + 2, 2, 3, "lit", "WOODDK", None)
        roof_band(b, 2, W - 3, top, top - 10, "KC", "tile", over=2, hip=2)
        tx0, tx1 = cx - 4, cx + 4
        wall(b, tx0, top - 16, tx1, top + 2, "STONEW", "ashlar")
        ell(b, cx - 3, top - 13, cx + 3, top - 7, "PLASTER", None, "box", base_tone=3)
        put(b, cx, top - 10, (30, 30, 30, 255)); put(b, cx, top - 11, (30, 30, 30, 255)); put(b, cx + 1, top - 10, (30, 30, 30, 255))
        roof_band(b, tx0, tx1, top - 16, top - 26, "KC", "slate", over=1, hip=5)
        vline(b, cx, top - 30, top - 26, pal("GOLD")[3])
        flagpole(b, cx, top - 34, 4, 4, 2)
        door_(b, cx, base, 4, 6, "WOODDK", "STONE", arch=True, step="STONE")
        contact_shadow(b, 3, W - 4, base)
        return
    if era == "magic":
        m_hall(b, 3, W - 4, base, 11, 11, hip=4)
        m_tower(b, cx, base - 11, 6, 10, 15, bend=3, door=False)
        for x in (1, W - 2): float_crystal(b, x, base - 16, "RUNE", 6)
        rune_circle(b, cx, base + 1, 8)
        return
    hover_pad(b, 1, W - 2, base)
    pod(b, 3, W - 4, base - 1, 12, 4, door_x=cx)
    glass_dome(b, cx, base - 17, 11, 10)
    spire(b, cx, base - 27, 6, 1)
    antenna(b, 6, base - 24, 7); antenna(b, W - 7, base - 24, 7)
    solar(b, 4, 11, base - 17)


# ====================================================================== ปราสาทราชา (เมืองหลวง) 84x84
def castle(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":   # ป้อมบนเนิน: รั้วซุงหลัง → กระท่อมใหญ่ → หอเสาสูง → รั้วหน้า + ประตู
        poly(b, [(0, base), (W - 1, base), (W - 8, base - 22), (8, base - 22)], "TURF", "turf", "box")
        palisade(b, 6, W - 7, base - 26, 12)
        s_hut(b, 20, base - 18, 9, 8, 15); s_hut(b, W - 21, base - 18, 9, 8, 15)
        s_hut(b, cx, base - 14, 17, 12, 30, tiers=True)
        skull(b, cx - 1, base - 26)
        for x in (5, W - 6):   # หอเสาสูง
            lp = pal("LOG")
            for xx in (x - 4, x + 4): vline(b, xx, base - 30, base, lp[1]); vline(b, xx + 1, base - 30, base, lp[2])
            for yy in range(base - 28, base, 6):
                for k in range(8): put(b, x - 4 + k, yy + k * 6 // 8, lp[3])
            rect(b, x - 6, base - 34, x + 6, base - 30, "LOG", "plank_v", "box")
            roof_cone(b, x, base - 34, 8, 11, "THATCH", "thatch", curve=2)
            flagpole(b, x, base - 52, 6, 4, 2)
        palisade(b, 12, cx - 7, base, 13); palisade(b, cx + 7, W - 13, base, 13)
        for x in (cx - 7, cx + 6):   # เสาประตู
            rect(b, x - 1, base - 17, x + 1, base, "LOG", "plank_v", "box")
        hline(b, cx - 8, cx + 8, base - 16, pal("LOG")[3]); hline(b, cx - 8, cx + 8, base - 15, pal("LOG")[1])
        banner(b, cx - 1, base - 14, 3, 5)
        totem(b, cx - 11, base, 18); totem(b, cx + 11, base, 18)
        firepit(b, cx - 3, base); firepit(b, cx + 3, base)
        return
    if era == "bronze":   # ซิกกูรัตหลวง + ตำหนักบนยอด + เสาโอเบลิสก์ + กำแพง
        rect(b, 2, base - 8, W - 3, base, "MUD", "daub", "box")
        hline(b, 3, W - 4, base - 7, pal("MUD")[4])
        y, tops = ziggurat(b, cx, base - 6, 5, 34, 6, 9, "MUD", 3, stair=True)
        b_block(b, cx - 8, cx + 8, y + 1, 9, 3, wins=[(cx - 5, y - 4), (cx + 4, y - 4)], vigas=False, kc_band=True)
        canopy(b, cx - 6, cx + 6, y - 11, 4)
        for x in (cx - 14, cx + 14): obelisk(b, x, base - 9, 20)
        pylon(b, cx - 15, cx - 5, base, 16); pylon(b, cx + 5, cx + 15, base, 16)
        frect(b, cx - 4, base - 10, cx + 4, base - 1, HOLE); hline(b, cx - 5, cx + 5, base - 11, pal("SAND")[3])
        for x in (cx - 13, cx - 7, cx + 7, cx + 13): banner(b, x - 1, base - 14, 3, 7)
        for x in (3, W - 5): palm(b, x, base, 18)
        return
    if era == "iron":   # ป้อมไม้ของจาร์ล: เนิน + รั้ว + โบสถ์ไม้ + หอดื่มใหญ่ + หอประตู
        poly(b, [(0, base), (W - 1, base), (W - 8, base - 20), (8, base - 20)], "TURF", "turf", "box")
        palisade(b, 6, W - 7, base - 24, 11)
        stave_tiers(b, cx + 22, base - 26, 8, 7, 2)
        n_long(b, 10, W - 22, base - 16, 9, 20, "STRAW", shields=5, porch=True)
        palisade(b, 4, cx - 9, base, 13); palisade(b, cx + 9, W - 5, base, 13)
        for x in (cx - 8, cx + 8):
            rect(b, x - 3, base - 22, x + 3, base, "WOODDK", "plank_v", "box")
            roof_band(b, x - 3, x + 3, base - 22, base - 30, "SHINGLE", "shingle", over=2, hip=3)
            dragon_cross(b, x, base - 30)
        hline(b, cx - 5, cx + 5, base - 17, pal("WOODDK")[2]); hline(b, cx - 5, cx + 5, base - 16, pal("WOODDK")[0])
        frect(b, cx - 4, base - 12, cx + 4, base - 1, HOLE)
        for x in range(cx - 4, cx + 5, 2): vline(b, x, base - 12, base - 1, pal("WOOD")[1])
        banner(b, cx - 1, base - 15, 3, 4)
        for x in (2, W - 3): runestone(b, x, base, 9)
        flagpole(b, cx - 8, base - 40, 8, 6, 3); flagpole(b, cx + 8, base - 40, 8, 6, 3)
        return
    if era == "kingdom":   # ปราสาทหิน: กำแพงหลัง+หอหลัง → ปราการกลาง → กำแพงหน้า+หอหน้า+ป้อมประตู
        wall(b, 12, base - 46, W - 13, base - 30, "STONEW", "ashlar"); battlements(b, 11, W - 12, base - 46, "STONEW")
        round_tower(b, 12, base - 28, 5, 30, roof_h=13); round_tower(b, W - 13, base - 28, 5, 30, roof_h=13)
        kt = keep(b, cx - 13, cx + 13, base - 14, 36)
        roof_band(b, cx - 11, cx + 11, kt - 3, kt - 15, "KC", "slate", over=1, hip=6)
        for tx in (cx - 12, cx + 12): round_tower(b, tx, kt + 6, 3, 12, roof_h=10)
        flagpole(b, cx, kt - 26, 10, 7, 4)
        banner(b, cx - 9, kt + 6, 3, 7); banner(b, cx + 7, kt + 6, 3, 7)
        wall(b, 6, base - 18, W - 7, base, "STONEW", "ashlar"); battlements(b, 5, W - 6, base - 18, "STONEW")
        gatehouse(b, cx, base, 9, 26)
        for x in (cx - 10, cx + 10): round_tower(b, x, base, 4, 28, roof_h=11)
        round_tower(b, 6, base, 6, 34, roof_h=15); round_tower(b, W - 7, base, 6, 34, roof_h=15)
        banner(b, cx - 1, base - 23, 3, 6)
        return
    if era == "magic":   # ปราสาทเวท: หอยอดงอหลายหอ + หอกลางสูงสุด + คริสตัลลอย
        m_tower(b, 14, base - 20, 6, 22, 16, bend=-3, door=False)
        m_tower(b, W - 15, base - 20, 6, 22, 16, bend=3, door=False)
        m_hall(b, 16, W - 17, base - 6, 14, 12, hip=6)
        m_tower(b, cx, base - 12, 9, 34, 24, bend=4, door=False)
        rect(b, 4, base - 10, W - 5, base, "MSTONE", "ashlar", "box")
        for x in range(4, W - 5, 4): rect(b, x, base - 13, x + 1, base - 10, "MSTONE", None, "box", top_lit=True)
        frect(b, cx - 4, base - 8, cx + 4, base - 1, (30, 20, 50, 255))
        for x in range(cx - 3, cx + 4): put(b, x, base - 8 + abs(x - cx) // 2, RUNE[2])
        m_tower(b, 6, base, 5, 24, 15, bend=-2, door=False); m_tower(b, W - 7, base, 5, 24, 15, bend=2, door=False)
        for x, y in ((24, base - 58), (W - 24, base - 58), (cx + 13, base - 70)): float_crystal(b, x, y, "RUNE", 7)
        rune_circle(b, cx, base + 1, 12)
        return
    # ดวงดาว: อาร์โคโลจีขั้นบันได + โดมใหญ่ + ยอดแหลม + หอคู่
    hover_pad(b, 2, W - 3, base)
    pod(b, 6, W - 7, base - 1, 16, 4, door_x=cx)
    pod(b, 14, W - 15, base - 21, 12, 4, kc_strip=True)
    glass_dome(b, cx, base - 37, 16, 14)
    spire(b, cx, base - 51, 14, 2)
    for x in (10, W - 11):
        m, d = mask(b); d.rounded_rectangle((x - 5, base - 58, x + 5, base - 1), radius=4, fill=255); paint(b, m, "ALLOY", "panel", "box")
        for y in range(base - 54, base - 6, 4): hline(b, x - 3, x + 3, y, pal("GLASS")[2]); put(b, x - 3, y, pal("GLASS")[4])
        glass_dome(b, x, base - 58, 4)
        antenna(b, x, base - 72, 9)
    solar(b, 16, 28, base - 22); solar(b, W - 29, W - 17, base - 22)


# ====================================================================== วัด/มหาวิหาร
def temple(b, era, grand=False):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":   # วงหินตั้ง (มองเฉียง: แถวหลังสูงกว่า)
        ring = 14 if not grand else 21
        ell(b, cx - ring - 2, base - 9, cx + ring + 2, base + 1, "TURF", "turf", "box")
        n = 8 if not grand else 10
        pos = [(cx + int(ring * math.cos(math.pi * (i / (n - 1)))), base - 6 - int(4 * math.sin(math.pi * (i / (n - 1))))) for i in range(n)]
        for x, y in sorted(pos, key=lambda p: p[1]):
            menhir(b, x, y, 12 if not grand else 16, 2)
        tri_h = 18 if not grand else 24
        if grand: menhir(b, cx, base - 10, 30, 3)
        menhir(b, cx - 4, base - 2, tri_h, 2); menhir(b, cx + 4, base - 2, tri_h, 2)
        rect(b, cx - 7, base - tri_h - 4, cx + 7, base - tri_h - 1, "STONEW", "rubble", "box", top_lit=True)
        banner(b, cx - 1, base - tri_h + 1, 3, 4)
        firepit(b, cx, base)
        if grand:
            for x in (3, W - 4): totem(b, x, base, 20)
        return
    if era == "bronze":
        if not grand:   # วิหารไพลอน
            wall(b, cx - 11, base - 14, cx + 11, base, "SAND", "daub")
            roof_flat(b, cx - 11, cx + 11, base - 14, 4, "SAND")
            pylon(b, 2, cx - 3, base, 22); pylon(b, cx + 3, W - 3, base, 22)
            frect(b, cx - 2, base - 13, cx + 2, base - 1, HOLE); hline(b, cx - 3, cx + 3, base - 14, pal("GOLD")[3])
            for x in (5, W - 8): banner(b, x, base - 18, 3, 9)
            obelisk(b, 0, base, 16); obelisk(b, W - 1, base, 16)
        else:   # ซิกกูรัตใหญ่ + วิหารทองบนยอด
            y, tops = ziggurat(b, cx, base, 5, 22, 4, 9, "MUD", 3)
            b_block(b, cx - 5, cx + 5, y + 1, 7, 3, vigas=False, kc_band=True)
            dome(b, cx, y - 9, 4, 4, "GOLD")
            for x in (2, W - 3): obelisk(b, x, base, 24)
        return
    if era == "iron":   # โบสถ์ไม้ซ้อนชั้น
        tiers = 3 if not grand else 4
        w = 13 if not grand else 18
        stave_tiers(b, cx, base, w, 9 if not grand else 11, tiers)
        door_(b, cx, base, 3, 5, "WOOD", "WOODDK", arch=True, step="COBBLE")
        if grand:
            for x in (3, W - 4): runestone(b, x, base, 10)
        return
    if era == "kingdom":
        if not grand:   # โบสถ์ประจำเมือง + หอระฆังยอดแหลม
            wall(b, 3, base - 13, W - 4, base, "STONEW", "ashlar")
            for wx in (6, W - 8): window(b, wx, base - 10, 2, 5, "lit", "STONE", None, arch=True)
            roof_band(b, 3, W - 4, base - 13, base - 23, "KC", "slate", over=2, hip=2)
            tt = keep(b, cx - 5, cx + 5, base, 27, crenel=False, wins=False)
            window(b, cx - 1, tt + 3, 2, 3, "dark", "STONE", None, arch=True)
            ell(b, cx - 3, base - 15, cx + 3, base - 9, "GOLD", None, "box"); put(b, cx, base - 12, KC)
            poly(b, [(cx - 6, tt + 1), (cx, tt - 14), (cx + 6, tt + 1)], "KC", "slate", "round")
            vline(b, cx, tt - 18, tt - 14, pal("GOLD")[3]); hline(b, cx - 1, cx + 1, tt - 17, pal("GOLD")[3])
            door_(b, cx, base, 4, 6, "WOODDK", "STONE", arch=True, step="STONE")
        else:   # มหาวิหารโกธิก: หอคู่ยอดแหลม + หน้าต่างกุหลาบ + ค้ำยัน
            wall(b, 4, base - 24, W - 5, base, "STONEW", "ashlar")
            roof_band(b, 8, W - 9, base - 24, base - 36, "KC", "slate", over=2, hip=2)
            for x in range(6, W - 5, 6): rect(b, x, base - 20, x + 1, base, "STONEW", None, "box", top_lit=True)
            gable_front(b, cx, base - 22, 9, 12, "STONEW", "KC", "ashlar")
            ell(b, cx - 4, base - 29, cx + 4, base - 21, "GOLD", None, "box")
            for a in range(0, 360, 45):
                put(b, cx + int(round(3 * math.cos(math.radians(a)))), base - 25 + int(round(3 * math.sin(math.radians(a)))), KC)
            put(b, cx, base - 25, pal("GOLD")[4])
            for tx in (9, W - 10):
                tt = keep(b, tx - 6, tx + 6, base, 40, crenel=False, wins=False)
                window(b, tx - 1, tt + 4, 2, 4, "dark", "STONE", None, arch=True)
                window(b, tx - 1, tt + 14, 2, 6, "lit", "STONE", None, arch=True)
                ell(b, tx - 2, tt + 25, tx + 2, tt + 29, "GOLD", None, "box")
                poly(b, [(tx - 7, tt + 1), (tx, tt - 18), (tx + 7, tt + 1)], "KC", "slate", "round")
                for sx in (tx - 6, tx + 6): poly(b, [(sx - 1, tt + 1), (sx, tt - 4), (sx + 1, tt + 1)], "STONEW", None, "box")
                vline(b, tx, tt - 22, tt - 18, pal("GOLD")[3]); hline(b, tx - 1, tx + 1, tt - 21, pal("GOLD")[3])
            frect(b, cx - 3, base - 12, cx + 3, base - 1, pal("STONE")[0])
            door_(b, cx, base, 5, 10, "WOODDK", "STONE", arch=True, step="STONE")
            for x in (cx - 6, cx + 6): window(b, x - 1, base - 16, 2, 6, "lit", "STONE", None, arch=True)
        contact_shadow(b, 3, W - 4, base)
        return
    if era == "magic":
        if not grand:
            m_hall(b, 4, W - 5, base, 9, 8, hip=3)
            m_tower(b, cx, base - 9, 6, 9, 22, bend=2, door=False)
            float_crystal(b, cx + 2, base - 44, "#ff9aff", 6)
            for x in (2, W - 3): float_crystal(b, x, base - 12, "RUNE", 5)
        else:
            m_hall(b, 4, W - 5, base, 14, 12, hip=5)
            m_tower(b, 9, base, 5, 26, 16, bend=-2, door=False); m_tower(b, W - 10, base, 5, 26, 16, bend=2, door=False)
            m_tower(b, cx, base - 14, 8, 14, 26, bend=3, door=False)
            ell(b, cx - 3, base - 63, cx + 3, base - 57, "#ff9aff", None)
            rune_circle(b, cx, base + 1, 14)
        return
    # ดวงดาว: วิหารโดมทอง + ลำแสง
    hover_pad(b, 1, W - 2, base)
    pod(b, cx - 12, cx + 12, base - 1, 10, 3, door_x=cx)
    dome(b, cx, base - 14, 10, 9, "GOLD", None)
    for y in range(2, base - 25): put(b, cx, y, (255, 250, 200, 110 + (y % 3) * 30))
    if grand:
        for x in (5, W - 6):
            m, d = mask(b); d.rounded_rectangle((x - 3, base - 36, x + 3, base - 1), radius=3, fill=255); paint(b, m, "ALLOY", "panel", "box")
            for y in range(base - 32, base - 4, 4): put(b, x, y, KC)
            spire(b, x, base - 36, 12, 2)
        pod(b, cx - 18, cx + 18, base - 1, 5, 2, glass_band=False) if False else None


# ====================================================================== ค่ายทหาร หอคอย ตลาด ยุ้ง บ่อน้ำ กิลด์
def barracks(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":
        s_hut(b, 12, base, 9, 8, 15)
        spear_rack(b, 24, base, 4)
        skull(b, 30, base - 12)
        return
    if era == "bronze":
        b_block(b, 2, W - 3, base, 11, 4, door=cx, kc_band=True)
        for x in (7, W - 8):
            ell(b, x - 2, base - 8, x + 2, base - 3, "GOLD", None, "sphere"); put(b, x, base - 6, KC)
        spear_rack(b, W - 6, base - 15, 3) if False else None
        rect(b, 2, base - 18, 9, base - 15, "MUD", "daub", "box")   # หอมุม
        rect(b, W - 10, base - 18, W - 3, base - 15, "MUD", "daub", "box")
        banner(b, cx - 1, base - 19, 3, 4)
        return
    if era == "iron":
        n_long(b, 2, W - 3, base, 7, 13, "STRAW", shields=4)
        for x in (1, W - 2): runestone(b, x, base, 6)
        return
    if era == "kingdom":
        top = keep(b, 3, W - 4, base, 15, wins=False)
        for wx in (6, 11, W - 12, W - 7): window(b, wx, top + 4, 2, 3, "lit", "STONE", None, arch=True)
        banner(b, cx - 1, top + 2, 3, 6)
        door_(b, cx, base, 4, 6, "WOODDK", "STONE", arch=True, step="STONE")
        flagpole(b, 4, top - 14, 10, 5, 3); flagpole(b, W - 5, top - 14, 10, 5, 3)
        contact_shadow(b, 3, W - 4, base)
        return
    if era == "magic":
        m_hall(b, 3, W - 4, base, 10, 10, hip=3)
        for x in (5, W - 6): crystal_cluster(b, x, base, "#ff6a6a")
        float_crystal(b, cx, base - 24, "#ff6a6a", 6)
        return
    hover_pad(b, 1, W - 2, base)
    pod(b, 2, W - 3, base - 1, 13, 3, glass_band=False)
    frect(b, cx - 7, base - 10, cx + 7, base - 2, pal("STEEL")[0])
    for y in range(base - 9, base - 2): hline(b, cx - 6, cx + 6, y, pal("STEEL")[2] if y % 2 else pal("STEEL")[1])
    for x in range(cx - 6, cx + 7, 2): put(b, x, base - 11, (255, 200, 60, 255))
    for x in (5, W - 6): antenna(b, x, base - 22, 6)


def tower(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":   # หอเสาไม้ยกสูง
        lp = pal("LOG")
        for x in (cx - 6, cx + 5):
            vline(b, x, base - 26, base, lp[1]); vline(b, x + 1, base - 26, base, lp[2])
        for y in range(base - 24, base - 2, 7):
            for k in range(11): put(b, cx - 5 + k, y + k * 5 // 11, lp[3])
        rect(b, cx - 7, base - 30, cx + 7, base - 25, "LOG", "plank_v", "box")
        roof_cone(b, cx, base - 30, 9, 11, "THATCH", "thatch", curve=2)
        flagpole(b, cx, base - 43, 3, 4, 2)
        return
    if era == "bronze":
        b_block(b, cx - 6, cx + 6, base, 30, 4, door=cx, wins=[(cx - 1, base - 24), (cx - 1, base - 15)], vigas=True)
        for x in range(cx - 6, cx + 7, 3): rect(b, x, base - 37, x + 1, base - 34, "MUD", None, "box", top_lit=True)
        banner(b, cx - 1, base - 27, 3, 4) if False else None
        flagpole(b, cx, base - 43, 6, 4, 2)
        return
    if era == "iron":
        wall(b, cx - 5, base - 26, cx + 5, base, "LOG", "log")
        door_(b, cx, base, 3, 4, "WOOD", "WOODDK", arch=False, step="COBBLE")
        rect(b, cx - 7, base - 31, cx + 7, base - 27, "WOODDK", "plank_v", "box")
        for x in range(cx - 7, cx + 8, 2): put(b, x, base - 32, pal("WOODDK")[3])
        for y in range(base - 22, base - 4, 7): window(b, cx - 1, y, 2, 2, "hole", "WOODDK", None)
        roof_band(b, cx - 7, cx + 7, base - 31, base - 41, "SHINGLE", "shingle", over=2, hip=5)
        dragon_cross(b, cx, base - 41)
        return
    if era == "kingdom":
        round_tower(b, cx, base, 7, 30, roof_h=13)
        door_(b, cx, base, 3, 5, "WOODDK", "STONE", arch=True, step="STONE")
        banner(b, cx - 1, base - 20, 3, 5)
        return
    if era == "magic":
        m_tower(b, cx, base, 6, 26, 15, bend=3, door=True)
        float_crystal(b, cx - 7, base - 34, "RUNE", 5)
        return
    m, d = mask(b); d.rounded_rectangle((cx - 4, base - 30, cx + 4, base - 1), radius=3, fill=255); paint(b, m, "ALLOY", "panel", "box")
    for y in range(base - 27, base - 6, 5): hline(b, cx - 2, cx + 2, y, pal("GLASS")[2]); put(b, cx - 2, y, pal("GLASS")[4])
    hover_pad(b, cx - 6, cx + 6, base)
    ell(b, cx - 7, base - 34, cx + 7, base - 29, "ALLOY", None, "box")
    for x in range(cx - 6, cx + 7, 2): put(b, x, base - 30, KC)
    glass_dome(b, cx, base - 33, 5)
    antenna(b, cx, base - 43, 5)


GOODS = ((230, 80, 60, 255), (240, 200, 60, 255), (100, 190, 80, 255), (220, 150, 230, 255))


def market_stall(b, era, x0, x1, yb, i=0):
    """แผงขายของตามยุค (ใช้ทั้งตลาดและแผงเดี่ยว)"""
    if era == "stone":
        for x in (x0, x1): vline(b, x, yb - 9, yb, pal("LOG")[1])
        poly(b, [(x0 - 1, yb - 9), (x1 + 1, yb - 9), (x1, yb - 12), (x0, yb - 12)], "HIDE", "daub", "box")
        rect(b, x0 + 1, yb - 3, x1 - 1, yb, "LOG", "log", "box")
        pot(b, x0 + 2, yb - 3); sack(b, x0 + 7, yb - 3)
    elif era == "bronze":
        rect(b, x0, yb - 4, x1, yb, "MUD", "daub", "box", top_lit=True)
        awning(b, x0, x1, yb - 11, 3, "KC", True, poles=4)
        pot(b, x0 + 1, yb - 4); pot(b, x0 + 6, yb - 4, "TERRA")
    elif era == "iron":
        rect(b, x0, yb - 4, x1, yb, "WOODDK", "plank_v", "box", top_lit=True)
        for x in (x0, x1): vline(b, x, yb - 8, yb - 4, pal("WOODDK")[1])
        roof_band(b, x0, x1, yb - 8, yb - 13, "STRAW", "thatch", over=1, hip=1, fringe=True)
        for k in range(3): put(b, x0 + 3 + k * 3, yb - 6, pal("STONE")[3])
    elif era == "kingdom":
        rect(b, x0, yb - 4, x1, yb, "WOODLT", "plank_h", "box", top_lit=True)
        awning(b, x0, x1, yb - 12, 3, "KC", True, poles=5)
    elif era == "magic":
        rect(b, x0, yb - 4, x1, yb, "MSTONE", "ashlar", "box", top_lit=True)
        for x in (x0, x1): vline(b, x, yb - 9, yb - 4, pal("MROOF")[2])
        roof_band(b, x0, x1, yb - 9, yb - 14, "MROOF", "slate", over=1, hip=2)
        for x in range(x0, x1 + 1, 2): put(b, x, yb - 9, KC)
        float_crystal(b, x1 - 2, yb - 5, "RUNE", 4)
    else:
        m, d = mask(b); d.rounded_rectangle((x0, yb - 6, x1, yb), radius=2, fill=255); paint(b, m, "ALLOY", None, "box", top_lit=True)
        for x in range(x0 + 2, x1 - 1): put(b, x, yb - 9, tuple(pal("GLASS")[3][:3]) + (210,)); put(b, x, yb - 10, tuple(pal("GLASS")[4][:3]) + (150,))
        for x in (x0 + 1, x1 - 1): vline(b, x, yb - 9, yb - 6, pal("STEEL")[2])
        hline(b, x0 + 1, x1 - 1, yb - 1, KC)
    for k in range(3): put(b, x0 + 3 + k * 3, yb - 5, GOODS[(k + i) % 4]); put(b, x0 + 4 + k * 3, yb - 5, GOODS[(k + i + 1) % 4])


def market(b, era):
    base = base_y(b); W = b.w
    for i, (x0, x1) in enumerate(((16, 27), (2, 13))):
        market_stall(b, era, x0, x1, base - (3 if x0 == 16 else 0), i)
    crate(b, 13, base)
    if era not in ("star", "magic"): barrel(b, W - 4, base)


def granary(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":   # ยุ้งบนเสา
        for x in (cx - 6, cx - 1, cx + 5): vline(b, x, base - 6, base, pal("LOG")[1])
        hline(b, cx - 8, cx + 8, base - 6, pal("LOG")[3])
        s_hut(b, cx, base - 7, 8, 6, 13, door=False)
        sack(b, 1, base); sack(b, W - 5, base)
        return
    if era == "bronze":   # ยุ้งโดมดินรังผึ้ง
        for x, r, yb in ((cx - 7, 6, base - 3), (cx + 7, 6, base - 3), (cx, 7, base)):
            dome(b, x, yb - 5, r, r + 4, "MUD", "daub")
            rect(b, x - r, yb - 5, x + r, yb, "MUD", "daub", "box")
            frect(b, x - 1, yb - 4, x + 1, yb - 1, HOLE)
        return
    if era == "iron":   # ยุ้งลอยบนเสาหิน (stabbur)
        for x in (cx - 8, cx - 1, cx + 6): rect(b, x, base - 4, x + 2, base, "STONE", None, "box")
        wall(b, cx - 9, base - 13, cx + 9, base - 5, "LOG", "log")
        door_(b, cx, base - 5, 3, 4, "WOOD", "WOODDK", arch=False, step=None)
        roof_band(b, cx - 9, cx + 9, base - 13, base - 24, "TURF", "turf", over=3, hip=3, fringe=True)
        dragon_cross(b, cx - 8, base - 24); dragon_cross(b, cx + 8, base - 24)
        return
    if era == "kingdom":   # ยุ้งฉางโรงนา ประตูใหญ่ไม้ไขว้
        wall(b, 3, base - 12, W - 4, base, "MUDRED", "plank_v")
        roof_band(b, 3, W - 4, base - 12, base - 24, "KC", "shingle", over=2, hip=1)
        gable_front(b, cx, base - 12, 6, 7, "MUDRED", "KC", "plank_v")
        frect(b, cx - 1, base - 16, cx + 1, base - 14, HOLE)
        rect(b, cx - 5, base - 9, cx + 5, base - 1, "WOOD", "plank_v", "box")
        for d in range(-4, 5): put(b, cx + d, base - 5 + (d * 4) // 5, pal("PLASTER")[3]); put(b, cx + d, base - 5 - (d * 4) // 5, pal("PLASTER")[3])
        hay(b, 0, base); hay(b, W - 5, base)
        contact_shadow(b, 3, W - 4, base)
        return
    if era == "magic":
        for x, r in ((cx - 6, 5), (cx + 6, 5)):
            m_tower(b, x, base, r, 12, 12, bend=(-2 if x < cx else 2), door=False, wins=False, finial="orb")
        m_tower(b, cx, base, 6, 14, 15, bend=2, door=True, wins=False)
        return
    for x in (cx - 7, cx + 7):
        drum(b, x, base - 18, base, 5, 2, "ALLOY", "ALLOY", "panel")
        for y in range(base - 15, base - 1, 4): put(b, x - 3, y, KC)
        glass_dome(b, x, base - 19, 3)
    hline(b, cx - 3, cx + 3, base - 12, pal("STEEL")[2]); hline(b, cx - 3, cx + 3, base - 11, pal("STEEL")[0])
    hover_pad(b, 2, W - 3, base)


def well(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    mat = {"stone": "COBBLE", "bronze": "MUD", "iron": "COBBLE", "kingdom": "STONEW", "magic": "MSTONE", "star": "ALLOY"}[era]
    water = "WATER" if era != "magic" else "MTEAL"
    if era == "bronze":
        drum(b, cx - 1, base - 5, base, 5, 2, mat, "SAND", "brick", inner=water)
        shaduf(b, cx + 4, base)
        return
    if era in ("kingdom", "iron"):
        wp = pal("WOODDK")
        for x in (cx - 5, cx + 5): vline(b, x, base - 12, base - 3, wp[1])
    drum(b, cx, base - 5, base, 6, 2, mat, None, "rubble" if era in ("stone", "iron") else ("ashlar" if era != "star" else "panel"), inner=water)
    if era == "kingdom":
        roof_band(b, cx - 5, cx + 5, base - 12, base - 17, "KC", "tile", over=1, hip=2)
        hline(b, cx - 4, cx + 4, base - 11, pal("WOODDK")[2]); vline(b, cx, base - 10, base - 7, (60, 50, 40, 255)); rect(b, cx - 1, base - 7, cx + 1, base - 6, "WOOD", None, "box")
    elif era == "iron":
        hline(b, cx - 6, cx + 6, base - 13, pal("WOODDK")[2]); vline(b, cx, base - 12, base - 7, (60, 50, 40, 255)); rect(b, cx - 1, base - 7, cx + 1, base - 6, "WOOD", None, "box")
    elif era == "stone":
        lp = pal("LOG")
        for k in range(10): put(b, cx - 5 + k // 2, base - 5 - k, lp[2]); put(b, cx + 5 - k // 2, base - 5 - k, lp[1])
        vline(b, cx, base - 14, base - 8, (90, 70, 50, 255)); pot(b, cx - 1, base - 6)
    elif era == "magic":
        float_crystal(b, cx, base - 10, "RUNE", 5)
    else:
        antenna(b, cx + 4, base - 14, 6)
        for x in range(cx - 5, cx + 6, 2): put(b, x, base - 2, RUNE[3])


def guild(b, era):
    base = base_y(b); W = b.w; cx = W // 2
    if era == "stone":
        palisade(b, 0, W - 1, base - 7, 6)
        s_hut(b, cx, base, 12, 10, 20)
        skull(b, cx - 1, base - 11)
        spear_rack(b, 2, base, 3); totem(b, W - 4, base, 14)
        return
    if era == "bronze":
        b_block(b, 2, W - 3, base, 12, 4, door=None, kc_band=True)
        b_block(b, cx - 9, cx + 9, base - 16, 8, 4, wins=[(cx - 6, base - 21), (cx + 5, base - 21)])
        rect(b, cx - 9, base - 11, cx + 9, base - 9, "SAND", None, "box", base_tone=3)
        for x in (cx - 7, cx - 2, cx + 3, cx + 8): lotus_column(b, x, base - 8, base)
        frect(b, cx - 1, base - 6, cx + 1, base - 1, HOLE)
        for x in (4, W - 7): banner(b, x, base - 10, 3, 7)
        return
    if era == "iron":
        stave_tiers(b, W - 9, base - 6, 7, 7, 2)
        n_long(b, 2, W - 10, base, 7, 14, "TURF", shields=3, porch=True)
        rect(b, W - 12, base - 6, W - 3, base, "LOG", "log", "box")
        flagpole(b, 2, base - 27, 12, 5, 3)
        return
    if era == "kingdom":
        k_house(b, 6, W - 7, base, 3, 8, 10, gable=(cx, 7, 10), chim=W - 12, door_x=cx, win_xs=(9, 15, 23, 28), flowerboxes=True)
        rect(b, cx - 5, base - 10, cx + 5, base - 8, "WOOD", None, "box", base_tone=3)
        for x in range(cx - 3, cx + 4, 2): put(b, x, base - 9, KC)
        flagpole(b, 2, base - 30, 22, 5, 3)
        return
    if era == "magic":
        m_hall(b, 3, W - 4, base, 13, 12, hip=5)
        m_tower(b, 8, base - 13, 4, 8, 12, bend=-2, door=False, wins=False)
        m_tower(b, W - 9, base - 13, 4, 8, 12, bend=2, door=False, wins=False)
        banner(b, cx - 1, base - 11, 3, 5)
        for x in (1, W - 2): float_crystal(b, x, base - 18, "RUNE", 6)
        return
    hover_pad(b, 1, W - 2, base)
    pod(b, 3, W - 4, base - 1, 15, 4, door_x=cx)
    glass_dome(b, cx, base - 20, 9, 8)
    antenna(b, W - 6, base - 31, 8)
    for x in range(cx - 7, cx + 8): put(b, x, base - 9, KC)


TYPES = {   # ชนิด: (กว้าง, สูง, ฟังก์ชัน)
    "house0": (24, 26, lambda b, e: house(b, e, 0)),
    "house1": (28, 30, lambda b, e: house(b, e, 1)),
    "house2": (26, 32, lambda b, e: house(b, e, 2)),
    "house3": (32, 26, lambda b, e: house(b, e, 3)),
    "shack": (20, 18, shack), "rowhouse": (40, 28, rowhouse), "mansion": (36, 34, mansion),
    "hall": (40, 40, hall), "castle": (84, 84, castle),
    "temple": (34, 44, temple), "cathedral": (50, 66, lambda b, e: temple(b, e, True)),
    "barracks": (36, 30, barracks), "tower": (20, 44, tower), "market": (30, 26, market),
    "granary": (28, 30, granary), "well": (16, 18, well), "guild": (40, 38, guild),
}


def render(era, t, types=None):
    w, h, fn = (types or TYPES)[t]
    bid = "%s_%s" % (era, t)
    b = B(w, h, seed=seed_of(bid))
    fn(b, era)
    return b.img


def build(write=True, only=None):
    prev = []
    for era in ERA_IDS:
        for t in TYPES:
            bid = "%s_%s" % (era, t)
            if only and only not in bid: continue
            img = render(era, t)
            prev.append(img)
            if write: save_frames(bid, img)
    return prev


if __name__ == "__main__":
    prev = build(write="preview" not in sys.argv)
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews", "eras7.png")
    sheet(prev, out, scale=3, cols=len(TYPES), bg=(74, 112, 52, 255))
    print("ok", len(prev), out)
