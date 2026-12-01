# เอฟเฟกต์ของมอดเอง (pixel art แอนิเมชัน) → GameResources/effects/ngd/<name>/<name>_<i>.png
# 11 ธาตุ × (slash · burst · cast · wave · buff · ult) + bolt · pillar · teleport
#
# วิธีวาด: แต่ละเฟรมคือ "สนามความสว่าง" (0..1) หลายชั้น → ตัดเป็น 4 ระดับสี (posterize) ตามเฉดของธาตุ
#   main  = ตัวเอฟเฟกต์หลัก มีขอบเข้ม (rim) อัตโนมัติ — อ่านออกทั้งบนพื้นสว่าง/มืด
#   top   = แสงวาบ/ประกาย วาดทับ ไม่มีขอบ
#   glow  = แสงเรืองโปร่งแสง (สีกลางของธาตุ)   ·   smoke = ควัน/หมอก/ฝุ่น โปร่งแสง
# จังหวะ: ก่อนกระแทก (anticipation) → กระแทก (สว่างสุด ใหญ่สุด) → สลาย (หดบาง เศษกระเด็น ควัน)
import os, math, random
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "NgaodaraPack", "GameResources", "effects", "ngd")
TAU = math.tau

# เฉดสีต่อธาตุ: ขอบเข้ม · มืด · กลาง · สว่าง · แกนขาว
RAMP = {
    "phys":    [(36, 40, 58), (98, 110, 138), (165, 180, 205), (222, 232, 244), (255, 255, 255)],
    "fire":    [(84, 20, 14), (196, 52, 18), (255, 128, 28), (255, 212, 80), (255, 255, 214)],
    "ice":     [(20, 40, 98), (46, 112, 205), (104, 196, 255), (196, 243, 255), (255, 255, 255)],
    "thunder": [(56, 28, 84), (196, 120, 24), (255, 204, 40), (255, 246, 132), (255, 255, 242)],
    "holy":    [(100, 60, 22), (214, 146, 44), (255, 212, 96), (255, 246, 196), (255, 255, 255)],
    "dark":    [(20, 6, 38), (74, 24, 130), (140, 62, 222), (208, 134, 255), (252, 226, 255)],
    "poison":  [(18, 46, 24), (48, 128, 36), (104, 210, 50), (188, 250, 98), (242, 255, 206)],
    "wind":    [(14, 62, 66), (34, 150, 132), (96, 226, 186), (198, 255, 236), (255, 255, 255)],
    "star":    [(24, 16, 78), (66, 58, 190), (118, 142, 255), (198, 214, 255), (255, 255, 255)],
    "blood":   [(46, 4, 14), (128, 10, 30), (208, 28, 48), (255, 98, 98), (255, 220, 220)],
    "nature":  [(16, 50, 24), (42, 118, 48), (92, 190, 70), (174, 238, 108), (244, 255, 210)],
    "grey":    [(52, 52, 66), (150, 150, 166), (200, 200, 214), (236, 236, 244), (255, 255, 255)],
}
SMOKE = {  # ควัน (เข้ม, อ่อน)
    "phys": ((120, 110, 92), (176, 166, 144)), "fire": ((62, 52, 54), (112, 98, 94)), "ice": ((150, 200, 236), (214, 240, 255)),
    "thunder": ((84, 70, 110), (150, 140, 170)), "holy": ((236, 214, 150), (255, 246, 214)), "dark": ((34, 14, 54), (76, 44, 108)),
    "poison": ((56, 104, 36), (110, 168, 66)), "wind": ((150, 220, 205), (214, 255, 242)), "star": ((60, 56, 130), (120, 130, 210)),
    "blood": ((92, 14, 24), (150, 40, 52)), "nature": ((70, 120, 50), (130, 186, 90)), "grey": ((70, 62, 86), (130, 118, 150)),
}
EL = {k: (RAMP[k][4], RAMP[k][2]) for k in RAMP if k != "grey"}   # (แกน, สีหลัก) — เผื่อสคริปต์อื่นอ้างถึง
ELEMENTS = ["phys", "fire", "ice", "thunder", "holy", "dark", "poison", "wind", "star", "blood", "nature"]


def save(name, frames):
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    for i, im in enumerate(frames): im.save(os.path.join(d, "%s_%d.png" % (name, i)))


def sd(el): return sum(ord(ch) * (k + 1) for k, ch in enumerate(el))


def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def eout(t): t = clamp(t); return 1 - (1 - t) ** 3
def ein(t): t = clamp(t); return t * t
def fadeout(t, start): return 1 - clamp((t - start) / (1 - start)) if start < 1 else 1.0


# ---------------------------------------------------------------- ผืนวาด
class C:
    def __init__(s, W, H):
        s.W, s.H = W, H
        yy, xx = np.mgrid[0:H, 0:W].astype(float)
        s.X, s.Y = xx + 0.5, yy + 0.5
        s.main, s.top, s.glow, s.smoke = (np.zeros((H, W)) for _ in range(4))

    def put(s, lay, val): np.maximum(getattr(s, lay), val, out=getattr(s, lay))

    def blob(s, cx, cy, r, v=1.0, ry=None, p=1.0, lay="main", mask=None):
        """จานกลมไล่แสง: กลาง = v ขอบ = ระดับมืดสุด → ได้วงซ้อนสีแบบพิกเซล"""
        if r <= 0.3 or v <= 0: return
        ry = r if ry is None else ry
        d = np.sqrt(((s.X - cx) / r) ** 2 + ((s.Y - cy) / max(ry, 0.3)) ** 2)
        lo = min(0.17, v)
        val = np.where(d < 1, lo + (v - lo) * np.clip(1 - d, 0, 1) ** p, 0)
        if mask is not None: val = val * mask
        s.put(lay, val)

    def ring(s, cx, cy, r, win=2.0, wout=1.0, v=1.0, ys=1.0, lay="main", mask=None):
        """วงแหวน: ขอบนอกคม (สว่าง) ไล่จางเข้าด้านใน"""
        if v <= 0 or r <= 0: return
        d = np.sqrt((s.X - cx) ** 2 + ((s.Y - cy) / ys) ** 2)
        val = np.where(d < r, 1 - (r - d) / max(win, 0.01), 1 - (d - r) / max(wout, 0.01))
        val = np.clip(val, 0, 1) * v
        if mask is not None: val = val * mask
        s.put(lay, val)

    def line(s, x0, y0, x1, y1, w=2.0, v0=1.0, v1=None, lay="main", edge=0.5):
        v1 = v0 if v1 is None else v1
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((s.X - x0) * dx + (s.Y - y0) * dy) / L2, 0, 1)
        dist = np.hypot(s.X - (x0 + t * dx), s.Y - (y0 + t * dy))
        hw = max(w / 2, 0.72)
        vt = v0 + (v1 - v0) * t
        s.put(lay, np.where(dist <= hw, vt * (1 - edge * dist / hw), 0))

    def poly(s, pts, w=2.0, v=1.0, v1=None, lay="main"):
        n = len(pts) - 1
        for k in range(n):
            a = v if v1 is None else v + (v1 - v) * k / max(1, n)
            b = v if v1 is None else v + (v1 - v) * (k + 1) / max(1, n)
            s.line(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], w, a, b, lay)

    def kite(s, cx, cy, ang, length, width, v=1.0, back=0.25, mid=0.3, lay="main", shade=True):
        """ผลึก/ใบไม้/ลิ้นไฟ/หยด: รูปว่าวมีด้านสว่าง-ด้านมืด"""
        if length <= 0.5 or v <= 0: return
        ca, sa = math.cos(ang), math.sin(ang)
        u = (s.X - cx) * ca + (s.Y - cy) * sa
        w_ = -(s.X - cx) * sa + (s.Y - cy) * ca
        L = length; m = mid * L; b = back * L
        hw = np.where(u < m, width * (u + b) / max(m + b, 0.01), width * (L - u) / max(L - m, 0.01))
        hw = np.maximum(hw, 0.55)
        inside = (u > -b) & (u < L) & (np.abs(w_) <= hw)
        val = v * (1 - 0.35 * np.abs(w_) / max(width, 0.5))
        if shade: val = val * np.where(w_ < 0, 1.0, 0.66)
        s.put(lay, np.where(inside, val, 0))

    def spark(s, x, y, size, v=1.0, lay="top", diag=0.0, rot=0.0):
        """ประกาย 4 แฉก (ใส่ diag = แฉกทแยงสั้น)"""
        for k in range(4):
            a = rot + k * TAU / 4
            s.line(x, y, x + math.cos(a) * size, y + math.sin(a) * size, 1.3, v, v * 0.4, lay, 0.2)
            if diag > 0:
                a2 = a + TAU / 8
                s.line(x, y, x + math.cos(a2) * size * diag, y + math.sin(a2) * size * diag, 1.0, v * 0.8, v * 0.35, lay, 0.2)
        s.blob(x, y, 1.6, v, lay=lay)

    def fill_mask(s, lay, mask): setattr(s, lay, getattr(s, lay) * mask)

    def polar(s, cx, cy, ys=1.0):
        dx, dy = s.X - cx, (s.Y - cy) / ys
        return np.hypot(dx, dy), np.arctan2(dy, dx)


