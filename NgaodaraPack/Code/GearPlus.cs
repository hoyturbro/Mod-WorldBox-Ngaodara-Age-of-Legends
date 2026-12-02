using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// อุปกรณ์รอบ 2:
    ///   ชุดเผ่า 4 เผ่า × 6 ชิ้น (มนุษย์/เอลฟ์/คนแคระ/ออร์ค) · ใส่ครบ 4/6 ชิ้นของเผ่าตัวเองได้โบนัส
    ///   ของต้องสาป 8 ชิ้น: แรงมาก แต่ดูดเลือดผู้ใช้ทุกเดือน และคำสาปอาจตื่น
    ///   รูน 8 ธาตุ ฝังได้ 2 ช่อง (แรงค์ C = 1 ช่อง · S = 2 ช่อง) · 2 ธาตุผสมกันเป็นคอมโบ
    ///   ตลาดมืด (เมืองใหญ่ที่มีกิลด์): ขายรูน ของต้องสาป อาวุธเทพ · ฮีโร่ที่มีเงินซื้อเอง
    ///   ช่างตำนาน: อาวุธที่หลอมจากโรงตีเหล็กเทพอาจได้ "นาม" ของมันเอง (+10% ดาเมจ)
    /// </summary>
    public static class GearPlus
    {
        // ================================================================ ชุดเผ่า
        public static readonly string[] Races = { "human", "elf", "dwarf", "orc" };
        static readonly Dictionary<string, string> RaceWeapon = new Dictionary<string, string>
            { { "human", "$sword" }, { "elf", "$bow" }, { "dwarf", "$hammer" }, { "orc", "$axe" } };
        static readonly Dictionary<string, Dictionary<string, float>> RaceBias = new Dictionary<string, Dictionary<string, float>>
        {
            { "human", new Dictionary<string, float> { { "health", 25 }, { "damage", 6 } } },
            { "elf", new Dictionary<string, float> { { "speed", 4 }, { "critical_chance", 0.05f } } },
            { "dwarf", new Dictionary<string, float> { { "armor", 6 }, { "health", 35 } } },
            { "orc", new Dictionary<string, float> { { "damage", 12 }, { "attack_speed", 8 } } },
        };
        static readonly Dictionary<string, Dictionary<string, float>> PieceBase = new Dictionary<string, Dictionary<string, float>>
        {
            { "weapon", new Dictionary<string, float> { { "damage", 32 } } },
            { "helmet", new Dictionary<string, float> { { "armor", 5 }, { "health", 25 } } },
            { "armor", new Dictionary<string, float> { { "armor", 11 }, { "health", 55 } } },
            { "boots", new Dictionary<string, float> { { "armor", 4 }, { "speed", 5 } } },
            { "ring", new Dictionary<string, float> { { "damage", 8 }, { "critical_chance", 0.04f } } },
            { "amulet", new Dictionary<string, float> { { "mana", 30 }, { "health", 25 } } },
        };
        static readonly Dictionary<string, string> SlotTpl = new Dictionary<string, string>
            { { "helmet", "$helmet" }, { "armor", "$armor" }, { "boots", "$boots" }, { "ring", "$ring" }, { "amulet", "$amulet" } };

        public static string RaceId(string race, string piece) => "ngd_race_" + race + "_" + piece;

        // ================================================================ ของต้องสาป
        public class Cursed { public string Id, Tpl, Group, Projectile; public Dictionary<string, float> Stats; }
        public static readonly List<Cursed> CursedItems = new List<Cursed>
        {
            new Cursed { Id = "ngd_cursed_bloodthirst", Tpl = "$sword", Group = "sword", Stats = new Dictionary<string, float> { { "damage", 95 }, { "critical_chance", 0.2f }, { "attack_speed", 20 } } },
            new Cursed { Id = "ngd_cursed_soulreaver", Tpl = "$axe", Group = "axe", Stats = new Dictionary<string, float> { { "damage", 110 }, { "targets", 4 } } },
            new Cursed { Id = "ngd_cursed_hexbow", Tpl = "$bow", Group = "bow", Projectile = "arrow", Stats = new Dictionary<string, float> { { "damage", 80 }, { "range", 10 }, { "critical_chance", 0.3f } } },
            new Cursed { Id = "ngd_cursed_lichstaff", Tpl = "$range", Group = "staff", Projectile = "freeze_orb", Stats = new Dictionary<string, float> { { "damage", 85 }, { "range", 11 }, { "mana", 200 } } },
            new Cursed { Id = "ngd_cursed_mask", Tpl = "$helmet", Stats = new Dictionary<string, float> { { "damage", 25 }, { "armor", 6 }, { "critical_chance", 0.1f } } },
            new Cursed { Id = "ngd_cursed_shroud", Tpl = "$armor", Stats = new Dictionary<string, float> { { "armor", 22 }, { "health", 220 } } },
            new Cursed { Id = "ngd_cursed_ring", Tpl = "$ring", Stats = new Dictionary<string, float> { { "damage", 30 }, { "critical_chance", 0.15f } } },
            new Cursed { Id = "ngd_cursed_idol", Tpl = "$amulet", Stats = new Dictionary<string, float> { { "mana", 150 }, { "health", 120 } } },
        };
        public static bool IsCursed(string id) => id != null && id.StartsWith("ngd_cursed_");

        // ================================================================ รูน
        public class Rune { public string Id, Status, Color; public float Time; }
        public static readonly Rune[] RuneList =
        {
            new Rune { Id = "fire", Status = "burning", Time = 3f, Color = "#ff6a3a" },
            new Rune { Id = "ice", Status = "slowness", Time = 3f, Color = "#8fd8ff" },
            new Rune { Id = "thunder", Status = "stunned", Time = 0.6f, Color = "#ffe45a" },
            new Rune { Id = "wind", Status = null, Color = "#9affc8" },
            new Rune { Id = "earth", Status = null, Color = "#c8964a" },
            new Rune { Id = "holy", Status = null, Color = "#fff2a8" },
            new Rune { Id = "dark", Status = null, Color = "#b48cff" },
            new Rune { Id = "poison", Status = "poisoned", Time = 4f, Color = "#9aff5a" },
        };
        // คอมโบ 2 ธาตุ (เรียงตามตัวอักษร) → (สถานะเสริม, เวลา, ดาเมจเสริม)
        static readonly Dictionary<string, (string status, float time, float bonus)> Combos = new Dictionary<string, (string, float, float)>
        {
            { "fire+wind", ("burning", 5f, 0.20f) },     // พายุเพลิง
            { "ice+thunder", ("frozen", 1.5f, 0.15f) },  // อัสนีน้ำแข็ง
            { "fire+ice", (null, 0f, 0.25f) },           // ไอระเบิด
            { "dark+holy", (null, 0f, 0.18f) },          // สนธยา (ดูดเลือด + ฟื้นฟู)
            { "dark+poison", ("poisoned", 8f, 0.12f) },  // โรคระบาด
            { "earth+thunder", ("stunned", 1.2f, 0.15f) }, // แผ่นดินไหว
            { "thunder+wind", (null, 0f, 0.15f) },       // พายุฟ้า (+ความเร็วโจมตี)
            { "earth+holy", (null, 0f, 0.10f) },         // ปราการศักดิ์สิทธิ์ (+เกราะ)
        };
        public static List<string> Runes(Actor a) { a.data.get("ngd_runes", out string s, ""); return s.Split(',').Where(x => x.Length > 0).ToList(); }
        public static int RuneSlots(Actor a) { int r = NgdData.GetRank(a); return r >= 5 ? 2 : r >= 2 ? 1 : 0; }
        public static string ComboKey(Actor a) { var r = Runes(a); if (r.Count < 2) return null; var k = string.Join("+", r.OrderBy(x => x, StringComparer.Ordinal)); return Combos.ContainsKey(k) ? k : null; }

        /// <summary>ฝังรูน (เต็มแล้ว = แทนช่องแรก) · force = ไม่สนจำนวนช่องตามแรงค์ (เทพ)</summary>
        public static bool Socket(Actor a, string rune, bool force = false)
        {
            if (a == null || RuneList.All(x => x.Id != rune)) return false;
            int slots = force ? 2 : RuneSlots(a);
            if (slots == 0) return false;
            var l = Runes(a);
            if (l.Count >= slots) l.RemoveAt(0);
            l.Add(rune);
            a.data.set("ngd_runes", string.Join(",", l));
            a.setStatsDirty();
            return true;
        }
        public static void ClearRunes(Actor a) { a.data.set("ngd_runes", ""); a.setStatsDirty(); }
        public static string RuneName(string r) => LM.Get("ngd_rune_" + r);
        public static string ComboName(string k) => k == null ? "" : LM.Get("ngd_combo_" + k.Replace("+", "_"));

        // ================================================================ ช่างตำนาน
        public static string WeaponName(Actor a)
        {
            a.data.get("ngd_wname", out string n, ""); a.data.get("ngd_wname_w", out string w, "");
            string cur = a?.equipment?.weapon?.getItem()?.getAsset()?.id;
            return n.Length > 0 && cur == w ? n : null;
        }
        /// <summary>ช่างตำนานตั้งนามอาวุธ (เรียกตอนโรงตีเหล็กหลอมให้ฮีโร่)</summary>
        public static void MaybeName(Actor hero, City c, float chance = 0.3f)
        {
            if (hero == null || UnityEngine.Random.value > chance) return;
            string w = hero.equipment?.weapon?.getItem()?.getAsset()?.id;
            if (w == null) return;
            var pre = LM.Get("ngd_wn_pre").Split('|'); var suf = LM.Get("ngd_wn_suf").Split('|');
            string name = SkillTree.Thai ? pre[UnityEngine.Random.Range(0, pre.Length)] + suf[UnityEngine.Random.Range(0, suf.Length)]
                                         : pre[UnityEngine.Random.Range(0, pre.Length)] + " " + suf[UnityEngine.Random.Range(0, suf.Length)];
            hero.data.set("ngd_wname", name); hero.data.set("ngd_wname_w", w);
            hero.setStatsDirty();
            Bio.AddKey(hero, "ngd_wn_bio", name, c?.name ?? "-");
            GuildSystem.Announce(string.Format(LM.Get("ngd_wn_ev"), c?.name ?? "-", hero.getName(), name));
        }

        // ================================================================ ลงทะเบียน
        public static void Register()
        {
            foreach (var race in Races)
                foreach (var piece in Gear.Pieces)
                {
                    string tpl = piece == "weapon" ? RaceWeapon[race] : SlotTpl[piece];
                    var a = Gear.Make(RaceId(race, piece), tpl, piece == "weapon", Rarity.R2_Epic, 900);
                    if (a == null) continue;
                    foreach (var kv in PieceBase[piece]) a.base_stats[kv.Key] = kv.Value * 1.1f;
                    foreach (var kv in RaceBias[race]) a.base_stats[kv.Key] += kv.Value * (piece == "weapon" || piece == "armor" ? 1f : 0.5f);
                    if (piece == "weapon" && race == "elf") { a.projectile = "arrow"; a.base_stats["range"] = 9; }
                }
            foreach (var c in CursedItems)
            {
                bool weapon = c.Group != null;
                var a = Gear.Make(c.Id, c.Tpl, weapon, Rarity.R3_Legendary, 1800);
                if (a == null) continue;
                foreach (var kv in c.Stats) a.base_stats[kv.Key] = kv.Value;
                a.base_stats["lifespan"] = -15;   // คำสาปกัดกินอายุขัย
                if (weapon) { a.group_id = c.Group; if (!string.IsNullOrEmpty(c.Projectile)) a.projectile = c.Projectile; }
            }
        }

        // ================================================================ ค่าพลัง
        static IEnumerable<string> EquippedIds(Actor a)
        {
            if (a?.equipment == null) yield break;
            foreach (var t in new[] { EquipmentType.Weapon, EquipmentType.Helmet, EquipmentType.Armor, EquipmentType.Boots, EquipmentType.Ring, EquipmentType.Amulet })
            {
                string id = null;
                try { var s = a.equipment.getSlot(t); if (s != null && !s.isEmpty()) id = s.getItem()?.getAsset()?.id; } catch { }
                if (id != null) yield return id;
            }
        }
        public static int RacePieces(Actor a, string race) => EquippedIds(a).Count(id => id.StartsWith("ngd_race_" + race + "_"));
        public static int CursedCount(Actor a) => EquippedIds(a).Count(IsCursed);

        public static void Apply(Actor a, BaseStats s)
        {
            string race = a.asset?.id;
            if (race != null && Races.Contains(race))
            {
                int n = RacePieces(a, race);
                if (n >= 4) { s["damage"] *= 1.10f; s["health"] *= 1.10f; }
                if (n >= 6)
                    switch (race)
                    {
                        case "human": s["damage"] *= 1.08f; s["health"] *= 1.08f; s["armor"] += 8; break;
                        case "elf": s["speed"] += 10; s["critical_chance"] += 0.1f; s["range"] += 2; break;
                        case "dwarf": s["armor"] += 18; s["health"] *= 1.15f; break;
                        case "orc": s["damage"] *= 1.2f; s["attack_speed"] += 20; break;
                    }
            }
            var runes = Runes(a);
            if (runes.Contains("earth")) s["armor"] += 8;
            if (runes.Contains("wind")) s["speed"] += 4;
            var ck = ComboKey(a);
            if (ck == "thunder+wind") s["attack_speed"] += 30;
            if (ck == "earth+holy") s["armor"] += 15;
            if (WeaponName(a) != null) s["damage"] *= 1.10f;
        }

        // ================================================================ ตีโดน (รูน)
        public static void OnHit(Actor atk, Actor victim, ref float dmg)
        {
            var runes = Runes(atk);
            if (runes.Count == 0) return;
            float bonus = 0.08f * runes.Count;
            foreach (var id in runes)
            {
                var r = RuneList.FirstOrDefault(x => x.Id == id);
                if (r == null || UnityEngine.Random.value > 0.2f) continue;
                if (r.Status != null) try { victim.addStatusEffect(r.Status, r.Time, true); } catch { }
                if (id == "holy") atk.restoreHealth(Mathf.Max(1, (int)(dmg * 0.1f)));
                if (id == "dark") atk.restoreHealth(Mathf.Max(1, (int)(dmg * 0.15f)));
            }
            var ck = ComboKey(atk);
            if (ck != null)
            {
                var c = Combos[ck];
                bonus += c.bonus;
                if (c.status != null && UnityEngine.Random.value < 0.25f) try { victim.addStatusEffect(c.status, c.time, true); } catch { }
                if (ck == "dark+holy" && UnityEngine.Random.value < 0.3f) atk.restoreHealth(Mathf.Max(1, (int)(dmg * 0.2f)));
            }
            dmg *= 1f + bonus;
        }

        // ================================================================ รายเดือน: คำสาป · ตลาดมืด
        public static void MonthlyTick(List<City> cities)
        {
            // คำสาป: ดูดเลือด 4%/ชิ้น/เดือน (ไม่ถึงตาย) · 1% คำสาปตื่น (ข่าว + ชีวประวัติ)
            foreach (var a in World.world.units)
            {
                if (a == null || !a.isAlive() || a.equipment == null) continue;
                int n = CursedCount(a);
                if (n == 0) continue;
                int loss = Mathf.Min(a.getHealth() - 1, (int)(a.getMaxHealth() * 0.04f * n));
                if (loss > 0) try { a.setHealth(a.getHealth() - loss); } catch { }
                a.data.get("ngd_curse_awake", out bool awake, false);
                if (!awake && UnityEngine.Random.value < 0.01f * n)
                {
                    a.data.set("ngd_curse_awake", true);
                    Bio.AddKey(a, "ngd_cu_bio");
                    if (NgdData.GetRank(a) >= 2) GuildSystem.Announce(string.Format(LM.Get("ngd_cu_ev"), a.getName()));
                    try { a.addStatusEffect("rage", 30f, true); } catch { }
                }
            }
            foreach (var c in cities) try { BlackMarketTick(c); } catch (Exception e) { NgdMod.LogOnce("black market: " + e.Message); }
        }

        public static bool HasBlackMarket(City c) => c != null && c.isAlive() && c.getPopulationPeople() >= 50 && GuildSystem.HasGuild(c);

        /// <summary>สินค้าตลาดมืด: "kind:id:price" คั่นด้วย ; (kind = rune / cursed / relic) · สุ่มใหม่ทุกปี</summary>
        public static List<(string kind, string id, int price)> Offers(City c)
        {
            c.data.get("ngd_bm", out string raw, "");
            var l = new List<(string, string, int)>();
            foreach (var e in raw.Split(';'))
            {
                var f = e.Split(':');
                if (f.Length == 3 && int.TryParse(f[2], out int p)) l.Add((f[0], f[1], p));
            }
            return l;
        }
        static void SaveOffers(City c, List<(string kind, string id, int price)> l) => c.data.set("ngd_bm", string.Join(";", l.Select(x => x.kind + ":" + x.id + ":" + x.price)));

        public static void Restock(City c)
        {
            var l = new List<(string, string, int)>();
            for (int i = 0; i < 2; i++) l.Add(("rune", RuneList[UnityEngine.Random.Range(0, RuneList.Length)].Id, 80 + UnityEngine.Random.Range(0, 60)));
            l.Add(("cursed", CursedItems[UnityEngine.Random.Range(0, CursedItems.Count)].Id, 250 + UnityEngine.Random.Range(0, 150)));
            var relic = Forge.NextRelic();
            if (relic != null && UnityEngine.Random.value < 0.4f) l.Add(("relic", relic, 600 + UnityEngine.Random.Range(0, 300)));
            SaveOffers(c, l);
            c.data.set("ngd_bm_m", WorldData.GetInt("jh_month"));
        }

        static void BlackMarketTick(City c)
        {
            if (!HasBlackMarket(c)) return;
            c.data.get("ngd_bm_m", out int m, -999);
            if (WorldData.GetInt("jh_month") - m >= 12) Restock(c);
            if (UnityEngine.Random.value > 0.08f) return;
            var buyer = Forge.Residents(c).Where(Progression.Official).OrderByDescending(NgdData.CombatPower).FirstOrDefault();
            if (buyer == null) return;
            var l = Offers(c);
            foreach (var o in l.ToList())
                if (buyer.data.money >= o.price && Buy(buyer, o.kind, o.id, c))
                {
                    buyer.data.money -= o.price;
                    l.Remove(o); SaveOffers(c, l);
                    break;
                }
        }

        /// <summary>มอบของจากตลาดมืดให้ฮีโร่ (ไม่หักเงิน)</summary>
        public static bool Buy(Actor a, string kind, string id, City c)
        {
            bool ok = kind == "rune" ? Socket(a, id) : kind == "relic" ? Arsenal.Give(a, id) : Gear.Equip(a, id);
            if (!ok) return false;
            string nm = kind == "rune" ? RuneName(id) : LM.Get("item_" + id);
            Bio.AddKey(a, "ngd_bm_bio", nm, c?.name ?? "-");
            if (kind != "rune") GuildSystem.Announce(string.Format(LM.Get("ngd_bm_ev"), a.getName(), nm, c?.name ?? "-"));
            return true;
        }

        // ================================================================ เลื่อนแรงค์ / ดรอปจากบอส
        /// <summary>แรงค์ B ขึ้นไป: ได้ชุดเผ่าตัวเองทีละชิ้น (30%) แทนชุดวัสดุ</summary>
        public static void OnRankUp(Actor a, int rank)
        {
            string race = a.asset?.id;
            if (rank < 3 || race == null || !Races.Contains(race) || UnityEngine.Random.value > 0.3f) return;
            var missing = Gear.Pieces.Where(p => !EquippedIds(a).Contains(RaceId(race, p))).ToList();
            if (missing.Count == 0) return;
            string piece = missing.Contains("weapon") && a.equipment?.weapon?.getItem()?.getAsset()?.id?.StartsWith("ngd_") == true
                ? missing.Where(p => p != "weapon").DefaultIfEmpty("weapon").First()   // ไม่ทับอาวุธเทพ/เซ็ตเทพ
                : missing[UnityEngine.Random.Range(0, missing.Count)];
            Gear.Equip(a, RaceId(race, piece));
        }

        /// <summary>บอสรอยแยก: 50% ได้รูน · 20% ได้ของต้องสาป</summary>
        public static void OnBossSlain(Actor killer)
        {
            if (killer == null || !killer.isAlive()) return;
            if (UnityEngine.Random.value < 0.5f && RuneSlots(killer) > 0) Socket(killer, RuneList[UnityEngine.Random.Range(0, RuneList.Length)].Id);
            if (UnityEngine.Random.value < 0.2f)
            {
                var c = CursedItems[UnityEngine.Random.Range(0, CursedItems.Count)];
                if (c.Group == null) Gear.Equip(killer, c.Id);   // ชิ้นเกราะต้องสาป (ไม่ทับอาวุธเทพที่เพิ่งได้)
            }
        }
    }

    /// <summary>รูนเพิ่มดาเมจ/สถานะตอนตีโดน (แยกจากธาตุชุด)</summary>
    [HarmonyPatch(typeof(Actor), "getHit")]
    public static class Patch_RuneHit
    {
        public static void Prefix(Actor __instance, ref float pDamage, BaseSimObject pAttacker)
        {
            try { if (pAttacker is Actor atk && atk != __instance) GearPlus.OnHit(atk, __instance, ref pDamage); }
            catch (Exception e) { NgdMod.LogOnce("rune hit: " + e.Message); }
        }
    }
}
