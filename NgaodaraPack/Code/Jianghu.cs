using System;
using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// ยุทธภพ (จอมยุทธ):
    ///   สำนัก 9 แห่ง (ธรรมะ 3 · เป็นกลาง 3 · อธรรม 3) ตั้งสำนักใหญ่ในเมือง รับศิษย์ทุกเผ่า
    ///   ตำแหน่ง: ศิษย์ใหม่ → ศิษย์ใน → ผู้อาวุโส → เจ้าสำนัก
    ///   พลังภายใน (ปี) สะสมทุกเดือน → เพิ่มพลังโจมตี/เลือด/มานา · ปิดด่านฝึกวิชาเร่งพลัง
    ///   คัมภีร์ยุทธ์ 22 เล่ม (สำนักละ 2 + ระดับตำนาน 4 มีเล่มเดียวในโลก) → สกิลใหม่ + ผลติดตัว
    ///   วิชาต้องห้าม → ธาตุไฟเข้าแทรก · ดวลธรรมะ-อธรรม · ประลองยุทธ์ทุก 5 ปี → ยอดฝีมืออันดับหนึ่งใต้หล้า · ฉายาจอมยุทธ
    /// </summary>
    public static class Jianghu
    {
        // ---------------------------------------------------------------- ข้อมูล
        public class Sect
        {
            public string Id, Th, En, Branch, Fx, Color; public int Align, Stat;
            public string[] Manuals;
        }

        public static readonly Sect[] Sects =
        {
            new Sect { Id = "cloud_sword", Th = "สำนักกระบี่เมฆา", En = "Cloud Sword Sect", Align = 1, Branch = "blade", Fx = "wind", Color = "#7ab0ff", Stat = 1, Manuals = new[] { "cloud_sword_art", "nine_heavens_sword" } },
            new Sect { Id = "vajra_fist", Th = "วัดหมัดวัชระ", En = "Vajra Fist Monastery", Align = 1, Branch = "martial", Fx = "holy", Color = "#f0a030", Stat = 2, Manuals = new[] { "vajra_palm", "golden_bell" } },
            new Sect { Id = "jade_spring", Th = "หุบเขาธารหยก", En = "Jade Spring Valley", Align = 1, Branch = "nature", Fx = "nature", Color = "#5ad0a0", Stat = 4, Manuals = new[] { "jade_needle", "spring_heart" } },
            new Sect { Id = "hidden_arrow", Th = "ตระกูลเกาทัณฑ์ซ่อนเงา", En = "Hidden Arrow Clan", Align = 0, Branch = "archery", Fx = "wind", Color = "#9ab04a", Stat = 1, Manuals = new[] { "shadow_arrow", "seven_star_volley" } },
            new Sect { Id = "thunder_palm", Th = "สำนักฝ่ามืออัสนี", En = "Thunder Palm Hall", Align = 0, Branch = "arcane", Fx = "thunder", Color = "#ffe04a", Stat = 3, Manuals = new[] { "thunder_palm", "heaven_thunder" } },
            new Sect { Id = "wanderer", Th = "สมาคมคนพเนจร", En = "Wanderers' Union", Align = 0, Branch = "command", Fx = "phys", Color = "#a07a4a", Stat = 5, Manuals = new[] { "wandering_staff", "drunken_fist" } },
            new Sect { Id = "venom_valley", Th = "หุบเขาพิษพันปี", En = "Thousand-Year Venom Valley", Align = -1, Branch = "shadow", Fx = "poison", Color = "#9aff4a", Stat = 3, Manuals = new[] { "venom_claw", "thousand_poison" } },
            new Sect { Id = "blood_moon", Th = "นิกายจันทร์โลหิต", En = "Blood Moon Sect", Align = -1, Branch = "beast", Fx = "blood", Color = "#e0283a", Stat = 0, Manuals = new[] { "blood_blade", "blood_devour" } },
            new Sect { Id = "shadow_hall", Th = "หอเงาสังหาร", En = "Shadow Assassin Hall", Align = -1, Branch = "shadow", Fx = "dark", Color = "#8a5ad0", Stat = 1, Manuals = new[] { "shadow_step", "soul_reaping" } },
        };

        public class Manual
        {
            public string Id, Th, En, Sect, Fx, TStatus, SStatus, PassKey; public int Tier;   // 1 พื้นฐาน · 2 วิชาลับ · 3 ตำนาน
            public Skills.Kind Kind; public float Mult, Radius, Range = 4f, Cd = 12f, TTime, STime, Heal, PassVal; public int Hits = 1; public bool Forbidden;
        }

        public static readonly Manual[] Manuals =
        {
            M("cloud_sword_art", "กระบี่เมฆาเริงระบำ", "Dancing Cloud Sword", "cloud_sword", 1, Skills.Kind.Multi, 1.2f, 0, "wind", hits: 4, pass: "speed", pv: 6),
            M("nine_heavens_sword", "กระบี่เก้าสวรรค์", "Nine Heavens Sword", "cloud_sword", 2, Skills.Kind.Aoe, 3.0f, 4f, "wind", range: 8, cd: 18, pass: "damage_pct", pv: 0.15f),
            M("vajra_palm", "ฝ่ามือวัชระ", "Vajra Palm", "vajra_fist", 1, Skills.Kind.Strike, 2.4f, 0, "holy", ts: "stunned", tt: 1.2f, pass: "health_pct", pv: 0.10f),
            M("golden_bell", "ระฆังทองคุ้มกาย", "Golden Bell Shield", "vajra_fist", 2, Skills.Kind.BuffSelf, 0, 0, "holy", cd: 25, ss: "invincible", st: 3f, pass: "armor", pv: 20),
            M("jade_needle", "เข็มหยกพิสุทธิ์", "Pure Jade Needles", "jade_spring", 1, Skills.Kind.Multi, 0.9f, 0, "nature", hits: 5, range: 10, ts: "slowness", tt: 2f, pass: "crit", pv: 0.06f),
            M("spring_heart", "ใจธารหยก", "Jade Spring Heart", "jade_spring", 2, Skills.Kind.Heal, 0, 7f, "nature", cd: 16, heal: 0.35f, pass: "health_pct", pv: 0.15f),
            M("shadow_arrow", "เกาทัณฑ์ซ่อนเงา", "Hidden Shadow Arrow", "hidden_arrow", 1, Skills.Kind.Strike, 2.6f, 0, "wind", range: 16, pass: "crit", pv: 0.08f),
            M("seven_star_volley", "เจ็ดดาวพุ่งไล่", "Seven Star Volley", "hidden_arrow", 2, Skills.Kind.Multi, 1.0f, 0, "star", hits: 7, range: 16, pass: "damage_pct", pv: 0.12f),
            M("thunder_palm", "ฝ่ามืออัสนี", "Thunder Palm", "thunder_palm", 1, Skills.Kind.Strike, 2.2f, 0, "thunder", ts: "stunned", tt: 0.8f, pass: "speed", pv: 4),
            M("heaven_thunder", "อัสนีเก้าชั้นฟ้า", "Ninefold Heaven Thunder", "thunder_palm", 2, Skills.Kind.Aoe, 3.2f, 4.5f, "thunder", range: 10, cd: 20, ts: "stunned", tt: 1.5f, pass: "damage_pct", pv: 0.15f),
            M("wandering_staff", "ไม้เท้าพเนจร", "Wanderer's Staff Art", "wanderer", 1, Skills.Kind.Around, 1.8f, 3f, "phys", ts: "slowness", tt: 2f, pass: "health_pct", pv: 0.08f),
            M("drunken_fist", "หมัดเมามาย", "Drunken Fist", "wanderer", 2, Skills.Kind.Multi, 1.3f, 0, "phys", hits: 5, ss: "dodge", st: 3f, pass: "crit", pv: 0.10f),
            M("venom_claw", "กรงเล็บพิษ", "Venom Claw", "venom_valley", 1, Skills.Kind.Strike, 2.0f, 0, "poison", ts: "poisoned", tt: 5f, pass: "damage_pct", pv: 0.08f),
            M("thousand_poison", "พันพิษสลายกระดูก", "Thousand Poisons Bone Melter", "venom_valley", 2, Skills.Kind.Aoe, 3.4f, 4f, "poison", range: 8, cd: 18, ts: "poisoned", tt: 8f, pass: "damage_pct", pv: 0.25f, forbidden: true),
            M("blood_blade", "ดาบจันทร์โลหิต", "Blood Moon Blade", "blood_moon", 1, Skills.Kind.Around, 2.2f, 3.5f, "blood", heal: 0.08f, pass: "damage_pct", pv: 0.10f),
            M("blood_devour", "วิชากลืนโลหิต", "Blood Devouring Art", "blood_moon", 2, Skills.Kind.Dash, 3.6f, 0, "blood", range: 8, cd: 15, heal: 0.25f, pass: "health_pct", pv: 0.25f, forbidden: true),
            M("shadow_step", "ก้าวเงาไร้รอย", "Traceless Shadow Step", "shadow_hall", 1, Skills.Kind.Dash, 2.4f, 0, "dark", range: 9, ss: "dodge", st: 2f, pass: "speed", pv: 8),
            M("soul_reaping", "สังหารไร้เสียง", "Silent Soul Reaping", "shadow_hall", 2, Skills.Kind.Strike, 4.5f, 0, "dark", cd: 20, ts: "stunned", tt: 1f, pass: "crit", pv: 0.15f),
            // ---- ตำนาน: เล่มเดียวในโลก ได้จากประลองยุทธ์/ถ้ำลับ ----
            M("heaven_earth_sutra", "คัมภีร์ฟ้าดิน", "Heaven and Earth Sutra", null, 3, Skills.Kind.Aoe, 4.0f, 5f, "holy", range: 10, cd: 22, pass: "health_pct", pv: 0.40f),
            M("void_sword", "กระบี่ไร้กระบวนท่า", "Formless Void Sword", null, 3, Skills.Kind.Multi, 1.8f, 0, "dark", hits: 6, range: 6, cd: 14, pass: "damage_pct", pv: 0.35f),
            M("sun_moon_sutra", "คัมภีร์สุริยันจันทรา", "Sun and Moon Sutra", null, 3, Skills.Kind.Aoe, 3.6f, 5f, "star", range: 10, cd: 20, heal: 0.15f, pass: "damage_pct", pv: 0.25f),
            M("star_shatter_fist", "หมัดทลายดารา", "Star-Shattering Fist", null, 3, Skills.Kind.Strike, 6.0f, 0, "star", cd: 18, ts: "stunned", tt: 2f, pass: "crit", pv: 0.20f),
        };

        static Manual M(string id, string th, string en, string sect, int tier, Skills.Kind k, float mult, float radius, string fx,
                        int hits = 1, float range = 4f, float cd = 12f, string ts = null, float tt = 0, string ss = null, float st = 0, float heal = 0,
                        string pass = null, float pv = 0, bool forbidden = false) =>
            new Manual { Id = id, Th = th, En = en, Sect = sect, Tier = tier, Kind = k, Mult = mult, Radius = radius, Fx = fx, Hits = hits, Range = range,
                Cd = cd, TStatus = ts, TTime = tt, SStatus = ss, STime = st, Heal = heal, PassKey = pass, PassVal = pv, Forbidden = forbidden };

        public static Sect GetSectDef(string id) => Sects.FirstOrDefault(s => s.Id == id);
        public static Manual GetManual(string id) => Manuals.FirstOrDefault(m => m.Id == id);
        static bool Th => SkillTree.Thai;
        public static string SectName(string id) { var s = GetSectDef(id); return s == null ? LM.Get("ngd_jh_no_sect") : Th ? s.Th : s.En; }
        public static string ManualName(string id) { var m = GetManual(id); return m == null ? id : Th ? m.Th : m.En; }
        public static string AlignName(int al) => LM.Get(al > 0 ? "ngd_jh_righteous" : al < 0 ? "ngd_jh_unorthodox" : "ngd_jh_neutral");
        public static string AlignColor(int al) => al > 0 ? "#ffe08a" : al < 0 ? "#ff6a7a" : "#9ad0c0";

        // ---------------------------------------------------------------- ข้อมูลตัวละคร
        public static string GetSect(Actor a) { a.data.get("ngd_sect", out string v, ""); return v; }
        public static void SetSect(Actor a, string id) { a.data.set("ngd_sect", id ?? ""); a.data.set("ngd_loadout_dirty", true); a.setStatsDirty(); }
        public static int Qi(Actor a) { a.data.get("ngd_qi", out int v, 0); return v; }
        public static void SetQi(Actor a, int v) { a.data.set("ngd_qi", Math.Max(0, Math.Min(QiMax, v))); a.setStatsDirty(); }
        public static void AddQi(Actor a, int v) => SetQi(a, Qi(a) + v);
        public const int QiMax = 9999;
        public static bool Deposed(Actor a) { a.data.get("ngd_deposed", out int v, 0); return v > 0; }
        public static bool Secluded(Actor a) { a.data.get("ngd_seclude", out int v, 0); return v > 0; }

        public static List<string> Known(Actor a)
        {
            a.data.get("ngd_manuals", out string s, "");
            return string.IsNullOrEmpty(s) ? new List<string>() : s.Split(',').Where(x => x.Length > 0).ToList();
        }
        public static bool Knows(Actor a, string id) => Known(a).Contains(id);
        public static bool Learn(Actor a, string id)
        {
            if (GetManual(id) == null || Knows(a, id)) return false;
            var l = Known(a); l.Add(id); a.data.set("ngd_manuals", string.Join(",", l));
            a.data.set("ngd_loadout_dirty", true); a.setStatsDirty();
            return true;
        }
        public static void Forget(Actor a, string id)
        {
            var l = Known(a); if (!l.Remove(id)) return;
            a.data.set("ngd_manuals", string.Join(",", l)); a.data.set("ngd_loadout_dirty", true); a.setStatsDirty();
        }

        /// <summary>ตำแหน่งในสำนัก: 0 ศิษย์ใหม่ · 1 ศิษย์ใน · 2 ผู้อาวุโส · 3 เจ้าสำนัก</summary>
        public static int Position(Actor a)
        {
            string s = GetSect(a);
            if (s == "") return -1;
            if (WorldData.GetString("sect_leader_" + s) == a.getID().ToString()) return 3;
            int r = NgdData.GetRank(a), q = Qi(a);
            if (r >= 4 || q >= 120) return 2;
            if (r >= 2 || q >= 30) return 1;
            return 0;
        }
        public static string PositionName(Actor a) { int p = Position(a); return p < 0 ? "" : LM.Get("ngd_jh_pos_" + p); }

        // ---- ฉายาจอมยุทธ: "สาย|คำท้าย" แปลตามภาษาตอนแสดง ----
        static readonly Dictionary<string, (string th, string en)> TitlePre = new Dictionary<string, (string, string)>
        {
            { "blade", ("กระบี่", "Sword") }, { "martial", ("หมัด", "Fist") }, { "archery", ("เกาทัณฑ์", "Arrow") }, { "arcane", ("ฝ่ามือ", "Palm") },
            { "holy", ("ประทีป", "Lantern") }, { "shadow", ("เงา", "Shadow") }, { "nature", ("หยก", "Jade") }, { "command", ("ทวน", "Spear") }, { "beast", ("พยัคฆ์", "Tiger") },
        };
        static readonly (string th, string en)[] TitleGood = { ("ไร้เงา", "Shadowless"), ("พิฆาตมาร", "Demonbane"), ("เมฆาคลั่ง", "Raging Cloud"), ("สะท้านปฐพี", "Earthshaker"),
            ("พันลี้", "of a Thousand Li"), ("ไร้เทียมทาน", "Peerless"), ("จันทร์เสี้ยว", "Crescent"), ("เทวะ", "Divine"), ("ทะลวงฟ้า", "Skypiercer"), ("หิมะร่วง", "Falling Snow") };
        static readonly (string th, string en)[] TitleEvil = { ("อสูร", "Demonic"), ("โลหิต", "Bloody"), ("ไร้ใจ", "Heartless"), ("พันศพ", "of a Thousand Corpses"), ("มรณะ", "Death"), ("ยมโลก", "Underworld") };

        public static string JTitle(Actor a)
        {
            a.data.get("ngd_jh_title", out string t, "");
            if (string.IsNullOrEmpty(t)) return "";
            if (t == "champion") return LM.Get("ngd_jh_champion_title");
            var p = t.Split('|');
            if (p.Length != 3 || !TitlePre.TryGetValue(p[0], out var pre)) return "";
            int i = int.TryParse(p[2], out var k) ? k : 0;
            var list = p[1] == "e" ? TitleEvil : TitleGood;
            var suf = list[Mathf.Abs(i) % list.Length];
            return Th ? pre.th + suf.th : pre.en + " " + suf.en;
        }
        public static void GiveTitle(Actor a, bool force = false)
        {
            a.data.get("ngd_jh_title", out string t, "");
            if (!string.IsNullOrEmpty(t) && !force) return;
            var s = GetSectDef(GetSect(a));
            string br = s?.Branch ?? (SkillTree.ClassBranches.TryGetValue(NgdData.GetClass(a) ?? "", out var bs) && bs.Length > 0 ? bs[0] : "blade");
            bool evil = (s != null && s.Align < 0) || Cult.IsCultist(a);
            a.data.set("ngd_jh_title", br + "|" + (evil ? "e" : "g") + "|" + UnityEngine.Random.Range(0, 100));
        }
        public static string DisplayName(Actor a)
        {
            string t = JTitle(a);
            return string.IsNullOrEmpty(t) ? a.getName() : "<color=#ffd76a>" + t + "</color> " + a.getName();
        }

        // ---------------------------------------------------------------- สกิลจากคัมภีร์
        static readonly Dictionary<string, Skills.Skill> _skills = new Dictionary<string, Skills.Skill>();
        public static Skills.Skill SkillOf(Manual m)
        {
            if (_skills.TryGetValue(m.Id, out var s)) return s;
            s = new Skills.Skill
            {
                Id = "man_" + m.Id, Cls = "manual", Source = SkillTree.Source.Manual, NameTh = m.Th, NameEn = m.En, Kind = m.Kind,
                Mult = m.Mult, Radius = m.Radius, Range = m.Range, Cooldown = m.Cd, Cast = m.Tier >= 3 ? 0.5f : 0.2f, Hits = m.Hits, Fx = m.Fx,
                TStatus = m.TStatus, TTime = m.TTime, SStatus = m.SStatus, STime = m.STime, HealPct = m.Heal, Mana = 8 + m.Tier * 8,
                Stat = GetSectDef(m.Sect)?.Stat ?? 0, Coef = 1.5f + m.Tier * 0.5f, Tier = m.Tier,
            };
            _skills[m.Id] = s;
            SkillTree.ById[s.Id] = s;
            return s;
        }
        public static IEnumerable<Skills.Skill> SkillsOf(Actor a)
        {
            foreach (var id in Known(a)) { var m = GetManual(id); if (m != null) yield return SkillOf(m); }
        }
        public static void Build() { foreach (var m in Manuals) SkillOf(m); }

        // ---------------------------------------------------------------- ผลต่อค่าสถานะ (เรียกจาก updateStats)
        public static void Apply(Actor a, BaseStats s)
        {
            int q = Qi(a);
            if (q > 0)
            {
                float m = 1f + Math.Min(q, 1000) * 0.002f + Math.Max(0, Math.Min(q, QiMax) - 1000) * 0.0005f;   // 1,000 ปี = ×3 · หลังจากนั้นเพิ่มช้าลง
                s["damage"] *= m; s["health"] *= m;
                s["mana"] += q * 2;
                s["lifespan"] += Math.Min(q, 3000) / 10f;   // ลมปราณยืดอายุ
            }
            var sect = GetSectDef(GetSect(a));
            if (sect != null)
            {
                int pos = Position(a);
                s["damage"] *= 1f + 0.03f * (pos + 1);
                s["armor"] += 2 * (pos + 1);
            }
            foreach (var id in Known(a))
            {
                var mm = GetManual(id); if (mm == null || mm.PassKey == null) continue;
                switch (mm.PassKey)
                {
                    case "damage_pct": s["damage"] *= 1f + mm.PassVal; break;
                    case "health_pct": s["health"] *= 1f + mm.PassVal; break;
                    case "crit": s["critical_chance"] += mm.PassVal; break;
                    case "speed": s["speed"] += mm.PassVal; break;
                    case "armor": s["armor"] += mm.PassVal; break;
                }
            }
        }

        // ---------------------------------------------------------------- บันทึกเหตุการณ์ยุทธภพ
        public static List<string> Log()
        {
            var raw = WorldData.GetString("jh_log");
            return string.IsNullOrEmpty(raw) ? new List<string>() : raw.Split('\n').Where(x => x.Length > 0).ToList();
        }
        public static void Event(string text, Actor who = null, bool announce = false)
        {
            var l = Log();
            string line = "[" + LM.Get("ngd_year") + " " + Eras.WorldYear() + "] " + text;
            l.Insert(0, line + (who != null ? "¤a" + who.getID() : ""));
            if (l.Count > 40) l.RemoveRange(40, l.Count - 40);
            WorldData.SetString("jh_log", string.Join("\n", l));
            try { Legends.Record(text, who); } catch { }
            if (announce) GuildSystem.Announce(text);
        }

        // ---------------------------------------------------------------- สำนักใหญ่ / สมาชิก
        public static City HQ(string sect)
        {
            var id = WorldData.GetString("sect_hq_" + sect);
            if (long.TryParse(id, out long cid)) { try { var c = World.world.cities.get(cid); if (c != null && c.isAlive()) return c; } catch { } }
            return null;
        }

        // ---- แผนที่ เมือง → สำนักใหญ่ (อ่านจากเธรดวาดภาพได้ปลอดภัย) ----
        static readonly Dictionary<long, string> _hqByCity = new Dictionary<long, string>();
        public static void RefreshHQMap()
        {
            var m = new Dictionary<long, string>();
            foreach (var s in Sects) { var c = HQ(s.Id); if (c != null && !m.ContainsKey(c.getID())) m[c.getID()] = s.Id; }
            lock (_hqByCity) { _hqByCity.Clear(); foreach (var kv in m) _hqByCity[kv.Key] = kv.Value; }
        }
        public static string HQSectOf(long cityId) { lock (_hqByCity) return _hqByCity.TryGetValue(cityId, out var s) ? s : null; }

        public static List<Actor> Members(string sect) =>
            World.world.units.Where(u => u != null && u.isAlive() && GetSect(u) == sect).ToList();

        public static List<Actor> MartialArtists() =>
            World.world.units.Where(u => u != null && u.isAlive() && (GetSect(u) != "" || Qi(u) >= 10 || Known(u).Count > 0)).ToList();

        static void EnsureHQ(List<City> cities)
        {
            var used = new HashSet<long>();
            foreach (var s in Sects) { var h = HQ(s.Id); if (h != null) used.Add(h.getID()); }
            var big = cities.Where(c => c.getPopulationPeople() >= 15 && Eras.CityEra(c) >= Eras.Bronze && !used.Contains(c.getID()))
                            .OrderByDescending(c => c.getPopulationPeople()).ToList();
            foreach (var s in Sects)
            {
                if (HQ(s.Id) != null || big.Count == 0) continue;
                var c = big[UnityEngine.Random.Range(0, Math.Min(big.Count, 6))];
                big.Remove(c);
                WorldData.SetString("sect_hq_" + s.Id, c.getID().ToString());
                Event(string.Format(LM.Get("ngd_jh_ev_found"), SectName(s.Id), c.name));
            }
        }

        static Sect PickSectFor(Actor a, List<City> cities)
        {
            var city = a.getCity();
            var cls = NgdData.GetClass(a) ?? "";
            var mine = SkillTree.ClassBranches.TryGetValue(cls, out var bs) ? bs : new string[0];
            bool evil = Cult.IsCultist(a);
            float best = -1; Sect pick = null;
            foreach (var s in Sects)
            {
                var hq = HQ(s.Id); if (hq == null) continue;
                float w = 1f + UnityEngine.Random.value;
                if (mine.Contains(s.Branch)) w += 2f;
                if (evil) w += s.Align < 0 ? 3f : -1f; else if (s.Align < 0) w -= 0.6f;
                if (hq == city) w += 2.5f;
                if (hq.kingdom == city?.kingdom) w += 1f;
                if (w > best) { best = w; pick = s; }
            }
            return pick;
        }

        public static void Join(Actor a, Sect s, bool announce = false)
        {
            SetSect(a, s.Id);
            Bio.AddKey(a, "ngd_jh_ev_join", a.getName(), SectName(s.Id));
            Learn(a, s.Manuals[0]);
            if (announce || NgdData.GetRank(a) >= 3)
                Event(string.Format(LM.Get("ngd_jh_ev_join"), a.getName(), SectName(s.Id)), a);
        }

        public static void Leave(Actor a)
        {
            string s = GetSect(a);
            if (s == "") return;
            SetSect(a, "");
            if (WorldData.GetString("sect_leader_" + s) == a.getID().ToString()) WorldData.SetString("sect_leader_" + s, "");
        }

        // ---------------------------------------------------------------- รายเดือน
        public static int Months;
        public static void MonthlyTick(List<City> cities)
        {
            Months++;
            EnsureHQ(cities);
            RefreshHQMap();
            var all = World.world.units.Where(u => u != null && u.isAlive() && u.asset != null && u.asset.can_be_inspected).ToList();
            var bySect = new Dictionary<string, List<Actor>>();
            foreach (var s in Sects) bySect[s.Id] = new List<Actor>();
            foreach (var a in all)
            {
                string sid = GetSect(a);
                if (sid != "" && bySect.ContainsKey(sid)) bySect[sid].Add(a);
            }

            // 1) รับศิษย์: นักผจญภัยที่ยังไม่มีสำนัก
            int recruited = 0;
            foreach (var a in all)
            {
                if (recruited > 25) break;
                if (GetSect(a) != "" || NgdData.GetRank(a) < 0 || a.getAge() < 14 || a.getCity() == null) continue;
                if (UnityEngine.Random.value > 0.04f) continue;
                var s = PickSectFor(a, cities); if (s == null) continue;
                Join(a, s); bySect[s.Id].Add(a); recruited++;
            }

            // 2) เจ้าสำนัก + วิชาตามตำแหน่ง + พลังภายใน
            foreach (var s in Sects)
            {
                var mem = bySect[s.Id];
                if (mem.Count == 0) continue;
                // เจ้าสำนักที่ถูกปลดเพราะแพ้สงครามหมดสิทธิ์ 2 ปี (ไม่งั้นได้คืนเดือนถัดไปและประกาศซ้ำ)
                var lead = (mem.Any(m => !Deposed(m)) ? mem.Where(m => !Deposed(m)) : mem).OrderByDescending(NgdData.CombatPower).First();
                string old = WorldData.GetString("sect_leader_" + s.Id);
                // เจ้าสำนักเดิมยังอยู่: ผู้ท้าชิงต้องแรงกว่าเกิน 25% ถึงจะแย่งตำแหน่ง (กันสลับไปมาทุกเดือน)
                var cur = long.TryParse(old, out long oid) ? mem.FirstOrDefault(m => m.getID() == oid) : null;
                if (cur != null && NgdData.CombatPower(lead) < NgdData.CombatPower(cur) * 1.25f) lead = cur;
                if (old != lead.getID().ToString())
                {
                    WorldData.SetString("sect_leader_" + s.Id, lead.getID().ToString());
                    GiveTitle(lead);
                    Learn(lead, s.Manuals[1]);
                    Event(string.Format(LM.Get("ngd_jh_ev_leader"), DisplayName(lead), SectName(s.Id)), lead, true);
                }
                foreach (var a in mem)
                {
                    a.data.get("ngd_deposed", out int dp, 0); if (dp > 0) a.data.set("ngd_deposed", dp - 1);
                    int pos = Position(a);
                    bool atHQ = a.getCity() != null && a.getCity() == HQ(s.Id);
                    bool secl = Secluded(a);   // บาลานซ์ (sim3): ~1–4 ปีต่อปีจริง · เก็บตัวฝึกได้ไวกว่ามาก
                    int gain = 1 + (pos >= 1 ? 1 : 0) + (pos >= 3 ? 1 : 0) + (atHQ ? 1 : 0) + (secl ? 2 : 0);
                    if (atHQ && NgdData.GetRank(a) >= 0) Progression.AddExp(a, 2 + pos);   // ฝึกที่หอสำนัก
                    if (UnityEngine.Random.value < (secl ? 0.5f : 1f / 6f)) AddQi(a, gain);
                    if (pos >= 1 && !Knows(a, s.Manuals[1]) && UnityEngine.Random.value < 0.08f)
                    {
                        Learn(a, s.Manuals[1]);
                        if (NgdData.GetRank(a) >= 3) Event(string.Format(LM.Get("ngd_jh_ev_secret"), DisplayName(a), ManualName(s.Manuals[1])), a);
                    }
                    if (pos >= 2) GiveTitle(a);
                }
            }

            // 3) ปิดด่าน: นับถอยหลัง · ออกด่านได้พลังก้อนใหญ่
            foreach (var a in all)
            {
                a.data.get("ngd_seclude", out int left, 0);
                if (left <= 0) continue;
                left--; a.data.set("ngd_seclude", left);
                if (left == 0)
                {
                    int bonus = 10 + UnityEngine.Random.Range(0, 20);
                    AddQi(a, bonus); Progression.AddExp(a, Progression.ExpToNext(a) / 2);
                    if (NgdData.GetRank(a) >= 2) Event(string.Format(LM.Get("ngd_jh_ev_seclude_out"), DisplayName(a), bonus), a);
                }
            }

            // 4) ธาตุไฟเข้าแทรก (ผู้ฝึกวิชาต้องห้าม)
            foreach (var a in all)
            {
                if (!Known(a).Any(id => GetManual(id)?.Forbidden == true)) continue;
                if (UnityEngine.Random.value > 0.015f) continue;
                Deviation(a);
            }

            // 5) ดวล ธรรมะ vs อธรรม
            if (UnityEngine.Random.value < 0.25f) TryDuel();

            // 6) ถ้ำลับ: พบคัมภีร์ตำนานที่ยังไม่มีเจ้าของ (หายากมาก)
            if (UnityEngine.Random.value < 0.01f)
            {
                var free = FreeLegendary();
                var lucky = all.Where(u => NgdData.GetRank(u) >= 2).OrderBy(_ => UnityEngine.Random.value).FirstOrDefault();
                if (free != null && lucky != null) { Learn(lucky, free); GiveTitle(lucky); Event(string.Format(LM.Get("ngd_jh_ev_cave"), DisplayName(lucky), ManualName(free)), lucky, true); }
            }

            // 7) ประลองยุทธ์ทุก 5 ปี
            int m = WorldData.GetInt("jh_month") + 1;
            WorldData.SetInt("jh_month", m);
            if (m % 60 == 0) Tournament();
            try { SectWars.MonthlyTick(); } catch (Exception e) { NgdMod.LogOnce("sect wars: " + e.Message); }
            try { Mentor.MonthlyTick(); } catch (Exception e) { NgdMod.LogOnce("mentor: " + e.Message); }
        }

        public static void Deviation(Actor a)
        {
            int lost = Math.Max(1, Qi(a) / 5);
            AddQi(a, -lost);
            if (a.getHealth() > 1) a.setHealth(Math.Max(1, a.getMaxHealth() / 4), true);
            try { a.addStatusEffect("stunned", 3f, true); } catch { }
            try { Fx.Impact(a, "blood", 1.6f); } catch { }
            Event(string.Format(LM.Get("ngd_jh_ev_deviation"), DisplayName(a), lost), a, NgdData.GetRank(a) >= 3);
        }

        public static string FreeLegendary()
        {
            var owned = new HashSet<string>();
            foreach (var u in World.world.units) if (u != null && u.isAlive()) foreach (var id in Known(u)) owned.Add(id);
            var free = Manuals.Where(x => x.Tier == 3 && !owned.Contains(x.Id)).ToList();
            return free.Count == 0 ? null : free[UnityEngine.Random.Range(0, free.Count)].Id;
        }

        /// <summary>โอกาสชนะ: พลังรวม (รากที่สอง ให้คนอ่อนกว่ามีลุ้น) + พลังภายใน + ดวง</summary>
        static double Power(Actor a) => Math.Sqrt(Math.Max(1, NgdData.CombatPower(a))) * (1 + Qi(a) * 0.002) * (0.75 + UnityEngine.Random.value * 0.5);

        public static Actor Duel(Actor x, Actor y, bool record = true)
        {
            var win = Power(x) >= Power(y) ? x : y;
            var lose = win == x ? y : x;
            lose.setHealth(Math.Max(1, (int)(lose.getHealth() * 0.4f)), true);
            AddQi(lose, -Math.Max(0, Qi(lose) / 20));
            AddQi(win, 3);
            win.data.renown += 5;
            try { SectWars.OnDuel(win, lose); } catch { }
            try { Fx.Slash(win, lose, "phys", 0); Fx.Impact(lose, "phys", 1.2f); } catch { }
            if (record) Event(string.Format(LM.Get("ngd_jh_ev_duel"), DisplayName(win), SectName(GetSect(win)), DisplayName(lose), SectName(GetSect(lose))), win,
                              NgdData.GetRank(win) >= 4);
            return win;
        }

        static void TryDuel()
        {
            // คนที่เพิ่งดวลไปพัก 6 เดือน (กันยอดฝีมือคนเดิมโผล่ในข่าวทุกเดือน)
            int now = WorldData.GetInt("jh_month");
            bool Rested(Actor u) { u.data.get("ngd_duel_m", out int m, -99); return now - m >= 6; }
            var good = World.world.units.Where(u => u != null && u.isAlive() && NgdData.GetRank(u) >= 2 && GetSectDef(GetSect(u))?.Align > 0 && Rested(u)).ToList();
            var bad = World.world.units.Where(u => u != null && u.isAlive() && NgdData.GetRank(u) >= 2 && GetSectDef(GetSect(u))?.Align < 0 && Rested(u)).ToList();
            if (good.Count == 0 || bad.Count == 0) return;
            var x = good[UnityEngine.Random.Range(0, good.Count)]; var y = bad[UnityEngine.Random.Range(0, bad.Count)];
            x.data.set("ngd_duel_m", now); y.data.set("ngd_duel_m", now);
            Duel(x, y);
        }

        // ---------------------------------------------------------------- ประลองยุทธ์
        public static List<string> LastBracket = new List<string>();
        public static Actor Tournament(bool force = false)
        {
            var pool = MartialArtists().Where(u => NgdData.GetRank(u) >= 1).OrderByDescending(NgdData.CombatPower).Take(8).ToList();
            if (pool.Count < 2 && !force) return null;
            if (pool.Count < 2) return null;
            var host = Sects.Select(s => HQ(s.Id)).Where(c => c != null).OrderBy(_ => UnityEngine.Random.value).FirstOrDefault();
            Event(string.Format(LM.Get("ngd_jh_ev_tourney_open"), host != null ? host.name : "-", pool.Count), null, true);
            LastBracket.Clear();
            var round = pool.OrderBy(_ => UnityEngine.Random.value).ToList();
            while (round.Count > 1)
            {
                var next = new List<Actor>();
                for (int i = 0; i + 1 < round.Count; i += 2)
                {
                    var w = Duel(round[i], round[i + 1], false);
                    LastBracket.Add(round[i].getName() + " vs " + round[i + 1].getName() + " → " + w.getName());
                    next.Add(w);
                }
                if (round.Count % 2 == 1) next.Add(round[round.Count - 1]);
                round = next;
            }
            var champ = round[0];
            champ.data.set("ngd_jh_title", "champion");
            WorldData.SetString("jh_champion", champ.getID().ToString());
            AddQi(champ, 30); champ.data.renown += 50;
            champ.restoreHealth(champ.getMaxHealth());
            var prize = FreeLegendary();
            if (prize != null) Learn(champ, prize);
            try { Fx.Ultimate(champ, "star"); } catch { }
            Event(string.Format(LM.Get("ngd_jh_ev_champion"), champ.getName(), SectName(GetSect(champ)), prize != null ? ManualName(prize) : "-"), champ, true);
            return champ;
        }

        public static Actor Champion()
        {
            if (!long.TryParse(WorldData.GetString("jh_champion"), out long id)) return null;
            try { var a = World.world.units.get(id); return a != null && a.isAlive() ? a : null; } catch { return null; }
        }
    }
}