def quant(F):
    q = np.zeros(F.shape, np.int8)
    q[F >= 0.15] = 2; q[F >= 0.38] = 3; q[F >= 0.6] = 4; q[F >= 0.82] = 5
    return q


def render(c, el, rim=True, glow_a=(95, 140)):
    R = RAMP[el]; sm = SMOKE[el]
    out = np.zeros((c.H, c.W, 4), np.uint8)
    s = c.smoke
    out[s >= 0.2] = sm[0] + (170,); out[s >= 0.5] = sm[1] + (205,)
    g = c.glow
    out[(g >= 0.2) & (s < 0.2)] = R[2] + (glow_a[0],); out[g >= 0.55] = R[3] + (glow_a[1],)
    q = quant(c.main); solid = q >= 2
    if rim:
        nb = np.zeros_like(solid)
        nb[1:] |= solid[:-1]; nb[:-1] |= solid[1:]; nb[:, 1:] |= solid[:, :-1]; nb[:, :-1] |= solid[:, 1:]
        out[nb & ~solid] = R[0] + (255,)
    for lv in range(2, 6): out[q == lv] = R[lv - 1] + (255,)
    qt = quant(c.top)
    for lv in range(2, 6): out[qt == lv] = R[lv - 1] + (255,)
    return Image.fromarray(out, "RGBA")


def noise(W, H, cell, seed):
    rng = np.random.RandomState(seed)
    g = rng.rand(H // cell + 3, W // cell + 3)
    ys = np.arange(H) / cell; xs = np.arange(W) / cell
    y0 = ys.astype(int); x0 = xs.astype(int)
    fy = ys - y0; fx = xs - x0; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c_ = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy[:, None]) + (c_ * (1 - fx) + d * fx) * fy[:, None]


def zig(x0, y0, x1, y1, segs, jit, rng):
    pts = [(x0, y0)]
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    for k in range(1, segs):
        f = k / segs; o = rng.uniform(-jit, jit)
        pts.append((x0 + dx * f + nx * o, y0 + dy * f + ny * o))
    pts.append((x1, y1))
    return pts


# ---------------------------------------------------------------- อนุภาคประจำธาตุ (ขั้นต่ำ 2px ให้อ่านออกตอนย่อ)
def particle(c, el, x, y, sz, v, ang=0.0, vx=0.0, vy=0.0, lay="main", rng=None):
    if v <= 0.05: return
    mv = math.atan2(vy, vx) if (vx or vy) else ang
    if el == "fire":       # ถ่านไฟ + ลิ้นไฟเล็ก
        c.blob(x, y, 1.1 + 0.6 * sz, v)
        if sz > 1.2: c.kite(x, y + 0.5, -math.pi / 2, 2.5 + sz, 1.0 + 0.3 * sz, v * 0.85, back=0.1, shade=False)
    elif el == "ice":      # เศษผลึก
        c.kite(x, y, ang, 3 + 1.6 * sz, 1.0 + 0.45 * sz, v)
    elif el == "thunder":  # ประกายไฟฟ้าซิกแซก
        r = rng or random.Random(int(x * 7 + y * 13))
        c.poly(zig(x - 2 * sz, y - sz, x + 2 * sz, y + sz, 3, 1.6, r), 1.2, v, lay="top")
        c.blob(x, y, 1.2, v * 0.8)
    elif el == "holy":     # ประกายกากบาท
        c.spark(x, y, 1.4 + 1.1 * sz, v, lay)
    elif el == "star":     # ดาวระยิบ
        c.spark(x, y, 1.8 + 1.3 * sz, v, lay, diag=0.5)
    elif el == "dark":     # ก้อนควันวิญญาณ
        c.blob(x, y, 1.3 + 0.8 * sz, v * 0.62)
        c.blob(x + 0.4, y - 0.4, 0.9, v * 0.9)
    elif el == "poison":   # ฟองพิษ
        c.ring(x, y, 1.0 + 0.7 * sz, 1.0, 0.6, v * 0.85)
        c.blob(x - 0.6, y - 0.6, 0.9, v)
    elif el == "blood":    # หยดเลือดหางยาว
        c.blob(x, y, 1.0 + 0.5 * sz, v * 0.9)
        c.kite(x, y, mv + math.pi, 2.5 + 1.5 * sz, 0.9 + 0.3 * sz, v * 0.7, back=0.0, mid=0.1, shade=False)
    elif el == "nature":   # ใบไม้
        c.kite(x, y, ang, 3.2 + 1.2 * sz, 1.3 + 0.4 * sz, v, back=0.05, mid=0.5)
    elif el == "wind":     # เส้นลม
        L = 3 + 2.2 * sz
        c.line(x - math.cos(mv) * L, y - math.sin(mv) * L, x, y, 1.3, v * 0.45, v)
    else:                  # phys: ประกายเหล็ก / เศษหิน
        if sz > 1.4: c.kite(x, y, ang, 2.5 + sz, 1.3 + 0.4 * sz, v * 0.8, back=0.5, mid=0.5)
        else: c.spark(x, y, 1.2 + sz, v, lay)


class P:
    __slots__ = ("x", "y", "vx", "vy", "g", "t0", "life", "sz", "ang", "spin", "drag")

    def __init__(s, x, y, vx, vy, g=0.0, t0=0.0, life=1.0, sz=1.0, ang=0.0, spin=0.0, drag=0.0):
        s.x, s.y, s.vx, s.vy, s.g, s.t0, s.life, s.sz, s.ang, s.spin, s.drag = x, y, vx, vy, g, t0, life, sz, ang, spin, drag

    def at(s, t):
        tt = t - s.t0
        if tt < 0 or tt > s.life: return None
        k = (1 - math.exp(-s.drag * tt)) / s.drag if s.drag > 0 else tt
        return (s.x + s.vx * k, s.y + s.vy * k + 0.5 * s.g * tt * tt, tt / s.life,
                s.vx * math.exp(-s.drag * tt), s.vy * math.exp(-s.drag * tt) + s.g * tt, s.ang + s.spin * tt)


def radial(rng, n, x, y, spd, t0=0.0, life=(0.6, 1.0), g=0.0, sz=(0.8, 1.8), r0=0.0, ys=1.0, up=0.0, drag=2.0, arc=(0, TAU)):
    ps = []
    for _ in range(n):
        a = rng.uniform(*arc); s = rng.uniform(*spd)
        ps.append(P(x + math.cos(a) * r0, y + math.sin(a) * r0 * ys, math.cos(a) * s, math.sin(a) * s * ys - up,
                    g, t0 if not isinstance(t0, tuple) else rng.uniform(*t0), rng.uniform(*life), rng.uniform(*sz),
                    rng.uniform(0, TAU), rng.uniform(-8, 8), drag))
    return ps


def draw_parts(c, el, ps, t, fade=1.0, lay="main", shrink=0.5, rng=None):
    for p in ps:
        st = p.at(t)
        if st is None: continue
        x, y, pr, vx, vy, ang = st
        v = (1 - pr ** 2.2) * fade
        particle(c, el, x, y, p.sz * (1 - shrink * pr), v, ang, vx, vy, lay, rng)


