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
    /// แท็บข้างของหน้าต่างเมือง (โคลนแท็บของเกม)
    ///   1) คลังเมือง: ทรัพยากรทุกชนิดของเกม แยกหมวด อาหาร/วัตถุดิบ/ของมีค่า เลือกจำนวน +10/+100/+1000/ลบ แล้วกดไอคอน
    ///   2) การปกครอง: ทอง เร่งวิจัย/ยุค ชื่อเสียงกิลด์ ล้างวิกฤต/หนี้ กวาดล้างลัทธิ รอยแยก มหันตภัย
    ///   3) โรงตีเหล็กเทพ: หลอมชิ้นเซ็ต/อาวุธเทพให้ฮีโร่ของเมือง
    /// หน้าตาใช้ชุด UI กลาง NgdUi (EditorTabs.cs)
    /// </summary>
    public static class CityTabs
    {
        const float W = 206f;
        public const string TabStock = "ngd_tab_city_stock", TabGov = "ngd_tab_city_gov", TabForge = "ngd_tab_city_forge", TabQuest = "ngd_tab_city_quest";
        static City _city;
        public static City Target => _city;
        static WindowMetaTabButtonsContainer _cont;
        static readonly Dictionary<string, WindowMetaTab> _tabs = new Dictionary<string, WindowMetaTab>();
        static int _step = 100;
        static readonly Dictionary<int, SimpleButton> _stepBtns = new Dictionary<int, SimpleButton>();
        static readonly Dictionary<string, Text> _amounts = new Dictionary<string, Text>();
        static Text _stockHeader, _govHeader, _forgeHeader, _forgeSet, _forgeRelic, _bmText;
        static Text _lnPop, _lnGold, _lnFood;
        static Text _lnEra, _lnResearch, _lnGovGold, _lnDebt, _lnCrisis, _lnGuild, _lnCult, _govHq;
        static Text _lnForgeEra, _lnForge, _lnHero, _lnNext, _lnWielder;

        public static void Inject(CityWindow w, City c)
        {
            _city = c;
            var cont = w.GetComponentsInChildren<WindowMetaTabButtonsContainer>(true).FirstOrDefault(x => x.name == "Tabs")
                       ?? w.GetComponentInChildren<WindowMetaTabButtonsContainer>(true);
            if (cont == null) { NgdMod.LogOnce("city tabs: container not found"); return; }
            if (_cont != cont || !_tabs.ContainsKey(TabStock) || _tabs[TabStock] == null)
            {
                _cont = cont; _tabs.Clear(); _amounts.Clear(); _stepBtns.Clear();
                var tpl = cont.GetComponentsInChildren<WindowMetaTab>(true).FirstOrDefault(t => t.name != "MainTab" && t.gameObject.activeSelf)
                          ?? cont.GetComponentsInChildren<WindowMetaTab>(true).FirstOrDefault();
                var content = w.transform.Find("Background/Scroll View/Viewport/Content");
                if (tpl == null || content == null) { NgdMod.LogOnce("city tabs: template/content missing"); return; }
                TwoColumns(cont, 4);
                MakeTab(cont, tpl, content, TabStock, "tab_city_stock", BuildStock);
                MakeTab(cont, tpl, content, TabGov, "tab_city_gov", BuildGov);
                MakeTab(cont, tpl, content, TabForge, "tab_city_forge", BuildForge);
                MakeTab(cont, tpl, content, TabQuest, "tab_city_quest", QuestBoard.BuildTab);
                content.gameObject.AddComponent<CityTabsUpdater>();
            }
            Refresh();
        }

        public static void ShowTab(string id)
        {
            try { if (_cont != null && _tabs.TryGetValue(id, out var t) && t != null) _cont.showTab(t); }
            catch (Exception e) { NgdMod.LogOnce("city show tab: " + e.Message); }
        }

        /// <summary>แท็บเกินความสูงหน้าต่าง → ขึ้นแถวที่ 2 ด้านนอก</summary>
        internal static void TwoColumns(WindowMetaTabButtonsContainer cont, int adding)
        {
            var grid = cont.GetComponent<GridLayoutGroup>();
            if (grid == null) return;
            int rows = 0;
            foreach (Transform ch in cont.transform) if (ch.gameObject.activeSelf) rows++;
            if (rows + adding <= 10) return;
            grid.startAxis = GridLayoutGroup.Axis.Vertical;
            grid.startCorner = GridLayoutGroup.Corner.UpperRight;
            grid.constraint = GridLayoutGroup.Constraint.FixedRowCount;
            grid.constraintCount = Math.Max(1, rows);
            // เริ่มจากขวา (แถวเดิมของเกมอยู่ติดหน้าต่าง) แล้วเลื่อนทั้งกลุ่มไปซ้าย 1 แถว ให้แถวเดิมอยู่ที่เดิม
            var rt = (RectTransform)cont.transform;
            rt.anchoredPosition -= new Vector2(grid.cellSize.x + grid.spacing.x, 0);
        }

        static void MakeTab(WindowMetaTabButtonsContainer cont, WindowMetaTab tpl, Transform content, string id, string icon, Action<Transform> build)
        {
            var go = UnityEngine.Object.Instantiate(tpl.gameObject, cont.transform);
            go.name = id;
            var tab = go.GetComponent<WindowMetaTab>();
            var iconImg = go.transform.Find("Icon")?.GetComponent<Image>();
            if (iconImg != null) iconImg.sprite = EditorTabs.Icon(icon);
            var tip = go.GetComponent<TipButton>();
            if (tip != null) { tip.textOnClick = id; tip.textOnClickDescription = id + "_desc"; }
            tab._worldtip_text = LM.Get(id);
            tab.tab_action = new WindowMetaTabEvent();
            tab.tab_action.AddListener(t => cont.showTab(t));
            var root = NgdUi.TabRoot(content, id + "_content");
            build(root);
            root.gameObject.SetActive(false);
            tab.tab_elements = new List<Transform> { root };
            if (!cont._tabs.Contains(tab)) cont._tabs.Add(tab);
            _tabs[id] = tab;
        }

        /// <summary>หัวการ์ดเมือง: ไอคอนแท็บ + ชื่อเมือง (ตัวหนา)</summary>
        static Text CityHead(Transform g, string icon)
        {
            var r = EditorTabs.Row(g, 18);
            EditorTabs.Img(r, EditorTabs.Icon(icon), 16);
            var t = EditorTabs.Txt(r, NgdUi.Inner(g) - 20, 18, 9, TextAnchor.MiddleLeft);
            NgdUi.Fit1(t, 9);
            return t;
        }

        // ------------------------------------------------ คลังเมือง
        static bool IsFood(ResourceAsset r) => r.type == ResType.Food || r.type == ResType.Ingredient_Food;
        static bool IsMaterial(ResourceAsset r) => r.type == ResType.Strategic || r.type == ResType.Ingredient;

        static void BuildStock(Transform p)
        {
            EditorTabs.Title(p, "ngd_city_stock_title");
            var hg = NgdUi.Group(p, "ui_card_gold");
            _stockHeader = CityHead(hg, "tab_city_stock");
            _lnPop = NgdUi.StatLine(hg, "ui_i_people", LM.Get("ngd_city_pop"));
            _lnGold = NgdUi.StatLine(hg, "ui_i_coin", LM.Get("ngd_city_gold"));
            _lnFood = NgdUi.StatLine(hg, "ui_i_food", LM.Get("ngd_city_food_total"));

            // ---- เลือกจำนวน (ทอง = ที่เลือกอยู่)
            EditorTabs.Section(p, "ngd_city_sec_amount");
            var ga = NgdUi.Group(p);
            var sr = EditorTabs.Row(ga, 22);
            NgdUi.Label(EditorTabs.Txt(sr, 40, 20, 8, TextAnchor.MiddleLeft), LM.Get("ngd_city_amount"));
            foreach (var n in new[] { 10, 100, 1000, -1 })
            {
                int nn = n;
                _stepBtns[n] = EditorTabs.TxtBtn(sr, n < 0 ? LM.Get("ngd_city_take") : "+" + n, 38, n < 0 ? "ngd_city_take" : "ngd_city_amount", () => { _step = nn; Refresh(); }, 20);
            }
            var all = AssetManager.resources.list.Where(r => r != null && !string.IsNullOrEmpty(r.path_icon) && Sprite(r) != null).ToList();
            Group(p, "ngd_city_food", all.Where(IsFood).ToList());
            Group(p, "ngd_city_materials", all.Where(IsMaterial).ToList());
            Group(p, "ngd_city_valuables", all.Where(r => !IsFood(r) && !IsMaterial(r)).ToList());
            EditorTabs.Spacer(p, 2);
            var fg = NgdUi.Group(p, "ui_card_gold");
            var fr = EditorTabs.Row(fg, 24);
            NgdUi.Paint(Big(fr, "ngd_city_fill_all", () => { foreach (var r in all) Give(r.id, Math.Abs(_step)); }), Tone.Green);
            NgdUi.Paint(Big(fr, "ngd_city_food_all", () => { foreach (var r in all.Where(IsFood)) Give(r.id, Math.Abs(_step)); }), Tone.Green);
        }

        static Sprite Sprite(ResourceAsset r) => SpriteTextureLoader.getSprite("ui/Icons/" + r.path_icon);

        static void Group(Transform p, string key, List<ResourceAsset> list)
        {
            if (list.Count == 0) return;
            EditorTabs.Section(p, key);
            var g = NgdUi.Group(p);
            Transform row = null;
            for (int i = 0; i < list.Count; i++)
            {
                if (i % 7 == 0) row = EditorTabs.Row(g, 28);
                var r = list[i]; var id = r.id;
                var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, row);
                b.Setup(() => Give(id, _step), Sprite(r), null, new Vector2(26, 26));
                b.name = "res_" + id;
                NgdUi.Paint(b, Tone.Dark);
                b.TipButton.SetTextTooltip(() => LocalizedTextManager.stringExists(id) ? LM.Get(id) : id, () => LM.Get("ngd_city_res_tip"), true);
                var t = EditorTabs.Txt(b.transform, 26, 26, 7, TextAnchor.LowerRight);
                t.horizontalOverflow = HorizontalWrapMode.Overflow;
                t.fontStyle = FontStyle.Bold;
                var ol = t.gameObject.AddComponent<Outline>(); ol.effectColor = new Color(0, 0, 0, 0.8f); ol.effectDistance = new Vector2(1, -1);
                var rt = t.rectTransform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = new Vector2(1, 0); rt.offsetMax = new Vector2(-1, 0);
                _amounts[id] = t;
            }
        }

        static void Give(string id, int n)
        {
            var c = _city;
            if (c == null || !c.isAlive()) return;
            try
            {
                if (n < 0) { int have = c.getResourcesAmount(id); if (have > 0) c.takeResource(id, have); }
                else
                {
                    int added = AddSpread(c, id, n);
                    if (added < n) EditorTabs.Toast(string.Format(LM.Get("ngd_city_storage_full"), added, n));
                }
            }
            catch (Exception e) { NgdMod.LogOnce("city give " + id + ": " + e.Message); }
            Refresh();
        }

        /// <summary>คลังแต่ละหลังเก็บได้ไม่เกิน maximum ของทรัพยากร: กระจายใส่หลายคลังจนครบหรือเต็มทั้งเมือง</summary>
        public static int AddSpread(City c, string id, int n)
        {
            int start = c.getResourcesAmount(id), left = n;
            for (int k = 0; k < 40 && left > 0; k++)
            {
                int b0 = c.getResourcesAmount(id);
                c.addResourcesToRandomStockpile(id, left);
                left -= c.getResourcesAmount(id) - b0;
            }
            return c.getResourcesAmount(id) - start;
        }

        // ------------------------------------------------ การปกครอง
        static void BuildGov(Transform p)
        {
            EditorTabs.Title(p, "ngd_city_gov_title");
            var hg = NgdUi.Group(p, "ui_card_gold");
            _govHeader = CityHead(hg, "tab_city_gov");
            _lnEra = NgdUi.StatLine(hg, "era_forward", LM.Get("ngd_ln_era"));
            _lnResearch = NgdUi.StatLine(hg, "ui_i_book", LM.Get("ngd_ln_research"));
            _lnGovGold = NgdUi.StatLine(hg, "ui_i_coin", LM.Get("ngd_city_gold"));
            _lnDebt = NgdUi.StatLine(hg, "ui_i_scroll", LM.Get("ngd_row_debt"));
            _lnCrisis = NgdUi.StatLine(hg, "ui_i_warn", LM.Get("ngd_row_crisis"));
            _lnGuild = NgdUi.StatLine(hg, "ui_i_flag", LM.Get("ngd_ln_guild"));
            _lnCult = NgdUi.StatLine(hg, "eye", LM.Get("ngd_cultist"));
            _govHq = EditorTabs.Txt(hg, W, 12, 8, TextAnchor.UpperLeft);

            EditorTabs.Section(p, "ngd_city_sec_wealth");
            var g1 = NgdUi.Group(p);
            var r1 = EditorTabs.Row(g1, 24);
            NgdUi.Paint(Big(r1, "ngd_city_gold100", () => AddSpread(_city, "gold", 100)), Tone.Gold);
            NgdUi.Paint(Big(r1, "ngd_city_gold1000", () => AddSpread(_city, "gold", 1000)), Tone.Gold);
            var r2 = EditorTabs.Row(g1, 24);
            Big(r2, "ngd_city_clear_crisis", () => Economy.Set(_city, "crisis", 0));
            Big(r2, "ngd_city_clear_debt", () => { Economy.Set(_city, "debt", 0); Economy.Set(_city, "debt_late", 0); });

            EditorTabs.Section(p, "ngd_city_sec_progress");
            var g2 = NgdUi.Group(p);
            var r3 = EditorTabs.Row(g2, 24);
            NgdUi.Paint(Big(r3, "ngd_city_era_up", () =>
            {
                int e = Mathf.Min(Eras.CityEra(_city) + 1, Eras.Ids.Length - 1);
                Economy.Set(_city, "research", Math.Max(Eras.Research(_city), Eras.ResearchNeeded[e]));
            }), Tone.Blue);
            Big(r3, "ngd_city_research", () => Economy.Set(_city, "research", Eras.Research(_city) + 500));
            var r4 = EditorTabs.Row(g2, 24);
            Big(r4, "ngd_city_fame", () => _city.data.set("ngd_guild_fame", GuildSystem.Fame(_city) + 50));
            Big(r4, "ngd_city_purge_cult", () =>
            {
                if (Economy.ByCity.TryGetValue(_city.getID(), out var ppl))
                    foreach (var a in ppl) if (a != null && a.isAlive()) { a.data.set("ngd_cult", false); a.data.set("ngd_cult_exposed", false); }
            });

            EditorTabs.Section(p, "ngd_sec_danger");
            var g3 = NgdUi.Group(p);
            var r5 = EditorTabs.Row(g3, 24);
            NgdUi.Paint(Big(r5, "ngd_city_rift", () => Rifts.OpenNear(_city, -1)), Tone.Purple);
            NgdUi.Paint(Big(r5, "ngd_city_calamity", () => Calamity.Spawn(_city)), Tone.Red);
        }

        // ------------------------------------------------ โรงตีเหล็กเทพ
        static void BuildForge(Transform p)
        {
            EditorTabs.Title(p, "ngd_city_forge_title");
            var hg = NgdUi.Group(p, "ui_card_gold");
            _forgeHeader = CityHead(hg, "tab_city_forge");
            _lnForgeEra = NgdUi.StatLine(hg, "era_forward", LM.Get("ngd_ln_era"));
            _lnForge = NgdUi.StatLine(hg, "ui_i_anvil", LM.Get("ngd_ln_forge"));
            _lnHero = NgdUi.StatLine(hg, "champion", LM.Get("ngd_forge_hero").TrimEnd(':', ' '));

            EditorTabs.Section(p, "ngd_forge_sec_set");
            var g1 = NgdUi.Group(p);
            _lnNext = NgdUi.StatLine(g1, "tab_armory", LM.Get("ngd_forge_next").TrimEnd(':', ' '));
            _forgeSet = EditorTabs.Txt(g1, W, 12, 8, TextAnchor.UpperLeft);
            var r1 = EditorTabs.Row(g1, 24);
            NgdUi.Paint(Big(r1, "ngd_forge_craft_set", () => Report(Forge.CraftSet(_city, out var h, out var it), h, it), false), Tone.Gold);
            Big(r1, "ngd_forge_fill_set", () => Fill(Forge.SetCost));

            EditorTabs.Section(p, "ngd_forge_sec_relic");
            var g2 = NgdUi.Group(p);
            _lnWielder = NgdUi.StatLine(g2, "p_relic", LM.Get("ngd_forge_for").TrimEnd(':', ' '));
            _forgeRelic = EditorTabs.Txt(g2, W, 12, 8, TextAnchor.UpperLeft);
            var r2 = EditorTabs.Row(g2, 24);
            NgdUi.Paint(Big(r2, "ngd_forge_craft_relic", () => Report(Forge.CraftRelic(_city, out var h, out var it), h, it), false), Tone.Gold);
            Big(r2, "ngd_forge_fill_relic", () => Fill(Forge.RelicCost));

            EditorTabs.Section(p, "ngd_bm_sec");
            var g3 = NgdUi.Group(p);
            _bmText = EditorTabs.Txt(g3, W, 12, 8, TextAnchor.UpperLeft);
            var r3 = EditorTabs.Row(g3, 24);
            NgdUi.Paint(Big(r3, "ngd_bm_give", () =>
            {
                var o = GearPlus.Offers(_city);
                var hero = Forge.Residents(_city).Where(Progression.Official).OrderByDescending(NgdData.CombatPower).FirstOrDefault();
                if (o.Count == 0 || hero == null) { EditorTabs.Toast("✖ " + LM.Get("ngd_bm_nothing")); return; }
                if (GearPlus.Buy(hero, o[0].kind, o[0].id, _city)) { o.RemoveAt(0); _city.data.set("ngd_bm", string.Join(";", o.Select(x => x.kind + ":" + x.id + ":" + x.price))); }
            }, false), Tone.Purple);
            Big(r3, "ngd_bm_restock", () => GearPlus.Restock(_city));
        }

        static void Fill((string id, int n)[] cost)
        {
            Forge.FillDeposit(_city, cost);
        }

        static void Report(string err, Actor hero, string item)
        {
            if (err == null) EditorTabs.Toast("✔ " + string.Format(LM.Get("ngd_forge_done"), LM.Get("item_" + item), hero?.getName()));
            else EditorTabs.Toast("✖ " + LM.Get(err));
        }

        static SimpleButton Big(Transform parent, string key, Action act, bool toast = true)
        {
            var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, parent);
            b.Setup(() =>
            {
                if (_city == null || !_city.isAlive()) return;
                try { act(); if (toast) EditorTabs.Toast("✔ " + LM.Get(key)); } catch (Exception e) { NgdMod.LogOnce("city act: " + e); }
                Refresh();
            }, null, LM.Get(key), new Vector2(99, 22));
            b.name = "btn_" + key;
            NgdUi.StyleLabel(b.Text, 8);
            b.TipButton.SetTextTooltip(() => LM.Get(key), () => EditorTabs.Desc(key), true);
            return b;
        }

        static void SetIfChanged(Text t, string s) { if (t != null && t.text != s) t.text = s; }

        /// <summary>ข้อความหลายบรรทัด: เปลี่ยนแล้วปรับความสูงให้พอดี (ซ่อนถ้าว่าง)</summary>
        static void SetBlock(Text t, string s)
        {
            if (t == null) return;
            if (t.text != s) { t.text = s; NgdUi.FitText(t, 0); }
            bool on = !string.IsNullOrEmpty(s);
            if (t.gameObject.activeSelf != on) t.gameObject.SetActive(on);
        }

        public static void Refresh()
        {
            var c = _city;
            if (c == null || !c.isAlive() || _stockHeader == null) return;
            foreach (var kv in _amounts) if (kv.Value != null) { int n = c.getResourcesAmount(kv.Key); SetIfChanged(kv.Value, n <= 0 ? "" : n >= 1000 ? (n / 1000f).ToString("0.#") + "k" : n.ToString()); }
            foreach (var kv in _stepBtns) if (kv.Value != null) NgdUi.Paint(kv.Value, kv.Key == _step ? (kv.Key < 0 ? Tone.Red : Tone.Gold) : Tone.Dark);
            string name = "<b>" + c.name + "</b>";
            SetIfChanged(_stockHeader, name);
            SetIfChanged(_lnPop, Num.Short(c.getPopulationPeople()));
            SetIfChanged(_lnGold, "<color=#ffd76a>" + Num.Short(Economy.Gold(c)) + "</color>");
            SetIfChanged(_lnFood, Num.Short(Economy.FoodOf(c)));
            try { QuestBoard.Refresh(c); } catch (Exception e) { NgdMod.LogOnce("quest board: " + e.Message); }
            if (_forgeHeader != null)
            {
                var hs = Forge.BestHero(c, Forge.SetRank);
                var hr = Forge.BestHero(c, Forge.RelicRank);
                SetIfChanged(_forgeHeader, name);
                SetIfChanged(_lnForgeEra, Eras.Name(Eras.CityEra(c)));
                SetIfChanged(_lnForge, Forge.HasForge(c) ? "<color=#8aff8a>" + LM.Get("ngd_forge_has_forge") + "</color>" : "<color=#ff8a8a>" + LM.Get("ngd_ln_no") + "</color>");
                SetIfChanged(_lnHero, hs != null ? hs.getName() + " <color=" + NgdData.RankColors[NgdData.GetRank(hs)] + ">" + NgdData.RankNames[NgdData.GetRank(hs)] + "</color>" : "<color=#888888>-</color>");
                string next = hs != null ? Forge.NextSetPiece(hs) : null;
                SetIfChanged(_lnNext, next != null ? LM.Get("item_" + next) : hs != null ? "<color=#8aff8a>" + LM.Get("ngd_forge_set_full") + "</color>" : "<color=#888888>-</color>");
                SetBlock(_forgeSet, (Forge.HasForge(c) ? "" : "<color=#ff8a8a>" + LM.Get("ngd_forge_no_forge") + "</color>\n") + Forge.CostText(c, Forge.SetCost));
                SetIfChanged(_lnWielder, hr != null ? hr.getName() : "<color=#888888>-</color>");
                SetBlock(_forgeRelic, Forge.CostText(c, Forge.RelicCost));
                if (_bmText != null)
                {
                    var offers = GearPlus.Offers(c);
                    SetBlock(_bmText, !GearPlus.HasBlackMarket(c) ? "<color=#a8a8a0>" + LM.Get("ngd_bm_closed") + "</color>"
                        : offers.Count == 0 ? "<color=#a8a8a0>" + LM.Get("ngd_bm_empty") + "</color>"
                        : string.Join("\n", offers.Select(o => "• " + (o.kind == "rune" ? GearPlus.RuneName(o.id) + " <color=#a8a8a0>(" + LM.Get("ngd_bm_kind_rune") + ")</color>"
                                                                   : LM.Get("item_" + o.id) + (o.kind == "cursed" ? " <color=#c58cff>(" + LM.Get("ngd_bm_kind_cursed") + ")</color>" : " <color=#ffd76a>(" + LM.Get("ngd_bm_kind_relic") + ")</color>"))
                                                            + "  <color=#ffd76a>" + o.price + "G</color>")));
                }
            }
            if (_govHeader != null)
            {
                SetIfChanged(_govHeader, name);
                SetIfChanged(_lnEra, Eras.Name(Eras.CityEra(c)));
                SetIfChanged(_lnResearch, Num.Short(Eras.Research(c)));
                SetIfChanged(_lnGovGold, "<color=#ffd76a>" + Num.Short(Economy.Gold(c)) + "</color>");
                int debt = Economy.Get(c, "debt"), crisis = Economy.Get(c, "crisis");
                SetIfChanged(_lnDebt, debt > 0 ? "<color=#ff9a6a>" + Num.Short(debt) + "</color>" : "0");
                SetIfChanged(_lnCrisis, crisis > 0 ? "<color=#ff6060>" + crisis + "</color>" : "<color=#8aff8a>" + LM.Get("ngd_ln_no") + "</color>");
                SetIfChanged(_lnGuild, GuildSystem.HasGuild(c) ? LM.Get("ngd_guild_tier_" + GuildSystem.GuildTier(c)) + "  <color=#a8a8a0>(" + GuildSystem.Fame(c) + ")</color>"
                    : GuildSystem.GuildUnderConstruction(c) ? "<color=#ffd76a>" + LM.Get("ngd_guild_building") + "</color>"
                    : "<color=#a8a8a0>" + string.Format(LM.Get("ngd_guild_none"), c.getPopulationPeople(), GuildSystem.MinPopulation) + "</color>");
                int cult = Cult.CountIn(c);
                SetIfChanged(_lnCult, cult > 0 ? "<color=#c070f0>" + cult + "</color>" : "0");
                SetBlock(_govHq, string.Join("\n", Jianghu.Sects.Where(s => Jianghu.HQ(s.Id) == c).Select(s => "<color=" + s.Color + ">◆ " + LM.Get("ngd_jh_hq") + ": " + Jianghu.SectName(s.Id) + "</color>")));
            }
        }
    }

    public class CityTabsUpdater : MonoBehaviour
    {
        float _t;
        void Update()
        {
            _t += Time.unscaledDeltaTime;
            if (_t < 0.5f) return;
            _t = 0;
            try
            {
                var sel = SelectedMetas.selected_city;
                if (sel != null && sel.isAlive() && sel != CityTabs.Target) CityTabs.Inject(GetComponentInParent<CityWindow>(), sel);
                else CityTabs.Refresh();
            }
            catch (Exception e) { NgdMod.LogOnce("city tabs refresh: " + e.Message); }
        }
    }
}
