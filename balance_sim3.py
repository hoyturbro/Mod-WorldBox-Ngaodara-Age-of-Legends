# บาลานซ์รอบ 3: ใช้ตัวเลขจริงจาก Balance.cs + ระบบใหม่ (สำนัก/พลังภายใน/ภารกิจ/สงครามสำนัก)
# เป้าหมาย: แรงค์ S ต้องอายุ ~100+ ปี · S5★ ~500+ ปี · พลังภายในไม่ทำให้พลังเฟ้อ
# ใช้: python balance_sim3.py [current|tuned]
import random, math, sys

RANKS = ["E", "D", "C", "B", "A", "S", "SS", "SSS", "U", "M", "G"]
EXPR = [70, 150, 300, 600, 1200, 110000, 160000, 600000, 2400000, 9000000, 36000000]   # Balance.ExpPerStar
BT = [0.80, 0.60, 0.45, 0.25, 0.10, 0.03, 0.02, 0.012, 0.008, 0.004]                      # Balance.BreakChance
LIFE = [0, 5, 12, 25, 70, 650, 1500, 4000, 10000, 30000, 100000]                          # Balance.LifespanBonus
DEATH = [0.0030, 0.0024, 0.0019, 0.0015, 0.0011, 0.0002, 0.0001, 0.00005, 0.00002, 0.00001, 0.000005]
PRE_MAGIC_S, STAR_ERA = 0.5, 1.5
TRAIN = 4 + 2 * 2          # Balance.TrainBase + TrainPerTier × กิลด์เฉลี่ย
KILL_RATE = 0.25
P_WAR_DEATH = 0.05   # โอกาสผู้แพ้ในสนามรบสิ้นชีพ (เดิม 0.12)


