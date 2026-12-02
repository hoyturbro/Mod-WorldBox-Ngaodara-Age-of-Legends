using System;
using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// การเมืองระดับอาณาจักร (ทุกเดือน · ข้อมูลใน WorldData ตาม id อาณาจักร):
    ///   คลังหลวง: รายรับจากประชากร + สนธิสัญญาการค้า · รายจ่ายค่าทหาร · ติดลบ = เสถียรภาพลด
    ///   เสถียรภาพ 0–100: บารมีกษัตริย์ · สงคราม · วิกฤตเมือง · คลังหลวง → ส่งผลต่อความภักดีทุกเมือง
    ///   สภาขุนนาง: เจ้าเมือง 3 คนที่แกร่งที่สุด · ความภักดีต่อกษัตริย์
    ///   รัฐประหาร: เสถียรภาพต่ำ + ขุนนางแกร่งกว่ากษัตริย์มาก → ยึดบัลลังก์ (หรือพาเมืองแยกตัว)
    ///   รัชทายาท: ลูกที่แกร่งที่สุดของกษัตริย์ · บัลลังก์ว่างเมื่อไหร่ได้ขึ้นครอง
    ///   สนธิสัญญาการค้า / พันธมิตรด้วยการแต่งงาน ระหว่างอาณาจักรที่ไม่ได้รบกัน
    /// </summary>
    public static class Realm
    {
        static string K(Kingdom k, string f) => "rk_" + f + "_" + k.getID();
        public static int Treasury(Kingdom k) => WorldData.GetInt(K(k, "tr"));
        public static int Stability(Kingdom k) { int v = WorldData.GetInt(K(k, "st"), -1); return v < 0 ? 60 : v; }
        static void SetStability(Kingdom k, int v) => WorldData.SetInt(K(k, "st"), Mathf.Clamp(v, 0, 100));
        static string TreatyKey(Kingdom a, Kingdom b) { long x = a.getID(), y = b.getID(); return "rk_treaty_" + Math.Min(x, y) + "_" + Math.Max(x, y); }
        public static bool HasTreaty(Kingdom a, Kingdom b) => WorldData.GetInt(TreatyKey(a, b)) > 0;

        public static List<Kingdom> Kingdoms() =>
            World.world.kingdoms.list.Where(k => k != null && k.isAlive() && k.isCiv() && k.countCities() > 0).ToList();

        public static Actor Heir(Kingdom k)
        {
            if (!long.TryParse(WorldData.GetString(K(k, "heir")), out long id)) return null;
            try { var a = World.world.units.get(id); return a != null && a.isAlive() && a.kingdom == k ? a : null; } catch { return null; }
        }

        /// <summary>สภาขุนนาง: เจ้าเมือง (ไม่ใช่กษัตริย์) 3 คนที่แกร่งที่สุด</summary>
        public static List<Actor> Nobles(Kingdom k) =>
            k.getCities().Select(c => c.leader).Where(a => a != null && a.isAlive() && a != k.king).OrderByDescending(NgdData.CombatPower).Take(3).ToList();

        /// <summary>ความภักดีของขุนนาง 0–100: เสถียรภาพ + กษัตริย์แกร่งกว่าเท่าไร</summary>
        public static int NobleLoyalty(Kingdom k, Actor noble)
        {
            int v = Stability(k);
            if (k.hasKing())
            {
                float ratio = (NgdData.CombatPower(noble) + 1f) / (NgdData.CombatPower(k.king) + 1f);
                v += ratio < 0.5f ? 20 : ratio < 1f ? 5 : ratio < 1.5f ? -10 : -25;
            }
            else v -= 20;
            return Mathf.Clamp(v, 0, 100);
        }

        /// <summary>ใช้ใน Economy.LoyaltyModifier: เสถียรภาพ 60 = 0 · 0 = -12 · 100 = +8</summary>
        public static int LoyaltyBonus(Kingdom k) => k == null ? 0 : (Stability(k) - 60) / 5;

        public static void MonthlyTick()
        {
            var ks = Kingdoms();
            foreach (var k in ks)
            {
                try { Tick(k, ks); } catch (Exception e) { NgdMod.LogOnce("realm: " + e.Message); }
            }
            // สนธิสัญญา / พันธมิตรด้วยการแต่งงาน (สุ่มคู่ละน้อย)
            if (ks.Count >= 2 && UnityEngine.Random.value < 0.08f) TryDiplomacy(ks);
        }

        static void Tick(Kingdom k, List<Kingdom> all)
        {
            // ---- คลังหลวง
            int pop = k.getPopulationPeople();
            int treaties = all.Count(o => o != k && HasTreaty(k, o));
            int income = pop / 8 + treaties * 3 + k.countCities();
            int warriors = 0; try { warriors = k.getUnits().Count(u => u != null && u.isAlive() && u.isWarrior()); } catch { }
            int upkeep = warriors / 3;
            int tr = Treasury(k) + income - upkeep;
            // ---- เสถียรภาพ: ค่อย ๆ เข้าหาเป้า
            int target = 60;
            if (k.hasKing()) target += Mathf.Clamp((NgdData.GetStat(k.king, 6) - 10) / 2, -10, 15);   // บารมี (CHA)
            else target -= 20;
            int wars = 0; try { wars = k.getWars(false).Count(); } catch { }
            target -= wars * 8;
            target -= k.getCities().Count(c => Economy.Get(c, "crisis") > 0) * 5;
            target += tr > 500 ? 10 : tr < 0 ? -15 : 0;
            target += treaties * 2;
            int st = Stability(k);
            st += Math.Sign(target - st) * Math.Min(2, Math.Abs(target - st));
            if (tr < 0) { tr = 0; st -= 2; }   // ล้มละลาย: ทหารไม่ได้ค่าจ้าง
            WorldData.SetInt(K(k, "tr"), Math.Min(tr, 999999));
            SetStability(k, st);

            // ---- รัชทายาท
            if (k.hasKing())
            {
                Actor heir = null;
                try { heir = k.king.getChildren(false).Where(c => c != null && c.isAlive() && c.kingdom == k).OrderByDescending(NgdData.CombatPower).FirstOrDefault(); } catch { }
                var old = Heir(k);
                if (heir != null && heir != old)
                {
                    WorldData.SetString(K(k, "heir"), heir.getID().ToString());
                    if (old == null) Announce(string.Format(LM.Get("ngd_rk_ev_heir"), k.king.getName(), heir.getName(), k.name));
                }
            }
            else
            {   // บัลลังก์ว่าง: รัชทายาทขึ้นครอง
                var h = Heir(k);
                if (h != null && h.isAdult())
                {
                    try { k.setKing(h, false); Announce(string.Format(LM.Get("ngd_rk_ev_crowned"), h.getName(), k.name)); SetStability(k, Stability(k) + 10); } catch { }
                    WorldData.SetString(K(k, "heir"), "");
                }
            }

            // ---- รัฐประหาร / แยกตัว
            if (Stability(k) < 25 && k.hasKing() && UnityEngine.Random.value < 0.03f)
            {
                var rebel = Nobles(k).OrderBy(n => NobleLoyalty(k, n)).FirstOrDefault();
                if (rebel != null && NobleLoyalty(k, rebel) < 20)
                {
                    var oldKing = k.king;
                    if (NgdData.CombatPower(rebel) > NgdData.CombatPower(oldKing) * 1.3f)
                    {   // ยึดบัลลังก์
                        try
                        {
                            k.removeKing();
                            k.setKing(rebel, false);
                            Bio.AddKey(rebel, "ngd_rk_bio_coup", oldKing.getName(), k.name);
                            Announce(string.Format(LM.Get("ngd_rk_ev_coup"), rebel.getName(), oldKing.getName(), k.name));
                            SetStability(k, 40);
                            WorldData.SetString(K(k, "heir"), "");
                        }
                        catch (Exception e) { NgdMod.LogOnce("coup: " + e.Message); }
                    }
                    else if (k.countCities() > 1 && rebel.city != null && rebel.city != k.capital)
                    {   // พาเมืองแยกตัว
                        try
                        {
                            var city = rebel.city;
                            var nk = city.makeOwnKingdom(rebel, true, false);
                            if (nk != null) Announce(string.Format(LM.Get("ngd_rk_ev_secede"), rebel.getName(), city.name, k.name));
                        }
                        catch (Exception e) { NgdMod.LogOnce("secede: " + e.Message); }
                    }
                }
            }
        }

        static void TryDiplomacy(List<Kingdom> ks)
        {
            var a = ks[UnityEngine.Random.Range(0, ks.Count)];
            var b = ks[UnityEngine.Random.Range(0, ks.Count)];
            if (a == b || a.isEnemy(b)) return;
            if (!HasTreaty(a, b))
            {
                WorldData.SetInt(TreatyKey(a, b), 1);
                Announce(string.Format(LM.Get("ngd_rk_ev_treaty"), a.name, b.name));
                return;
            }
            // มีสนธิสัญญาแล้ว → อาจผูกพันธมิตรด้วยการแต่งงาน
            if (a.getAlliance() != null || b.getAlliance() != null || !a.hasKing() || !b.hasKing()) return;
            Actor x = Royal(a), y = Royal(b);
            if (x == null || y == null) return;
            try
            {
                x.becomeLoversWith(y);
                World.world.alliances.newAlliance(a, b);
                Bio.AddKey(x, "ngd_rk_bio_marry", y.getName(), b.name);
                Bio.AddKey(y, "ngd_rk_bio_marry", x.getName(), a.name);
                Announce(string.Format(LM.Get("ngd_rk_ev_marriage"), x.getName(), a.name, y.getName(), b.name));
            }
            catch (Exception e) { NgdMod.LogOnce("marriage: " + e.Message); }
        }

        /// <summary>เชื้อพระวงศ์ที่ยังโสด: ลูกของกษัตริย์ที่โตแล้ว (ไม่งั้นกษัตริย์เองถ้าโสด)</summary>
        static Actor Royal(Kingdom k)
        {
            try
            {
                var kid = k.king.getChildren(false).FirstOrDefault(c => c != null && c.isAlive() && c.isAdult() && !c.hasLover());
                if (kid != null) return kid;
            }
            catch { }
            return k.king.hasLover() ? null : k.king;
        }

        /// <summary>สงครามยกเลิกสนธิสัญญา (เรียกทุกเดือน)</summary>
        public static void BreakTreatiesAtWar()
        {
            var ks = Kingdoms();
            for (int i = 0; i < ks.Count; i++)
                for (int j = i + 1; j < ks.Count; j++)
                    if (ks[i].isEnemy(ks[j]) && HasTreaty(ks[i], ks[j]))
                    {
                        WorldData.SetInt(TreatyKey(ks[i], ks[j]), 0);
                        Announce(string.Format(LM.Get("ngd_rk_ev_treaty_broken"), ks[i].name, ks[j].name));
                    }
        }

        static void Announce(string s) => GuildSystem.Announce(s);
    }
}
