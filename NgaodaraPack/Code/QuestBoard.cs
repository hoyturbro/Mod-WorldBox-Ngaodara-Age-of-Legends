using System;
using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using NeoModLoader.General.UI.Prefabs;
using UnityEngine;
using UnityEngine.UI;

namespace NgaodaraPack
{
    /// <summary>
    /// กระดานภารกิจกิลด์ (ต่อยอดระบบล่ามอนเดิม):
    ///   ภารกิจ 7 แบบ: ล่ามอน (สด จากระบบกิลด์เดิม) · ค่าหัว · คุ้มกันคาราวาน · เก็บวัตถุดิบ · สำรวจถ้ำ · ปราบโจร · ปิดรอยแยก
    ///   ทุกเดือน: กิลด์ประกาศงาน → นักผจญภัยแรงค์ถึงรวมทีมรับงาน → ใช้เวลาหลายเดือน → ผลตามฝีมือ vs ความยาก
    ///   สำเร็จ: ทองจากคลังเมือง + EXP + ชื่อเสียงกิลด์ (+ของพิเศษตามประเภท) · ล้มเหลว: บาดเจ็บ
    /// เก็บในข้อมูลเมือง "ngd_qboard" (อยู่ในเซฟ)
    /// </summary>
    public static class QuestBoard
    {
        public static readonly string[] Types = { "bounty", "escort", "gather", "explore", "bandit", "rift" };

        public class Q
        {
            public string Type, Target, Status = "open", Note = "";   // open · taken · done · fail
            public int Rank, Reward, Exp, Months, Left, Year, Danger;
            public List<long> Party = new List<long>();
        }

        // ---------------------------------------------------------------- เก็บ/อ่าน
        public static List<Q> Load(City c)
        {
            c.data.get("ngd_qboard", out string raw, "");
            var l = new List<Q>();
            if (string.IsNullOrEmpty(raw)) return l;
            foreach (var line in raw.Split('\n'))
            {
                var f = line.Split('|');
                if (f.Length < 11) continue;
                try
                {
                    l.Add(new Q
                    {
                        Type = f[0], Rank = int.Parse(f[1]), Reward = int.Parse(f[2]), Exp = int.Parse(f[3]), Months = int.Parse(f[4]), Left = int.Parse(f[5]),
                        Status = f[6], Party = f[7].Split(';').Where(x => x.Length > 0).Select(long.Parse).ToList(), Year = int.Parse(f[8]), Danger = int.Parse(f[9]),
                        Target = f[10], Note = f.Length > 11 ? f[11] : ""
                    });
                }
                catch { }
            }
            return l;
        }

        public static void Save(City c, List<Q> l)
        {
            var keep = l.Where(q => q.Status == "open" || q.Status == "taken").Concat(l.Where(q => q.Status == "done" || q.Status == "fail").Reverse().Take(5).Reverse()).ToList();
            c.data.set("ngd_qboard", string.Join("\n", keep.Select(q => string.Join("|", q.Type, q.Rank, q.Reward, q.Exp, q.Months, q.Left, q.Status,
                string.Join(";", q.Party), q.Year, q.Danger, (q.Target ?? "").Replace("|", " ").Replace("\n", " "), (q.Note ?? "").Replace("|", " ").Replace("\n", " ")))));
        }

        // ---------------------------------------------------------------- สร้างงาน
        static readonly string[] Caves = { "ถ้ำมังกรหลับ", "ถ้ำคริสตัล", "ถ้ำหมอกดำ", "ถ้ำค้างคาว", "เหมืองร้าง", "สุสานโบราณ" };
        static readonly string[] CavesEn = { "Sleeping Dragon Cave", "Crystal Cave", "Black Fog Cave", "Bat Cave", "Abandoned Mine", "Ancient Tomb" };

