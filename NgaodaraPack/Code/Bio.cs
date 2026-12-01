using System;
using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;
using UnityEngine.UI;

namespace NgaodaraPack
{
    /// <summary>
    /// ชีวประวัติฮีโร่: บันทึกเส้นทางชีวิตของแต่ละคน (ข้อมูลตัวละคร "ngd_bio" อยู่ในเซฟ)
    ///   รับเหตุการณ์อัตโนมัติจากพงศาวดาร (Legends.Record ที่ระบุตัวคน) + ตื่นพลัง ทะลวงแรงค์ ภารกิจกิลด์ สัตว์คู่ใจ ฯลฯ
    ///   แสดงในแท็บ "ชีวประวัติ" ของหน้าต่างตัวละคร
    /// </summary>
    public static class Bio
    {
        public const int Max = 40;

        public static List<(int year, string text)> Entries(Actor a)
        {
            a.data.get("ngd_bio", out string raw, "");
            var l = new List<(int, string)>();
            if (string.IsNullOrEmpty(raw)) return l;
            foreach (var line in raw.Split('\n'))
            {
                int k = line.IndexOf('|');
                if (k <= 0) continue;
                if (int.TryParse(line.Substring(0, k), out int y)) l.Add((y, line.Substring(k + 1)));
            }
            return l;
        }

        public static void Add(Actor a, string text)
        {
            if (a == null || a.data == null || string.IsNullOrEmpty(text)) return;
            try
            {
                var l = Entries(a);
                int year = Eras.WorldYear();
                string clean = text.Replace("\n", " ").Replace("|", " ");
                if (l.Count > 0 && l[0].text == clean) return;   // กันซ้ำติดกัน
                l.Insert(0, (year, clean));
                if (l.Count > Max) l.RemoveRange(Max, l.Count - Max);
                a.data.set("ngd_bio", string.Join("\n", l.Select(e => e.year + "|" + e.text)));
            }
            catch (Exception e) { NgdMod.LogOnce("bio add: " + e.Message); }
        }

        public static void AddKey(Actor a, string key, params object[] args)
        {
            try { Add(a, string.Format(LM.Get(key), args)); } catch { Add(a, key); }
        }

        // =============================================================== แท็บ "ชีวประวัติ"
        const float W = 206f;
        public const string TabId = "ngd_tab_bio";
        static Transform _root;
        static string _sig = "";

        public static void BuildTab(Transform p) { _root = p; EditorTabs.Title(p, "ngd_bio_title"); }

        static Text Para(Transform p, string text, int size = 8)
        {
            var t = EditorTabs.Txt(p, W, 12, size, TextAnchor.UpperLeft);
            t.text = text; NgdUi.FitText(t, 0);
            return t;
        }

        public static void Refresh(Actor a)
        {
            if (_root == null || a == null) return;
            if (!_root.gameObject.activeInHierarchy && _sig != "") return;
            a.data.get("ngd_bio", out string raw, "");
            string sig = a.getID() + "|" + raw.GetHashCode() + "|" + a.getAge() + "|" + a.data.kills + "|" + SkillTree.Thai;
            if (sig == _sig) return;
            _sig = sig;
            for (int i = _root.childCount - 1; i >= 1; i--) UnityEngine.Object.Destroy(_root.GetChild(i).gameObject);
            var p = _root;

            // ---- ตัวตน
            var hg = NgdUi.Group(p, "ui_card_gold");
            string jt = Jianghu.JTitle(a);
            Para(hg, "<b>" + Legends.FullName(a) + "</b>" + (jt != "" ? "\n<color=#ffd76a>" + jt + "</color>" : ""), 9);
            int r = NgdData.GetRank(a);
            var cls = Classes.Get(NgdData.GetClass(a));
            NgdUi.StatLine(hg, "bio_birth", LM.Get("ngd_bio_born")).text = string.Format(LM.Get("ngd_bio_born_v"), Eras.WorldYear() - a.getAge(), a.getAge());
            NgdUi.StatLine(hg, "ui_i_people", LM.Get("ngd_bio_race")).text = a.asset != null ? LM.Get(a.asset.getLocaleID()) : "-";
            NgdUi.StatLine(hg, "tab_city_gov", LM.Get("ngd_bio_home")).text = (a.getCity()?.name ?? "-") + (a.kingdom != null && a.kingdom.isCiv() ? " / " + a.kingdom.name : "");
            NgdUi.StatLine(hg, "r_" + (r >= 0 ? NgdData.RankNames[r] : "E"), LM.Get("ngd_bio_path")).text = r >= 0
                ? "<color=" + NgdData.RankColors[r] + ">" + NgdData.RankNames[r] + " " + NgdData.GetStar(a) + "★</color> " + (cls != null ? Classes.TierName(cls, r) : "")
                : "<color=#aaaaaa>" + LM.Get("ngd_no_rank") + "</color>";
            var sect = Jianghu.GetSectDef(Jianghu.GetSect(a));
            if (sect != null) NgdUi.StatLine(hg, "sect_" + sect.Id, LM.Get("ngd_jh_sect_lbl")).text = "<color=" + sect.Color + ">" + Jianghu.SectName(sect.Id) + "</color> " + Jianghu.PositionName(a);

            // ---- ผลงาน
            EditorTabs.Section(p, "ngd_bio_sec_deeds");
            var g2 = NgdUi.Group(p);
            NgdUi.StatLine(g2, "ui_i_sword", LM.Get("ngd_bio_kills")).text = Num.Short(a.data.kills);
            NgdUi.StatLine(g2, "ui_i_crown", LM.Get("ngd_bio_renown")).text = Num.Short(a.data.renown);
            NgdUi.StatLine(g2, "ui_i_child", LM.Get("ngd_bio_children")).text = SafeChildren(a).ToString();
            NgdUi.StatLine(g2, "qi", LM.Get("ngd_jh_qi")).text = Jianghu.Qi(a) + " " + LM.Get("ngd_jh_years");
            NgdUi.StatLine(g2, "man_cloud_sword_art", LM.Get("ngd_bio_manuals")).text = Jianghu.Known(a).Count.ToString();
            var pets = Companions.PetsOf(a);
            if (pets.Count > 0) NgdUi.StatLine(g2, "companion", LM.Get("ngd_sec_companion")).text = string.Join(", ", pets.Select(x => x.getName()));
            var w = a.equipment?.weapon?.getItem()?.getAsset();
            if (w != null && Arsenal.Relics.Any(x => x.Id == w.id)) NgdUi.StatLine(g2, "p_relic", LM.Get("ngd_bio_relic")).text = "<color=#ffd76a>" + LM.Get("item_" + w.id) + "</color>";

            // ---- เส้นทางชีวิต
            EditorTabs.Section(p, "ngd_bio_sec_timeline");
            var l = Entries(a);
            var g3 = NgdUi.Group(p);
            if (l.Count == 0) Para(g3, "<color=#aaaaaa>" + LM.Get("ngd_bio_empty") + "</color>");
            else Para(g3, string.Join("\n", l.Select(e => "<color=#ffd76a>" + LM.Get("ngd_year") + " " + e.year + "</color>\n  " + e.text)));
        }

        static int SafeChildren(Actor a)
        {
            try { return a.getChildren(true).Count(); } catch { return 0; }
        }
    }
}
