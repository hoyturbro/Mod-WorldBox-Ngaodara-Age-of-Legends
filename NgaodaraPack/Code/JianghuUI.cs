using System;
using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using NeoModLoader.General.UI;
using NeoModLoader.General.UI.Prefabs;
using UnityEngine;
using UnityEngine.UI;

namespace NgaodaraPack
{
    /// <summary>
    /// UI ยุทธภพ:
    ///   1) แท็บ "ยุทธภพ" ในหน้าต่างตัวละคร — แก้ได้ทุกอย่าง: สำนัก ตำแหน่ง พลังภายใน ปิดด่าน ฉายา คัมภีร์ (กดเรียน/ลืม) ดวล
    ///   2) หน้าต่าง "ยุทธภพ" — ยอดฝีมืออันดับหนึ่ง · ทำเนียบยุทธภพ 10 อันดับ · สำนักทั้ง 9 · บันทึกยุทธภพ
    /// หน้าตาใช้ชุด UI กลาง NgdUi (EditorTabs.cs)
    /// </summary>
    public static class JianghuUI
    {
        const float W = 206f;
        public const string TabId = "ngd_tab_jianghu";
        static Transform _root;
        static string _sig = "";

        static Color Hex(string h) { ColorUtility.TryParseHtmlString(h, out var c); return c; }
        static readonly Color Gold = new Color(1f, 0.85f, 0.4f);

        // =============================================================== แท็บในหน้าต่างตัวละคร
        public static void BuildTab(Transform p)
        {
            _root = p;
            EditorTabs.Title(p, "ngd_jh_tab_title");
        }

        static Text Para(Transform p, string text, int size = 8) => NgdUi.Para(p, text, size);

        static SimpleButton IconToggle(Transform parent, string icon, float size, bool on, Func<string> title, Func<string> desc, Action act)
        {
            var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, parent);
            b.Setup(() => { try { act(); } catch (Exception e) { NgdMod.LogOnce("jh ui: " + e.Message); } _sig = ""; EditorTabs.Refresh(true); }, EditorTabs.Icon(icon), null, new Vector2(size, size));
            NgdUi.Paint(b, on ? Tone.Gold : Tone.Dark);
            if (b.Icon != null) b.Icon.color = on ? Color.white : new Color(0.72f, 0.72f, 0.76f, 0.95f);
            b.TipButton.SetTextTooltip(title, desc, true);
            b.name = "btn_jh_" + icon;
            return b;
        }

        static SimpleButton Btn(Transform row, string key, float w, Action act, Tone tone = Tone.Normal)
        {
            var b = EditorTabs.TxtBtn(row, LM.Get(key), w, key, () =>
            {
                var a = EditorTabs.Target;
                if (a == null || !a.isAlive()) return;
                try { act(); a.setStatsDirty(); EditorTabs.Toast("✔ " + LM.Get(key)); } catch (Exception e) { NgdMod.LogOnce("jh act: " + e); }
                _sig = ""; EditorTabs.Refresh(true);
            }, 20);
            NgdUi.Paint(b, tone);
            return b;
        }

        public static string ManualDesc(Actor a, Jianghu.Manual m)
        {
            var lines = new List<string>();
            lines.Add(LM.Get("ngd_jh_tier_" + m.Tier));
            if (m.Sect != null) lines.Add("<color=#a8a8a0>" + Jianghu.SectName(m.Sect) + "</color>");
            if (m.Forbidden) lines.Add("<color=#ff6a6a>" + LM.Get("ngd_jh_forbidden") + "</color>");
            lines.Add(LM.Get("ngd_jh_skill") + ":");
            lines.Add("  " + EditorTabs.DescribeSkill(a, Jianghu.SkillOf(m)).Replace("\n", "\n  "));
            if (m.PassKey != null) lines.Add(LM.Get("ngd_jh_passive") + ": " + PassText(m));
            return string.Join("\n", lines);
        }

        static string PassText(Jianghu.Manual m)
        {
            switch (m.PassKey)
            {
                case "damage_pct": return string.Format(LM.Get("ngd_pas_damage"), (int)(m.PassVal * 100));
                case "health_pct": return string.Format(LM.Get("ngd_pas_health"), (int)(m.PassVal * 100));
                case "crit": return string.Format(LM.Get("ngd_pas_crit"), (int)(m.PassVal * 100));
                case "speed": return LM.Get("ngd_jh_pass_speed") + " +" + m.PassVal;
                case "armor": return LM.Get("ngd_jh_pass_armor") + " +" + m.PassVal;
            }
            return "";
        }