        public static Q Post(City c, string type = null, int rank = -1)
        {
            type = type ?? Types[UnityEngine.Random.Range(0, Types.Length)];
            if (rank < 0)
            {
                var adv = Forge.Residents(c).Where(a => NgdData.GetRank(a) >= 0).Select(NgdData.GetRank).ToList();
                int baseR = adv.Count > 0 ? (int)adv.Average() : 0;
                rank = Mathf.Clamp(baseR + UnityEngine.Random.Range(-1, 2), 0, 7);
            }
            float mul = type == "explore" ? 1.6f : type == "rift" ? 1.8f : type == "bounty" ? 1.4f : type == "escort" ? 1.2f : type == "gather" ? 0.6f : 1f;
            var q = new Q
            {
                Type = type, Rank = rank, Months = type == "gather" ? 1 : type == "escort" ? UnityEngine.Random.Range(2, 4) : UnityEngine.Random.Range(1, 4),
                Reward = (int)((15 + 25 * (rank + 1) * (rank + 1)) * mul), Exp = (int)((40 + rank * 60) * mul),
                Danger = rank * 12 + UnityEngine.Random.Range(0, 12), Year = Eras.WorldYear(), Target = MakeTarget(c, type),
            };
            q.Left = q.Months;
            var l = Load(c); l.Add(q); Save(c, l);
            return q;
        }

        static string MakeTarget(City c, string type)
        {
            bool th = SkillTree.Thai;
            switch (type)
            {
                case "escort":
                    var other = World.world.cities.Where(x => x != null && x.isAlive() && x != c).OrderBy(_ => UnityEngine.Random.value).FirstOrDefault();
                    return other != null ? other.name : "-";
                case "explore": int i = UnityEngine.Random.Range(0, Caves.Length); return th ? Caves[i] : CavesEn[i];
                case "bounty": case "bandit":
                    try { return NameGenerator.getName("human_name"); } catch { return "?"; }
            }
            return "";
        }

        // ---------------------------------------------------------------- รายเดือน
        public static int Resolved;
        public static void MonthlyTick(List<City> cities)
        {
            foreach (var c in cities)
            {
                if (!GuildSystem.HasGuild(c)) continue;
                var l = Load(c);
                int tier = GuildSystem.GuildTier(c);
                if (l.Count(q => q.Status == "open") < 2 + tier / 2 && UnityEngine.Random.value < 0.5f) { Post(c); l = Load(c); }
                var busy = new HashSet<long>(l.Where(q => q.Status == "taken").SelectMany(q => q.Party));
                foreach (var q in l.Where(q => q.Status == "open")) Assign(c, q, busy);
                foreach (var q in l.Where(q => q.Status == "taken").ToList())
                {
                    q.Left--;
                    if (q.Left <= 0) Resolve(c, q, null);
                }
                Save(c, l);
            }
        }

        static void Assign(City c, Q q, HashSet<long> busy)
        {
            var cands = Forge.Residents(c).Where(a => NgdData.GetRank(a) >= q.Rank && Progression.InGuild(a) && a.isAdult() && !a.isKing() && !busy.Contains(a.getID()) && a.getHealthRatio() > 0.5f && !Cult.IsCultist(a))
                                          .OrderBy(a => Math.Abs(NgdData.GetRank(a) - q.Rank)).ThenBy(_ => UnityEngine.Random.value).ToList();
            int size = q.Type == "gather" ? 1 : q.Type == "escort" ? 3 : q.Type == "explore" || q.Type == "rift" ? 4 : 2;
            if (cands.Count == 0) return;
            q.Party = cands.Take(size).Select(a => a.getID()).ToList();
            foreach (var id in q.Party) busy.Add(id);
            q.Status = "taken";
        }

        static List<Actor> PartyActors(Q q) => q.Party.Select(id => { try { return World.world.units.get(id); } catch { return null; } }).Where(a => a != null && a.isAlive()).ToList();