def exp_next(pl):
    r = min((pl - 1) // 12, 10); st = (pl - 1) % 12
    return int(EXPR[r] * (1 + st / 11))


def poisson(lam, rnd):
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rnd.random()
        if p <= L: return k
        k += 1


def qi_gain(mode, pos, at_hq, rnd):
    """พลังภายในต่อเดือน: current = โค้ดเดิม · tuned = ข้อเสนอใหม่ (~1–4 ปีต่อปีจริง)"""
    if mode == "current":
        g = 1 + (1 if pos >= 1 else 0) + (2 if pos >= 3 else 0) + (1 if at_hq else 0)
        return g if rnd.random() < 0.5 else 0
    g = 1 + (1 if pos >= 1 else 0) + (1 if pos >= 3 else 0) + (1 if at_hq else 0)
    return g if rnd.random() < 1 / 6 else 0


def qi_mult(q):
    return 1 + min(q, 1000) * 0.002 + max(0, min(q, 9999) - 1000) * 0.0005


def life(era, mode, rnd, war_rate):
    genius = rnd.random() < 0.03
    spi = rnd.randint(3, 10) + (6 if genius else 0)
    s7 = sum(rnd.randint(3, 10) + (6 if genius else 0) for _ in range(7))
    age = rnd.randint(18, 28); lifespan = rnd.gauss(72, 10)
    r = 0 if s7 < 60 else 1 if s7 < 72 else 2 if s7 < 86 else 3 if s7 < 100 else 4 if s7 < 115 else 5
    star, exp, m, qi, sect, at_hq = 1, 0.0, 0, 0, False, False
    reach = {r: age}; s5 = None; qi_at = {}
    while True:
        m += 1
        if m % 12 == 0:
            age += 1; spi += 0.2
            for a in (100, 300, 500):
                if age == a: qi_at[a] = qi
            if age > 1100: break
        if age > lifespan + LIFE[r] + min(qi, 3000) / 10: break
        if rnd.random() < DEATH[r]: break
        if not sect and rnd.random() < 0.04: sect, at_hq = True, rnd.random() < 1 / 9
        pos = 0 if r < 2 else 1 if r < 4 else 2
        if sect:
            qi = min(9999, qi + qi_gain(mode, pos, at_hq, rnd))
            # สงครามสำนัก: สำนักอยู่ในศึก war_rate ของเวลา · ยอดฝีมือลงดวล ~50% ต่อเดือน · แพ้ 50% · แพ้แล้วตาย P_WAR_DEATH
            pd = 0.01 if r >= 5 else 0.03 if r >= 4 else 0.06
            if r >= 2 and rnd.random() < war_rate * 0.5 * 0.5 * pd: break
        gain = TRAIN + sum(15 + (r * 12 + star) * 1.5 for _ in range(poisson(KILL_RATE, rnd)))
        if rnd.random() < 0.12: gain += (40 + r * 60) * 1.2                     # ภารกิจกิลด์
        if sect and at_hq: gain += 2 + pos
        if genius: gain *= 2
        exp += gain
        while star < 12 and exp >= exp_next(r * 12 + star):
            exp -= exp_next(r * 12 + star); star += 1
            if r == 5 and star == 5 and s5 is None: s5 = age
        if star >= 12 and exp >= exp_next(r * 12 + star) and r < 10:
            c = BT[r] * (1 + spi * 0.01)
            if r + 1 >= 5 and era < 4: c *= PRE_MAGIC_S
            if r + 1 >= 6 and era >= 5: c *= STAR_ERA
            if rnd.random() < c:
                r += 1; star = 1; exp = 0; reach[r] = age
            else:
                if r >= 4: star = max(1, star - 2); exp = 0
                else: exp *= 0.7
    return r, age, reach, s5, qi, qi_at


def run(era, mode, n=5000, war_rate=0.06):
    rnd = random.Random(3)
    ages = {k: [] for k in range(11)}; s5 = []; qis_s = []; qi_age = {100: [], 300: [], 500: []}; final = [0] * 11
    for _ in range(n):
        r, age, reach, s5age, qi, qi_at = life(era, mode, rnd, war_rate)
        final[r] += 1
        for k, a in reach.items(): ages[k].append(a)
        if s5age: s5.append(s5age)
        if r >= 5: qis_s.append(qi)
        for a, v in qi_at.items(): qi_age[a].append(v)
    print("=== ยุค %d · พลังภายใน: %s ===" % (era, mode))
    for k in range(1, 11):
        if ages[k]:
            a = sorted(ages[k])
            print("  %-3s ถึงตอนอายุ เฉลี่ย %5.0f · ต่ำสุด %4d · %5d คน" % (RANKS[k], sum(a) / len(a), a[0], len(a)))
    if s5: print("  S5★ อายุเฉลี่ย %.0f · ต่ำสุด %d · %d คน" % (sum(s5) / len(s5), min(s5), len(s5)))
    for a, v in qi_age.items():
        if v:
            avg = sum(v) / len(v)
            print("  พลังภายในตอนอายุ %d: เฉลี่ย %5.0f ปี (×%.2f ดาเมจ) · สูงสุด %d" % (a, avg, qi_mult(avg), max(v)))
    if qis_s: print("  พลังภายในของแรงค์ S ขึ้นไป (ตอนจบชีวิต): เฉลี่ย %.0f" % (sum(qis_s) / len(qis_s)))


def scan():
    """ลองชุดตัวเลข: อายุขัยแรงค์ A และอัตราตายงานของแรงค์ B/A"""
    global LIFE, DEATH
    base_life, base_death = LIFE[:], DEATH[:]
    for lifeA, lifeB, dB in ((70, 25, 1.0), (70, 25, 0.7)):
        LIFE = base_life[:]; DEATH = base_death[:]
        LIFE[4] = lifeA; LIFE[3] = lifeB; DEATH[3] *= dB; DEATH[4] *= dB
        print("##### LIFE A=%d B=%d deathB/A ×%.1f" % (lifeA, lifeB, dB))
        run(4, "tuned", n=8000)


if __name__ == "__main__":
    if sys.argv[1:] == ["scan"]: scan()
    else:
        modes = sys.argv[1:] or ["current", "tuned"]
        for mode in modes:
            for era in (3, 5): run(era, mode)