# ---------------------------------------------------------------- รอยฟัน: เสี้ยวจันทร์กวาด (ขอบนอกคมสีขาว) + ภาพติดตา + เศษธาตุ
def slash(el, n=8, S=32):
    rng = random.Random(sd(el) ^ 0x51)
    cx, cy, R, ys = 18.5, 16.0, 14.5, 0.74
    A0, A1 = math.radians(86), math.radians(274)
    g = {"fire": -35, "blood": 70, "poison": 50, "nature": 14, "ice": 30, "phys": 25}.get(el, 0)
    ps = []
    for _ in range(16):   # เศษปลิวจากปลายดาบตามทาง
        t0 = rng.uniform(0.1, 0.55)
        a = A0 + (A1 - A0) * eout(t0 / 0.45)
        x, y = cx + math.cos(a) * (R - 1), cy + math.sin(a) * (R - 1) * ys
        tang = a + math.pi / 2; spd = rng.uniform(14, 26); out = rng.uniform(4, 12)
        vx = math.cos(tang) * spd + math.cos(a) * out; vy = math.sin(tang) * spd + math.sin(a) * out - (8 if el == "fire" else 0)
        ps.append(P(x, y, vx, vy, g, t0, rng.uniform(0.35, 0.6), rng.uniform(0.9, 1.9), rng.uniform(0, TAU), rng.uniform(-10, 10), 1.8))

    def crescent(c, head, tail, off, thick_mul, vmul, lay="main", core=True):
        span = max(head - tail, 0.02)
        dx, dy = c.X - cx, (c.Y - cy) / ys
        d_out = np.hypot(dx, dy)
        d_in = np.hypot(dx - off, dy)
        ang = np.arctan2(dy, dx); ang = np.where(ang < 0, ang + TAU, ang)
        u = (ang - tail) / span
        depth = R - d_out                           # ระยะจากขอบนอก
        width = np.maximum(d_in - R + depth, 0.01)  # ความหนาเฉพาะจุดของเสี้ยว
        taper = np.clip(np.minimum((1 - u) / 0.22, u / 0.35), 0, 1)
        ok = (u >= 0) & (u <= 1) & (depth >= -0.4) & (depth <= width * thick_mul * taper)
        q = np.clip(depth / np.maximum(width * thick_mul, 0.5), 0, 1)
        val = ((1.0 if core else 0.75) - 0.78 * q) * (0.45 + 0.55 * np.clip(u, 0, 1)) * vmul
        c.put(lay, np.where(ok, val, 0))

    frames = []
    for i in range(n):
        t = i / (n - 1); c = C(S, S)
        head = A0 + (A1 - A0) * eout(t / 0.45)
        tail = A0 + (A1 - A0) * 0.8 * ein((t - 0.12) / 0.8)
        fade = fadeout(t, 0.5)
        thick = 1.0 - 0.6 * clamp((t - 0.35) / 0.65)
        if i >= 1:
            crescent(c, head, tail, 6.0, thick, 0.6 + 0.4 * fade)
            if t < 0.75:   # ภาพติดตาบาง ๆ ด้านใน (สีเข้มกว่า)
                ah = A0 + (A1 - A0) * eout((t - 0.1) / 0.45)
                crescent(c, ah, tail + 0.15, 9.5, 0.55, 0.55 * fade, core=False)
        hx, hy = cx + math.cos(head) * (R - 1.5), cy + math.sin(head) * (R - 1.5) * ys
        if t < 0.5: c.spark(hx, hy, 6 - 7 * t, 1.0, "top", diag=0.45)     # ประกายปลายดาบ
        span = max(head - tail, 0.02)
        # ลายเฉพาะธาตุบนตัวเสี้ยว
        r2 = random.Random(i * 31 + 7)
        if el == "thunder" and 0.1 < t < 0.85:
            for k in range(2):
                a = tail + span * r2.uniform(0.35, 0.95); x, y = cx + math.cos(a) * R, cy + math.sin(a) * R * ys
                c.poly(zig(x, y, x + math.cos(a) * 7, y + math.sin(a) * 6, 3, 1.8, r2), 1.2, fade + 0.1, lay="top")
        if el == "fire" and t > 0.12:   # ลิ้นไฟลุกจากสันดาบ
            for k in range(4):
                a = tail + span * r2.uniform(0.2, 0.9); x, y = cx + math.cos(a) * (R - 2), cy + math.sin(a) * (R - 2) * ys
                c.kite(x, y, -math.pi / 2 + r2.uniform(-0.3, 0.3), r2.uniform(3, 6) * fade + 1.5, 1.7, 0.9 * fade + 0.05, back=0.1, shade=False)
        if el == "ice" and t > 0.25:    # ผลึกงอกตามรอย
            for k in range(4):
                a = A0 + (A1 - A0) * (0.25 + 0.17 * k); x, y = cx + math.cos(a) * (R - 2), cy + math.sin(a) * (R - 2) * ys
                if tail < a < head: c.kite(x, y, a + (k % 2 - 0.5) * 0.6, 5 * (0.5 + 0.5 * fade), 1.7, 0.95 * fade + 0.05)
        if el == "dark" and t > 0.2:    # หนวดเงาลากตาม
            for k in range(3):
                a0 = tail + span * (0.25 + 0.3 * k)
                pts = [(cx + math.cos(a0 - j * 0.14) * (R - 1 - j * 1.8), cy + math.sin(a0 - j * 0.14) * (R - 1 - j * 1.8) * ys + j) for j in range(5)]
                c.poly(pts, 2.0, 0.62 * fade + 0.05, 0.3 * fade)
        if el == "wind" and t > 0.1:    # เส้นลมคู่ขนาน
            dx, dy = c.X - cx, (c.Y - cy) / ys
            d = np.hypot(dx, dy); ang = np.arctan2(dy, dx); ang = np.where(ang < 0, ang + TAU, ang)
            for off, lag in ((3.0, 0.25), (-4.5, 0.4)):
                a_m = (ang >= tail + span * lag) & (ang <= head - 0.1)
                c.put("main", np.where(a_m & (np.abs(d - (R + off)) < 0.75), 0.7 * fade, 0))
        if el == "holy" and 0.15 < t < 0.8:
            for k in range(2):
                a = tail + span * (0.4 + 0.4 * k); c.spark(cx + math.cos(a) * (R + 1), cy + math.sin(a) * (R + 1) * ys, 3, fade, "top")
        if el == "star" and 0.15 < t < 0.85:
            a = tail + span * 0.55; c.spark(cx + math.cos(a) * (R - 4), cy + math.sin(a) * (R - 4) * ys, 3 + (i % 2), fade, "top", diag=0.6)
        draw_parts(c, el, ps, t, 1.0, rng=random.Random(i))
        frames.append(render(c, el))
    return frames


