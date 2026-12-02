using System;
using System.Linq;
using NeoModLoader.General;
using NeoModLoader.General.UI;
using NeoModLoader.General.UI.Prefabs;
using UnityEngine;
using UnityEngine.UI;

namespace NgaodaraPack
{
    /// <summary>หน้าต่าง "ราชสำนัก": ทุกอาณาจักร · คลังหลวง · เสถียรภาพ · กษัตริย์ · รัชทายาท · สภาขุนนาง · สนธิสัญญา/พันธมิตร</summary>
    public static class RealmUI
    {
        const string WindowId = "ngd_realm";
        static ScrollWindow _win;
        static Transform _list;

        static void EnsureWindow()
        {
            if (_win != null) return;
            _win = WindowCreator.CreateEmptyWindow(WindowId, WindowId, "ngd/realm");
            var content = _win.transform.Find("Background/Scroll View/Viewport/Content");
            var fit = content.gameObject.GetComponent<ContentSizeFitter>() ?? content.gameObject.AddComponent<ContentSizeFitter>();
            fit.verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            var vlg = content.gameObject.GetComponent<VerticalLayoutGroup>() ?? content.gameObject.AddComponent<VerticalLayoutGroup>();
            vlg.padding = new RectOffset(6, 6, 6, 8); vlg.spacing = 3;
            vlg.childControlHeight = true; vlg.childControlWidth = true; vlg.childForceExpandHeight = false; vlg.childForceExpandWidth = false;
            vlg.childAlignment = TextAnchor.UpperCenter;
            _list = content;
        }

        static string StabColor(int s) => s >= 70 ? "#9aff9a" : s >= 40 ? "#ffd76a" : "#ff7a7a";

        public static void Open()
        {
            EnsureWindow();
            for (int i = _list.childCount - 1; i >= 0; i--) UnityEngine.Object.Destroy(_list.GetChild(i).gameObject);
            NgdUi.ListHeader(_list, "ngd_rk_title");
            var ks = Realm.Kingdoms().OrderByDescending(k => k.getPopulationPeople()).ToList();
            if (ks.Count == 0)
            {
                var c0 = NgdUi.ListCard(_list, 22, "ui_card", new Color(0, 0, 0, 0.3f), null);
                NgdUi.ListText(c0, 178, 8).text = "<color=#aaaaaa>" + LM.Get("ngd_rk_none") + "</color>";
            }
            foreach (var k in ks)
            {
                long capId = k.capital != null ? k.capital.getID() : -1;
                var kk = k;
                var card = NgdUi.ListCard(_list, 70, "ui_card_light", new Color(0.55f, 0.48f, 0.3f, 0.5f),
                    () => { try { var t = kk.capital?.getTile(false); if (t != null) { ScrollWindow.hideAllEvent(false); World.world.locatePosition(t.posV3); } } catch { } });
                var t = NgdUi.ListText(card, 178, 8);
                int st = Realm.Stability(k);
                var heir = Realm.Heir(k);
                var nobles = Realm.Nobles(k);
                string treat = string.Join(", ", ks.Where(o => o != k && Realm.HasTreaty(k, o)).Select(o => o.name));
                string ally = k.getAlliance() != null ? string.Join(", ", k.getAlliance().kingdoms_list.Where(o => o != k).Select(o => o.name)) : "";
                t.text = "<b><color=#ffd76a>" + k.name + "</color></b>  <color=#a8a8a0>" + string.Format(LM.Get("ngd_rk_pop"), k.getPopulationPeople(), k.countCities()) + "</color>\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_rk_king") + ":</color> " + (k.hasKing() ? Legends.FullName(k.king) : "<color=#ff7a7a>" + LM.Get("ngd_rk_vacant") + "</color>")
                    + "   <color=#c2c4b2>" + LM.Get("ngd_rk_heir") + ":</color> " + (heir != null ? heir.getName() : "-") + "\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_rk_treasury") + ":</color> <color=#ffd76a>" + Num.Short(Realm.Treasury(k)) + "</color>"
                    + "   <color=#c2c4b2>" + LM.Get("ngd_rk_stability") + ":</color> <color=" + StabColor(st) + ">" + st + "</color>\n"
                    + "<color=#c2c4b2>" + LM.Get("ngd_rk_nobles") + ":</color> "
                    + (nobles.Count == 0 ? "-" : string.Join(", ", nobles.Select(n => n.getName() + " <color=" + StabColor(Realm.NobleLoyalty(k, n)) + ">(" + Realm.NobleLoyalty(k, n) + ")</color>")))
                    + (treat.Length > 0 ? "\n<color=#c2c4b2>" + LM.Get("ngd_rk_treaties") + ":</color> " + treat : "")
                    + (ally.Length > 0 ? "\n<color=#c2c4b2>" + LM.Get("ngd_rk_allies") + ":</color> " + ally : "");
                NgdUi.FitCard(card, t, 70);
            }
            ScrollWindow.showWindow(WindowId);
        }
    }
}