        /// <summary>สรุปผล (force: true = สำเร็จแน่ · false = ล้มเหลวแน่ · null = ทอยตามฝีมือ)</summary>
        public static void Resolve(City c, Q q, bool? force)
        {
            var party = PartyActors(q);
            bool ok;
            if (force.HasValue) ok = force.Value;
            else if (party.Count == 0) ok = false;
            else
            {
                double pl = party.Average(a => NgdData.PowerLevel(a));
                double chance = 0.45 + (pl - q.Danger) / 40.0 + party.Count * 0.06;
                ok = UnityEngine.Random.value < Mathf.Clamp((float)chance, 0.1f, 0.95f);
            }
            Resolved++;
            if (ok)
            {
                int paid = Math.Min(q.Reward, Economy.Gold(c));
                if (paid > 0) c.takeResource("gold", paid);
                foreach (var a in party) { Progression.AddExp(a, q.Exp); a.data.money += paid / Math.Max(1, party.Count); }
                c.data.set("ngd_guild_fame", GuildSystem.Fame(c) + 1 + q.Rank);
                string extra = "";
                switch (q.Type)
                {
                    case "gather":
                        foreach (var res in new[] { "herbs", "mythril", "gems", "silver" })
                            if (AssetManager.resources.get(res) != null) { CityTabs.AddSpread(c, res, 5 + q.Rank * 5); extra = LM.Get("ngd_q_extra_gather"); break; }
                        break;
                    case "explore":
                        if (party.Count > 0 && UnityEngine.Random.value < 0.25f + q.Rank * 0.04f)
                        {
                            var lucky = party[UnityEngine.Random.Range(0, party.Count)];
                            var item = Gear.RandomArmorPiece();
                            if (Gear.Equip(lucky, item)) extra = string.Format(LM.Get("ngd_q_extra_item"), lucky.getName(), LM.Get("item_" + item));
                        }
                        else if (party.Count > 0 && UnityEngine.Random.value < 0.06f)
                        {
                            var lucky = party[0];
                            var m = Jianghu.Manuals.Where(x => x.Tier == 1).OrderBy(_ => UnityEngine.Random.value).First();
                            if (Jianghu.Learn(lucky, m.Id)) extra = string.Format(LM.Get("ngd_q_extra_manual"), lucky.getName(), Jianghu.ManualName(m.Id));
                        }
                        break;
                    case "bandit":
                        { int cr = Economy.Get(c, "crisis"); if (cr > 0) Economy.Set(c, "crisis", cr - 1); extra = LM.Get("ngd_q_extra_bandit"); }
                        break;
                    case "rift":
                        foreach (var a in party) Progression.AddExp(a, q.Exp / 2);
                        extra = LM.Get("ngd_q_extra_rift");
                        break;
                }
                q.Status = "done";
                foreach (var a in party) Bio.AddKey(a, "ngd_bio_ev_quest_ok", Title(q), c.name);
                q.Note = string.Format(LM.Get("ngd_q_note_done"), Num.Short(paid)) + (extra != "" ? "\n" + extra : "");
                if (q.Rank >= 3 && party.Count > 0)
                    Legends.Record(string.Format(LM.Get("ngd_q_ev_done"), c.name, Title(q), party[0].getName()), party[0], c);
            }
            else
            {
                foreach (var a in party) a.setHealth(Math.Max(1, a.getHealth() / 2), true);
                q.Status = "fail";
                foreach (var a in party) Bio.AddKey(a, "ngd_bio_ev_quest_fail", Title(q));
                q.Note = LM.Get("ngd_q_note_fail");
            }
        }

        public static string Title(Q q)
        {
            string t = LM.Get("ngd_q_" + q.Type);
            return string.IsNullOrEmpty(q.Target) ? t : string.Format(LM.Get("ngd_q_" + q.Type + "_t"), q.Target);
        }

        // =============================================================== แท็บเมือง "กระดานภารกิจ"
        const float W = 206f;
        static Transform _root;
        static string _sig = "";

        public static void BuildTab(Transform p) { _root = p; EditorTabs.Title(p, "ngd_q_title"); }