# ---------------------------------------------------------------- ระเบิดตอนโดน: วาบ → วงกระแทก + แฉก → เศษ/ควัน
def burst(el, n=8, S=32):
    rng = random.Random(sd(el) ^ 0x77)
    cx = cy = S / 2
    g = {"blood": 55, "poison": 40, "phys": 45, "nature": 8, "fire": -25, "ice": 30}.get(el, 0)
    ps = radial(rng, 14, cx, cy, (34, 50), t0=0.06, life=(0.5, 0.8), g=g, sz=(1.0, 2.0), r0=3, drag=1.6)
    smoke = radial(rng, 6, cx, cy, (4, 9), t0=0.3, life=(0.6, 0.7), up=3)
    nz = noise(S, S, 4, rng.randint(0, 999))
    rays = [rng.uniform(0, TAU) for _ in range(6)]
    frames = []
    for i in range(n):
        t = i / (n - 1); c = C(S, S)
        fade = fadeout(t, 0.45)
        r = 3 + 10 * eout(t / 0.75)
        # 0: วาบขาว (anticipation/impact)
        if i == 0:
            c.blob(cx, cy, 4.5, 1.0, lay="top"); c.spark(cx, cy, 9, 1.0, "top", diag=0.5)
            c.blob(cx, cy, 6, 0.6)
        # ลูกไฟร้อนกลางวง (เฟรมแรก ๆ)
        hot = 1 - clamp(t / 0.28)
        if hot > 0 and el not in ("dark", "fire"): c.blob(cx, cy, r * 0.85 * hot + 2, 0.2 + 0.85 * hot, p=0.8)
        # วงกระแทก
        if i >= 1 and el not in ("fire", "poison", "dark"):
            mask = None
            if t > 0.4: mask = (nz > 0.35 + 0.5 * (t - 0.4)).astype(float)
            c.ring(cx, cy, r, 1.5 + 2.5 * (1 - t), 1.0, 0.95 * fade + 0.05, mask=mask)
        # ---- ลายเฉพาะธาตุ
        if el == "phys":
            for k in range(8):
                a = k * TAU / 8 + 0.2; L = (6 + 7 * (k % 2)) * (1 - t) + 2
                if t < 0.6: c.kite(cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.6, a, L, 1.4, 0.95, back=0.0, mid=0.15, shade=False)
            if t > 0.25:
                for sx in (-1, 1): c.blob(cx + sx * (5 + 6 * t), cy + 5 - 2 * t, 3.5 + 3 * t, fade + 0.15, ry=2.5 + 2 * t, lay="smoke")
        elif el == "fire":
            rr = 4 + 8 * eout(t / 0.5)
            ccy = cy - 3 * t
            d, _ = c.polar(cx, ccy, 1.0)
            fb = 0.55 + 0.6 * np.roll(nz, -i * 2, axis=0)
            v = np.clip(1.05 - d / (rr * fb + 1.5), 0, 1) * (1.25 - t * 1.05)
            c.put("main", np.where(d < rr + 3, v, 0))
            r2 = random.Random(i * 19 + 5)
            for k in range(6):   # ลิ้นไฟเลีย (สุ่มใหม่ทุกเฟรม = ไฟกระพือ)
                a = -math.pi / 2 + r2.uniform(-1.2, 1.2)
                L = (4 + 6 * r2.random()) * (1 - 0.55 * t)
                c.kite(cx + math.cos(a) * rr * 0.55, ccy + math.sin(a) * rr * 0.55, -math.pi / 2 + (a + math.pi / 2) * 0.5,
                       L + 1, 1.8, 0.9 * fade + 0.1, back=0.1, mid=0.25, shade=False)
            if t > 0.35: c.blob(cx, cy - 5 - 6 * t, 4 + 5 * t, fade + 0.25, ry=3 + 3 * t, lay="smoke")
        elif el == "ice":
            for k, a in enumerate(rays):
                L = (5 + 8 * eout(t / 0.3)) * (1 if t < 0.55 else 0.0)
                if L > 0: c.kite(cx, cy, a, L, 2.4, 1.0)
            if t >= 0.55:   # แตกกระจาย
                for k, a in enumerate(rays):
                    dd = 6 + 14 * (t - 0.55)
                    c.kite(cx + math.cos(a) * dd, cy + math.sin(a) * dd + 10 * (t - 0.55) ** 2, a + k, 4 * fade + 1, 1.5, 0.9 * fade + 0.1)
        elif el == "thunder":
            r2 = random.Random(i * 7 + 1)
            if t < 0.75:
                for k in range(5):
                    a = rays[k % 6] + r2.uniform(-0.3, 0.3); L = 6 + 9 * eout(t / 0.4)
                    pts = zig(cx, cy, cx + math.cos(a) * L, cy + math.sin(a) * L, 3, 1.6, r2)
                    c.poly(pts, 2.6, 0.62 * fade + 0.1); c.poly(pts, 1.1, 1.0 * fade, lay="top")
                    if k % 2 == 0:
                        x0, y0 = pts[2]; b_ = a + r2.choice((-0.7, 0.7))
                        c.poly(zig(x0, y0, x0 + math.cos(b_) * 5, y0 + math.sin(b_) * 5, 2, 1.0, r2), 1.1, 0.9 * fade, lay="top")
            if i % 2 == 1 and t < 0.6: c.blob(cx, cy, 5, 1.0, lay="top")
        elif el == "holy":
            rot = t * 0.6
            for k in range(4):
                a = rot + k * TAU / 4; L = (9 + 6 * eout(t / 0.3)) * (1 - 0.5 * t)
                c.kite(cx, cy, a, L * fade + 2, 2.2, 1.0, back=0.0, mid=0.12, shade=False, lay="top")
                c.kite(cx, cy, a + TAU / 8, L * 0.55 * fade + 1, 1.4, 0.8, back=0.0, mid=0.12, shade=False, lay="top")
            c.ring(cx, cy - 1, 5 + 6 * eout(t), 1.2, 0.8, 0.85 * fade, ys=0.45)
        elif el == "dark":
            if t < 0.3:     # ยุบตัวเข้า (anticipation)
                c.ring(cx, cy, 11 - 25 * t, 1.5, 1.0, 1.0)
                c.blob(cx, cy, 3 + 4 * t, 0.5)
            else:           # หลุมดำขยาย + หนวด
                rr = (3 + 8 * eout((t - 0.3) / 0.4)) * (1 - 0.7 * clamp((t - 0.7) / 0.3))
                c.blob(cx, cy, rr, 0.45 * fade, p=0.3)
                c.ring(cx, cy, rr, 1.8, 0.8, 0.85 * fade + 0.1)
                for k in range(5):
                    a0 = k * TAU / 5 + t * 2
                    pts = [(cx + math.cos(a0 + j * 0.35) * (rr + j * 1.8), cy + math.sin(a0 + j * 0.35) * (rr + j * 1.8)) for j in range(5)]
                    c.poly(pts, 2.0, 0.7 * fade, 0.25 * fade)
        elif el == "poison":
            rr = 4 + 7 * eout(t / 0.5)
            d, _ = c.polar(cx, cy, 1.0)
            v = np.clip(1 - d / (rr * (0.6 + 0.6 * nz)), 0, 1) * (1.0 - 0.6 * t) * (0.3 + 0.7 * fade)
            c.put("main", np.where(d < rr + 3, v, 0))
            if t > 0.25: c.blob(cx, cy - 2 * t, 7 + 6 * t, fade, lay="smoke")
        elif el == "blood":
            d, _ = c.polar(cx, cy, 1.0)
            sr = (3 + 6 * eout(t / 0.35)) * (1 - 0.5 * t)
            v = np.clip(1 - d / (sr * (0.6 + 0.7 * nz) + 1), 0, 1) * (1.1 - 0.8 * t)
            c.put("main", np.where(d < sr + 4, v, 0))
            for k in range(7):   # สายเลือดพุ่ง โค้งตกตามแรงโน้มถ่วง
                a = rays[k % 6] + k * 0.9
                dd = 4 + 11 * eout(t / 0.5)
                hx, hy = cx + math.cos(a) * dd, cy + math.sin(a) * dd + 14 * t * t
                tx, ty = cx + math.cos(a) * dd * 0.45, cy + math.sin(a) * dd * 0.45 + 5 * t * t
                if t < 0.85: c.line(tx, ty, hx, hy, 1.6, 0.4 * fade, 0.8 * fade + 0.1)
                c.blob(hx, hy, 1.8 - 0.6 * t, 0.95 * fade + 0.1)
        elif el == "nature":
            for k in range(5):
                a = k * TAU / 5 + t * 1.5; dd = 2 + 8 * eout(t / 0.6)
                c.kite(cx + math.cos(a) * dd, cy + math.sin(a) * dd, a + 0.8, 6 * (1 - 0.4 * t), 2.6, 0.95 * fade + 0.1, back=0.05, mid=0.5)
        elif el == "wind":
            for k in range(3):
                a0 = k * TAU / 3 + t * 5; rr = 3 + 9 * eout(t / 0.7)
                pts = [(cx + math.cos(a0 + j * 0.3) * (rr - j * 0.9), cy + math.sin(a0 + j * 0.3) * (rr - j * 0.9)) for j in range(7)]
                c.poly(pts, 1.8, 1.0 * fade, 0.3 * fade)
        elif el == "star":
            rot = (math.pi / 4) * (i % 2)
            L = (12 - 7 * t) * (1 if t < 0.7 else 0.5)
            c.spark(cx, cy, L, 1.0, "top", diag=0.45, rot=rot)
            c.spark(cx, cy, L, 0.7, "main", diag=0.0, rot=rot)
        draw_parts(c, el, ps, t, 1.0)
        if el in ("phys", "fire", "dark", "thunder"):
            for p in smoke:
                st = p.at(t)
                if st: c.blob(st[0], st[1], 2 + 3 * st[2], 1 - st[2], lay="smoke")
        frames.append(render(c, el))
    return frames


# ---------------------------------------------------------------- วงร่ายเวทบนพื้น (เล่นวน 8 เฟรมต่อเนื่องไร้รอยต่อ)
GLYPH = {"fire": (3, 1), "ice": (6, 2), "thunder": (4, 1), "holy": (4, 1), "dark": (5, 2), "poison": (3, 1),
         "wind": (3, 1), "star": (8, 3), "blood": (4, 1), "nature": (5, 2), "phys": (4, 1)}