        public static void Refresh(Actor a)
        {
            if (_root == null || a == null) return;
            if (!_root.gameObject.activeInHierarchy && _sig != "") return;
            string sig = a.getID() + "|" + Jianghu.GetSect(a) + "|" + Jianghu.Qi(a) + "|" + string.Join(",", Jianghu.Known(a)) + "|" + Jianghu.JTitle(a)
                         + "|" + Jianghu.Position(a) + "|" + (Jianghu.Secluded(a) ? 1 : 0) + "|" + SkillTree.Thai
                         + "|" + Mentor.MasterOf(a)?.getID() + "|" + Mentor.DiscipleOf(a)?.getID();
            if (sig == _sig) return;
            _sig = sig;
            for (int i = _root.childCount - 1; i >= 1; i--) UnityEngine.Object.Destroy(_root.GetChild(i).gameObject);
            var p = _root;
            var sect = Jianghu.GetSectDef(Jianghu.GetSect(a));
            int qi = Jianghu.Qi(a);
            a.data.get("ngd_seclude", out int secl, 0);
            bool forbidden = Jianghu.Known(a).Any(id => Jianghu.GetManual(id)?.Forbidden == true);

            // ---- การ์ดหัว: ตราสำนัก ชื่อ แล้วค่าทีละบรรทัด
            var hg = NgdUi.Group(p, "ui_card_gold");
            var hr = EditorTabs.Row(hg, 30);
            EditorTabs.Img(hr, EditorTabs.Icon(sect != null ? "sect_" + sect.Id : "sect_none"), 28);
            var ht = EditorTabs.Txt(hr, NgdUi.Inner(hg) - 32, 30, 9, TextAnchor.MiddleLeft);
            ht.text = "<b>" + Jianghu.DisplayName(a) + "</b>";
            NgdUi.Fit1(ht, 9);
            NgdUi.StatLine(hg, "sect_none", LM.Get("ngd_jh_sect_lbl")).text = sect != null ? "<color=" + sect.Color + ">" + Jianghu.SectName(sect.Id) + "</color>" : "<color=#aaaaaa>" + LM.Get("ngd_jh_no_sect") + "</color>";
            if (sect != null) NgdUi.StatLine(hg, "ui_i_crown", LM.Get("ngd_jh_position")).text = Jianghu.PositionName(a);
            var mMaster = Mentor.MasterOf(a); var mDisc = Mentor.DiscipleOf(a);
            if (mMaster != null) NgdUi.StatLine(hg, "ui_i_crown", LM.Get("ngd_mt_master")).text = "<color=#ffd76a>" + mMaster.getName() + "</color>";
            if (mDisc != null) NgdUi.StatLine(hg, "plus", LM.Get("ngd_mt_disciple")).text = "<color=#9aff9a>" + mDisc.getName() + "</color>";
            NgdUi.StatLine(hg, "qi", LM.Get("ngd_jh_qi")).text = "<color=#7affe0>" + Num.Short(qi) + " " + LM.Get("ngd_jh_years") + "</color>";
            var notes = new List<string>();
            if (secl > 0) notes.Add("<color=#c8b0ff>◆ " + string.Format(LM.Get("ngd_jh_secluding"), secl) + "</color>");
            if (forbidden) notes.Add("<color=#ff6a6a>◆ " + LM.Get("ngd_jh_forbidden_warn") + "</color>");
            if (Jianghu.Champion() == a) notes.Add("<color=#ffd76a>★ " + LM.Get("ngd_jh_champion_title") + "</color>");
            if (notes.Count > 0) Para(hg, string.Join("\n", notes));

            // ---- สำนัก (กดเพื่อเข้า/ย้าย)
            EditorTabs.Section(p, "ngd_jh_sec_sect");
            var gs = NgdUi.Group(p);
            Transform row = null;
            for (int i = 0; i < Jianghu.Sects.Length; i++)
            {
                if (i % 5 == 0) row = EditorTabs.Row(gs, 30);
                var s = Jianghu.Sects[i];
                var hq = Jianghu.HQ(s.Id);
                IconToggle(row, "sect_" + s.Id, 28, sect == s,
                    () => Jianghu.SectName(s.Id),
                    () => "<color=" + Jianghu.AlignColor(s.Align) + ">" + Jianghu.AlignName(s.Align) + "</color>\n" + LM.Get("ngd_jh_hq") + ": " + (hq != null ? hq.name : "-")
                          + "\n" + LM.Get("ngd_jh_arts") + ":\n" + string.Join("\n", s.Manuals.Select(x => "• " + Jianghu.ManualName(x))),
                    () => { if (Jianghu.GetSect(EditorTabs.Target) == s.Id) return; Jianghu.Leave(EditorTabs.Target); Jianghu.Join(EditorTabs.Target, s, true); });
            }
            var r1 = EditorTabs.Row(gs, 22);
            Btn(r1, "ngd_jh_btn_leave", 99, () => Jianghu.Leave(EditorTabs.Target), Tone.Dark);
            Btn(r1, "ngd_jh_btn_lead", 99, () =>
            {
                var t = EditorTabs.Target; var sid = Jianghu.GetSect(t);
                if (sid == "") return;
                WorldData.SetString("sect_leader_" + sid, t.getID().ToString());
                var sd = Jianghu.GetSectDef(sid); foreach (var mid in sd.Manuals) Jianghu.Learn(t, mid);
                Jianghu.GiveTitle(t);
                Jianghu.Event(string.Format(LM.Get("ngd_jh_ev_leader"), Jianghu.DisplayName(t), Jianghu.SectName(sid)), t);
            }, Tone.Gold);

            // ---- พลังภายใน
            EditorTabs.Section(p, "ngd_jh_sec_qi");
            var gq = NgdUi.Group(p);
            var r2 = EditorTabs.Row(gq, 22);
            Btn(r2, "ngd_jh_qi_m10", 47, () => Jianghu.AddQi(EditorTabs.Target, -10), Tone.Dark);
            Btn(r2, "ngd_jh_qi_p10", 47, () => Jianghu.AddQi(EditorTabs.Target, 10));
            Btn(r2, "ngd_jh_qi_p100", 49, () => Jianghu.AddQi(EditorTabs.Target, 100));
            Btn(r2, "ngd_jh_qi_p1000", 51, () => Jianghu.AddQi(EditorTabs.Target, 1000), Tone.Gold);
            var r3 = EditorTabs.Row(gq, 22);
            Btn(r3, "ngd_jh_btn_seclude", 99, () => EditorTabs.Target.data.set("ngd_seclude", 12), Tone.Blue);
            Btn(r3, "ngd_jh_btn_deviation", 99, () => Jianghu.Deviation(EditorTabs.Target), Tone.Red);

            // ---- ฉายา
            EditorTabs.Section(p, "ngd_jh_sec_title");
            var gt = NgdUi.Group(p);
            var tt = Para(gt, string.IsNullOrEmpty(Jianghu.JTitle(a)) ? "<color=#aaaaaa>" + LM.Get("ngd_jh_no_title") + "</color>" : "<b><color=#ffd76a>✦ " + Jianghu.JTitle(a) + " ✦</color></b>", 9);
            tt.alignment = TextAnchor.UpperCenter;
            var r4 = EditorTabs.Row(gt, 22);
            Btn(r4, "ngd_jh_btn_title", 99, () => Jianghu.GiveTitle(EditorTabs.Target, true));
            Btn(r4, "ngd_jh_btn_untitle", 99, () => EditorTabs.Target.data.set("ngd_jh_title", ""), Tone.Dark);

            // ---- คัมภีร์ยุทธ์ (กด = เรียน/ลืม)
            EditorTabs.Section(p, "ngd_jh_sec_manual");
            var gm = NgdUi.Group(p);
            Para(gm, "<color=#aaaaaa>" + LM.Get("ngd_jh_manual_hint2") + "</color>");
            var known = Jianghu.Known(a);
            for (int i = 0; i < Jianghu.Manuals.Length; i++)
            {
                if (i % 6 == 0) row = EditorTabs.Row(gm, 30);
                var m = Jianghu.Manuals[i];
                bool on = known.Contains(m.Id);
                var b = IconToggle(row, "man_" + m.Id, 30, on, () => (m.Tier == 3 ? "★ " : "") + Jianghu.ManualName(m.Id), () => ManualDesc(EditorTabs.Target, m),
                    () => { var t = EditorTabs.Target; if (Jianghu.Knows(t, m.Id)) Jianghu.Forget(t, m.Id); else Jianghu.Learn(t, m.Id); });
                if (m.Tier == 3)
                {   // วิชาตำนาน: ดาวทองมุมขวาบน
                    var st = EditorTabs.Img(b.transform, EditorTabs.Icon("star16"), 10);
                    var srt = st.rectTransform; srt.anchorMin = srt.anchorMax = new Vector2(1, 1); srt.anchoredPosition = new Vector2(-4, -4);
                }
            }
            if (known.Count > 0)
            {
                var gk = NgdUi.Group(p);
                Para(gk, string.Join("\n", known.Select(id => { var m = Jianghu.GetManual(id); return m == null ? id : "• " + (m.Tier == 3 ? "<color=#ffd76a>" : m.Forbidden ? "<color=#ff8a8a>" : "<color=#ffffff>") + Jianghu.ManualName(id) + "</color> <color=#aaaaaa>(" + LM.Get("ngd_jh_tier_" + m.Tier) + ")</color>"; })));
            }

            // ---- ยุทธภพ
            EditorTabs.Section(p, "ngd_jh_sec_world");
            var gw = NgdUi.Group(p);
            var r5 = EditorTabs.Row(gw, 22);
            Btn(r5, "ngd_jh_btn_duel", 99, () =>
            {
                var t = EditorTabs.Target;
                var foe = Jianghu.MartialArtists().Where(u => u != t).OrderByDescending(u => Math.Abs(NgdData.CombatPower(u) - NgdData.CombatPower(t)) < NgdData.CombatPower(t) ? 1 : 0)
                    .ThenBy(_ => UnityEngine.Random.value).FirstOrDefault();
                if (foe != null) Jianghu.Duel(t, foe);
            }, Tone.Red);
            Btn(r5, "ngd_jh_btn_window", 99, OpenWindow, Tone.Blue);
        }