        static Text Para(Transform p, string text, int size = 8)
        {
            var t = EditorTabs.Txt(p, W, 12, size, TextAnchor.UpperLeft);
            t.text = text; NgdUi.FitText(t, 0);
            return t;
        }

        static void Btn(Transform row, string key, float w, Tone tone, Action act)
        {
            var b = EditorTabs.TxtBtn(row, LM.Get(key), w, key, () =>
            {
                var c = CityTabs.Target; if (c == null || !c.isAlive()) return;
                try { act(); EditorTabs.Toast("✔ " + LM.Get(key)); } catch (Exception e) { NgdMod.LogOnce("quest ui: " + e); }
                _sig = ""; Refresh(c);
            }, 20);
            b.name = "btn_" + key;
            NgdUi.Paint(b, tone);
        }

        public static void Refresh(City c)
        {
            if (_root == null || c == null || !c.isAlive()) return;
            if (!_root.gameObject.activeInHierarchy && _sig != "") return;
            var l = Load(c);
            var live = GuildSystem.GetQuest(c);
            string sig = c.getID() + "|" + c.data.get_string_safe() + "|" + (live?.Monster?.getID() ?? 0) + "|" + (live?.Party.Count ?? 0) + "|" + SkillTree.Thai;
            if (sig == _sig) return;
            _sig = sig;
            for (int i = _root.childCount - 1; i >= 1; i--) UnityEngine.Object.Destroy(_root.GetChild(i).gameObject);
            var p = _root;

            // ---- หัว: กิลด์
            var hg = NgdUi.Group(p, "ui_card_gold");
            NgdUi.StatLine(hg, "tab_city_quest", LM.Get("ngd_q_guild")).text = GuildSystem.HasGuild(c)
                ? LM.Get("ngd_guild_tier_" + GuildSystem.GuildTier(c)) : "<color=#ff8a8a>" + LM.Get("ngd_q_no_guild") + "</color>";
            NgdUi.StatLine(hg, "ui_i_crown", LM.Get("ngd_q_fame")).text = GuildSystem.Fame(c).ToString();
            NgdUi.StatLine(hg, "ui_i_people", LM.Get("ngd_q_adventurers")).text = Forge.Residents(c).Count(a => NgdData.GetRank(a) >= 0).ToString();
            NgdUi.StatLine(hg, "q_done", LM.Get("ngd_q_done_count")).text = l.Count(q => q.Status == "done") + " / " + l.Count(q => q.Status == "done" || q.Status == "fail");
            var r0 = EditorTabs.Row(hg, 22);
            Btn(r0, "ngd_q_btn_post", 99, Tone.Gold, () => Post(c));
            Btn(r0, "ngd_q_btn_month", 99, Tone.Blue, () => MonthlyTick(new List<City> { c }));

            // ---- ล่ามอนที่กำลังเกิดขึ้นจริง
            if (live != null && live.Monster != null && live.Monster.isAlive())
            {
                EditorTabs.Section(p, "ngd_q_sec_live");
                var g = NgdUi.Group(p, "ui_card_light");
                var hr = EditorTabs.Row(g, 26);
                EditorTabs.Img(hr, EditorTabs.Icon("q_hunt"), 24);
                var t = EditorTabs.Txt(hr, W - 40, 26, 8, TextAnchor.MiddleLeft);
                int mr = Math.Max(0, NgdData.GetRank(live.Monster));
                t.text = "<b>" + string.Format(LM.Get("ngd_q_hunt_t"), live.Monster.getName()) + "</b>\n<color=" + NgdData.RankColors[mr] + ">" + NgdData.RankNames[mr] + "</color>";
                Para(g, LM.Get("ngd_q_party") + ":\n" + string.Join("\n", live.Party.Where(a => a != null && a.isAlive()).Select(a => "• " + a.getName() + " <color=#aaaaaa>" + NgdData.RankNames[Math.Max(0, NgdData.GetRank(a))] + "</color>")));
            }

            // ---- งานบนกระดาน
            EditorTabs.Section(p, "ngd_q_sec_board");
            var open = l.Where(q => q.Status == "open" || q.Status == "taken").ToList();
            if (open.Count == 0) Para(p, "<color=#aaaaaa>" + LM.Get("ngd_q_empty") + "</color>");
            for (int i = 0; i < open.Count; i++) Card(p, c, l, open[i]);

            // ---- ผลงานล่าสุด
            var past = l.Where(q => q.Status == "done" || q.Status == "fail").Reverse().ToList();
            if (past.Count > 0)
            {
                EditorTabs.Section(p, "ngd_q_sec_history");
                foreach (var q in past) Card(p, c, l, q);
            }
        }