def cast(el, n=8, W=48, H=26):
    cx, cy, rx, ry = W / 2, 16.0, 22.0, 9.0
    ys = ry / rx
    m, step = GLYPH[el]
    rng = random.Random(9)
    motes = [(rng.uniform(0, TAU), rng.random(), rng.uniform(0.9, 1.5)) for _ in range(6)]
    frames = []
    for i in range(n):
        c = C(W, H); ph = i / n
        pulse = 0.88 + 0.12 * math.cos(TAU * ph)
        c.blob(cx, cy, rx - 1, 0.6 * pulse, ry=ry - 0.5, p=0.6, lay="glow")
        c.ring(cx, cy, rx, 1.3, 0.7, 0.85 * pulse, ys=ys)                 # วงนอก (มีขอบเข้ม)
        c.ring(cx, cy, rx - 5.5, 0.9, 0.5, 0.62 * pulse, ys=ys, lay="top")   # วงใน
        for k in range(12):   # อักษรรูนบนแถบระหว่างวง หมุนตามเข็ม
            a = k * TAU / 12 + ph * TAU / 12
            x, y = cx + math.cos(a) * (rx - 2.8), cy + math.sin(a) * (rx - 2.8) * ys
            tx, ty = -math.sin(a) * 1.3, math.cos(a) * 1.3 * ys
            c.line(x - tx, y - ty, x + tx, y + ty, 1.0, 1.0 if k % 3 == 0 else 0.66, lay="top", edge=0.1)
        pts = []             # สัญลักษณ์ธาตุตรงกลาง หมุนทวน
        for k in range(m):
            a = -math.pi / 2 + k * TAU / m - ph * TAU / m
            pts.append((cx + math.cos(a) * (rx - 7), cy + math.sin(a) * (rx - 7) * ys))
        for k in range(m):
            p0, p1 = pts[k], pts[(k + step) % m]
            c.line(p0[0], p0[1], p1[0], p1[1], 1.0, 0.5 * pulse, lay="top", edge=0.0)
        c.blob(cx, cy, 2.4, 0.95 * pulse, ry=1.3, lay="top")
        for a, off, sz in motes:   # ประกายธาตุลอยขึ้นจากขอบวง
            pp = (ph + off) % 1
            x, y = cx + math.cos(a) * rx * 0.85, cy + math.sin(a) * ry * 0.85 - pp * 13
            particle(c, el, x, y, sz * (1 - 0.4 * pp), (1 - pp) ** 0.7, a, 0, -1)
        frames.append(render(c, el, glow_a=(55, 85)))
    return frames


# ---------------------------------------------------------------- คลื่นพื้นที่: วงกระแทกบนพื้นขยาย + ลายธาตุตามแนวหน้าคลื่น
def wave(el, n=9, W=56, H=40):
    rng = random.Random(sd(el) ^ 0x33)
    cx, cy, RX = W / 2, 26.0, 25.0
    ys = 0.5
    nz = noise(W, H, 5, rng.randint(0, 999))
    g = {"blood": 70, "poison": 50, "phys": 70, "nature": 20, "fire": -20, "ice": 60}.get(el, 30)
    ps = radial(rng, 20, cx, cy, (40, 60), t0=(0.04, 0.25), life=(0.5, 0.75), g=g * 1.5, sz=(1.0, 2.0), r0=4, ys=ys, up=18, drag=1.4)
    feats = [rng.uniform(0, TAU) for _ in range(12)]
    frames = []
    for i in range(n):
        t = i / (n - 1); c = C(W, H)
        fade = fadeout(t, 0.55) * 0.85 + 0.15 * (1 - t)
        rx = 4 + (RX - 4) * eout(t / 0.8)
        if i == 0:
            c.blob(cx, cy, 7, 1.0, ry=3.5, lay="top"); c.spark(cx, cy - 2, 8, 1.0, "top", diag=0.4)
        if t < 0.55: c.blob(cx, cy, rx * 0.95, 0.9 * (1 - t / 0.55), ry=rx * ys * 0.95, p=0.5, lay="glow")
        mask = None
        if t > 0.45:
            _, ang = c.polar(cx, cy, ys)
            mask = (nz > 0.3 + 0.6 * (t - 0.45)).astype(float)
        c.ring(cx, cy, rx, 2 + 4 * (1 - t), 1.0, 0.95 * fade + 0.08, ys=ys, mask=mask)
        if t < 0.5: c.ring(cx, cy, rx * 0.55, 1.5, 0.8, 0.5 * (1 - t * 2), ys=ys)
        # ลายธาตุตามแนวหน้าคลื่น (มุมมองเฉียง: ลอย "ขึ้น" = -y)
        r2 = random.Random(i * 13 + 7)
        for k, a in enumerate(feats):
            x, y = cx + math.cos(a) * rx, cy + math.sin(a) * rx * ys
            front = 0.65 + 0.35 * math.sin(a)        # ด้านหน้า (ล่าง) ชัดกว่า
            if el == "fire":
                h = (4 + 4 * r2.random()) * (1 - 0.6 * t) * front
                c.kite(x, y, -math.pi / 2 + r2.uniform(-0.25, 0.25), h + 1, 1.8, 0.95 * fade + 0.05, back=0.1, shade=False)
            elif el == "ice" and k % 2 == 0:
                s_ = clamp(t / 0.35) * (1 if t < 0.75 else 0.5)
                c.kite(x, y, -math.pi / 2 + (k % 3 - 1) * 0.35, (5 + 3 * (k % 3)) * s_ * front + 1, 2.2, 1.0)
            elif el == "thunder" and k % 3 == 0 and t < 0.8:
                c.poly(zig(x, y, x + r2.uniform(-3, 3), y - 9 * front, 3, 2, r2), 1.2, fade, lay="top")
            elif el == "holy" and k % 2 == 0 and t < 0.85:
                c.line(x, y, x, y - (9 + 4 * r2.random()) * front * (1 - t * 0.5), 1.8, 0.9 * fade, 0.2, lay="top")
            elif el == "dark" and k % 2 == 0:
                pts = [(x + math.sin(j * 0.9 + t * 6 + k) * 1.5, y - j * 2.2 * front) for j in range(4)]
                c.poly(pts, 2.0, 0.65 * fade, 0.3 * fade)
            elif el == "poison" and k % 2 == 0:
                bb = (t * 3 + k * 0.37) % 1
                particle(c, el, x, y - bb * 6, 1.2, (1 - bb) * fade + 0.1)
            elif el == "blood" and k % 2 == 1 and t < 0.75:
                c.kite(x, y, -math.pi / 2 + r2.uniform(-0.5, 0.5), 5 * front * (1 - t), 1.6, 0.9 * fade + 0.1, back=0.0, mid=0.7)
            elif el == "nature" and k % 2 == 0:
                gr = clamp(t / 0.4) * fade
                pts = [(x + math.sin(j * 1.1 + k) * 1.6, y - j * 2.0 * gr * front) for j in range(5)]
                c.poly(pts, 1.6, 0.6, 0.6)
                c.kite(pts[-1][0], pts[-1][1], -math.pi / 2 + 0.8 * (1 if k % 4 else -1), 3.5 * gr + 0.5, 1.6, 0.95 * gr + 0.05, back=0.05, mid=0.5)
            elif el == "wind" and k % 2 == 0:
                ta = a + 0.6
                c.line(x, y, x + math.cos(ta) * 7, y + math.sin(ta) * 3.5 - 2, 1.3, 0.9 * fade, 0.3 * fade)
            elif el == "star" and k % 3 == 0 and t < 0.85:
                c.spark(x, y - 3 * front, 3 + 1.5 * ((i + k) % 2), fade, "top", diag=0.5)
            elif el == "phys" and k % 2 == 0 and t > 0.15:
                c.blob(x, y - 1, 3 + 3 * t, 0.8 * fade + 0.2, ry=2 + 1.5 * t, lay="smoke")
        draw_parts(c, el, ps, t, 1.0, rng=r2)
        if el in ("fire", "dark", "poison", "ice") and t > 0.3:
            c.blob(cx, cy - 4 * t, rx * 0.7, fade * 0.8, ry=rx * 0.35, lay="smoke")
        frames.append(render(c, el))
    return frames