        // =============================================================== หน้าต่างยุทธภพ
        const string WindowId = "ngd_jianghu";
        static ScrollWindow _win;
        static Transform _list;

        public static void EnsureWindow()
        {
            if (_win != null) return;
            _win = WindowCreator.CreateEmptyWindow(WindowId, WindowId, "ngd/jianghu");
            var content = _win.transform.Find("Background/Scroll View/Viewport/Content");
            var fit = content.gameObject.GetComponent<ContentSizeFitter>() ?? content.gameObject.AddComponent<ContentSizeFitter>();
            fit.verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            var vlg = content.gameObject.GetComponent<VerticalLayoutGroup>() ?? content.gameObject.AddComponent<VerticalLayoutGroup>();
            vlg.padding = new RectOffset(6, 6, 6, 8); vlg.spacing = 3;
            vlg.childControlHeight = true; vlg.childControlWidth = true; vlg.childForceExpandHeight = false; vlg.childForceExpandWidth = false;
            vlg.childAlignment = TextAnchor.UpperCenter;
            _list = content;
        }

        static Text T(Transform parent, int size, float w = 178)
        {
            var t = NgdUi.ListText(parent, w, size);
            return t;
        }

        static void Header(string key) => NgdUi.ListHeader(_list, key);

        static Transform Card(float h, string frame, Color tint, Action onClick) => NgdUi.ListCard(_list, h, frame, tint, onClick);

