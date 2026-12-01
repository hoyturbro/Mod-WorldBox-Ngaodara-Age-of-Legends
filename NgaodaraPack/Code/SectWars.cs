using System;
using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// สงครามสำนัก:
    ///   ความแค้น (ธรรมะ ↔ อธรรม) สะสมจากการดวล/การตาย → ถึงเกณฑ์หรือดวงชง → ประกาศสงคราม
    ///   ศึก 3–6 เดือน: ทุกเดือนยอดฝีมือสองฝ่ายปะทะกันหลายคู่ (แพ้อาจตาย) · คะแนนนำขาด = ชนะ · หมดเวลา = ฝ่ายคะแนนมากชนะ
    ///   ผล: ฝ่ายชนะยึดสำนักใหญ่ (ฝ่ายแพ้ย้ายไปเมืองอื่น) · ปล้นคัมภีร์วิชาลับ · เจ้าสำนักฝ่ายแพ้เสียตำแหน่ง
    /// ข้อมูลอยู่ใน WorldData (อยู่ในเซฟ)
    /// </summary>
    public static class SectWars
    {
        public class War { public string A, D; public int Months, ScoreA, ScoreD, Dead; }   // A = ฝ่ายบุก · D = ฝ่ายตั้งรับ
        public const int TensionWar = 150;   // บาลานซ์ (sim3): สงครามไม่ถี่เกินไป

        // ---------------------------------------------------------------- ข้อมูล
        static string Key(string x, string y) => string.CompareOrdinal(x, y) < 0 ? x + "+" + y : y + "+" + x;
        public static int Tension(string x, string y) => WorldData.GetInt("sw_t_" + Key(x, y));
        public static void AddTension(string x, string y, int v)
        {
            if (string.IsNullOrEmpty(x) || string.IsNullOrEmpty(y) || x == y) return;
            WorldData.SetInt("sw_t_" + Key(x, y), Mathf.Clamp(Tension(x, y) + v, 0, 200));
        }

        public static List<War> Wars()
        {
            var raw = WorldData.GetString("sw_wars");
            var l = new List<War>();
            if (string.IsNullOrEmpty(raw)) return l;
            foreach (var line in raw.Split(';'))
            {
                var f = line.Split(',');
                if (f.Length < 6) continue;
                try { l.Add(new War { A = f[0], D = f[1], Months = int.Parse(f[2]), ScoreA = int.Parse(f[3]), ScoreD = int.Parse(f[4]), Dead = int.Parse(f[5]) }); } catch { }
            }
            return l;
        }
        static void Save(List<War> l) => WorldData.SetString("sw_wars", string.Join(";", l.Select(w => string.Join(",", w.A, w.D, w.Months, w.ScoreA, w.ScoreD, w.Dead))));
        public static War WarOf(string sect) => Wars().FirstOrDefault(w => w.A == sect || w.D == sect);
        public static bool AtWar(string sect) => WarOf(sect) != null;

        static string N(string s) => Jianghu.SectName(s);

        // ---------------------------------------------------------------- ประกาศ / สงบ
        public static War Declare(string attacker, string defender, bool god = false)
        {
            if (attacker == defender || AtWar(attacker) || AtWar(defender)) return null;
            if (Jianghu.HQ(defender) == null || Jianghu.Members(attacker).Count == 0) return null;
            var w = new War { A = attacker, D = defender, Months = UnityEngine.Random.Range(3, 7) };
            var l = Wars(); l.Add(w); Save(l);
            AddTension(attacker, defender, -60);
            Jianghu.Event(string.Format(LM.Get("ngd_sw_ev_declare"), N(attacker), N(defender), Jianghu.HQ(defender)?.name ?? "-"), null, true);
            return w;
        }

        public static void Peace(War w, bool god = true)
        {
            var l = Wars(); l.RemoveAll(x => x.A == w.A && x.D == w.D); Save(l);
            Jianghu.Event(string.Format(LM.Get("ngd_sw_ev_peace"), N(w.A), N(w.D)), null, true);
        }

        /// <summary>ประกาศสงครามสุ่ม (คู่ธรรมะ–อธรรมที่ความแค้นสูงสุด)</summary>
        public static War DeclareRandom()
        {
            var good = Jianghu.Sects.Where(s => s.Align > 0 && !AtWar(s.Id) && Jianghu.HQ(s.Id) != null).ToList();
            var bad = Jianghu.Sects.Where(s => s.Align < 0 && !AtWar(s.Id) && Jianghu.HQ(s.Id) != null).ToList();
            var pairs = (from g in good from b in bad select (g, b)).OrderByDescending(p => Tension(p.g.Id, p.b.Id) + UnityEngine.Random.value * 30).ToList();
            foreach (var (g, b) in pairs)
            {
                bool goodAttacks = UnityEngine.Random.value < 0.5f;
                var w = goodAttacks ? Declare(g.Id, b.Id, true) : Declare(b.Id, g.Id, true);
                if (w != null) return w;
            }
            return null;
        }

        // ---------------------------------------------------------------- รายเดือน
        public static void MonthlyTick()
        {
            // ความแค้นค่อย ๆ ลด · ธรรมะ-อธรรมแค้นกันเองนิดหน่อยทุกเดือน
            foreach (var g in Jianghu.Sects.Where(s => s.Align > 0))
                foreach (var b in Jianghu.Sects.Where(s => s.Align < 0))
                {
                    float r = UnityEngine.Random.value;
                    AddTension(g.Id, b.Id, r < 0.25f ? 1 : r > 0.93f ? -1 : 0);   // ขึ้นช้า ๆ และจางลงบ้างถ้าไม่มีเรื่อง
                }

            HuntTraitors();
            var l = Wars();
            foreach (var w in l.ToList()) Battle(w, l);
            Save(l);

            // เปิดศึกใหม่: ความแค้นถึงเกณฑ์ หรือโชคชะตา (1% ต่อเดือน)
            if (l.Count < 2)
            {
                foreach (var g in Jianghu.Sects.Where(s => s.Align > 0))
                    foreach (var b in Jianghu.Sects.Where(s => s.Align < 0))
                        if (Tension(g.Id, b.Id) >= TensionWar && !AtWar(g.Id) && !AtWar(b.Id))
                        { if (UnityEngine.Random.value < 0.5f) Declare(g.Id, b.Id); else Declare(b.Id, g.Id); return; }
                if (UnityEngine.Random.value < 0.01f) DeclareRandom();
            }
        }

        /// <summary>ศึก 1 เดือน: ยอดฝีมือ 2 ฝ่ายดวลกันหลายคู่</summary>
        public static void Battle(War w, List<War> all)
        {
            var A = Fighters(w.A); var D = Fighters(w.D);
            if (A.Count == 0 || D.Count == 0) { Finish(w, all, A.Count > 0); return; }
            int rounds = Math.Min(4, Math.Min(A.Count, D.Count) + 1);
            int dead0 = w.Dead;
            for (int i = 0; i < rounds; i++)
            {
                var x = A[UnityEngine.Random.Range(0, A.Count)]; var y = D[UnityEngine.Random.Range(0, D.Count)];
                if (x == null || y == null || !x.isAlive() || !y.isAlive()) continue;
                var win = Jianghu.Duel(x, y, false);
                var lose = win == x ? y : x;
                if (win == x) w.ScoreA += 1 + NgdData.GetRank(y) / 2; else w.ScoreD += 1 + NgdData.GetRank(x) / 2;
                win.data.get("ngd_sw_w", out int wk, 0); win.data.set("ngd_sw_w", wk + 1);   // นับชัยในศึกนี้ (หาวีรชน)
                // สนามรบจริง: ผู้แพ้ที่เลือดเหลือน้อยมีโอกาสสิ้นใจ (ยกเว้นอมตะ)
                int lr = NgdData.GetRank(lose);
                float pDie = lr >= 5 ? 0.01f : lr >= 4 ? 0.03f : 0.06f;   // บาลานซ์ (sim3): ยอดฝีมือตายยาก ไม่งั้นไม่มีใครถึง S5★
                if (!NgdData.IsImmortal(lose) && UnityEngine.Random.value < pDie)
                {
                    w.Dead++;
                    Bio.AddKey(lose, "ngd_sw_bio_fell", N(Jianghu.GetSect(win)));
                    Jianghu.Event(string.Format(LM.Get("ngd_sw_ev_fell"), Jianghu.DisplayName(lose), N(Jianghu.GetSect(lose)), Jianghu.DisplayName(win)), win, NgdData.GetRank(lose) >= 4);
                    try { lose.die(false, AttackType.Weapon, true, true); } catch { }
                }
                else Bio.AddKey(win, "ngd_sw_bio_won", Jianghu.DisplayName(lose), N(Jianghu.GetSect(lose)));
            }
            // เอฟเฟกต์เฉพาะเดือนที่มีผู้สิ้นชีพ (ไม่รกจอทุกเดือน)
            if (w.Dead > dead0) try { var f = D.FirstOrDefault(x => x != null && x.isAlive()) ?? A.FirstOrDefault(x => x != null && x.isAlive()); if (f != null) Fx.Ultimate(f, "blood"); } catch { }
            w.Months--;
            int lead = w.ScoreA - w.ScoreD;
            // ศิษย์ทรยศ: ฝ่ายที่ตามเกิน 4 แต้ม มีโอกาส 10%/เดือนที่ศิษย์ (ไม่ใช่เจ้าสำนัก) แปรพักตร์ไปฝ่ายที่นำ
            if (Math.Abs(lead) > 4 && Math.Abs(lead) < 8 && UnityEngine.Random.value < 0.10f)
            {
                string from = lead > 0 ? w.D : w.A, to = lead > 0 ? w.A : w.D;
                var traitor = Jianghu.Members(from).Where(a => a != null && a.isAlive() && Jianghu.Position(a) < 3).OrderBy(_ => UnityEngine.Random.value).FirstOrDefault();
                var toDef = Jianghu.GetSectDef(to);
                if (traitor != null && toDef != null)
                {
                    Jianghu.Leave(traitor); Jianghu.Join(traitor, toDef);
                    WorldData.SetString("sw_traitors", (WorldData.GetString("sw_traitors") + ";" + traitor.getID() + ":" + from).Trim(';'));
                    Bio.AddKey(traitor, "ngd_sw_bio_defect", N(from), N(to));
                    Jianghu.Event(string.Format(LM.Get("ngd_sw_ev_defect"), Jianghu.DisplayName(traitor), N(from), N(to)), traitor, NgdData.GetRank(traitor) >= 3);
                }
            }
            if (Math.Abs(lead) >= 8 || w.Months <= 0) Finish(w, all, lead > 0);
        }

        static List<Actor> Fighters(string sect) =>
            Jianghu.Members(sect).Where(a => NgdData.GetRank(a) >= 1).OrderByDescending(NgdData.CombatPower).Take(8).ToList();

        static void Finish(War w, List<War> all, bool attackerWins)
        {
            all.RemoveAll(x => x.A == w.A && x.D == w.D);
            string win = attackerWins ? w.A : w.D, lose = attackerWins ? w.D : w.A;
            var loseDef = Jianghu.GetSectDef(lose); var winDef = Jianghu.GetSectDef(win);
            string plunder = null;
            // ปล้นคัมภีร์วิชาลับของฝ่ายแพ้ให้เจ้าสำนักฝ่ายชนะ
            if (long.TryParse(WorldData.GetString("sect_leader_" + win), out long lid))
            {
                Actor lead = null; try { lead = World.world.units.get(lid); } catch { }
                if (lead != null && lead.isAlive() && loseDef != null && Jianghu.Learn(lead, loseDef.Manuals[1])) plunder = loseDef.Manuals[1];
            }
            // ฝ่ายบุกชนะ: ยึดสำนักใหญ่ ฝ่ายแพ้ต้องย้าย
            if (attackerWins)
            {
                var hq = Jianghu.HQ(lose);
                if (hq != null)
                {
                    WorldData.SetString("sect_hq_" + win, hq.getID().ToString());
                    WorldData.SetString("sect_hq_" + lose, "");   // สำนักแพ้จะตั้งสำนักใหญ่ใหม่ในเดือนถัดไป
                }
            }
            // เจ้าสำนักฝ่ายแพ้เสียตำแหน่ง
            if (long.TryParse(WorldData.GetString("sect_leader_" + lose), out long oldId))
                try { World.world.units.get(oldId)?.data.set("ngd_deposed", 24); } catch { }
            WorldData.SetString("sect_leader_" + lose, "");
            Jianghu.RefreshHQMap();
            WorldData.SetInt("sw_wins_" + win, WorldData.GetInt("sw_wins_" + win) + 1);
            // วีรชนสงคราม: ฝ่ายชนะที่ชนะดวลมากที่สุด → ชื่อเสียง + พลังภายใน + บันทึกชีวประวัติ
            int Wins(Actor a) { a.data.get("ngd_sw_w", out int k, 0); return k; }
            var hero = Jianghu.Members(win).Where(a => a != null && a.isAlive()).OrderByDescending(Wins).FirstOrDefault();
            if (hero != null && Wins(hero) > 0)
            {
                int k = Wins(hero);
                hero.data.renown += 20 + k * 5; Jianghu.AddQi(hero, 10 + k * 3);
                Bio.AddKey(hero, "ngd_sw_bio_hero", N(lose));
                Jianghu.Event(string.Format(LM.Get("ngd_sw_ev_hero"), Jianghu.DisplayName(hero), N(win), k), hero, true);
                try { Fx.Ultimate(hero, "star"); } catch { }
            }
            foreach (var a in Jianghu.Members(win).Concat(Jianghu.Members(lose))) a?.data.set("ngd_sw_w", 0);
            Jianghu.Event(string.Format(LM.Get(attackerWins ? "ngd_sw_ev_win_siege" : "ngd_sw_ev_win_defend"), N(win), N(lose), w.ScoreA + " : " + w.ScoreD, w.Dead)
                          + (plunder != null ? " " + string.Format(LM.Get("ngd_sw_ev_plunder"), Jianghu.ManualName(plunder)) : ""), null, true);
        }

        /// <summary>ล่าคนทรยศ: ทุกเดือนโอกาส 4% ต่อคน ที่ผู้อาวุโส/เจ้าสำนักของสำนักเดิมตามไปดวลถึงตาย (ชนะ = ตาย · แพ้ = รอดและพ้นบัญชี)</summary>
        public static void HuntTraitors(bool force = false)
        {
            var raw = WorldData.GetString("sw_traitors");
            if (string.IsNullOrEmpty(raw)) return;
            var keep = new List<string>();
            foreach (var e in raw.Split(';'))
            {
                var f = e.Split(':');
                if (f.Length < 2 || !long.TryParse(f[0], out long id)) continue;
                Actor t = null; try { t = World.world.units.get(id); } catch { }
                if (t == null || !t.isAlive()) continue;                       // ตายไปแล้ว → พ้นบัญชี
                if (!force && UnityEngine.Random.value >= 0.04f) { keep.Add(e); continue; }
                var hunter = Jianghu.Members(f[1]).Where(a => a != null && a.isAlive() && Jianghu.Position(a) >= 2).OrderByDescending(NgdData.CombatPower).FirstOrDefault();
                if (hunter == null) { keep.Add(e); continue; }
                var win = Jianghu.Duel(hunter, t, false);
                if (win == hunter)
                {
                    Bio.AddKey(hunter, "ngd_sw_bio_purge", Jianghu.DisplayName(t));
                    Jianghu.Event(string.Format(LM.Get("ngd_sw_ev_purge"), Jianghu.DisplayName(hunter), N(f[1]), Jianghu.DisplayName(t)), hunter, NgdData.GetRank(t) >= 3);
                    if (!NgdData.IsImmortal(t)) try { t.die(false, AttackType.Weapon, true, true); } catch { }
                }
                else
                {
                    Bio.AddKey(t, "ngd_sw_bio_purge_fail", Jianghu.DisplayName(hunter));
                    Jianghu.Event(string.Format(LM.Get("ngd_sw_ev_purge_fail"), Jianghu.DisplayName(hunter), N(f[1]), Jianghu.DisplayName(t)), t, false);
                }
            }
            WorldData.SetString("sw_traitors", string.Join(";", keep));
        }

        // ---------------------------------------------------------------- hooks
        /// <summary>ดวลข้ามฝ่ายเพิ่มความแค้น</summary>
        public static void OnDuel(Actor win, Actor lose)
        {
            var a = Jianghu.GetSectDef(Jianghu.GetSect(win)); var b = Jianghu.GetSectDef(Jianghu.GetSect(lose));
            if (a != null && b != null && a.Align * b.Align < 0) AddTension(a.Id, b.Id, 6);
        }
    }
}