# ---------------------------------------------------------------- ออร่าบัฟ: วงพื้นเรือง → เส้นแสงพุ่งขึ้น → ประกายธาตุลอย
def buff(el, n=8, W=20, H=28):
    rng = random.Random(sd(el) ^ 0x99)
    cx, cy = W / 2, H - 5.0
    streaks = [(rng.uniform(3, W - 3), rng.uniform(0.0, 0.35), rng.uniform(6, 10)) for _ in range(5)]
    motes = [(rng.uniform(3, W - 3), rng.uniform(0.15, 0.5), rng.uniform(0.9, 1.6)) for _ in range(6)]
    frames = []
    for i in range(n):
        t = i / (n - 1); c = C(W, H)
        fade = fadeout(t, 0.6)
        rr = 3 + 5 * eout(t / 0.5)
        if i == 0: c.blob(cx, cy, 5, 1.0, ry=2.5, lay="top"); c.spark(cx, cy - 1, 5, 1.0, "top")
        c.ring(cx, cy, rr, 2.0, 1.0, 0.95 * fade + 0.05, ys=0.45)
        if t < 0.5: c.blob(cx, cy, rr, 0.8 * (1 - 2 * t), ry=rr * 0.4, lay="glow")
        for x, t0, L in streaks:   # เส้นแสงพุ่ง
            tt = (t - t0) / 0.45
            if 0 <= tt <= 1:
                y = cy - 2 - tt * (H - 6)
                c.line(x, y, x, y + L * (1 - tt * 0.5), 1.8, 1.0 - tt * 0.5, 0.15)
        for x, t0, sz in motes:
            tt = (t - t0) / 0.55
            if 0 <= tt <= 1:
                y = cy - 4 - tt * (H - 10)
                particle(c, el, x + math.sin(tt * 6 + x) * 1.2, y, sz, (1 - tt ** 2), tt * 6, 0, -1)
        if 0.3 < t < 0.9: c.spark(cx, 5, 4 * (1 - abs(t - 0.6) * 3) + 1, 1.0, "top", diag=0.5)
        frames.append(render(c, el))
    return frames