        static void Pic(Transform parent, Sprite s, float size)
        {
            var go = new GameObject("pic", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(size, size);
            var img = go.AddComponent<Image>(); img.sprite = s; img.preserveAspect = true; img.raycastTarget = false;
            if (s == null) img.color = new Color(0, 0, 0, 0);
            else if (s.texture != null) s.texture.filterMode = FilterMode.Point;
        }

        static Sprite Portrait(Actor a)
        {
            Sprite s = null;
            try { s = a.getLastColoredSprite(); } catch { }
            if (s == null) try { s = a.calculateMainSprite(); } catch { }
            return s;
        }

        static readonly Color[] Medal = { new Color(1f, 0.82f, 0.3f), new Color(0.82f, 0.86f, 0.95f), new Color(0.85f, 0.55f, 0.3f) };

        static void HeroCard(int place, Actor a)
        {
            long id = a.getID();
            var card = place == 1 ? Card(48, "ui_card_gold", Color.white, () => Legends.GoTo(true, id))
                     : place <= 3 ? Card(48, "ui_card_light", new Color(Medal[place - 1].r, Medal[place - 1].g, Medal[place - 1].b, 0.7f), () => Legends.GoTo(true, id))
                     : Card(48, "ui_card", Color.white, () => Legends.GoTo(true, id));
            var n = T(card, 10, 14); n.alignment = TextAnchor.MiddleCenter; n.text = "<b>" + place + "</b>";
            if (place <= 3) n.color = Medal[place - 1];
            Pic(card, Portrait(a), 24);
            var sid = Jianghu.GetSect(a);
            var sd = Jianghu.GetSectDef(sid);
            int r = NgdData.GetRank(a);
            var col = new GameObject("icons", typeof(RectTransform));
            col.transform.SetParent(card, false);
            ((RectTransform)col.transform).sizeDelta = new Vector2(16, 36);
            var vl = col.AddComponent<VerticalLayoutGroup>(); vl.spacing = 2; vl.childAlignment = TextAnchor.MiddleCenter;
            vl.childControlWidth = false; vl.childControlHeight = false; vl.childForceExpandWidth = false; vl.childForceExpandHeight = false;
            Pic(col.transform, EditorTabs.Icon(sid != "" ? "sect_" + sid : "sect_none"), 16);
            if (r >= 0) Pic(col.transform, EditorTabs.Icon("r_" + NgdData.RankNames[r]), 16);
            var t = T(card, 8, 104);
            t.text = "<b>" + Jianghu.DisplayName(a) + "</b>\n"
                + (sd != null ? "<color=" + sd.Color + ">" + Jianghu.SectName(sid) + "</color>" : "<color=#aaaaaa>" + LM.Get("ngd_jh_no_sect") + "</color>") + "\n"
                + "<color=#7affe0>" + LM.Get("ngd_jh_qi") + " " + Num.Short(Jianghu.Qi(a)) + "</color>\n"
                + "<color=#ffd76a>CP " + Num.Short(NgdData.CombatPower(a)) + "</color>";
            NgdUi.FitCard(card, t, 48);
        }

        public static void OpenWindow()
        {
            EnsureWindow();
            for (int i = _list.childCount - 1; i >= 0; i--) UnityEngine.Object.Destroy(_list.GetChild(i).gameObject);

            // ---- ปุ่มเทพ
            RectTransform br = null; int bi = 0;
            foreach (var (key, act, tone) in new (string, Action, Tone)[] {
                ("ngd_jh_btn_tourney", () => { var c = Jianghu.Tournament(true); EditorTabs.Toast(c != null ? "★ " + c.getName() : LM.Get("ngd_jh_no_fighters")); }, Tone.Gold),
                ("ngd_jh_btn_rand_duel", () => { var l = Jianghu.MartialArtists().OrderBy(_ => UnityEngine.Random.value).Take(2).ToList(); if (l.Count == 2) Jianghu.Duel(l[0], l[1]); }, Tone.Red),
                ("ngd_sw_btn_declare", () => { var w = SectWars.DeclareRandom(); if (w == null) EditorTabs.Toast(LM.Get("ngd_sw_no_pair")); }, Tone.Purple),
                ("ngd_sw_btn_peace", () => { foreach (var w in SectWars.Wars()) SectWars.Peace(w); }, Tone.Green) })
            {
                if (bi++ % 2 == 0)
                {   // 2 ปุ่มต่อแถว (4 ปุ่มแถวเดียวล้นกรอบหน้าต่าง)
                    br = Card(24, "ui_card", new Color(1, 1, 1, 0), null).GetComponent<RectTransform>();
                    br.GetComponent<HorizontalLayoutGroup>().childAlignment = TextAnchor.MiddleCenter;
                }
                var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, br);
                var k = key; var ac = act;
                b.Setup(() => { try { ac(); } catch (Exception e) { NgdMod.LogOnce("jh window: " + e.Message); } OpenWindow(); }, null, LM.Get(k), new Vector2(104, 20));
                NgdUi.StyleLabel(b.Text, 8);
                NgdUi.Paint(b, tone);
                b.TipButton.SetTextTooltip(() => LM.Get(k), () => EditorTabs.Desc(k), true);
                b.name = "btn_" + k;
            }

            // ---- ยอดฝีมืออันดับหนึ่ง
            Header("ngd_jh_champion_title");
            var champ = Jianghu.Champion();
            if (champ != null) HeroCard(1, champ);
            else T(_list, 8).text = "<color=#aaaaaa>" + LM.Get("ngd_jh_no_champion") + "</color>";

            // ---- ทำเนียบยุทธภพ
            Header("ngd_jh_ranking");
            var top = Jianghu.MartialArtists().OrderByDescending(NgdData.CombatPower).Take(10).ToList();
            if (top.Count == 0) T(_list, 8).text = "<color=#aaaaaa>" + LM.Get("ngd_jh_empty") + "</color>";
            for (int i = 0; i < top.Count; i++) HeroCard(i + 1, top[i]);

            // ---- สงครามสำนัก
            Header("ngd_sw_title");
            var wars = SectWars.Wars();
            if (wars.Count == 0) T(_list, 8).text = "<color=#aaaaaa>" + LM.Get("ngd_sw_none") + "</color>";
            foreach (var w in wars)
            {
                var a = Jianghu.GetSectDef(w.A); var d = Jianghu.GetSectDef(w.D);
                var card = Card(52, "ui_card", new Color(1f, 0.35f, 0.35f, 0.45f), null);
                Pic(card, EditorTabs.Icon("sect_war"), 26);
                var t = T(card, 8, 140);
                t.text = "<b><color=" + a.Color + ">" + Jianghu.SectName(w.A) + "</color></b> vs <b><color=" + d.Color + ">" + Jianghu.SectName(w.D) + "</color></b>\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_sw_siege") + ":</color> " + (Jianghu.HQ(w.D)?.name ?? "-") + "\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_sw_score") + ":</color> <color=#ffd76a>" + w.ScoreA + " : " + w.ScoreD + "</color>\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_sw_left") + ":</color> " + string.Format(LM.Get("ngd_q_months"), w.Months) + "   <color=#ff8a8a>" + string.Format(LM.Get("ngd_sw_dead"), w.Dead) + "</color>";
                NgdUi.FitCard(card, t, 52);
            }

            // ---- สำนักทั้ง 9
            Header("ngd_jh_sects");
            foreach (var s in Jianghu.Sects.OrderByDescending(x => x.Align))
            {
                var mem = Jianghu.Members(s.Id);
                var hq = Jianghu.HQ(s.Id);
                Actor lead = null;
                if (long.TryParse(WorldData.GetString("sect_leader_" + s.Id), out long lid)) try { lead = World.world.units.get(lid); } catch { }
                if (lead != null && !lead.isAlive()) lead = null;
                long goId = lead != null ? lead.getID() : -1;
                var sc = Hex(s.Color);
                var card = Card(58, "ui_card_light", new Color(sc.r, sc.g, sc.b, 0.55f), goId >= 0 ? (Action)(() => Legends.GoTo(true, goId)) : null);
                Pic(card, EditorTabs.Icon("sect_" + s.Id), 28);
                var t = T(card, 8, 138);
                t.text = "<b><color=" + s.Color + ">" + Jianghu.SectName(s.Id) + "</color></b>\n"
                    + "<color=" + Jianghu.AlignColor(s.Align) + ">" + Jianghu.AlignName(s.Align) + "</color>\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_jh_hq") + ":</color> " + (hq != null ? hq.name : "-") + "\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_jh_members") + ":</color> " + mem.Count + "\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_jh_pos_3") + ":</color> " + (lead != null ? Jianghu.DisplayName(lead) : "-")
                    + (SectWars.WarOf(s.Id) is SectWars.War sw ? "\n<color=#ff6a6a>✦ " + string.Format(LM.Get("ngd_sw_at_war"), Jianghu.SectName(sw.A == s.Id ? sw.D : sw.A)) + "</color>" : "")
                    + "\n<color=#c2c4b2>" + LM.Get("ngd_sw_wins") + ":</color> " + WorldData.GetInt("sw_wins_" + s.Id);
                NgdUi.FitCard(card, t, 58);
            }

            // ---- บันทึกยุทธภพ
            Header("ngd_jh_log");
            var log = Jianghu.Log();
            if (log.Count == 0) T(_list, 8).text = "<color=#aaaaaa>" + LM.Get("ngd_jh_empty") + "</color>";
            foreach (var raw in log.Take(25))
            {
                string text = raw; long id = -1;
                int k = raw.IndexOf("¤a");
                if (k >= 0) { long.TryParse(raw.Substring(k + 2), out id); text = raw.Substring(0, k); }
                if (text.StartsWith("[")) { int e = text.IndexOf(']'); if (e > 0) text = "<color=#ffd76a>" + text.Substring(0, e + 1) + "</color>" + text.Substring(e + 1); }
                long gid = id;
                var row = Card(26, "ui_card", Color.white, id >= 0 ? (Action)(() => Legends.GoTo(true, gid)) : null);
                var tt = T(row, 8, 168);
                tt.text = text + (id >= 0 ? "\n<color=#7fd0ff>→ " + LM.Get("ngd_chron_goto") + "</color>" : "");
                NgdUi.FitCard(row, tt, 26);
            }
            ScrollWindow.showWindow(WindowId);
        }
    }
}
