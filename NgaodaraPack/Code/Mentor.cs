using System;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// อาจารย์–ศิษย์สายตรง (ยุทธภพ):
    ///   ยอดฝีมือแรงค์ S ขึ้นไปในสำนักรับศิษย์สายตรง 1 คน (ศิษย์ร่วมสำนักที่ลงทะเบียนกิลด์แล้ว และแรงค์ต่ำกว่าอย่างน้อย 2 ขั้น)
    ///   ทุกเดือน: ศิษย์ได้ EXP ตามแรงค์อาจารย์ · มีโอกาสได้วิชาของอาจารย์
    ///   ศิษย์แรงค์เท่าอาจารย์ = "ศิษย์เหนือครู" → จบการศึกษา · อาจารย์ตาย → ศิษย์สืบทอดอาวุธก่อนใคร (Refine.Inherit)
    /// ข้อมูล: actor ngd_master / ngd_disciple (id)
    /// </summary>
    public static class Mentor
    {
        static Actor Get(Actor a, string key)
        {
            if (a == null) return null;
            a.data.get(key, out string s, "");
            if (!long.TryParse(s, out long id)) return null;
            try { var x = World.world.units.get(id); return x != null && x.isAlive() ? x : null; } catch { return null; }
        }
        public static Actor MasterOf(Actor a) => Get(a, "ngd_master");
        public static Actor DiscipleOf(Actor a) => Get(a, "ngd_disciple");

        public static void Bond(Actor master, Actor disciple)
        {
            master.data.set("ngd_disciple", disciple.getID().ToString());
            disciple.data.set("ngd_master", master.getID().ToString());
            Bio.AddKey(master, "ngd_mt_bio_take", disciple.getName());
            Bio.AddKey(disciple, "ngd_mt_bio_become", master.getName());
            Jianghu.Event(string.Format(LM.Get("ngd_mt_ev_bond"), Jianghu.DisplayName(master), disciple.getName(), Jianghu.SectName(Jianghu.GetSect(master))), master, NgdData.GetRank(master) >= 6);
        }

        public static void Release(Actor master, Actor disciple)
        {
            master?.data.set("ngd_disciple", "");
            disciple?.data.set("ngd_master", "");
        }

        /// <summary>เรียกทุกเดือนจาก Jianghu.MonthlyTick</summary>
        public static void MonthlyTick()
        {
            foreach (var s in Jianghu.Sects)
            {
                var mem = Jianghu.Members(s.Id);
                if (mem.Count < 2) continue;
                foreach (var m in mem.Where(x => NgdData.GetRank(x) >= 5).ToList())
                {
                    var d = DiscipleOf(m);
                    if (d == null)
                    {
                        if (UnityEngine.Random.value > 0.05f) continue;
                        int mr = NgdData.GetRank(m);
                        var pick = mem.Where(x => x != m && MasterOf(x) == null && DiscipleOf(x) == null && x.isAdult()
                                                  && NgdData.GetRank(x) >= 0 && NgdData.GetRank(x) <= mr - 2)
                                      .OrderByDescending(x => NgdData.IsGenius(x) ? 1 : 0).ThenByDescending(NgdData.CombatPower).FirstOrDefault();
                        if (pick != null) Bond(m, pick);
                        continue;
                    }
                    Train(m, d);
                }
            }
        }

        static void Train(Actor m, Actor d)
        {
            if (Jianghu.GetSect(d) != Jianghu.GetSect(m)) { Release(m, d); return; }   // ศิษย์ออกจากสำนัก/แปรพักตร์
            int mr = NgdData.GetRank(m), dr = NgdData.GetRank(d);
            if (dr >= mr)
            {   // ศิษย์เหนือครู → จบการศึกษา
                Bio.AddKey(d, "ngd_mt_bio_surpass", m.getName());
                Jianghu.Event(string.Format(LM.Get("ngd_mt_ev_surpass"), Jianghu.DisplayName(d), Jianghu.DisplayName(m)), d, true);
                try { Fx.Ultimate(d, "star"); } catch { }
                Release(m, d);
                return;
            }
            Progression.AddExp(d, 10 + mr * 6);
            // ถ่ายทอดวิชา 3%/เดือน
            if (UnityEngine.Random.value < 0.03f)
            {
                var teach = Jianghu.Known(m).Where(id => !Jianghu.Knows(d, id)).OrderBy(_ => UnityEngine.Random.value).FirstOrDefault();
                if (teach != null && Jianghu.Learn(d, teach))
                    Jianghu.Event(string.Format(LM.Get("ngd_mt_ev_teach"), Jianghu.DisplayName(m), d.getName(), Jianghu.ManualName(teach)), d, false);
            }
        }

        /// <summary>อาจารย์ตาย: บันทึกในชีวประวัติศิษย์ (เรียกจาก Patch_Die ก่อนตาย)</summary>
        public static void OnDeath(Actor dead)
        {
            var d = DiscipleOf(dead);
            if (d != null) { Bio.AddKey(d, "ngd_mt_bio_mourn", dead.getName()); Release(dead, d); }
            var m = MasterOf(dead);
            if (m != null) Release(m, dead);
        }
    }
}