# ---------------------------------------------------------------- ไม้ตาย: ภาพใหญ่เฉพาะธาตุ (มีลงมา/ดูดเข้า → ระเบิด → สลาย)
def ult(el, n=10, S=64):
    rng = random.Random(sd(el) ^ 0xA1)
    cx, cy = S / 2, 38.0
    nz = noise(S, S, 6, rng.randint(0, 999)); nz2 = noise(S, S, 3, rng.randint(0, 999))
    g = {"blood": 70, "poison": 50, "phys": 80, "nature": 10, "fire": -25, "ice": 60, "star": 0}.get(el, 20)
    ps = radial(rng, 26, cx, cy, (22, 40), t0=(0.22, 0.4), life=(0.45, 0.7), g=g, sz=(1.2, 2.4), r0=4, up=10, drag=1.6)
    rays = [rng.uniform(0, TAU) for _ in range(8)]
    frames = []
    T_IMP = 2 / (n - 1)   # เฟรมที่กระแทก
    for i in range(n):
        t = i / (n - 1); c = C(S, S)
        pre = i < 2
        k_ = clamp((t - T_IMP) / (1 - T_IMP))     # 0..1 หลังกระแทก
        fade = fadeout(k_, 0.5)
        # ---- วงกระแทกบนพื้น (ทุกธาตุ)
        if not pre:
            rr = 8 + 22 * eout(k_ / 0.7)
            mask = (nz > 0.25 + 0.7 * (k_ - 0.5)).astype(float) if k_ > 0.5 else None
            c.ring(cx, cy, rr, 2 + 4 * (1 - k_), 1.2, 0.9 * fade + 0.1, ys=0.45, mask=mask)
            if k_ < 0.5: c.blob(cx, cy, rr, 0.9 * (1 - 2 * k_), ry=rr * 0.45, p=0.5, lay="glow")
        if i == 2:   # วาบใหญ่
            c.blob(cx, cy - 6, 13, 1.0, lay="top", p=0.6)
            c.spark(cx, cy - 6, 26, 1.0, "top", diag=0.5)
        # ---- ลายเฉพาะธาตุ
        if el == "fire":
            if pre:   # อุกกาบาตตกจากขวาบน
                f = 0.45 if i == 0 else 0.15
                mx, my = cx + 26 * f * 1.6, cy - 6 - 40 * f * 1.6
                c.blob(mx, my, 6.5, 1.0); c.kite(mx, my, math.atan2(-40, 26), 22, 6, 0.85, back=0.0, mid=0.05, shade=False)
                c.blob(mx + 8, my - 12, 6, 0.8, lay="smoke")
            else:     # ลูกไฟเห็ดพุ่ง
                rr = 8 + 12 * eout(k_ / 0.5)
                ccy = cy - 6 - 10 * k_
                d, _ = c.polar(cx, ccy, 1.0)
                v = np.clip(1 - d / (rr * (0.55 + 0.6 * nz) + 1), 0, 1) * (1.2 - k_ * 1.0)
                c.put("main", np.where(d < rr + 4, v, 0))
                c.line(cx, cy, cx, ccy, 7 * (1 - k_) + 2, 0.75 * fade, 0.9 * fade)
                r2 = random.Random(i * 23 + 1)
                for k in range(8):
                    a = -math.pi / 2 + r2.uniform(-1.3, 1.3)
                    c.kite(cx + math.cos(a) * rr * 0.6, ccy + math.sin(a) * rr * 0.6, -math.pi / 2 + (a + math.pi / 2) * 0.6,
                           (5 + 9 * r2.random()) * (1 - 0.5 * k_), 2.6, 0.9 * fade + 0.05, back=0.1, mid=0.25, shade=False)
                if k_ > 0.25: c.blob(cx, ccy - 8, 12 + 8 * k_, fade + 0.15, ry=8 + 4 * k_, lay="smoke")
        elif el == "ice":
            if pre:   # ไอเย็นดูดเข้า
                for k, a in enumerate(rays):
                    dd = 26 - 12 * i
                    c.kite(cx + math.cos(a) * dd, cy - 6 + math.sin(a) * dd * 0.6, a + math.pi, 6, 1.8, 0.9)
                c.blob(cx, cy - 6, 4 + 3 * i, 1.0)
            else:     # ผลึกยักษ์งอก แล้วแตก
                grow = eout(k_ / 0.3)
                for k in range(7):
                    a = -math.pi / 2 + (k - 3) * 0.38
                    L = (16 + 10 * (1 - abs(k - 3) / 3)) * grow
                    bx = cx + (k - 3) * 3.5
                    if k_ < 0.65: c.kite(bx, cy, a, L, 3.4 + (1 - abs(k - 3) / 3) * 1.5, 1.0, back=0.12)
                    else:
                        s2 = (k_ - 0.65) / 0.35
                        for j in range(3):
                            dd = L * (0.3 + 0.3 * j)
                            c.kite(bx + math.cos(a) * dd + (j - 1) * 10 * s2, cy + math.sin(a) * dd + 22 * s2 * s2,
                                   a + j * 1.3 + s2 * 3, 7 * (1 - s2) + 1.5, 2.2, 1 - 0.6 * s2)
                if k_ > 0.2 and k_ < 0.65 and i % 2: c.spark(cx + 4, cy - 22 * grow, 5, 1.0, "top", diag=0.5)
                if k_ > 0.6: c.blob(cx, cy - 2, 24, 0.9 * fade, ry=8, lay="smoke")
        elif el == "thunder":
            r2 = random.Random(i * 5 + 2)
            if pre or i in (3, 5):   # สายฟ้าใหญ่ฟาดลง
                pts = zig(cx + r2.uniform(-4, 4), 0, cx, cy - 4, 7, 4, r2)
                w = 2.5 if i == 0 else 5.5
                c.poly(pts, w, 0.75); c.poly(pts, w * 0.45, 1.0, lay="top")
                for b in range(2):
                    j = r2.randint(2, 5); x0, y0 = pts[j]
                    c.poly(zig(x0, y0, x0 + r2.uniform(-14, 14), y0 + r2.uniform(5, 12), 3, 2.5, r2), 1.2, 1.0, lay="top")
            if not pre:
                dome = 10 + 12 * eout(k_ / 0.5)
                c.ring(cx, cy - 4, dome, 2.5, 1.0, 0.75 * fade + 0.1, mask=(c.Y < cy).astype(float))
                for k in range(6):
                    a = rays[k] + r2.uniform(-0.4, 0.4)
                    if k_ < 0.85:
                        pts = zig(cx, cy - 4, cx + math.cos(a) * dome * 1.3, cy - 4 + math.sin(a) * dome * 0.9, 5, 3, r2)
                        c.poly(pts, 2.6, 0.6 * fade + 0.1); c.poly(pts, 1.1, fade, lay="top")
                if i % 2 == 0 and k_ < 0.6: c.blob(cx, cy - 4, 7, 1.0, lay="top")
        elif el == "holy":
            if pre:   # ลำแสงลงจากฟ้า
                w = 3 if i == 0 else 7
                c.line(cx, 0, cx, cy - 2, w, 0.75, 1.0); c.line(cx, 0, cx, cy - 2, w * 0.45, 1.0, lay="top")
            else:
                rot = k_ * 0.5
                L = (24 + 6 * eout(k_ / 0.3)) * (1 - 0.5 * k_)
                for k in range(8):
                    a = rot + k * TAU / 8
                    LL = L if k % 2 == 0 else L * 0.55
                    c.kite(cx, cy - 8, a, LL * fade + 2, 3.0 if k % 2 == 0 else 2.0, 1.0, back=0.0, mid=0.1, shade=False, lay="top")
                c.ring(cx, cy - 8, 10 + 4 * eout(k_), 2.0, 1.0, 0.95 * fade + 0.05)              # วงรัศมี
                c.ring(cx, cy - 24 - 4 * k_, 7, 1.5, 0.8, 0.9 * fade + 0.05, ys=0.35)           # ฮาโล
                if k_ < 0.5: c.line(cx, 0, cx, cy - 10, 4 * (1 - 2 * k_) + 1, 0.4, 0.9, lay="top")
        elif el == "dark":
            if pre:   # หนวดเงาดูดเข้า
                for k in range(6):
                    a0 = k * TAU / 6 + i * 0.4; R0 = 28 - 10 * i
                    pts = [(cx + math.cos(a0 + j * 0.3) * (R0 - j * 3), cy - 8 + math.sin(a0 + j * 0.3) * (R0 - j * 3) * 0.7) for j in range(5)]
                    c.poly(pts, 2.4, 0.4, 0.8)
                c.blob(cx, cy - 8, 5 - i, 0.95)
            else:
                rr = 6 + 14 * eout(k_ / 0.4)
                if k_ > 0.45: rr *= 1 - (k_ - 0.45) * 1.5          # ยุบกลับ
                c.blob(cx, cy - 8, rr, 0.3 * fade + 0.05, p=0.2)
                if i % 2 == 1 and k_ < 0.6: c.ring(cx, cy - 8, rr * 0.6, 1.2, 0.8, 0.9, lay="top")
                c.ring(cx, cy - 8, rr, 2.5, 1.2, 0.9 * fade + 0.1)
                for k in range(7):
                    a0 = k * TAU / 7 + k_ * 3
                    pts = [(cx + math.cos(a0 + j * 0.32) * (rr + j * 3.2), cy - 8 + math.sin(a0 + j * 0.32) * (rr + j * 3.2) * 0.8) for j in range(6)]
                    c.poly(pts, 2.6, 0.8 * fade, 0.3 * fade)
                c.blob(cx, cy - 4, 22, fade, ry=12, lay="smoke")
        elif el == "poison":
            if pre:   # ฟองพิษพองขึ้น
                c.ring(cx, cy - 8, 5 + 5 * i, 2.0, 1.0, 1.0); c.blob(cx, cy - 8, 5 + 5 * i, 0.5, p=0.3)
                c.blob(cx - 2 - 2 * i, cy - 11 - 2 * i, 1.5 + i, 1.0)
            else:     # แตกสาด + เมฆพิษเดือด
                rr = 10 + 14 * eout(k_ / 0.5)
                d, _ = c.polar(cx, cy - 6, 1.1)
                v = np.clip(1 - d / (rr * (0.5 + 0.7 * nz)), 0, 1) * (1.0 - 0.7 * k_) * (0.25 + 0.75 * fade)
                c.put("main", np.where(d < rr + 6, v, 0))
                c.blob(cx, cy - 8 - 6 * k_, 18 + 8 * k_, 1.0 * fade + 0.1, ry=12 + 4 * k_, lay="smoke")
                for k in range(9):
                    bb = (k_ * 2.5 + k * 0.29) % 1
                    a = rays[k % 8] + k
                    particle(c, el, cx + math.cos(a) * rr * 0.8, cy - 6 + math.sin(a) * rr * 0.5 - bb * 10, 2.0, (1 - bb) * fade + 0.1)
        elif el == "blood":
            if pre:   # กากบาทโลหิตก่อตัว
                L = 10 + 12 * i
                for a in (math.radians(-40), math.radians(220)):
                    c.kite(cx, cy - 10, a, L, 3, 1.0, back=1.0, mid=0.5, shade=False)
            else:
                L = 26 * (1 - 0.6 * k_)
                for a in (math.radians(-40), math.radians(220)):
                    c.kite(cx, cy - 10, a, L, 3.5 * fade + 0.6, 0.95 * fade + 0.05, back=1.0, mid=0.5, shade=False)
                for k in range(8):   # หยดเลือดสาด
                    a = rays[k]; dd = 6 + 20 * eout(k_ / 0.5)
                    c.kite(cx + math.cos(a) * dd, cy - 10 + math.sin(a) * dd * 0.8 + 18 * k_ * k_, a, 6 * fade + 2, 2.4, 0.9 * fade + 0.1, back=0.0, mid=0.7)
                c.blob(cx, cy, 16 + 6 * k_, 0.6 * fade + 0.2, ry=6, lay="smoke")
        elif el == "nature":
            if pre:   # ใบไม้วนเข้า
                for k in range(8):
                    a = k * TAU / 8 + i * 0.8; dd = 26 - 9 * i
                    c.kite(cx + math.cos(a) * dd, cy - 8 + math.sin(a) * dd * 0.6, a + 1.2, 5, 2.0, 0.95, back=0.05, mid=0.5)
            else:     # เถาหนามระเบิดออก
                gr = eout(k_ / 0.4) * (1 - clamp((k_ - 0.7) / 0.3) * 0.6)
                for k in range(6):
                    a0 = rays[k]; sgn = 1 if k % 2 else -1
                    pts = [(cx + math.cos(a0 + sgn * j * 0.2) * j * 4.2 * gr, cy - 4 + math.sin(a0 + sgn * j * 0.2) * j * 4.2 * gr * 0.7 - j * 1.5 * gr) for j in range(7)]
                    c.poly(pts, 3.0, 0.55, 0.5)
                    for j in (2, 4, 6):
                        x, y = pts[j]
                        c.kite(x, y, a0 + sgn * 1.3, 4.5 * gr + 0.5, 2.0, 0.95, back=0.05, mid=0.5)
                    c.kite(pts[3][0], pts[3][1], a0 - sgn * 1.4, 3 * gr, 1.0, 0.75, back=0.0, mid=0.0, shade=False)   # หนาม
                c.blob(cx, cy - 4, 7 * (1 - k_) + 1, 0.9 * fade)
        elif el == "wind":   # พายุหมุน
            h = 42 * (eout(t / 0.4)) * (1 - 0.3 * k_)
            for j in range(7):
                yy = cy - j * h / 7
                rr = (4 + j * 2.6) * (0.4 + 0.6 * eout(t / 0.3))
                phase = t * 9 + j * 0.9
                ang = np.arctan2((c.Y - yy) / 0.35, c.X - cx)
                seg = (np.sin(ang * 2 + phase) > -0.2).astype(float)
                c.ring(cx + math.sin(j * 0.7 + t * 5) * 2, yy, rr, 1.8, 0.8, (1.0 - 0.06 * j) * fade + 0.05, ys=0.35, mask=seg)
            if not pre:
                for k in range(6):
                    a = rays[k] + t * 9; dd = 10 + 10 * k_
                    particle(c, "nature" if k % 2 else "wind", cx + math.cos(a) * dd, cy - 14 + math.sin(a) * dd * 0.35 - k * 3, 1.6, fade + 0.1, a, -math.sin(a), math.cos(a))
                c.blob(cx, cy, 20 + 6 * k_, 0.8 * fade, ry=6, lay="smoke")
        elif el == "star":
            if pre:   # ดาวตกจากซ้ายบน
                f = 0.5 if i == 0 else 0.18
                mx, my = cx - 26 * f * 1.5, cy - 8 - 40 * f * 1.5
                c.kite(mx, my, math.atan2(-40, -26), 22, 3.5, 0.85, back=0.0, mid=0.05, shade=False)
                c.spark(mx, my, 6, 1.0, "top", diag=0.5)
            else:
                rot = (math.pi / 4) * (i % 2) * 0.5
                L = (26 - 10 * k_) * (1 if k_ < 0.7 else 0.6)
                c.spark(cx, cy - 8, L, 1.0, "top", diag=0.5, rot=rot)
                c.kite(cx, cy - 8, -math.pi / 2, L * 0.9, 3, 0.8, back=1.0, mid=0.5, shade=False)
                c.kite(cx, cy - 8, 0, L * 0.9, 3, 0.8, back=1.0, mid=0.5, shade=False)
                c.ring(cx, cy - 8, 9 + 6 * eout(k_), 1.5, 0.8, 0.8 * fade + 0.1)
                # กลุ่มดาวเชื่อมเส้น
                pts = [(cx + math.cos(a) * (18 + 6 * (k % 2)), cy - 10 + math.sin(a) * (14 + 4 * (k % 2))) for k, a in enumerate(sorted(rays[:6]))]
                if k_ > 0.1:
                    vis = clamp((k_ - 0.1) / 0.3) * fade
                    c.poly(pts + [pts[0]], 1.0, 0.55 * vis, lay="main")
                    for k, (x, y) in enumerate(pts): c.spark(x, y, 3 + 2 * ((i + k) % 2), vis + 0.05, "top", diag=0.5)
        else:   # phys: กากบาทฟันยักษ์ + หลุมแรงกระแทก + หินปลิว
            if pre:
                L = 12 + 12 * i
                c.kite(cx, cy - 10, math.radians(-35), L, 3, 1.0, back=1.0, mid=0.5, shade=False)
                if i == 1: c.kite(cx, cy - 10, math.radians(35), L, 3, 1.0, back=1.0, mid=0.5, shade=False)
            else:
                L = 28 * (1 - 0.7 * k_)
                for a in (math.radians(-35), math.radians(35)):
                    c.kite(cx, cy - 10, a, L, 3.5 * fade + 0.5, 0.95 * fade + 0.05, back=1.0, mid=0.5, shade=False)
                if k_ > 0.1:
                    for sx in (-1, 1): c.blob(cx + sx * (10 + 10 * k_), cy - 2 - 3 * k_, 8 + 5 * k_, fade + 0.1, ry=5 + 3 * k_, lay="smoke")
        if not pre: draw_parts(c, el, ps, t, 1.0, rng=random.Random(i))
        frames.append(render(c, el))
    return frames