namespace NgaodaraPack
{
    /// <summary>ตราสำนักลอยเหนือเมืองที่เป็นสำนักใหญ่ (มองเห็นตอนซูมออก)</summary>
    public class SectMarkers : UnityEngine.MonoBehaviour
    {
        public static bool Enabled = true;
        readonly System.Collections.Generic.List<UnityEngine.SpriteRenderer> _pool = new System.Collections.Generic.List<UnityEngine.SpriteRenderer>();
        float _scan;
        UnityEngine.Sprite _war;
        readonly System.Collections.Generic.List<(City c, UnityEngine.Sprite s)> _hq = new System.Collections.Generic.List<(City, UnityEngine.Sprite)>();

        void LateUpdate()
        {
            try
            {
                var cam = World.world != null ? World.world.camera : null;
                if (!Enabled || cam == null || cam.orthographicSize < 25f) { Hide(0); return; }
                _scan -= UnityEngine.Time.unscaledDeltaTime;
                if (_scan <= 0)
                {
                    _scan = 2f; _hq.Clear();
                    if (_war == null) { _war = EditorTabs.Icon("war_marker"); if (_war != null && _war.texture != null) _war.texture.filterMode = UnityEngine.FilterMode.Point; }
                    foreach (var s in Jianghu.Sects)
                    {
                        var c = Jianghu.HQ(s.Id); if (c == null) continue;
                        var sp = EditorTabs.Icon("sect_" + s.Id);
                        if (sp != null && sp.texture != null) sp.texture.filterMode = UnityEngine.FilterMode.Point;
                        if (sp != null) _hq.Add((c, sp));
                    }
                }
                int n = 0;
                foreach (var (c, sp) in _hq)
                {
                    if (c == null || !c.isAlive()) continue;
                    var t = c.getTile(false); if (t == null) continue;
                    while (_pool.Count <= n)
                    {
                        var go = new UnityEngine.GameObject("ngd_sect_marker"); go.transform.SetParent(transform, false);
                        var r = go.AddComponent<UnityEngine.SpriteRenderer>(); r.sortingOrder = 31900;
                        int id = UnityEngine.SortingLayer.NameToID("EffectsTop"); if (UnityEngine.SortingLayer.IsValid(id)) r.sortingLayerID = id;
                        _pool.Add(r);
                    }
                    var sr = _pool[n++];
                    sr.sprite = sp;
                    float size = UnityEngine.Mathf.Clamp(cam.orthographicSize * 0.06f, 1.5f, 9f);
                    float sc = size / UnityEngine.Mathf.Max(0.01f, sp.bounds.size.x);
                    sr.transform.localScale = new UnityEngine.Vector3(sc, sc, 1f);
                    sr.transform.position = new UnityEngine.Vector3(t.posV3.x + size * 0.9f, t.posV3.y + size * 1.2f, 0f);
                    sr.color = new UnityEngine.Color(1f, 1f, 1f, 0.92f);
                    if (!sr.gameObject.activeSelf) sr.gameObject.SetActive(true);
                    // ศึกที่สำนักใหญ่: ดาบไขว้ข้างตรา
                    string sid = Jianghu.HQSectOf(c.getID());
                    if (sid != null && SectWars.AtWar(sid) && _war != null)
                    {
                        while (_pool.Count <= n)
                        {
                            var go2 = new UnityEngine.GameObject("ngd_sect_marker"); go2.transform.SetParent(transform, false);
                            var r2 = go2.AddComponent<UnityEngine.SpriteRenderer>(); r2.sortingOrder = 31901;
                            int id2 = UnityEngine.SortingLayer.NameToID("EffectsTop"); if (UnityEngine.SortingLayer.IsValid(id2)) r2.sortingLayerID = id2;
                            _pool.Add(r2);
                        }
                        var wr = _pool[n++];
                        wr.sprite = _war;
                        float ws = size * 0.7f / UnityEngine.Mathf.Max(0.01f, _war.bounds.size.x);
                        wr.transform.localScale = new UnityEngine.Vector3(ws, ws, 1f);
                        wr.transform.position = new UnityEngine.Vector3(t.posV3.x + size * 1.7f, t.posV3.y + size * 1.6f, 0f);
                        wr.color = UnityEngine.Color.white;
                        if (!wr.gameObject.activeSelf) wr.gameObject.SetActive(true);
                    }
                }
                Hide(n);
            }
            catch (System.Exception e) { NgdMod.LogOnce("sect markers: " + e.Message); Enabled = false; }
        }

        void Hide(int from) { for (int i = from; i < _pool.Count; i++) if (_pool[i].gameObject.activeSelf) _pool[i].gameObject.SetActive(false); }
    }
}
