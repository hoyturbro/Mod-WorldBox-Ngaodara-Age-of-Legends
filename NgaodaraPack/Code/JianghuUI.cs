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

        static Text Para(Transform p, string text, int size = 8)
        {
            var t = EditorTabs.Txt(p, W, 12, size, TextAnchor.UpperLeft);
            t.text = text;
            ((RectTransform)t.transform).sizeDelta = new Vector2(W, t.preferredHeight + 4);
            return t;
        }

        static SimpleButton IconToggle(Transform parent, string icon, float size, bool on, Func<string> title, Func<string> desc, Action act)
        {
            var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, parent);
            b.Setup(() => { try { act(); } catch (Exception e) { NgdMod.LogOnce("jh ui: " + e.Message); } _sig = ""; EditorTabs.Refresh(true); }, EditorTabs.Icon(icon), null, new Vector2(size, size));
            b.Background.color = on ? Gold : new Color(0.55f, 0.55f, 0.6f);
            if (b.Icon != null) b.Icon.color = on ? Color.white : new Color(0.6f, 0.6f, 0.65f, 0.9f);
            b.TipButton.SetTextTooltip(title, desc, true);
            b.name = "btn_jh_" + icon;
            return b;
        }

        static void Btn(Transform row, string key, float w, Action act, Color? col = null)
        {
            var b = EditorTabs.TxtBtn(row, LM.Get(key), w, key, () =>
            {
                var a = EditorTabs.Target;
                if (a == null || !a.isAlive()) return;
                try { act(); a.setStatsDirty(); EditorTabs.Toast("✔ " + LM.Get(key)); } catch (Exception e) { NgdMod.LogOnce("jh act: " + e); }
                _sig = ""; EditorTabs.Refresh(true);
            }, 18);
            if (col.HasValue) b.Background.color = col.Value;
        }

        public static string ManualDesc(Actor a, Jianghu.Manual m)
        {
            var lines = new List<string>();
            lines.Add(LM.Get("ngd_jh_tier_" + m.Tier) + (m.Sect != null ? " · " + Jianghu.SectName(m.Sect) : ""));
            if (m.Forbidden) lines.Add("<color=#ff6a6a>" + LM.Get("ngd_jh_forbidden") + "</color>");
            lines.Add(LM.Get("ngd_jh_skill") + ":");
            lines.Add(EditorTabs.DescribeSkill(a, Jianghu.SkillOf(m)));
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
                         + "|" + Jianghu.Position(a) + "|" + (Jianghu.Secluded(a) ? 1 : 0) + "|" + SkillTree.Thai;
            if (sig == _sig) return;
            _sig = sig;
            for (int i = _root.childCount - 1; i >= 1; i--) UnityEngine.Object.Destroy(_root.GetChild(i).gameObject);
            var p = _root;
            var sect = Jianghu.GetSectDef(Jianghu.GetSect(a));
            int qi = Jianghu.Qi(a);
            a.data.get("ngd_seclude", out int secl, 0);
            bool forbidden = Jianghu.Known(a).Any(id => Jianghu.GetManual(id)?.Forbidden == true);

            // ---- หัว
            var hr = EditorTabs.Row(p, 30);
            EditorTabs.Img(hr, EditorTabs.Icon(sect != null ? "sect_" + sect.Id : "sect_none"), 28);
            var ht = EditorTabs.Txt(hr, W - 34, 30, 8, TextAnchor.MiddleLeft);
            ht.text = "<b>" + Jianghu.DisplayName(a) + "</b>\n"
                + (sect != null ? "<color=" + sect.Color + ">" + Jianghu.SectName(sect.Id) + "</color> · " + Jianghu.PositionName(a)
                                : "<color=#aaaaaa>" + LM.Get("ngd_jh_no_sect") + "</color>");
            Para(p, LM.Get("ngd_jh_qi") + ": <color=#7affe0>" + qi + " " + LM.Get("ngd_jh_years") + "</color>"
                    + (secl > 0 ? "\n<color=#c8b0ff>" + string.Format(LM.Get("ngd_jh_secluding"), secl) + "</color>" : "")
                    + (forbidden ? "\n<color=#ff6a6a>" + LM.Get("ngd_jh_forbidden_warn") + "</color>" : "")
                    + (Jianghu.Champion() == a ? "\n<color=#ffd76a>★ " + LM.Get("ngd_jh_champion_title") + "</color>" : ""));

            // ---- สำนัก (กดเพื่อเข้า/ย้าย)
            EditorTabs.Section(p, "ngd_jh_sec_sect");
            Transform row = null;
            for (int i = 0; i < Jianghu.Sects.Length; i++)
            {
                if (i % 5 == 0) row = EditorTabs.Row(p, 28);
                var s = Jianghu.Sects[i];
                var hq = Jianghu.HQ(s.Id);
                IconToggle(row, "sect_" + s.Id, 26, sect == s,
                    () => Jianghu.SectName(s.Id),
                    () => "<color=" + Jianghu.AlignColor(s.Align) + ">" + Jianghu.AlignName(s.Align) + "</color>\n" + LM.Get("ngd_jh_hq") + ": " + (hq != null ? hq.name : "-")
                          + "\n" + LM.Get("ngd_jh_arts") + ": " + string.Join(", ", s.Manuals.Select(Jianghu.ManualName)),
                    () => { if (Jianghu.GetSect(EditorTabs.Target) == s.Id) return; Jianghu.Leave(EditorTabs.Target); Jianghu.Join(EditorTabs.Target, s, true); });
            }
            var r1 = EditorTabs.Row(p, 20);
            Btn(r1, "ngd_jh_btn_leave", 100, () => Jianghu.Leave(EditorTabs.Target), new Color(1f, 0.7f, 0.7f));
            Btn(r1, "ngd_jh_btn_lead", 100, () =>
            {
                var t = EditorTabs.Target; var sid = Jianghu.GetSect(t);
                if (sid == "") return;
                WorldData.SetString("sect_leader_" + sid, t.getID().ToString());
                var sd = Jianghu.GetSectDef(sid); foreach (var mid in sd.Manuals) Jianghu.Learn(t, mid);
                Jianghu.GiveTitle(t);
                Jianghu.Event(string.Format(LM.Get("ngd_jh_ev_leader"), Jianghu.DisplayName(t), Jianghu.SectName(sid)), t);
            }, Gold);

            // ---- พลังภายใน
            EditorTabs.Section(p, "ngd_jh_sec_qi");
            var r2 = EditorTabs.Row(p, 20);
            Btn(r2, "ngd_jh_qi_m10", 48, () => Jianghu.AddQi(EditorTabs.Target, -10));
            Btn(r2, "ngd_jh_qi_p10", 48, () => Jianghu.AddQi(EditorTabs.Target, 10));
            Btn(r2, "ngd_jh_qi_p100", 50, () => Jianghu.AddQi(EditorTabs.Target, 100));
            Btn(r2, "ngd_jh_qi_p1000", 52, () => Jianghu.AddQi(EditorTabs.Target, 1000));
            var r3 = EditorTabs.Row(p, 20);
            Btn(r3, "ngd_jh_btn_seclude", 100, () => EditorTabs.Target.data.set("ngd_seclude", 12));
            Btn(r3, "ngd_jh_btn_deviation", 100, () => Jianghu.Deviation(EditorTabs.Target), new Color(1f, 0.6f, 0.6f));

            // ---- ฉายา
            EditorTabs.Section(p, "ngd_jh_sec_title");
            Para(p, string.IsNullOrEmpty(Jianghu.JTitle(a)) ? "<color=#aaaaaa>" + LM.Get("ngd_jh_no_title") + "</color>" : "<b><color=#ffd76a>" + Jianghu.JTitle(a) + "</color></b>", 9);
            var r4 = EditorTabs.Row(p, 20);
            Btn(r4, "ngd_jh_btn_title", 100, () => Jianghu.GiveTitle(EditorTabs.Target, true));
            Btn(r4, "ngd_jh_btn_untitle", 100, () => EditorTabs.Target.data.set("ngd_jh_title", ""));

            // ---- คัมภีร์ยุทธ์ (กด = เรียน/ลืม)
            EditorTabs.Section(p, "ngd_jh_sec_manual");
            Para(p, "<color=#aaaaaa>" + LM.Get("ngd_jh_manual_hint") + "</color>");
            var known = Jianghu.Known(a);
            for (int i = 0; i < Jianghu.Manuals.Length; i++)
            {
                if (i % 6 == 0) row = EditorTabs.Row(p, 30);
                var m = Jianghu.Manuals[i];
                bool on = known.Contains(m.Id);
                var b = IconToggle(row, "man_" + m.Id, 30, on, () => (m.Tier == 3 ? "★ " : "") + Jianghu.ManualName(m.Id), () => ManualDesc(EditorTabs.Target, m),
                    () => { var t = EditorTabs.Target; if (Jianghu.Knows(t, m.Id)) Jianghu.Forget(t, m.Id); else Jianghu.Learn(t, m.Id); });
                if (m.Tier == 3 && !on) b.Background.color = new Color(0.75f, 0.6f, 0.35f);
            }
            if (known.Count > 0)
                Para(p, string.Join("\n", known.Select(id => { var m = Jianghu.GetManual(id); return m == null ? id : "• " + (m.Tier == 3 ? "<color=#ffd76a>" : m.Forbidden ? "<color=#ff8a8a>" : "<color=#ffffff>") + Jianghu.ManualName(id) + "</color> <color=#aaaaaa>(" + LM.Get("ngd_jh_tier_" + m.Tier) + ")</color>"; })));

            // ---- ยุทธภพ
            EditorTabs.Section(p, "ngd_jh_sec_world");
            var r5 = EditorTabs.Row(p, 20);
            Btn(r5, "ngd_jh_btn_duel", 100, () =>
            {
                var t = EditorTabs.Target;
                var foe = Jianghu.MartialArtists().Where(u => u != t).OrderByDescending(u => Math.Abs(NgdData.CombatPower(u) - NgdData.CombatPower(t)) < NgdData.CombatPower(t) ? 1 : 0)
                    .ThenBy(_ => UnityEngine.Random.value).FirstOrDefault();
                if (foe != null) Jianghu.Duel(t, foe);
            });
            Btn(r5, "ngd_jh_btn_window", 100, OpenWindow, Gold);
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
            vlg.padding = new RectOffset(6, 6, 6, 6); vlg.spacing = 3;
            vlg.childControlHeight = true; vlg.childControlWidth = true; vlg.childForceExpandHeight = false; vlg.childForceExpandWidth = false;
            vlg.childAlignment = TextAnchor.UpperCenter;
            _list = content;
        }

        static Text T(Transform parent, int size, float w = 178)
        {
            var go = new GameObject("text", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var t = go.AddComponent<Text>();
            t.font = LocalizedTextManager.current_font; t.fontSize = size; t.supportRichText = true; t.color = Color.white;
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow; t.raycastTarget = false;
            var le = go.AddComponent<LayoutElement>(); le.preferredWidth = w;
            ((RectTransform)go.transform).sizeDelta = new Vector2(w, 26);
            return t;
        }

        static void Header(string key)
        {
            var t = T(_list, 10);
            t.alignment = TextAnchor.MiddleCenter;
            t.text = "<b><color=#ffd76a>✦ " + LM.Get(key) + " ✦</color></b>";
        }

        static Transform Card(float h, Color bg, Action onClick)
        {
            var go = new GameObject("card", typeof(RectTransform));
            go.transform.SetParent(_list, false);
            var img = go.AddComponent<Image>(); img.color = bg;
            var le = go.AddComponent<LayoutElement>(); le.preferredWidth = 178; le.minHeight = h; le.preferredHeight = h;
            var hl = go.AddComponent<HorizontalLayoutGroup>();
            hl.padding = new RectOffset(3, 3, 2, 2); hl.spacing = 4; hl.childAlignment = TextAnchor.MiddleLeft;
            hl.childControlWidth = false; hl.childControlHeight = false; hl.childForceExpandWidth = false; hl.childForceExpandHeight = false;
            if (onClick != null)
            {
                var b = go.AddComponent<Button>(); b.targetGraphic = img;
                var cb = b.colors; cb.highlightedColor = new Color(1.6f, 1.4f, 0.8f); b.colors = cb;
                b.onClick.AddListener(() => onClick());
            }
            return go.transform;
        }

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

        static void HeroCard(int place, Actor a)
        {
            long id = a.getID();
            var card = Card(44, place == 1 ? new Color(1f, 0.82f, 0.3f, 0.25f) : new Color(0, 0, 0, 0.22f), () => Legends.GoTo(true, id));
            var n = T(card, 10, 14); n.alignment = TextAnchor.MiddleCenter; n.text = "<b>" + place + "</b>";
            Pic(card, Portrait(a), 24);
            var sid = Jianghu.GetSect(a);
            Pic(card, EditorTabs.Icon(sid != "" ? "sect_" + sid : "sect_none"), 18);
            var sd = Jianghu.GetSectDef(sid);
            int r = NgdData.GetRank(a);
            var t = T(card, 8, 104);
            t.text = "<b>" + Jianghu.DisplayName(a) + "</b>\n"
                + (sd != null ? "<color=" + sd.Color + ">" + Jianghu.SectName(sid) + "</color> " : "")
                + (r >= 0 ? "<color=" + NgdData.RankColors[r] + ">" + NgdData.RankNames[r] + "</color>" : "") + "\n"
                + "<color=#7affe0>" + LM.Get("ngd_jh_qi") + " " + Jianghu.Qi(a) + "</color>  <color=#ffd76a>CP " + Num.Short(NgdData.CombatPower(a)) + "</color>";
        }

        public static void OpenWindow()
        {
            EnsureWindow();
            for (int i = _list.childCount - 1; i >= 0; i--) UnityEngine.Object.Destroy(_list.GetChild(i).gameObject);

            // ---- ปุ่มเทพ
            var br = Card(24, new Color(0, 0, 0, 0), null);
            foreach (var (key, act) in new (string, Action)[] {
                ("ngd_jh_btn_tourney", () => { var c = Jianghu.Tournament(true); EditorTabs.Toast(c != null ? "★ " + c.getName() : LM.Get("ngd_jh_no_fighters")); }),
                ("ngd_jh_btn_rand_duel", () => { var l = Jianghu.MartialArtists().OrderBy(_ => UnityEngine.Random.value).Take(2).ToList(); if (l.Count == 2) Jianghu.Duel(l[0], l[1]); }) })
            {
                var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, br);
                var k = key; var ac = act;
                b.Setup(() => { try { ac(); } catch (Exception e) { NgdMod.LogOnce("jh window: " + e.Message); } OpenWindow(); }, null, LM.Get(k), new Vector2(84, 20));
                b.Text.font = LocalizedTextManager.current_font; b.Text.fontSize = 8;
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
                var card = Card(44, new Color(Hex(s.Color).r, Hex(s.Color).g, Hex(s.Color).b, 0.16f), goId >= 0 ? (Action)(() => Legends.GoTo(true, goId)) : null);
                Pic(card, EditorTabs.Icon("sect_" + s.Id), 28);
                var t = T(card, 8, 140);
                t.text = "<b><color=" + s.Color + ">" + Jianghu.SectName(s.Id) + "</color></b>  <color=" + Jianghu.AlignColor(s.Align) + ">" + Jianghu.AlignName(s.Align) + "</color>\n"
                    + LM.Get("ngd_jh_hq") + ": " + (hq != null ? hq.name : "-") + "   " + LM.Get("ngd_jh_members") + ": " + mem.Count + "\n"
                    + LM.Get("ngd_jh_pos_3") + ": " + (lead != null ? Jianghu.DisplayName(lead) : "-");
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
                var row = Card(26, new Color(0, 0, 0, id >= 0 ? 0.18f : 0.08f), id >= 0 ? (Action)(() => Legends.GoTo(true, gid)) : null);
                var tt = T(row, 8, 170); tt.text = text;
            }
            ScrollWindow.showWindow(WindowId);
        }
    }
}