# ---------------------------------------------------------------- ใช้ร่วม (สีเทา → ย้อมด้วย tint ในเกม)
def bolt(n=6, W=16, H=48):
    frames = []
    for i in range(n):
        c = C(W, H); rng = random.Random(i // 2 * 11 + 3)
        pts = zig(W / 2 + rng.uniform(-3, 3), 0, W / 2, H - 4, 8, 3.2, rng)
        if i == 0: c.poly(pts, 1.2, 1.0, lay="top")
        elif i < 4:
            w = 4.5 if i == 1 else 3.2
            c.poly(pts, w, 0.72); c.poly(pts, w * 0.4, 1.0, lay="top")
            for b in range(2):
                j = rng.randint(2, 6); x0, y0 = pts[j]
                c.poly(zig(x0, y0, x0 + rng.choice((-1, 1)) * rng.uniform(4, 7), y0 + rng.uniform(4, 9), 3, 1.5, rng), 1.2, 0.95, lay="top")
            c.blob(W / 2, H - 4, 6 - i, 1.0, ry=3, lay="top")
            c.ring(W / 2, H - 4, 4 + 2 * i, 1.4, 0.8, 0.8, ys=0.4)
        else:
            f = 1 - (i - 3) / 3
            c.poly(pts[-4:], 1.6, 0.6 * f)
            c.ring(W / 2, H - 4, 7 + i, 1.2, 0.8, 0.7 * f, ys=0.4)
            for k in range(3): c.spark(W / 2 + (k - 1) * 4, H - 8 - k * 4 - (i - 3) * 3, 2.5, f)
        frames.append(render(c, "grey"))
    return frames


def pillar(n=6, W=16, H=48):
    frames = []
    for i in range(n):
        c = C(W, H); ph = i / n
        w = 4.2 + 1.0 * math.sin(TAU * ph)
        top = np.clip((c.Y - 2) / 14, 0, 1)                        # จางที่ปลายบน
        d = np.abs(c.X - W / 2)
        c.put("main", np.where(d < w, (1 - 0.65 * d / w) * top, 0))
        c.put("top", np.where(d < 1.2, top * 0.95, 0))
        c.put("glow", np.where(d < w + 1.5, top * 0.7, 0))
        c.blob(W / 2, H - 4, 7, 1.0, ry=3)
        for k in range(4):
            pp = (ph + k / 4) % 1
            particle(c, "holy", W / 2 + (3 if k % 2 else -3) * (1 + pp), H - 6 - pp * (H - 10), 0.8, 1 - pp, lay="top")
        frames.append(render(c, "grey"))
    return frames


def teleport(n=7, S=24):
    rng = random.Random(5)
    puffs = [P(S / 2 + math.cos(a) * 3, S / 2 + 4 + math.sin(a) * 2, math.cos(a) * 20, math.sin(a) * 12 - 6, 0, 0.12, 0.85, 1, 0, 0, 2.2)
             for a in (k * TAU / 9 + 0.3 for k in range(9))]
    frames = []
    for i in range(n):
        t = i / (n - 1); c = C(S, S)
        if i == 0:
            c.line(S / 2, 1, S / 2, S - 3, 3.5, 1.0, lay="top"); c.blob(S / 2, S / 2 + 4, 6, 1.0, ry=3)
        elif i == 1:
            c.blob(S / 2, S / 2 + 3, 9, 0.95, ry=6); c.spark(S / 2, S / 2 + 3, 11, 1.0, "top", diag=0.4)
        for p in puffs:
            st = p.at(t)
            if st:
                r = 3 + 3 * st[2]
                c.blob(st[0], st[1], r, 1.0 - st[2], lay="smoke")
                if st[2] < 0.6: c.blob(st[0] - 0.8, st[1] - 1.0, r * 0.55, 0.62 * (1 - st[2] / 0.6))
        if 1 <= i <= 4:   # เส้นพุ่งขึ้น
            for k, x in enumerate((S / 2 - 6, S / 2 + 1, S / 2 + 6)):
                y0 = S - 6 - (i - 1) * 4 - k * 2
                c.line(x, y0, x, y0 - 5, 1.4, 0.9 - 0.15 * i, 0.2, lay="top")
        frames.append(render(c, "grey"))
    return frames


GENS = (("slash", slash), ("burst", burst), ("cast", cast), ("wave", wave), ("buff", buff), ("ult", ult))


def build(write=True):
    out = {}
    for el in ELEMENTS:
        for name, fn in GENS:
            out["%s_%s" % (name, el)] = fn(el)
    for name, fn in (("bolt", bolt), ("pillar", pillar), ("teleport", teleport)):
        out[name] = fn()
    if write:
        for k, fr in out.items(): save(k, fr)
    return out


if __name__ == "__main__":
    anims = build()
    # ภาพตัวอย่าง: แต่ละแถว = 1 แอนิเมชัน
    scale = 3
    rows = list(anims.values())
    W = max(sum(f.width + 2 for f in a) for a in rows) * scale
    H = sum(max(f.height for f in a) + 2 for a in rows) * scale
    sheet = Image.new("RGBA", (W, H), (30, 34, 40, 255)); y = 0
    for a in rows:
        x = 0
        for f in a:
            sheet.alpha_composite(f.resize((f.width * scale, f.height * scale), Image.NEAREST), (x, y)); x += (f.width + 2) * scale
        y += (max(f.height for f in a) + 2) * scale
    os.makedirs(os.path.join(ROOT, "previews"), exist_ok=True)
    sheet.save(os.path.join(ROOT, "previews", "fx_preview.png"))
    print("ok", len(anims))