        static void Card(Transform p, City c, List<Q> all, Q q)
        {
            bool taken = q.Status == "taken", done = q.Status == "done", fail = q.Status == "fail";
            var g = NgdUi.Group(p, done ? "ui_card_light" : "ui_card");
            var hr = EditorTabs.Row(g, 26);
            EditorTabs.Img(hr, EditorTabs.Icon("q_" + q.Type), 24);
            var t = EditorTabs.Txt(hr, W - 62, 26, 8, TextAnchor.MiddleLeft);
            t.text = "<b>" + Title(q) + "</b>\n" + LM.Get("ngd_q_rank_req") + " <color=" + NgdData.RankColors[q.Rank] + ">" + NgdData.RankNames[q.Rank] + "</color>";
            EditorTabs.Img(hr, EditorTabs.Icon(done ? "q_done" : fail ? "q_fail" : taken ? "ui_i_hourglass" : "q_open"), 18);
            var lines = new List<string>
            {
                LM.Get("ngd_q_reward") + ": <color=#ffd76a>" + Num.Short(q.Reward) + " " + LM.Get("ngd_q_gold") + "</color>  +" + Num.Short(q.Exp) + " EXP",
                LM.Get("ngd_q_time") + ": " + (taken ? string.Format(LM.Get("ngd_q_left"), q.Left) : string.Format(LM.Get("ngd_q_months"), q.Months)),
            };
            if (q.Party.Count > 0)
            {
                lines.Add(LM.Get("ngd_q_party") + ":");
                foreach (var a in PartyActors(q)) lines.Add("• " + a.getName() + " <color=#aaaaaa>" + NgdData.RankNames[Math.Max(0, NgdData.GetRank(a))] + "</color>");
            }
            if (!string.IsNullOrEmpty(q.Note)) lines.Add((done ? "<color=#8aff8a>" : "<color=#ff8a8a>") + q.Note + "</color>");
            Para(g, string.Join("\n", lines));
            if (q.Status == "open" || taken)
            {
                var r = EditorTabs.Row(g, 22);
                int idx = all.IndexOf(q);
                if (!taken) Btn(r, "ngd_q_btn_assign", 99, Tone.Green, () =>
                {
                    var l = Load(c); if (idx < 0 || idx >= l.Count) return;
                    var busy = new HashSet<long>(l.Where(x => x.Status == "taken").SelectMany(x => x.Party));
                    Assign(c, l[idx], busy); Save(c, l);
                });
                Btn(r, "ngd_q_btn_win", 99, Tone.Gold, () =>
                {
                    var l = Load(c); if (idx < 0 || idx >= l.Count) return;
                    if (l[idx].Status == "open") { var busy = new HashSet<long>(l.Where(x => x.Status == "taken").SelectMany(x => x.Party)); Assign(c, l[idx], busy); }
                    Resolve(c, l[idx], true); Save(c, l);
                });
            }
        }
    }

    static class CityDataExt
    {
        /// <summary>ลายเซ็นข้อมูลกระดาน (เปลี่ยนเมื่อกระดานเปลี่ยน)</summary>
        public static string get_string_safe(this CityData d) { try { d.get("ngd_qboard", out string s, ""); return s.GetHashCode().ToString(); } catch { return ""; } }
    }
}
