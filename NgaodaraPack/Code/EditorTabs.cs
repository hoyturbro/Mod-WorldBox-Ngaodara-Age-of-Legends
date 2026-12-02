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
    /// แท็บข้างของหน้าต่าง Info (โคลนปุ่มแท็บของเกมเอง หน้าตาและการทำงานเหมือนแท็บ "นิสัย/อุปกรณ์")
    ///   1) แก้ค่าสถานะ: ค่า 7 ตัว (ช่องกรอกกว้าง) · แรงค์/ดาว · อาชีพ → แก้เป็น "ร่าง" แล้วกด บันทึก / ยกเลิก / รีเซ็ต
    ///   2) คลังอาวุธ: อาวุธเทพ · เซ็ตธาตุ (ทั้งชุด/รายชิ้น) · ชุดวัสดุ · ถอดทั้งหมด
    ///   3) พลังเทพ: ปุ่มมีชื่อกำกับ (อมตะ เปิด/ปิด, ฟื้นเลือด, อายุ, EXP, ทะลวง, สังหาร ...)
    /// หน้าตา: ใช้ชุด UI กลาง NgdUi (แถบหัวข้อมีไอคอน การ์ดพื้นเข้ม ปุ่มสีตามหน้าที่) ท้ายไฟล์นี้
    /// </summary>
    public static class EditorTabs
    {
        const float W = 206f;
        public const string TabStats = "ngd_tab_stats", TabArmory = "ngd_tab_armory", TabDivine = "ngd_tab_divine", TabSkills = "ngd_tab_skills";

        static Actor _target;
        public static Actor Target => _target;
        static WindowMetaTabButtonsContainer _cont;
        static readonly Dictionary<string, WindowMetaTab> _tabs = new Dictionary<string, WindowMetaTab>();

        // ---------- ร่างการแก้ไข ----------
        class Draft
        {
            public long[] Stats = new long[7];
            public int Rank, Star, Level;
            public string Cls, Name;
            public int[] Info = new int[InfoKeys.Length];   // อายุ ฆ่า เงิน ของปล้น ความสุข ความอิ่ม ชื่อเสียง เลือด มานา สตามินา
            public Draft Clone() => new Draft { Stats = (long[])Stats.Clone(), Rank = Rank, Star = Star, Cls = Cls, Level = Level, Name = Name, Info = (int[])Info.Clone() };
            public bool Same(Draft o) => o != null && Rank == o.Rank && Star == o.Star && Cls == o.Cls && Level == o.Level && Name == o.Name
                                         && Stats.SequenceEqual(o.Stats) && Info.SequenceEqual(o.Info);
        }

        static readonly string[] InfoKeys = { "age", "kills", "money", "loot", "happiness", "nutrition", "renown", "health", "mana", "stamina" };
        const int I_AGE = 0, I_HP = 7;
        static Draft _draft, _current;
        static readonly Dictionary<long, Draft> _original = new Dictionary<long, Draft>();

        static Draft Read(Actor a)
        {
            NgdData.EnsureStats(a);
            var d = new Draft { Rank = NgdData.GetRank(a), Star = NgdData.GetStar(a), Cls = NgdData.GetClass(a), Level = a.data.level };
            for (int i = 0; i < 7; i++) d.Stats[i] = NgdData.GetStatL(a, i);
            d.Name = a.getName();
            d.Info = new[] { a.getAge(), a.data.kills, a.data.money, a.data.loot, a.data.happiness, a.data.nutrition, a.data.renown, a.getHealth(), a.getMana(), a.data.stamina };
            return d;
        }

        // ---------- อ้างอิง UI ----------
        static Text _statsHeader, _armoryHeader, _divineHeader, _applyLabel;
        static Text _lnHp, _lnCp, _lnLv, _lnPts, _lnAge, _lnLvBonus, _lnUnsaved;
        static Text _lnRefine, _lnRefineA, _lnRunes;
        static Text _lnWeapon, _lnSet, _lnDivHp, _lnDivExp, _divTags, _petInfo;
        static Image _badge;
        static readonly TextInput[] _inputs = new TextInput[7];
        static readonly TextInput[] _infoInputs = new TextInput[10];
        static TextInput _nameInput;
        public static TextInput StatInput(int i) => _inputs[i];
        static Transform _kidsBox;
        static long _kidsFor = -1; static int _kidsCount = -1;
        static TextInput _levelInput;
        static readonly SimpleButton[] _rankBtns = new SimpleButton[11];
        static readonly SimpleButton[] _starBtns = new SimpleButton[12];
        static readonly Dictionary<string, SimpleButton> _classBtns = new Dictionary<string, SimpleButton>();
        static SimpleButton _immortalBtn, _applyBtn, _noRankBtn;
        static Text _immortalLabel;

        static readonly Color Gold = new Color(1f, 0.85f, 0.4f);
        static readonly Color DirtyCol = new Color(1f, 0.93f, 0.45f);

        public static void SetTarget(Actor a)
        {
            if (a == null) return;
            if (_target != a)
            {
                _target = a;
                _current = Read(a);
                _draft = _current.Clone();
                if (!_original.ContainsKey(a.data.id)) _original[a.data.id] = _current.Clone();
                foreach (var t in _inputs) if (t != null) t.input.SetTextWithoutNotify("");
            }
        }

        /// <summary>เรียกจาก UnitWindow.showStatsRows: ฝังแท็บ (ครั้งแรก) และผูกกับตัวที่แสดงอยู่</summary>
        public static void Inject(UnitWindow w, Actor a)
        {
            SetTarget(a);
            var cont = w.GetComponentsInChildren<WindowMetaTabButtonsContainer>(true).FirstOrDefault(c => c.name == "Tabs")
                       ?? w.GetComponentInChildren<WindowMetaTabButtonsContainer>(true);
            if (cont == null) { NgdMod.LogOnce("editor: tab container not found"); return; }
            if (_cont != cont || !_tabs.ContainsKey(TabStats) || _tabs[TabStats] == null)
            {
                _cont = cont;
                _tabs.Clear();
                Build(w, cont);
            }
            Refresh(true);
        }

        public static void ShowTab(string id)
        {
            try { if (_cont != null && _tabs.TryGetValue(id, out var t) && t != null) _cont.showTab(t); }
            catch (Exception e) { NgdMod.LogOnce("editor show tab: " + e.Message); }
        }

        static void Build(UnitWindow w, WindowMetaTabButtonsContainer cont)
        {
            var tpl = cont.GetComponentsInChildren<WindowMetaTab>(true).FirstOrDefault(t => t.name == "Traits")
                      ?? cont.GetComponentsInChildren<WindowMetaTab>(true).FirstOrDefault();
            var content = w.transform.Find("Background/Scroll View/Viewport/Content");
            if (tpl == null || content == null) { NgdMod.LogOnce("editor: template/content missing"); return; }
            CityTabs.TwoColumns(cont, 5);   // แท็บเกินความสูงหน้าต่าง → แถวที่ 2 ด้านนอก
            MakeTab(cont, tpl, content, TabStats, "tab_stats", BuildStats);
            AttachToVanillaTab(cont, content, "Equipment", TabArmory, BuildArmory);
            MakeTab(cont, tpl, content, TabDivine, "tab_divine", BuildDivine);
            MakeTab(cont, tpl, content, TabSkills, "tab_skills", BuildSkills);
            MakeTab(cont, tpl, content, JianghuUI.TabId, "jianghu", JianghuUI.BuildTab);
            MakeTab(cont, tpl, content, Bio.TabId, "tab_bio", Bio.BuildTab);
            content.gameObject.AddComponent<EditorUpdater>();
        }

        /// <summary>ใส่เนื้อหาของมอดต่อท้ายแท็บที่เกมมีอยู่แล้ว (เช่นคลังอาวุธ → แท็บ Equipment ของเกม)</summary>
        static void AttachToVanillaTab(WindowMetaTabButtonsContainer cont, Transform content, string vanillaTab, string id, Action<Transform> build)
        {
            var tab = cont.GetComponentsInChildren<WindowMetaTab>(true).FirstOrDefault(t => t.name == vanillaTab);
            if (tab == null) { NgdMod.LogOnce("vanilla tab missing: " + vanillaTab); return; }
            var root = NgdUi.TabRoot(content, id + "_content");
            build(root);
            root.gameObject.SetActive(false);
            if (tab.tab_elements == null) tab.tab_elements = new List<Transform>();
            tab.tab_elements.Add(root);
            _tabs[id] = tab;
        }

        static void MakeTab(WindowMetaTabButtonsContainer cont, WindowMetaTab tpl, Transform content, string id, string icon, Action<Transform> build)
        {
            var go = UnityEngine.Object.Instantiate(tpl.gameObject, cont.transform);
            go.name = id;
            var tab = go.GetComponent<WindowMetaTab>();
            var iconImg = go.transform.Find("Icon")?.GetComponent<Image>();
            if (iconImg != null) iconImg.sprite = Icon(icon);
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

        // =====================================================================
        // แท็บ 1: แก้ค่าสถานะ
        // =====================================================================
        static void BuildStats(Transform p)
        {
            Title(p, "ngd_editor_title");

            // ---- การ์ดหัว: ป้ายแรงค์ + ชื่อ/แรงค์/อาชีพ แล้วค่าสำคัญทีละบรรทัด
            var hero = NgdUi.Group(p, "ui_card_gold");
            var head = Row(hero, 40);
            _badge = Img(head, Icon("r_E"), 24);
            _statsHeader = Txt(head, NgdUi.Inner(hero) - 30, 40, 8, TextAnchor.MiddleLeft);
            _lnHp = NgdUi.StatLine(hero, "ui_i_heart", LM.Get("ngd_f_health"));
            _lnCp = NgdUi.StatLine(hero, "ui_i_sword", LM.Get("ngd_ln_cp"));
            _lnLv = NgdUi.StatLine(hero, "exp", LM.Get("ngd_ln_level"));
            _lnPts = NgdUi.StatLine(hero, "pts", LM.Get("ngd_ln_points"));
            _lnLvBonus = NgdUi.StatLine(hero, "plus", LM.Get("ngd_lv_bonus"));
            _lnAge = NgdUi.StatLine(hero, "ui_i_hourglass", LM.Get("ngd_age"));
            _lnUnsaved = NgdUi.StatLine(hero, "ui_i_warn", "<color=#ffe070>" + LM.Get("ngd_unsaved") + "</color>");

            // ---- ข้อมูลพื้นฐาน (ลำดับช่องกรอก: ชื่อ, อายุ, ฆ่า, ... — ชุดทดสอบอ้างอิงลำดับนี้)
            Section(p, "ngd_sec_basic");
            var gb = NgdUi.Group(p);
            var nr = Row(gb, 20);
            NgdUi.Label(Txt(nr, 36, 18, 8, TextAnchor.MiddleLeft), LM.Get("ngd_f_name"));
            _nameInput = TextField(nr, 162, v => { if (!string.IsNullOrEmpty(v.Trim())) { _draft.Name = v.Trim(); Refresh(true); } });
            for (int i = 0; i < InfoKeys.Length; i += 2)
            {
                var ir = Row(gb, 20);
                for (int k = i; k < i + 2 && k < InfoKeys.Length; k++)
                {
                    int idx = k;
                    NgdUi.Label(Txt(ir, 36, 18, 8, TextAnchor.MiddleLeft), LM.Get("ngd_f_" + InfoKeys[k]));
                    _infoInputs[k] = Input(ir, 61, v => { if (ParseBig(v, int.MaxValue, out long n)) _draft.Info[idx] = (int)Math.Max(0, n); Refresh(true); });
                }
            }

            // ---- ค่าสถานะ 7 ตัว (ปุ่ม +10 ของแถวที่ 3 = VIT ชุดทดสอบใช้ลำดับนี้)
            Section(p, "ngd_sec_stats");
            var gs = NgdUi.Group(p);
            for (int i = 0; i < 7; i++)
            {
                int idx = i;
                var r = Row(gs, 20);
                var ic = Img(r, Icon("s_" + NgdData.StatKeys[i]), 14);
                Tooltip(ic.gameObject, "ngd_stat_" + NgdData.StatKeys[i], "ngd_stat_" + NgdData.StatKeys[i] + "_desc");
                ic.raycastTarget = true;
                Txt(r, 26, 18, 9, TextAnchor.MiddleLeft).text = "<b>" + NgdData.StatNames[i] + "</b>";
                Step(TxtBtn(r, "-10", 22, "ngd_btn_minus", () => Bump(idx, -10)));
                Step(TxtBtn(r, "-", 16, "ngd_btn_minus", () => Bump(idx, -1)));
                _inputs[i] = Input(r, 72, v => { if (ParseBig(v, NgdData.StatMax, out long n)) _draft.Stats[idx] = Math.Max(1L, n); Refresh(true); });
                Step(TxtBtn(r, "+", 16, "ngd_btn_plus", () => Bump(idx, 1)));
                Step(TxtBtn(r, "+10", 22, "ngd_btn_plus10", () => Bump(idx, 10)));
            }

            // ---- เลเวลของเกม (แยกจากแรงค์กิลด์)
            Section(p, "ngd_sec_level");
            var gl = NgdUi.Group(p);
            var lr = Row(gl, 20);
            Img(lr, Icon("exp"), 14);
            Txt(lr, 26, 18, 9, TextAnchor.MiddleLeft).text = "<b>LV</b>";
            Step(TxtBtn(lr, "-10", 22, "ngd_btn_level_minus", () => { _draft.Level = Mathf.Clamp(_draft.Level - 10, 1, Balance.LevelMax); Refresh(true); }));
            Step(TxtBtn(lr, "-", 16, "ngd_btn_level_minus", () => { _draft.Level = Mathf.Clamp(_draft.Level - 1, 1, Balance.LevelMax); Refresh(true); }));
            _levelInput = Input(lr, 72, v =>
            {
                if (ParseBig(v, Balance.LevelMax, out long n)) _draft.Level = Mathf.Clamp((int)n, 1, Balance.LevelMax);
                Refresh(true);
            });
            Step(TxtBtn(lr, "+", 16, "ngd_btn_level_plus", () => { _draft.Level = Mathf.Clamp(_draft.Level + 1, 1, Balance.LevelMax); Refresh(true); }));
            Step(TxtBtn(lr, "+10", 22, "ngd_btn_level_plus", () => { _draft.Level = Mathf.Clamp(_draft.Level + 10, 1, Balance.LevelMax); Refresh(true); }));

            // ---- แรงค์และดาว
            Section(p, "ngd_sec_rank");
            var gr = NgdUi.Group(p);
            Transform rk = null;
            for (int i = 0; i < NgdData.RankNames.Length; i++)
            {
                if (i % 6 == 0) rk = Row(gr, 24);
                int ri = i;
                _rankBtns[i] = IconBtn(rk, "r_" + NgdData.RankNames[i], 24, "ngd_pick_rank", () => { _draft.Rank = ri; Refresh(true); });
            }
            _noRankBtn = TxtBtn(rk, LM.Get("ngd_no_rank_short"), 50, "ngd_no_rank", () => { _draft.Rank = -1; Refresh(true); }, 22);
            Transform st = null;
            for (int i = 0; i < NgdData.MaxStar; i++)
            {
                if (i % 6 == 0) st = Row(gr, 20);
                int si = i + 1;
                _starBtns[i] = TxtBtn(st, si + "★", 31, "ngd_pick_star", () => { _draft.Star = si; if (_draft.Rank < 0) _draft.Rank = 0; Refresh(true); });
            }

            // ---- อาชีพ
            Section(p, "ngd_sec_class");
            var gc = NgdUi.Group(p);
            Transform cr = null;
            for (int i = 0; i < Classes.All.Length; i++)
            {
                if (i % 7 == 0) cr = Row(gc, 26);
                var c = Classes.All[i];
                _classBtns[c.Id] = IconBtn(cr, "c_" + c.Id, 26, "ngd_class_" + c.Id, () => { _draft.Cls = c.Id; if (_draft.Rank < 0) _draft.Rank = 0; Refresh(true); });
            }

            // ---- แถบบันทึก: เขียว = บันทึก · เทา = ยกเลิก/รีเซ็ต
            Spacer(p, 2);
            var bar = NgdUi.Group(p, "ui_card_gold");
            var br = Row(bar, 24);
            _applyBtn = TxtBtn(br, LM.Get("ngd_btn_apply"), 88, "ngd_btn_apply", Apply, 24);
            NgdUi.Paint(_applyBtn, Tone.Green);
            _applyLabel = _applyBtn.Text;
            NgdUi.Paint(TxtBtn(br, LM.Get("ngd_btn_cancel"), 54, "ngd_btn_cancel", () => { _draft = _current.Clone(); ClearInputs(); Refresh(true); }, 24), Tone.Dark);
            NgdUi.Paint(TxtBtn(br, LM.Get("ngd_btn_reset"), 54, "ngd_btn_reset", () =>
            {
                if (_target != null && _original.TryGetValue(_target.data.id, out var o)) { _draft = o.Clone(); ClearInputs(); Refresh(true); }
            }, 24), Tone.Dark);
            BuildKids(p);
        }

        static void Step(SimpleButton b) => NgdUi.Paint(b, Tone.Dark);

        static void Bump(int idx, int d) { _draft.Stats[idx] = Math.Max(1L, Math.Min(NgdData.StatMax, _draft.Stats[idx] + d)); Refresh(true); }
        static void ClearInputs() { foreach (var t in _inputs) if (t != null) t.input.SetTextWithoutNotify(""); _levelInput?.input.SetTextWithoutNotify(""); }

        /// <summary>บันทึกร่างลงตัวละคร แล้วแสดงผลที่เปลี่ยนจริง (เลือด/พลังโจมตี)</summary>
        public static void Apply()
        {
            var a = _target;
            if (a == null || !a.isAlive()) { GodMenu.Tip("ngd_no_target"); return; }
            if (_draft.Same(_current)) { Toast(LM.Get("ngd_nothing_to_save")); return; }
            int hp0 = a.getMaxHealth(); int dmg0 = (int)a.stats["damage"];
            try
            {
                if (_draft.Rank >= 0 && NgdData.GetRank(a) < 0) Progression.Awaken(a);
                for (int i = 0; i < 7; i++) if (_draft.Stats[i] != _current.Stats[i]) NgdData.SetStat(a, i, _draft.Stats[i]);
                NgdData.SetRank(a, _draft.Rank);
                if (_draft.Rank >= 0) NgdData.SetStar(a, _draft.Star);
                NgdData.SetClass(a, _draft.Cls);
                if (_draft.Level != a.data.level) { a.data.level = Mathf.Clamp(_draft.Level, 1, Balance.LevelMax); a.data.experience = 0; }
                if (_draft.Name != _current.Name && !string.IsNullOrEmpty(_draft.Name)) a.setName(_draft.Name, true);
                var inf = _draft.Info; var cur = _current.Info;
                if (inf[I_AGE] != cur[I_AGE]) SetAge(a, inf[I_AGE]);
                if (inf[1] != cur[1]) a.data.kills = inf[1];
                if (inf[2] != cur[2]) a.data.money = inf[2];
                if (inf[3] != cur[3]) a.data.loot = inf[3];
                if (inf[4] != cur[4]) a.data.happiness = inf[4];
                if (inf[5] != cur[5]) a.data.nutrition = inf[5];
                if (inf[6] != cur[6]) a.data.renown = inf[6];
                if (inf[8] != cur[8]) a.data.mana = inf[8];
                if (inf[9] != cur[9]) a.data.stamina = inf[9];
                bool hpEdited = inf[I_HP] != cur[I_HP];
                int hpWant = inf[I_HP];
                if (hpEdited) NgdTicker.Later(0.1f, () => { if (a.isAlive()) a.setHealth(Math.Max(1, Math.Min(hpWant, a.getMaxHealth())), true); });
                else a.data.set("ngd_heal_after", true);
                a.setStatsDirty();
            }
            catch (Exception e) { NgdMod.LogOnce("editor apply: " + e); }
            _current = Read(a);
            _draft = _current.Clone();
            ClearInputs();
            Refresh(true);
            var who = a;
            NgdTicker.Later(0.15f, () =>
            {
                if (who == null || !who.isAlive()) return;
                Toast(string.Format(LM.Get("ngd_saved"), hp0, who.getMaxHealth(), dmg0, (int)who.stats["damage"]));
            });
        }

        // =====================================================================
        // แท็บ 2: คลังอาวุธ
        // =====================================================================
        static void BuildArmory(Transform p)
        {
            Title(p, "ngd_armory_title");
            var hg = NgdUi.Group(p, "ui_card_gold");
            _armoryHeader = Txt(hg, W, 12, 8, TextAnchor.MiddleLeft);   // เก็บไว้ให้ Refresh รู้ว่าสร้างแล้ว (ซ่อน)
            _armoryHeader.gameObject.SetActive(false);
            _lnWeapon = NgdUi.StatLine(hg, "ui_i_sword", LM.Get("ngd_weapon"));
            _lnSet = NgdUi.StatLine(hg, "tab_armory", LM.Get("ngd_set_bonus"));
            // ตีบวก: ปุ่มเทพ (ฟรี แต่ยังมีโอกาสล้มเหลวตามจริง) + ปุ่มรีเซ็ต
            var rr = Row(hg, 22);
            IconBtn(rr, "plus", 22, "ngd_rf_btn", () => Act(() =>
            {
                int r = Refine.Try(_target);
                Toast(LM.Get(r == 1 ? "ngd_rf_ok" : r == 0 ? "ngd_rf_fail" : r == -1 ? "ngd_rf_drop" : "ngd_rf_cant") + Refine.Tag(_target));
            }, "ngd_rf_btn"));
            IconBtn(rr, "ui_i_warn", 22, "ngd_rf_reset", () => Act(() => Refine.Set(_target, 0), "ngd_rf_reset"));
            _lnRefine = Txt(rr, 150, 20, 8, TextAnchor.MiddleLeft);
            var ra = Row(hg, 22);
            IconBtn(ra, "plus", 22, "ngd_rf_btn_a", () => Act(() =>
            {
                int r = Refine.Try(_target, true);
                Toast(LM.Get(r == 1 ? "ngd_rf_ok" : r == 0 ? "ngd_rf_fail" : r == -1 ? "ngd_rf_drop" : "ngd_rf_cant") + Refine.Tag(_target, true));
            }, "ngd_rf_btn_a"));
            IconBtn(ra, "ui_i_warn", 22, "ngd_rf_reset", () => Act(() => Refine.Set(_target, 0, true), "ngd_rf_reset"));
            _lnRefineA = Txt(ra, 150, 20, 8, TextAnchor.MiddleLeft);

            Section(p, "ngd_sec_relic");
            var gw = NgdUi.Group(p);
            Transform wr = null; int k = 0;
            foreach (var r in Arsenal.Relics)
            {
                if (k++ % 8 == 0) wr = Row(gw, 24);
                var rid = r.Id;
                var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, wr);
                b.Setup(() => Act(() => Arsenal.Give(_target, rid), "item_" + rid), SpriteTextureLoader.getSprite("ui/Icons/items/icon_" + rid), null, new Vector2(23, 23));
                b.TipButton.SetTextTooltip(() => LM.Get("item_" + rid), () => LM.Get(rid + "_description"), true);
                NgdUi.Paint(b, Tone.Dark);
            }

            Section(p, "ngd_sec_sets");
            var ge = NgdUi.Group(p);
            foreach (var el in Gear.Elements)
            {
                var id = el.Id;
                var r = Row(ge, 22);
                IconBtn(r, "e_" + id, 22, "ngd_set_" + id, () => Act(() => Gear.EquipSet(_target, id), "ngd_set_" + id));
                var nm = Txt(r, 44, 20, 8, TextAnchor.MiddleLeft);
                nm.text = "<b><color=" + el.Color + ">" + LM.Get("ngd_el_" + id) + "</color></b>";
                NgdUi.Fit1(nm, 8);
                foreach (var piece in Gear.Pieces)
                {
                    var itemId = Gear.SetId(id, piece);
                    var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, r);
                    b.Setup(() => Act(() => Gear.Equip(_target, itemId), "item_" + itemId), SpriteTextureLoader.getSprite("ui/Icons/items/icon_" + itemId), null, new Vector2(20, 20));
                    b.TipButton.SetTextTooltip(() => LM.Get("item_" + itemId), () => LM.Get(itemId + "_description"), true);
                    NgdUi.Paint(b, Tone.Dark);
                }
            }

            // ---- ชุดเผ่า
            Section(p, "ngd_sec_race_sets");
            var grc = NgdUi.Group(p);
            foreach (var race in GearPlus.Races)
            {
                var rc = race;
                var r = Row(grc, 22);
                var nm = Txt(r, 64, 20, 8, TextAnchor.MiddleLeft);
                nm.text = "<b><color=#ffd76a>" + LM.Get("ngd_race_set_" + rc) + "</color></b>";
                NgdUi.Fit1(nm, 8);
                foreach (var piece in Gear.Pieces)
                {
                    var itemId = GearPlus.RaceId(rc, piece);
                    var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, r);
                    b.Setup(() => Act(() => Gear.Equip(_target, itemId), "item_" + itemId), SpriteTextureLoader.getSprite("ui/Icons/items/icon_" + itemId), null, new Vector2(20, 20));
                    b.TipButton.SetTextTooltip(() => LM.Get("item_" + itemId), () => LM.Get(itemId + "_description"), true);
                    NgdUi.Paint(b, Tone.Dark);
                }
            }

            // ---- ของต้องสาป
            Section(p, "ngd_sec_cursed");
            var gcu = NgdUi.Group(p);
            var cr = Row(gcu, 24);
            foreach (var cu in GearPlus.CursedItems)
            {
                var cid = cu.Id;
                var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, cr);
                b.Setup(() => Act(() => Gear.Equip(_target, cid), "item_" + cid), SpriteTextureLoader.getSprite("ui/Icons/items/icon_" + cid), null, new Vector2(23, 23));
                b.TipButton.SetTextTooltip(() => LM.Get("item_" + cid), () => LM.Get(cid + "_description"), true);
                NgdUi.Paint(b, Tone.Purple);
            }

            // ---- รูน
            Section(p, "ngd_sec_runes");
            var gru = NgdUi.Group(p);
            var rr2 = Row(gru, 24);
            foreach (var ru in GearPlus.RuneList)
            {
                var rid = ru.Id;
                NgdUi.Paint(IconBtn(rr2, "rune_" + rid, 23, "ngd_rune_" + rid, () => Act(() => GearPlus.Socket(_target, rid, true), "ngd_rune_" + rid)), Tone.Dark);
            }
            NgdUi.Paint(IconBtn(rr2, "ui_i_warn", 23, "ngd_rune_clear", () => Act(() => GearPlus.ClearRunes(_target), "ngd_rune_clear")), Tone.Red);
            _lnRunes = Txt(gru, W, 12, 8, TextAnchor.MiddleLeft);

            Section(p, "ngd_sec_materials");
            var gm = NgdUi.Group(p);
            var mr = Row(gm, 24);
            for (int t = 0; t < Gear.Materials.Length; t++)
            {
                int tt = t;
                NgdUi.Paint(IconBtn(mr, "m_" + Gear.Materials[t], 24, "ngd_mat_" + Gear.Materials[t], () => Act(() => Gear.EquipMaterial(_target, tt), "ngd_mat_" + Gear.Materials[tt])), Tone.Dark);
            }
            NgdUi.Paint(TxtBtn(mr, LM.Get("ngd_btn_unequip"), 76, "ngd_btn_unequip", () => Act(() => Gear.UnequipAll(_target), "ngd_btn_unequip"), 24), Tone.Red);
        }

        // =====================================================================
        // แท็บ 3: พลังเทพ (ปุ่มมีชื่อกำกับ)
        // =====================================================================
        static void BuildDivine(Transform p)
        {
            Title(p, "ngd_divine_title");
            var hg = NgdUi.Group(p, "ui_card_gold");
            _divineHeader = Txt(hg, W, 14, 9, TextAnchor.MiddleLeft);
            _lnDivHp = NgdUi.StatLine(hg, "ui_i_heart", LM.Get("ngd_f_health"));
            _lnDivExp = NgdUi.StatLine(hg, "exp", LM.Get("ngd_ln_exp"));
            _divTags = Txt(hg, W, 12, 8, TextAnchor.UpperLeft);

            Section(p, "ngd_sec_life");
            var g1 = NgdUi.Group(p);
            var r1 = Row(g1, 24);
            _immortalBtn = Labeled(r1, "immortal", "ngd_btn_immortal", () => NgdData.SetImmortal(_target, !NgdData.IsImmortal(_target)));
            _immortalLabel = _immortalBtn.Text;
            NgdUi.Paint(Labeled(r1, "heal", "ngd_btn_heal", () => _target.restoreHealth(_target.getMaxHealth())), Tone.Green);
            var r2 = Row(g1, 24);
            Labeled(r2, "young", "ngd_btn_young", () => SetAge(_target, 18));
            Labeled(r2, "older", "ngd_btn_older", () => SetAge(_target, _target.getAge() + 10));

            Section(p, "ngd_sec_power");
            var g2 = NgdUi.Group(p);
            var r0 = Row(g2, 24);
            Labeled(r0, "plus", "ngd_btn_level_up", () => LevelUp(_target, 1));
            Labeled(r0, "plus", "ngd_btn_level_up10", () => LevelUp(_target, 10));
            var r3 = Row(g2, 24);
            Labeled(r3, "exp", "ngd_btn_exp", () => Progression.AddExp(_target, Progression.ExpToNext(_target)));
            NgdUi.Paint(Labeled(r3, "break", "ngd_btn_break", () =>
            {
                Progression.Awaken(_target);
                if (NgdData.GetRank(_target) < NgdData.RankNames.Length - 1) Progression.TryBreakthrough(_target, true);
            }), Tone.Gold);
            var r4 = Row(g2, 24);
            Labeled(r4, "pts", "ngd_btn_pts", () => { Progression.Awaken(_target); NgdData.SetPoints(_target, NgdData.GetPoints(_target) + 10); });
            Labeled(r4, "dice", "ngd_btn_allot", () => Classes.AutoAllocate(_target));
            var r5 = Row(g2, 24);
            Labeled(r5, "star16", "ngd_btn_awaken", () => Progression.Awaken(_target));
            NgdUi.Paint(Labeled(r5, "minus", "ngd_btn_unrank", () => NgdData.SetRank(_target, -1)), Tone.Dark);

            // ---- สัตว์คู่ใจ / ภูตอัญเชิญ
            Section(p, "ngd_sec_companion");
            var gp = NgdUi.Group(p);
            _petInfo = Txt(gp, W, 12, 8, TextAnchor.UpperLeft);
            var rp1 = Row(gp, 24);
            Labeled(rp1, "pet_wolf", "ngd_btn_pet_wolf", () => Companions.Summon(_target, Companions.GetKind("wolf"), true));
            Labeled(rp1, "pet_bear", "ngd_btn_pet_bear", () => Companions.Summon(_target, Companions.GetKind("bear"), true));
            var rp2 = Row(gp, 24);
            Labeled(rp2, "pet_spirit", "ngd_btn_pet_spirit", () => Companions.Summon(_target, Companions.GetKind("spirit"), true));
            Labeled(rp2, "pet_skeleton", "ngd_btn_pet_skeleton", () => Companions.Summon(_target, Companions.GetKind("skeleton"), true));
            var rp3 = Row(gp, 24);
            NgdUi.Paint(Labeled(rp3, "pet_dragon", "ngd_btn_pet_dragon", () => Companions.Summon(_target, Companions.GetKind("dragon"), true)), Tone.Gold);
            NgdUi.Paint(Labeled(rp3, "pet_dismiss", "ngd_btn_pet_dismiss", () => Companions.ReleaseAll(_target)), Tone.Dark);

            Section(p, "ngd_sec_danger");
            var g3 = NgdUi.Group(p);
            var r6 = Row(g3, 24);
            var kill = Labeled(r6, "kill", "ngd_btn_kill", () =>
            {
                NgdData.SetImmortal(_target, false);
                _target.data.set("ngd_heal_after", false);
                _target.getHit(_target.getMaxHealth() * 10f, true, AttackType.Divine, null, false, false, false);
                if (_target.isAlive()) _target.die(false, AttackType.Divine, true, true);
            });
            NgdUi.Paint(kill, Tone.Red);
        }

        /// <summary>ขึ้นเลเวลของเกมจริง (ผ่าน addExperience → levelUp ของเกม) ชนเพดานเกมแล้วจึงตั้งค่าตรง</summary>
        public static void LevelUp(Actor a, int times)
        {
            for (int i = 0; i < times; i++)
            {
                if (a.data.level >= Balance.LevelMax) { a.data.level = Balance.LevelMax; break; }
                int lv = a.data.level;
                try { a.addExperience(Math.Max(1, a.getExpToLevelup() - a.data.experience)); } catch { }
                if (a.data.level == lv) { a.data.level = lv + 1; a.data.experience = 0; }
            }
            a.setStatsDirty();
        }

        // =====================================================================
        // แท็บ 4: สกิล + Skill Tree (หน้าเดียวกับเมนูเทพ: ดู · ใส่/ถอดสล็อต · เรียน)
        // =====================================================================
        static Transform _skillRoot;
        static string _skillSig = "";
        static string _branch = "blade";

        static void BuildSkills(Transform p)
        {
            _skillRoot = p;
            Title(p, "ngd_skills_title");
        }

        static string Sec(float v) => v <= 0 ? LM.Get("ngd_sk_instant") : v.ToString("0.#") + " " + LM.Get("ngd_sk_sec");

        public static string DescribeSkill(Actor a, Skills.Skill s) => Describe(a, s);

        /// <summary>บรรทัดยุทธภพใต้ชื่อ: สำนัก + ตำแหน่ง / พลังภายใน (บรรทัดละอย่าง)</summary>
        static string JianghuLine(Actor a)
        {
            var sd = Jianghu.GetSectDef(Jianghu.GetSect(a));
            int qi = Jianghu.Qi(a);
            if (sd == null && qi <= 0) return "";
            return (sd != null ? "\n<color=" + sd.Color + ">" + Jianghu.SectName(sd.Id) + "</color> " + Jianghu.PositionName(a) : "")
                + (qi > 0 ? "\n<color=#7affe0>" + LM.Get("ngd_jh_qi") + " " + Num.Short(qi) + "</color>" : "");
        }

        static string L(string key, string value) => "<color=#bdbfae>" + LM.Get(key) + ":</color> " + value;

        /// <summary>รายละเอียดสกิล บรรทัดละหนึ่งค่า</summary>
        static string Describe(Actor a, Skills.Skill s)
        {
            var lines = new List<string>();
            if (s.Passive)
            {
                string k = s.PassKey == "damage_pct" ? "ngd_pas_damage" : s.PassKey == "health_pct" ? "ngd_pas_health" : s.PassKey == "crit" ? "ngd_pas_crit" : "ngd_pas_cd";
                lines.Add("<color=#9fd8ff>" + string.Format(LM.Get(k), (int)(s.PassVal * 100)) + "</color>");
                return string.Join("\n", lines);
            }
            lines.Add("<color=#9fd8ff>" + LM.Get("ngd_sk_kind_" + s.Kind) + "</color>");
            if (s.Mult > 0)
            {
                string d = (int)(s.Mult * 100) + "%";
                if (s.Stat >= 0) d += " +" + s.Coef.ToString("0.#") + "%/" + NgdData.StatNames[s.Stat];
                d += "  ≈ <color=#ffd76a>" + Num.Short(Skills.Damage(a, s)) + "</color>" + (s.Hits > 1 ? " × " + s.Hits : "");
                lines.Add(L("ngd_sk_damage", d));
            }
            if (s.HealPct > 0) lines.Add(L("ngd_sk_heal", (int)(s.HealPct * 100) + "% HP"));
            lines.Add(L("ngd_sk_cd", Sec(s.Cooldown)));
            lines.Add(L("ngd_sk_cast", Sec(s.Cast)));
            if (s.Range > 0) lines.Add(L("ngd_sk_range", s.Range.ToString("0.#")));
            if (s.Radius > 0) lines.Add(L("ngd_sk_area", s.Radius.ToString("0.#")));
            if (s.Mana > 0) lines.Add(L("ngd_sk_mana", "<color=#7fb8ff>" + s.Mana + "</color>"));
            if (s.TStatus != null) lines.Add(L("ngd_sk_effect", LM.Get("ngd_st_" + s.TStatus) + " " + Sec(s.TTime)));
            if (s.SStatus != null) lines.Add("<color=#bdbfae>" + LM.Get("ngd_sk_effect") + " (" + LM.Get(s.Kind == Skills.Kind.BuffAllies || s.Kind == Skills.Kind.Heal ? "ngd_sk_allies" : "ngd_sk_self") + "):</color> "
                                             + LM.Get("ngd_st_" + s.SStatus) + " " + Sec(s.STime));
            float left = Skills.ReadyIn(a, s);
            if (left > 0) lines.Add("<color=#aaaaaa>" + string.Format(LM.Get("ngd_skill_cd_left"), left.ToString("0.0")) + "</color>");
            return string.Join("\n", lines);
        }

        static Text Para(Transform p, string text, int size = 8) => NgdUi.Para(p, text, size);

        static void SkillChanged(Actor a) { a.data.set("ngd_loadout_dirty", true); _skillSig = ""; Refresh(true); }

        /// <summary>การ์ดสกิล: ไอคอน + ชื่อ + ที่มา (+ ปุ่มด้านขวา) แล้วรายละเอียดทีละบรรทัด</summary>
        static Transform SkillCard(Transform p, Actor a, Skills.Skill s, string prefix, string nameColor, string frame, bool details)
        {
            var g = NgdUi.Group(p, frame);
            var r = Row(g, 22);
            var ic = Img(r, NgdUi.SkillIcon(s), 20);
            var t = Txt(r, NgdUi.Inner(g) - 24 - 44, 22, 8, TextAnchor.MiddleLeft);
            t.text = "<b><color=" + nameColor + ">" + prefix + SkillTree.Name(s) + "</color></b>\n<color=#a8a8a0>" + SkillTree.SourceName(s) + "</color>";
            if (details) Para(g, Describe(a, s));
            return r;
        }

        static void RefreshSkills(Actor a)
        {
            if (_skillRoot == null || !_skillRoot.gameObject.activeInHierarchy && _skillSig != "") return;
            var (slots, ult) = Skills.LoadoutOf(a);
            var learned = SkillTree.Learned(a);
            string sig = a.data.id + "|" + string.Join(",", slots.Select(s => s.Id)) + "|" + (ult?.Id ?? "-") + "|" + string.Join(",", learned) + "|" + SkillTree.Points(a)
                         + "|" + _branch + "|" + NgdData.GetRank(a) + "|" + NgdData.GetClass(a) + "|" + DamageNumbers.Enabled + "|" + (int)(Time.time / 2f);
            if (sig == _skillSig) return;
            _skillSig = sig;
            for (int i = _skillRoot.childCount - 1; i >= 1; i--) UnityEngine.Object.Destroy(_skillRoot.GetChild(i).gameObject);
            var p = _skillRoot;
            int rank = NgdData.GetRank(a);
            var c = Classes.Get(NgdData.GetClass(a));

            // ---- การ์ดหัว: ไอคอนอาชีพ ชื่อ อาชีพ แรงค์ / แต้มสกิล
            var hg = NgdUi.Group(p, "ui_card_gold");
            var hr0 = Row(hg, 30);
            Img(hr0, c != null ? Icon("c_" + c.Id) : Icon("tab_skills"), 26);
            var ht = Txt(hr0, NgdUi.Inner(hg) - 30, 30, 8, TextAnchor.MiddleLeft);
            ht.text = "<b>" + Legends.FullName(a) + "</b>\n"
                    + (c != null ? Classes.TierName(c, Math.Max(0, rank)) : "<color=#aaaaaa>" + LM.Get("ngd_sk_no_class") + "</color>")
                    + (rank >= 0 ? "  <color=" + NgdData.RankColors[rank] + "><b>" + NgdData.RankNames[rank] + "</b></color>" : "");
            NgdUi.StatLine(hg, "pts", LM.Get("ngd_sp")).text = "<color=#7fd0ff>" + SkillTree.Points(a) + "</color>";
            var hr = Row(hg, 20);
            TxtBtn(hr, LM.Get("ngd_sp_add5"), 64, "ngd_sp_add5", () => { SkillTree.AddPoints(a, 5); SkillChanged(a); }, 20);
            TxtBtn(hr, LM.Get("ngd_slots_auto"), 68, "ngd_slots_auto", () => { SkillTree.AutoSlots(a); SkillChanged(a); }, 20);
            NgdUi.Paint(TxtBtn(hr, LM.Get("ngd_tree_reset"), 64, "ngd_tree_reset", () => { SkillTree.ResetTree(a, true); SkillChanged(a); }, 20), Tone.Red);

            // ---- Skill Tree: สรุป + ปุ่มเปิดหน้าต่างใหญ่ (3 สายเคียงกัน)
            Section(p, "ngd_sec_tree");
            var gt = NgdUi.Group(p);
            NgdUi.StatLine(gt, "skilltree", LM.Get("ngd_st_learned")).text = learned.Count + " / " + SkillTree.Nodes.Count;
            var top = SkillTree.TopBranch(a);
            if (top != null)
            {
                var b = SkillTree.Branches.First(x => x.Id == top);
                NgdUi.StatLine(gt, "star16", LM.Get("ngd_st_main").TrimEnd(':', ' ')).text = SkillTree.Thai ? b.Th : b.En;
            }
            var tr = Row(gt, 24);
            var ob = TxtBtn(tr, LM.Get("ngd_st_open"), NgdUi.Inner(gt), "ngd_st_open", () => SkillTreeWindow.Open(a), 24);
            NgdUi.Paint(ob, Tone.Gold);
            NgdUi.ButtonIcon(ob, "skilltree");
            ob.name = "btn_open_skilltree";

            // ---- อัลติเมท
            Section(p, "ngd_sec_ult");
            if (ult != null)
            {
                SkillCard(p, a, ult, "★ ", "#ff9a5a", "ui_card_gold", true);
                a.data.get("ngd_ult_pick", out string pick, "");
                var ur = Row(p, 20);
                var u1 = TxtBtn(ur, LM.Get("ngd_ult_unique"), 99, "ngd_ult_unique", () => { a.data.set("ngd_ult_pick", "unique"); SkillChanged(a); }, 20);
                var u2 = TxtBtn(ur, LM.Get("ngd_ult_class"), 99, "ngd_ult_class", () => { a.data.set("ngd_ult_pick", "class"); SkillChanged(a); }, 20);
                NgdUi.Paint(u1, pick == "unique" ? Tone.Gold : Tone.Dark);
                NgdUi.Paint(u2, pick == "class" ? Tone.Gold : Tone.Dark);
            }
            else
            {
                var gu = NgdUi.Group(p);
                Para(gu, "<color=#aaaaaa>" + LM.Get("ngd_ult_locked") + "</color>");
            }

            // ---- สล็อต 6 ช่อง
            Section(p, "ngd_sec_slots");
            for (int i = 0; i < SkillTree.Slots; i++)
            {
                if (i >= slots.Count)
                {
                    var ge = NgdUi.Group(p);
                    var er = Row(ge, 18);
                    Img(er, Icon("lock"), 12).color = new Color(1, 1, 1, 0.5f);
                    Txt(er, NgdUi.Inner(ge) - 16, 18, 8, TextAnchor.MiddleLeft).text = "<color=#888888>" + (i + 1) + ". " + LM.Get("ngd_slot_empty") + "</color>";
                    continue;
                }
                var s = slots[i];
                var sid = s.Id;
                var r = SkillCard(p, a, s, (i + 1) + ". ", "#ffd76a", "ui_card", true);
                NgdUi.Paint(TxtBtn(r, LM.Get("ngd_slot_remove"), 42, "ngd_slot_remove", () => { SkillTree.ToggleSlot(a, sid); SkillChanged(a); }, 18), Tone.Dark);
            }

            // ---- สกิลที่ใช้ได้แต่ยังไม่ได้ใส่ (แถวกะทัดรัด: ชี้ดูรายละเอียด)
            var avail = SkillTree.Available(a).Where(s => !slots.Contains(s)).ToList();
            if (avail.Count > 0)
            {
                Section(p, "ngd_sec_avail");
                var ga = NgdUi.Group(p);
                foreach (var s in avail)
                {
                    var r = Row(ga, 20);
                    var sk = s;
                    var ic = Img(r, NgdUi.SkillIcon(s), 16);
                    ic.raycastTarget = true;
                    var tip = ic.gameObject.AddComponent<TipButton>();
                    tip.SetTextTooltip(() => SkillTree.Name(sk), () => Describe(a, sk), true);
                    Txt(r, NgdUi.Inner(ga) - 18 - 46, 20, 8, TextAnchor.MiddleLeft).text = SkillTree.Name(s) + "\n<color=#a8a8a0>" + SkillTree.SourceName(s) + "</color>";
                    var sid = s.Id;
                    NgdUi.Paint(TxtBtn(r, LM.Get("ngd_slot_add"), 42, "ngd_slot_add", () => { SkillTree.ToggleSlot(a, sid); SkillChanged(a); }, 18), Tone.Green);
                }
            }

            // ---- ตั้งค่า
            Section(p, "ngd_sec_settings");
            var gs = NgdUi.Group(p);
            var dr = Row(gs, 24);
            var dn = Labeled(dr, "pts", "ngd_btn_dmgnum", () => DamageNumbers.Enabled = !DamageNumbers.Enabled, NgdUi.Inner(gs));
            NgdUi.Paint(dn, DamageNumbers.Enabled ? Tone.Gold : Tone.Dark);
        }

        static void SetAge(Actor a, int years)
        {
            years = Math.Max(0, years);
            double yearLen = Date.getMonthTime() * 12.0;
            a.data.created_time = World.world.getCurWorldTime() - years * yearLen;
            a.setStatsDirty();
        }

        /// <summary>ทำทันที (อุปกรณ์/พลังเทพ) แล้วแจ้งผล</summary>
        static void Act(Action act, string key)
        {
            if (_target == null || !_target.isAlive()) { GodMenu.Tip("ngd_no_target"); return; }
            try
            {
                act();
                if (_target.isAlive() && _target.getHealth() > 0) _target.data.set("ngd_heal_after", true);
                _target.setStatsDirty();
                Toast("✔ " + LM.Get(key));
            }
            catch (Exception e) { NgdMod.LogOnce("editor act: " + e); }
            Refresh(true);   // ร่างที่ยังไม่บันทึกคงไว้ ค่าที่เกมเปลี่ยนจะตามมาเองใน Refresh
        }

        static bool _dirtyFlag;

        internal static void Toast(string text)
        {
            try { WorldTip.showNow(text, false, "top", 2.5f); } catch { }
        }

        // =====================================================================
        // อัปเดต
        // =====================================================================
        public static void Refresh(bool full)
        {
            var a = _target;
            if (a == null || _statsHeader == null) return;
            if (!a.isAlive()) { _statsHeader.text = "<color=#888888>" + LM.Get("ngd_dead") + "</color>"; return; }
            // ค่าปัจจุบันเปลี่ยนจากเกม (เช่นขึ้นดาว) และยังไม่ได้แก้อะไร: ร่างตามค่าจริง
            var now = Read(a);
            if (!now.Same(_current))
            {   // ค่าที่ผู้เล่นยังไม่ได้แก้ ให้ตามค่าจริงของเกม (เลือด/มานา/อายุ/แต้มจากเลเวล ฯลฯ) — ช่องที่แก้ไว้คงค่าเดิม
                for (int i = 0; i < 7; i++) if (_draft.Stats[i] == _current.Stats[i]) _draft.Stats[i] = now.Stats[i];
                for (int i = 0; i < _draft.Info.Length; i++) if (_draft.Info[i] == _current.Info[i]) _draft.Info[i] = now.Info[i];
                if (_draft.Rank == _current.Rank) _draft.Rank = now.Rank;
                if (_draft.Star == _current.Star) _draft.Star = now.Star;
                if (_draft.Cls == _current.Cls) _draft.Cls = now.Cls;
                if (_draft.Level == _current.Level) _draft.Level = now.Level;
                if (_draft.Name == _current.Name) _draft.Name = now.Name;
                _current = now;
            }
            _dirtyFlag = !_draft.Same(_current);

            int r = _draft.Rank;
            _badge.enabled = r >= 0;
            if (r >= 0) _badge.sprite = Icon("r_" + NgdData.RankNames[r]);
            var c = Classes.Get(_draft.Cls);
            string col = r >= 0 ? NgdData.RankColors[r] : "#cccccc";
            _statsHeader.text = "<b>" + Legends.FullName(a) + "</b>\n"
                + (r >= 0 ? "<color=" + col + "><b>" + NgdData.RankNames[r] + " " + _draft.Star + "★</b></color>"
                            + (Progression.Official(_target) ? "  <color=#9aff9a>" + LM.Get("ngd_guild_card") + "</color>" : "  <color=#a8a8a0>" + LM.Get("ngd_unofficial") + "</color>")
                          : "<color=#aaaaaa>" + LM.Get("ngd_no_rank") + "</color>")
                + "\n" + (c != null ? Classes.TierName(c, Math.Max(0, r)) : "<color=#aaaaaa>" + LM.Get("ngd_no_class") + "</color>")
                + JianghuLine(a);
            NgdUi.FitRow(_statsHeader, 30);

            long cpNow = NgdData.CombatPower(a), cpNew = PreviewCP(a, _draft);
            _lnHp.text = Num.Short(a.getHealth()) + " / " + Num.Short(a.getMaxHealth());
            _lnCp.text = cpNew != cpNow ? Num.Short(cpNow) + " → <color=#ffe070>" + Num.Short(cpNew) + "</color>" : "<color=#ffd76a>" + Num.Short(cpNow) + "</color>";
            _lnLv.text = a.data.level + "  <color=#a8a8a0>(" + Num.Short(a.data.experience) + " / " + Num.Short(a.getExpToLevelup()) + ")</color>";
            _lnPts.text = NgdData.GetPoints(a).ToString();
            _lnLvBonus.text = "+" + Math.Max(0, a.data.level - 1) * Balance.PointsPerLevel;
            _lnAge.text = a.getAge().ToString();

            for (int i = 0; i < 7; i++)
            {
                var t = _inputs[i];
                if (t == null || t.input.isFocused) continue;
                string v = _draft.Stats[i] >= NgdData.StatMax ? "MAX" : _draft.Stats[i].ToString();
                if (t.input.text != v) t.input.SetTextWithoutNotify(v);
                t.text.color = _draft.Stats[i] != _current.Stats[i] ? DirtyCol : Color.white;
            }
            for (int i = 0; i < _infoInputs.Length; i++)
            {
                var t = _infoInputs[i];
                if (t == null || t.input.isFocused) continue;
                string v = _draft.Info[i].ToString();
                if (t.input.text != v) t.input.SetTextWithoutNotify(v);
                t.text.color = _draft.Info[i] != _current.Info[i] ? DirtyCol : Color.white;
            }
            if (_nameInput != null && !_nameInput.input.isFocused)
            {
                if (_nameInput.input.text != _draft.Name) _nameInput.input.SetTextWithoutNotify(_draft.Name ?? "");
                _nameInput.text.color = _draft.Name != _current.Name ? DirtyCol : Color.white;
            }
            RefreshKids(a);
            if (_levelInput != null && !_levelInput.input.isFocused)
            {
                string lv = Balance.LevelText(_draft.Level);
                if (_levelInput.input.text != lv) _levelInput.input.SetTextWithoutNotify(lv);
                _levelInput.text.color = _draft.Level != _current.Level ? DirtyCol : Color.white;
            }
            for (int i = 0; i < _rankBtns.Length; i++)
                if (_rankBtns[i] != null) NgdUi.Paint(_rankBtns[i], i == _draft.Rank ? Tone.Gold : Tone.Dark);
            if (_noRankBtn != null) NgdUi.Paint(_noRankBtn, _draft.Rank < 0 ? Tone.Gold : Tone.Dark);
            for (int i = 0; i < _starBtns.Length; i++)
                if (_starBtns[i] != null) NgdUi.Paint(_starBtns[i], _draft.Rank >= 0 && i + 1 == _draft.Star ? Tone.Gold : Tone.Dark);
            foreach (var kv in _classBtns) if (kv.Value != null) NgdUi.Paint(kv.Value, kv.Key == _draft.Cls ? Tone.Gold : Tone.Dark);
            int n = 0;
            if (_applyLabel != null)
            {
                for (int i = 0; i < 7; i++) if (_draft.Stats[i] != _current.Stats[i]) n++;
                if (_draft.Rank != _current.Rank) n++;
                if (_draft.Star != _current.Star) n++;
                if (_draft.Cls != _current.Cls) n++;
                if (_draft.Level != _current.Level) n++;
                if (_draft.Name != _current.Name) n++;
                for (int i = 0; i < _draft.Info.Length; i++) if (_draft.Info[i] != _current.Info[i]) n++;
                _applyLabel.text = LM.Get("ngd_btn_apply") + (n > 0 ? " (" + n + ")" : "");
            }
            if (_lnUnsaved != null)
            {
                var line = _lnUnsaved.transform.parent.gameObject;
                if (line.activeSelf != _dirtyFlag) line.SetActive(_dirtyFlag);
                _lnUnsaved.text = n > 0 ? "<color=#ffe070>" + n + "</color>" : "";
            }

            RefreshSkills(a);
            try { JianghuUI.Refresh(a); } catch (Exception e) { NgdMod.LogOnce("jianghu tab: " + e.Message); }
            try { Bio.Refresh(a); } catch (Exception e) { NgdMod.LogOnce("bio tab: " + e.Message); }
            var (atk, def, pieces) = Gear.Info(a);
            string w = a.equipment?.weapon?.getItem()?.getAsset()?.id;
            if (_lnWeapon != null)
            {
                _lnWeapon.text = w != null ? (GearPlus.WeaponName(a) is string wn ? "<color=#ffd76a>«" + wn + "»</color> " : "") + LM.Get("item_" + w) + Refine.Tag(a) + Refine.SoulTag(a) : "<color=#888888>-</color>";
                int rl = Refine.Level(a);
                if (_lnRefine != null) _lnRefine.text = rl >= Refine.Max ? LM.Get("ngd_rf_max")
                    : string.Format(LM.Get("ngd_rf_line"), rl, rl + 1, Mathf.RoundToInt(Refine.Chance[rl] * 100), rl * 6);
                if (_lnRunes != null)
                {
                    var runes = GearPlus.Runes(a); var ck = GearPlus.ComboKey(a);
                    _lnRunes.text = string.Format(LM.Get("ngd_rune_line"), runes.Count, Math.Max(GearPlus.RuneSlots(a), runes.Count))
                        + (runes.Count > 0 ? "  " + string.Join(" + ", runes.Select(x => "<color=" + GearPlus.RuneList.First(r => r.Id == x).Color + ">" + GearPlus.RuneName(x) + "</color>")) : "")
                        + (ck != null ? "  <color=#ffd76a>= " + GearPlus.ComboName(ck) + "</color>" : "")
                        + (GearPlus.CursedCount(a) > 0 ? "\n<color=#c58cff>" + string.Format(LM.Get("ngd_cu_line"), GearPlus.CursedCount(a)) + "</color>" : "");
                }
                int ra = Refine.Level(a, true);
                if (_lnRefineA != null) _lnRefineA.text = ra >= Refine.Max ? LM.Get("ngd_rf_max")
                    : string.Format(LM.Get("ngd_rf_line_a"), ra, ra + 1, Mathf.RoundToInt(Refine.Chance[ra] * 100), ra * 5);
                _lnSet.text = def != null ? LM.Get("ngd_el_" + def) + "  <color=#ffd76a>" + pieces + "/6</color>" : "<color=#888888>-</color>";
            }
            bool imm = NgdData.IsImmortal(a);
            if (_immortalBtn != null)
            {
                NgdUi.Paint(_immortalBtn, imm ? Tone.Gold : Tone.Normal);
                _immortalLabel.text = LM.Get(imm ? "ngd_immortal_on" : "ngd_immortal_off");
            }
            if (_divineHeader != null)
            {
                _divineHeader.text = "<b>" + Legends.FullName(a) + "</b>";
                _lnDivHp.text = Num.Short(a.getHealth()) + " / " + Num.Short(a.getMaxHealth());
                _lnDivExp.text = Num.Short(NgdData.GetExp(a)) + " / " + Num.Short(Progression.ExpToNext(a));
                var tags = new List<string>();
                if (imm) tags.Add("<color=#ffd76a>✦ " + LM.Get("ngd_immortal") + "</color>");
                if (NgdData.IsGenius(a)) tags.Add("<color=#ffd76a>✦ " + LM.Get("ngd_genius") + "</color>");
                if (Cult.IsCultist(a)) tags.Add("<color=#c070f0>✦ " + LM.Get("ngd_cultist") + "</color>");
                string tt = string.Join("\n", tags);
                if (_divTags.text != tt) { _divTags.text = tt; NgdUi.FitText(_divTags, 0); }
                _divTags.gameObject.SetActive(tags.Count > 0);
            }
            if (_petInfo != null)
            {
                var pets = Companions.PetsOf(a);
                var own = Companions.OwnerOf(a);
                string pt;
                if (own != null) pt = string.Format(LM.Get("ngd_pet_is_pet"), own.getName());
                else if (pets.Count == 0) pt = "<color=#aaaaaa>" + LM.Get("ngd_pet_none") + "</color>"
                    + (Companions.NaturalKind(a) != null ? "\n" + string.Format(LM.Get("ngd_pet_natural"), LM.Get("ngd_pet_" + Companions.NaturalKind(a).Id)) : "");
                else pt = string.Join("\n", pets.Select(x => "• " + x.getName() + "  <color=#aaaaaa>" + Num.Short(x.getHealth()) + "/" + Num.Short(x.getMaxHealth()) + "</color>"));
                if (_petInfo.text != pt) { _petInfo.text = pt; NgdUi.FitText(_petInfo, 0); }
            }
        }

        /// <summary>CP ของร่าง (ใช้สูตรเดียวกับ NgdData.CombatPower)</summary>
        static long PreviewCP(Actor a, Draft d)
        {
            double sum = d.Stats.Sum();
            int pl = d.Rank < 0 ? 0 : d.Rank * NgdData.MaxStar + d.Star;
            float m = Balance.HealthMul(pl);
            float baseHp = a.getMaxHealth() / Math.Max(0.01f, NgdData.RankMultiplier(a)) - _current.Stats[2] * 12f;
            double hp = Math.Min(StatCaps.Big, (baseHp + d.Stats[2] * 12.0) * m);
            return (long)Math.Min(9e18, sum * 10.0 * m + hp * 0.5);
        }

        // =====================================================================
        // ตัวช่วยสร้าง UI (ฟอนต์/ปุ่ม/ช่องกรอกของเกม) — ขนาดในการ์ด (group) หดตามความกว้างด้านในอัตโนมัติ
        // =====================================================================
        internal static Sprite Icon(string name) => SpriteTextureLoader.getSprite("ui/Icons/ngd/" + name);

        internal static Transform Row(Transform p, float h)
        {
            var go = new GameObject("row", typeof(RectTransform));
            go.transform.SetParent(p, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(NgdUi.Inner(p), h);
            var hl = go.AddComponent<HorizontalLayoutGroup>();
            hl.spacing = 2;
            hl.childControlWidth = false; hl.childControlHeight = false;
            hl.childForceExpandWidth = false; hl.childForceExpandHeight = false;
            hl.childAlignment = TextAnchor.MiddleCenter;
            return go.transform;
        }

        internal static void Spacer(Transform p, float h) { var go = new GameObject("space", typeof(RectTransform)); go.transform.SetParent(p, false); ((RectTransform)go.transform).sizeDelta = new Vector2(NgdUi.Inner(p), h); }

        /// <summary>แบนเนอร์หัวแท็บ (กรอบทองคู่ + เพชรสองข้าง)</summary>
        internal static void Title(Transform p, string key) => NgdUi.Banner(p, LM.Get(key));

        /// <summary>แถบหัวข้อ: ไอคอนประจำหมวด + ตัวหนังสือทอง + เส้นทองด้านล่าง</summary>
        internal static void Section(Transform p, string key) => NgdUi.Header(p, LM.Get(key), NgdUi.SectionIcon(key));

        internal static Text Txt(Transform parent, float w, float h, int size, TextAnchor anchor)
        {
            float inner = NgdUi.Inner(parent);
            if (w > inner) w = inner;
            var go = new GameObject("text", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(w, h);
            var t = go.AddComponent<Text>();
            t.font = LocalizedTextManager.current_font;
            t.fontSize = size;
            t.color = Color.white;
            t.alignment = anchor;
            t.supportRichText = true;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            t.raycastTarget = false;
            var sh = go.AddComponent<Shadow>();
            sh.effectColor = new Color(0, 0, 0, 0.6f);
            sh.effectDistance = new Vector2(1, -1);
            return t;
        }

        internal static Image Img(Transform parent, Sprite s, float size)
        {
            var go = new GameObject("img", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(size, size);
            var img = go.AddComponent<Image>();
            img.sprite = s;
            img.preserveAspect = true;
            img.raycastTarget = false;
            if (s == null) img.color = new Color(0, 0, 0, 0);
            else if (s.texture != null) s.texture.filterMode = FilterMode.Point;
            return img;
        }

        static TextInput TextField(Transform parent, float w, Action<string> onCommit)
        {
            var t = Input(parent, w, onCommit);
            t.input.contentType = InputField.ContentType.Standard;
            t.input.characterLimit = 32;
            return t;
        }

        // ---------------- ลูก: ไปหา · ตัดออก · เปลี่ยนชื่อ · เพิ่มลูก ----------------
        static void BuildKids(Transform p)
        {
            Section(p, "ngd_sec_children");
            var g = NgdUi.Group(p);
            var box = new GameObject("kids", typeof(RectTransform));
            box.transform.SetParent(g, false);
            var vlg = box.AddComponent<VerticalLayoutGroup>();
            vlg.spacing = 2; vlg.childControlHeight = false; vlg.childControlWidth = false; vlg.childForceExpandHeight = false; vlg.childForceExpandWidth = false;
            vlg.childAlignment = TextAnchor.UpperCenter;
            box.AddComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            ((RectTransform)box.transform).sizeDelta = new Vector2(NgdUi.Inner(g), 0);
            _kidsBox = box.transform;
            var r = Row(g, 22);
            NgdUi.Paint(TxtBtn(r, LM.Get("ngd_add_son"), 99, "ngd_add_son", () => AddKid(ActorSex.Male), 20), Tone.Blue);
            NgdUi.Paint(TxtBtn(r, LM.Get("ngd_add_daughter"), 99, "ngd_add_daughter", () => AddKid(ActorSex.Female), 20), Tone.Purple);
        }

        static void AddKid(ActorSex sex)
        {
            var a = _target;
            if (a == null || !a.isAlive()) return;
            try
            {
                var kid = BabyMaker.makeBaby(a, null, sex, false, 0, null, true, false);
                if (kid != null) Toast("✔ " + string.Format(LM.Get("ngd_kid_born"), kid.getName()));
            }
            catch (Exception e) { NgdMod.LogOnce("add kid: " + e); }
            _kidsCount = -1;
        }

        static void RefreshKids(Actor a)
        {
            if (_kidsBox == null || a == null) return;
            var kids = new List<Actor>();
            try { foreach (var k in a.getChildren(false)) if (k != null && k.isAlive()) kids.Add(k); } catch { }
            if (_kidsFor == a.data.id && _kidsCount == kids.Count) return;
            _kidsFor = a.data.id; _kidsCount = kids.Count;
            for (int i = _kidsBox.childCount - 1; i >= 0; i--) UnityEngine.Object.Destroy(_kidsBox.GetChild(i).gameObject);
            float w = ((RectTransform)_kidsBox).sizeDelta.x;
            if (kids.Count == 0)
            {
                var t = Txt(_kidsBox, w, 14, 8, TextAnchor.MiddleCenter);
                t.text = "<color=#aaaaaa>" + LM.Get("ngd_kid_none") + "</color>";
                return;
            }
            foreach (var k in kids)
            {
                var kid = k;
                var r = Row(_kidsBox, 20);
                ((RectTransform)r).sizeDelta = new Vector2(w, 20);
                var nameIn = TextField(r, 96, v => { if (kid.isAlive() && !string.IsNullOrEmpty(v.Trim())) { kid.setName(v.Trim(), true); Toast("✔ " + v.Trim()); } });
                nameIn.input.SetTextWithoutNotify(kid.getName());
                Txt(r, 22, 18, 8, TextAnchor.MiddleCenter).text = "<color=#bdbfae>" + kid.getAge() + "</color>";
                NgdUi.Paint(TxtBtn(r, LM.Get("ngd_kid_goto"), 38, "ngd_kid_goto", () => { if (kid.isAlive()) { World.world.locatePosition(kid.current_position); ActionLibrary.openUnitWindow(kid); } }, 18), Tone.Blue);
                NgdUi.Paint(TxtBtn(r, LM.Get("ngd_kid_remove"), 38, "ngd_kid_remove", () =>
                {
                    long me = _target != null ? _target.data.id : -1;
                    if (kid.data.parent_id_1 == me) kid.data.parent_id_1 = -1;
                    if (kid.data.parent_id_2 == me) kid.data.parent_id_2 = -1;
                    _kidsCount = -1; Toast("✔ " + LM.Get("ngd_kid_removed"));
                }, 18), Tone.Red);
            }
        }

        /// <summary>อ่านตัวเลขที่ผู้เล่นพิมพ์: รองรับ 1,234 · 1.5k · 2m · 3b · MAX · ช่องว่าง/ผิด = ไม่เปลี่ยน</summary>
        internal static bool ParseBig(string v, long max, out long n)
        {
            n = 0;
            if (string.IsNullOrWhiteSpace(v)) return false;
            var t = v.Trim().Replace(",", "").Replace(" ", "").ToUpperInvariant();
            if (t == "MAX") { n = max; return true; }
            double mul = 1;
            if (t.EndsWith("K")) { mul = 1e3; t = t.Substring(0, t.Length - 1); }
            else if (t.EndsWith("M")) { mul = 1e6; t = t.Substring(0, t.Length - 1); }
            else if (t.EndsWith("B")) { mul = 1e9; t = t.Substring(0, t.Length - 1); }
            if (!double.TryParse(t, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out double d)) return false;
            d *= mul;
            if (double.IsNaN(d)) return false;
            n = (long)Math.Max(0, Math.Min(max, Math.Round(d)));
            return true;
        }

        static TextInput Input(Transform parent, float w, Action<string> onCommit)
        {
            var t = UnityEngine.Object.Instantiate(TextInput.Prefab, parent);
            t.Setup("", _ => { }, null, null);
            t.SetSize(new Vector2(w, 18));
            t.text.font = LocalizedTextManager.current_font;
            t.text.fontSize = 10;
            t.text.alignment = TextAnchor.MiddleCenter;
            // ห้ามใช้ IntegerNumber: Unity จะลบตัวอักษรตอนตั้งค่าข้อความ ทำให้ "MAX" กลายเป็นช่องว่าง (เลขหาย)
            t.input.contentType = InputField.ContentType.Standard;
            t.input.characterValidation = InputField.CharacterValidation.None;
            t.input.characterLimit = 16;
            t.input.onEndEdit.AddListener(v => onCommit(v));
            if (t.icon != null) t.icon.gameObject.SetActive(false);   // ไอคอนดินสอของ NML ล้นทับปุ่มข้าง ๆ
            return t;
        }

        static void Tooltip(GameObject go, string titleKey, string descKey)
        {
            var tip = go.GetComponent<TipButton>() ?? go.AddComponent<TipButton>();
            tip.SetTextTooltip(() => LM.Get(titleKey), () => LM.Get(descKey), true);
        }

        internal static string Desc(string key) { string k = key + "_desc"; return LocalizedTextManager.stringExists(k) ? LM.Get(k) : ""; }

        internal static SimpleButton IconBtn(Transform parent, string icon, float size, string tipKey, Action act)
        {
            var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, parent);
            b.Setup(() => act(), Icon(icon), null, new Vector2(size, size));
            b.name = "btn_" + icon;
            b.TipButton.SetTextTooltip(() => LM.Get(tipKey), () => Desc(tipKey), true);
            if (b.Icon != null && b.Icon.sprite != null && b.Icon.sprite.texture != null) b.Icon.sprite.texture.filterMode = FilterMode.Point;
            return b;
        }

        internal static SimpleButton TxtBtn(Transform parent, string text, float w, string tipKey, Action act, float h = 18)
        {
            var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, parent);
            b.Setup(() => act(), null, text, new Vector2(w, h));
            b.name = "btn_" + tipKey + "_" + text;
            NgdUi.StyleLabel(b.Text, h >= 22 ? 9 : 8);
            b.TipButton.SetTextTooltip(() => LM.Get(tipKey), () => Desc(tipKey), true);
            return b;
        }

        /// <summary>ปุ่มใหญ่ ไอคอน + ชื่อ (เข้าใจได้ทันทีว่ากดแล้วทำอะไร)</summary>
        static SimpleButton Labeled(Transform parent, string icon, string key, Action act, float w = 99)
        {
            var b = UnityEngine.Object.Instantiate(SimpleButton.Prefab, parent);
            b.Setup(() => Act(act, key), null, LM.Get(key), new Vector2(w, 22));
            b.name = "btn_" + key;
            NgdUi.StyleLabel(b.Text, 8);
            b.Text.alignment = TextAnchor.MiddleLeft;
            var rt = b.Text.rectTransform; rt.anchorMin = new Vector2(0, 0); rt.anchorMax = new Vector2(1, 1); rt.offsetMin = new Vector2(21, 0); rt.offsetMax = new Vector2(-3, 0);
            var ic = Img(b.transform, Icon(icon), 16);
            var irt = ic.rectTransform; irt.anchorMin = irt.anchorMax = new Vector2(0, 0.5f); irt.anchoredPosition = new Vector2(11, 0);
            b.TipButton.SetTextTooltip(() => LM.Get(key), () => Desc(key), true);
            return b;
        }
    }

    public class EditorUpdater : MonoBehaviour
    {
        float _t;
        void Update()
        {
            _t += Time.unscaledDeltaTime;
            if (_t < 0.4f) return;
            _t = 0;
            try
            {
                if (SelectedUnit.isSet() && SelectedUnit.unit != null && SelectedUnit.unit.isAlive() && SelectedUnit.unit != EditorTabs.Target)
                    EditorTabs.SetTarget(SelectedUnit.unit);
                EditorTabs.Refresh(false);
            } catch (Exception e) { NgdMod.LogOnce("editor refresh: " + e.Message); }
        }
    }

    /// <summary>สีปุ่มตามหน้าที่: Normal = ปุ่มแดงของเกม · Gold = หลัก/เลือกอยู่ · Green = ยืนยัน/เพิ่ม · Red = อันตราย · Dark = รอง/ยังไม่เลือก · Blue = ไปหา/เปิดหน้าต่าง</summary>
    public enum Tone { Normal, Gold, Green, Red, Dark, Blue, Purple }

    /// <summary>
    /// ชุด UI กลางของมอด (ใช้ทุกแท็บ/หน้าต่าง): กรอบ 9-slice จาก art13_ui_skin.py (1 พิกเซล = 1 หน่วย UI เหมือนปุ่มของเกม)
    /// ถ้าโหลดภาพไม่ได้ จะถอยไปใช้สีพื้นเรียบ ๆ (ทุกปุ่ม/การ์ดยังทำงานเหมือนเดิม)
    /// </summary>
    public static class NgdUi
    {
        public const float W = 206f;
        const float Pad = 3f;
        static readonly Dictionary<string, Sprite> _sliced = new Dictionary<string, Sprite>();
        static readonly Dictionary<string, Sprite> _skillIcons = new Dictionary<string, Sprite>();
        static Sprite _vanillaBtn; static Image.Type _vanillaType = Image.Type.Sliced; static float _vanillaMul = 1f;
        static float _ppu;

        static float Ppu
        {
            get
            {
                if (_ppu <= 0)
                {
                    float r = 100f;
                    try { var sc = UnityEngine.Object.FindObjectOfType<CanvasScaler>(); if (sc != null && sc.referencePixelsPerUnit > 0) r = sc.referencePixelsPerUnit; } catch { }
                    _ppu = r;
                }
                return _ppu;
            }
        }

        /// <summary>sprite แบบ 9-slice สร้างจากภาพใน ui/Icons/ngd (border = ซ้าย ล่าง ขวา บน เป็นพิกเซล)</summary>
        public static Sprite Sliced(string name, int l, int b, int r, int t)
        {
            if (_sliced.TryGetValue(name, out var s) && s != null) return s;
            try
            {
                var src = SpriteTextureLoader.getSprite("ui/Icons/ngd/" + name);
                if (src != null && src.texture != null)
                {
                    src.texture.filterMode = FilterMode.Point;
                    s = Sprite.Create(src.texture, src.textureRect, new Vector2(0.5f, 0.5f), Ppu, 0, SpriteMeshType.FullRect, new Vector4(l, b, r, t));
                    s.name = "ngd9_" + name;
                }
            }
            catch (Exception e) { NgdMod.LogOnce("ui skin " + name + ": " + e.Message); }
            _sliced[name] = s;
            return s;
        }

        static void Frame(Image img, string name, int border, Color fallback)
        {
            var s = Sliced(name, border, border, border, border);
            if (s != null) { img.sprite = s; img.type = Image.Type.Sliced; img.color = Color.white; }
            else img.color = fallback;
        }

        /// <summary>ความกว้างด้านในของพ่อ: ในการ์ด (group) หักขอบซ้าย/ขวา</summary>
        public static float Inner(Transform p)
        {
            if (p == null) return W;
            if (p.name == "group") return ((RectTransform)p).sizeDelta.x - Pad * 2;
            if (p.name == "row" || p.name == "line" || p.name == "kids") return ((RectTransform)p).sizeDelta.x;
            return W;
        }

        static Color Fallback(Tone t)
        {
            switch (t)
            {
                case Tone.Gold: return new Color(1f, 0.85f, 0.4f);
                case Tone.Green: return new Color(0.55f, 1f, 0.55f);
                case Tone.Red: return new Color(1f, 0.5f, 0.5f);
                case Tone.Dark: return new Color(0.55f, 0.55f, 0.62f);
                case Tone.Blue: return new Color(0.6f, 0.8f, 1f);
                case Tone.Purple: return new Color(0.85f, 0.65f, 1f);
            }
            return Color.white;
        }

        /// <summary>เปลี่ยนสีปุ่ม (เปลี่ยน sprite ไม่ใช้การย้อมสี ปุ่มแดงของเกมย้อมแล้วสีเพี้ยน)</summary>
        public static void Paint(SimpleButton b, Tone t)
        {
            if (b == null || b.Background == null) return;
            var img = b.Background;
            if (_vanillaBtn == null && img.sprite != null && !img.sprite.name.StartsWith("ngd9_")) { _vanillaBtn = img.sprite; _vanillaType = img.type; _vanillaMul = img.pixelsPerUnitMultiplier; }
            if (t == Tone.Normal)
            {
                if (_vanillaBtn != null && img.sprite != _vanillaBtn) { img.sprite = _vanillaBtn; img.type = _vanillaType; img.pixelsPerUnitMultiplier = _vanillaMul; }
                img.color = Color.white;
                return;
            }
            var s = Sliced("ui_btn_" + t.ToString().ToLowerInvariant(), 4, 4, 4, 4);
            if (s == null) { img.color = Fallback(t); return; }
            if (img.sprite != s)
            {
                img.sprite = s; img.type = Image.Type.Sliced; img.pixelsPerUnitMultiplier = 1f;
                var btn = b.Button;
                if (btn != null && btn.transition == Selectable.Transition.SpriteSwap)
                {   // สลับ sprite ของเกมตอนชี้จะทับสีปุ่มใหม่ → ใช้การย้อมสีแทน
                    btn.transition = Selectable.Transition.ColorTint;
                    var cb = ColorBlock.defaultColorBlock; cb.highlightedColor = new Color(1f, 1f, 0.92f); cb.pressedColor = new Color(0.78f, 0.78f, 0.78f); btn.colors = cb;
                }
            }
            img.color = Color.white;
        }

        /// <summary>ตัวหนังสือบนปุ่ม: ย่อเองเมื่อยาวเกินปุ่ม (ไม่ล้น) ขนาดเท่ากันทั้งมอด</summary>
        public static void StyleLabel(Text t, int max)
        {
            if (t == null) return;
            t.font = LocalizedTextManager.current_font;
            t.fontSize = max;
            t.resizeTextForBestFit = true;
            t.resizeTextMaxSize = max;
            t.resizeTextMinSize = 5;
            t.alignment = TextAnchor.MiddleCenter;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Truncate;
            t.supportRichText = true;
        }

        /// <summary>ไอคอนเล็กชิดซ้ายบนปุ่มข้อความ (ข้อความเลื่อนหลบ)</summary>
        public static void ButtonIcon(SimpleButton b, string icon)
        {
            var sp = EditorTabs.Icon(icon);
            if (b == null || sp == null) return;
            var ic = EditorTabs.Img(b.transform, sp, 16);
            var irt = ic.rectTransform; irt.anchorMin = irt.anchorMax = new Vector2(0, 0.5f); irt.anchoredPosition = new Vector2(14, 0);
            var rt = b.Text.rectTransform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = new Vector2(24, 0); rt.offsetMax = new Vector2(-6, 0);
        }

        /// <summary>รากของแท็บ (ชื่อ &lt;id&gt;_content ชุดทดสอบค้นด้วยชื่อนี้)</summary>
        public static Transform TabRoot(Transform content, string name)
        {
            var root = new GameObject(name, typeof(RectTransform));
            root.transform.SetParent(content, false);
            var vlg = root.AddComponent<VerticalLayoutGroup>();
            vlg.childAlignment = TextAnchor.UpperCenter; vlg.spacing = 3; vlg.padding = new RectOffset(4, 4, 4, 10);
            vlg.childControlHeight = false; vlg.childControlWidth = false; vlg.childForceExpandHeight = false; vlg.childForceExpandWidth = false;
            root.AddComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            var le = root.AddComponent<LayoutElement>(); le.preferredWidth = W + 8; le.minWidth = W + 8;
            return root.transform;
        }

        /// <summary>การ์ด: พื้นเข้มจางแบบช่องฝังของเกม ใส่ row/text/ปุ่มข้างในได้ (ความสูงตามเนื้อหา)</summary>
        public static Transform Group(Transform p, string frame = "ui_card", float w = -1)
        {
            if (w <= 0) w = Inner(p);
            var go = new GameObject("group", typeof(RectTransform));
            go.transform.SetParent(p, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(w, 10);
            var img = go.AddComponent<Image>(); img.raycastTarget = false;
            Frame(img, frame, 4, frame == "ui_card_gold" ? new Color(1f, 0.8f, 0.3f, 0.14f) : new Color(0, 0, 0, 0.18f));
            var vlg = go.AddComponent<VerticalLayoutGroup>();
            vlg.padding = new RectOffset((int)Pad, (int)Pad, 3, 3); vlg.spacing = 2; vlg.childAlignment = TextAnchor.UpperCenter;
            vlg.childControlHeight = false; vlg.childControlWidth = false; vlg.childForceExpandHeight = false; vlg.childForceExpandWidth = false;
            go.AddComponent<ContentSizeFitter>().verticalFit = ContentSizeFitter.FitMode.PreferredSize;
            return go.transform;
        }

        /// <summary>แบนเนอร์หัวแท็บ</summary>
        public static Text Banner(Transform p, string text, float w = -1)
        {
            if (w <= 0) w = Inner(p);
            var go = new GameObject("banner", typeof(RectTransform));
            go.transform.SetParent(p, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(w, 20);
            var le = go.AddComponent<LayoutElement>(); le.preferredWidth = w; le.preferredHeight = 20; le.minHeight = 20;
            var img = go.AddComponent<Image>(); img.raycastTarget = false;
            var s = Sliced("ui_title", 8, 5, 8, 5);
            if (s != null) { img.sprite = s; img.type = Image.Type.Sliced; } else img.color = new Color(0, 0, 0, 0.3f);
            var t = EditorTabs.Txt(go.transform, w - 20, 20, 10, TextAnchor.MiddleCenter);
            var rt = t.rectTransform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = new Vector2(11, 0); rt.offsetMax = new Vector2(-11, 0);
            t.resizeTextForBestFit = true; t.resizeTextMaxSize = 10; t.resizeTextMinSize = 6; t.verticalOverflow = VerticalWrapMode.Truncate;
            t.text = "<b><color=#ffd76a>" + text + "</color></b>";
            return t;
        }

        /// <summary>แถบหัวข้อ: ไอคอน 12 หน่วย + ตัวหนังสือทอง (ย่อเองถ้ายาว)</summary>
        public static Text Header(Transform p, string text, string icon, float w = -1)
        {
            if (w <= 0) w = Inner(p);
            if (p.childCount > 1 && p.name != "group") EditorTabs.Spacer(p, 1);
            var go = new GameObject("section", typeof(RectTransform));
            go.transform.SetParent(p, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(w, 16);
            var le = go.AddComponent<LayoutElement>(); le.preferredWidth = w; le.preferredHeight = 16; le.minHeight = 16;
            var img = go.AddComponent<Image>(); img.raycastTarget = false;
            var s = Sliced("ui_header", 5, 4, 5, 4);
            if (s != null) { img.sprite = s; img.type = Image.Type.Sliced; } else img.color = new Color(0, 0, 0, 0.25f);
            float x = 6;
            var sp = string.IsNullOrEmpty(icon) ? null : EditorTabs.Icon(icon);
            if (sp != null)
            {
                var ic = EditorTabs.Img(go.transform, sp, 12);
                var irt = ic.rectTransform; irt.anchorMin = irt.anchorMax = new Vector2(0, 0.5f); irt.anchoredPosition = new Vector2(x + 6, 0.5f);
                x += 15;
            }
            var t = EditorTabs.Txt(go.transform, w - x - 4, 16, 9, TextAnchor.MiddleLeft);
            var rt = t.rectTransform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = new Vector2(x, 0); rt.offsetMax = new Vector2(-4, 0);
            t.resizeTextForBestFit = true; t.resizeTextMaxSize = 9; t.resizeTextMinSize = 6; t.verticalOverflow = VerticalWrapMode.Truncate;
            t.text = "<b><color=#ffd76a>" + text + "</color></b>";
            return t;
        }

        static readonly Dictionary<string, string> SecIcons = new Dictionary<string, string>
        {
            { "ngd_sec_basic", "ui_i_user" }, { "ngd_sec_stats", "tab_stats" }, { "ngd_sec_level", "exp" }, { "ngd_sec_rank", "r_S" },
            { "ngd_sec_class", "c_swordsman" }, { "ngd_sec_children", "ui_i_child" }, { "ngd_sec_relic", "p_relic" }, { "ngd_sec_sets", "tab_armory" },
            { "ngd_sec_materials", "m_iron" }, { "ngd_sec_life", "ui_i_heart" }, { "ngd_sec_power", "ui_i_bolt" }, { "ngd_sec_danger", "ui_i_skull" },
            { "ngd_sec_ult", "star16" }, { "ngd_sec_slots", "ui_i_grid" }, { "ngd_sec_avail", "ui_i_book" }, { "ngd_sec_tree", "skilltree" },
            { "ngd_sec_settings", "ui_i_cog" },
            { "ngd_city_food", "ui_i_food" }, { "ngd_city_materials", "ui_i_ore" }, { "ngd_city_valuables", "ui_i_gem" },
            { "ngd_city_sec_wealth", "ui_i_coin" }, { "ngd_city_sec_progress", "era_forward" }, { "ngd_city_sec_amount", "pts" },
            { "ngd_forge_sec_set", "tab_armory" }, { "ngd_forge_sec_relic", "p_relic" },
            { "ngd_jh_sec_sect", "sect_none" }, { "ngd_jh_sec_qi", "qi" }, { "ngd_jh_sec_title", "ui_i_scroll" }, { "ngd_jh_sec_manual", "ui_i_book" },
            { "ngd_jh_sec_world", "jianghu" }, { "ngd_jh_champion_title", "champion" }, { "ngd_jh_ranking", "tournament" }, { "ngd_jh_sects", "sect_none" },
            { "ngd_jh_log", "ui_i_scroll" }, { "ngd_hall_title", "champion" }, { "ngd_chron_events", "chronicle" },
            { "ngd_wg_sec_shape", "ui_i_globe" }, { "ngd_wg_sec_size", "map_continent" }, { "ngd_wg_sec_civ", "ui_i_flag" },
            { "ngd_wg_sec_era", "era_stone" }, { "ngd_wg_sec_heroes", "champion" },
        };

        public static string SectionIcon(string key) => key != null && SecIcons.TryGetValue(key, out var v) ? v : "star16";

        /// <summary>บรรทัดค่า: ไอคอน · ชื่อ (เทา) · ค่า (ชิดขวา) — คืน Text ของค่าเพื่ออัปเดต</summary>
        public static Text StatLine(Transform p, string icon, string label, float h = 13)
        {
            float w = Inner(p);
            var go = new GameObject("line", typeof(RectTransform));
            go.transform.SetParent(p, false);
            ((RectTransform)go.transform).sizeDelta = new Vector2(w, h);
            float x = 2;
            var sp = string.IsNullOrEmpty(icon) ? null : EditorTabs.Icon(icon);
            if (sp != null)
            {
                var ic = EditorTabs.Img(go.transform, sp, 11);
                var irt = ic.rectTransform; irt.anchorMin = irt.anchorMax = new Vector2(0, 0.5f); irt.anchoredPosition = new Vector2(x + 5.5f, 0);
                x += 14;
            }
            var lt = EditorTabs.Txt(go.transform, w, h, 8, TextAnchor.MiddleLeft);
            var lrt = lt.rectTransform; lrt.anchorMin = Vector2.zero; lrt.anchorMax = Vector2.one; lrt.offsetMin = new Vector2(x, 0); lrt.offsetMax = new Vector2(-2, 0);
            lt.horizontalOverflow = HorizontalWrapMode.Overflow;
            lt.text = "<color=#c2c4b2>" + label + "</color>";
            var vt = EditorTabs.Txt(go.transform, w, h, 8, TextAnchor.MiddleRight);
            var vrt = vt.rectTransform; vrt.anchorMin = Vector2.zero; vrt.anchorMax = Vector2.one; vrt.offsetMin = new Vector2(x, 0); vrt.offsetMax = new Vector2(-3, 0);
            vt.horizontalOverflow = HorizontalWrapMode.Overflow;
            vt.fontStyle = FontStyle.Bold;
            return vt;
        }

        /// <summary>ย่อหน้าความสูงตามเนื้อหา</summary>
        public static Text Para(Transform p, string text, int size = 8)
        {
            var t = EditorTabs.Txt(p, Inner(p), 12, size, TextAnchor.UpperLeft);
            t.text = text;
            FitText(t, 0);
            return t;
        }

        public static void FitText(Text t, float min)
        {
            if (t == null) return;
            var rt = t.rectTransform;
            rt.sizeDelta = new Vector2(rt.sizeDelta.x, Mathf.Max(min, t.preferredHeight + 3));
        }

        /// <summary>ข้อความในแถว: ปรับความสูงข้อความและแถวตามเนื้อหา</summary>
        public static void FitRow(Text t, float min)
        {
            if (t == null) return;
            float h = Mathf.Max(min, t.preferredHeight + 2);
            var rt = t.rectTransform;
            if (Mathf.Abs(rt.sizeDelta.y - h) < 0.5f) return;
            rt.sizeDelta = new Vector2(rt.sizeDelta.x, h);
            var row = rt.parent as RectTransform;
            if (row != null && row.name == "row") row.sizeDelta = new Vector2(row.sizeDelta.x, h);
        }

        /// <summary>ป้ายสั้นหน้าช่องกรอก: สีเทาอ่อน ย่อเองถ้าคำยาว</summary>
        public static void Label(Text t, string text)
        {
            t.text = "<color=#c2c4b2>" + text + "</color>";
            Fit1(t, t.fontSize);
        }

        /// <summary>ข้อความบรรทัดเดียวที่ห้ามขึ้นบรรทัดใหม่: ย่อเองให้พอดีกล่อง</summary>
        public static void Fit1(Text t, int max)
        {
            t.resizeTextForBestFit = true; t.resizeTextMaxSize = max; t.resizeTextMinSize = 5;
            t.verticalOverflow = VerticalWrapMode.Truncate;
        }

        /// <summary>ไอคอนสกิลตามที่มา: สาย Skill Tree · คัมภีร์ · ธาตุเซ็ต · อาวุธเทพ · อาชีพ</summary>
        public static Sprite SkillIcon(Skills.Skill s)
        {
            if (s == null) return null;
            if (_skillIcons.TryGetValue(s.Id, out var c)) return c;
            Sprite sp = null;
            try
            {
                switch (s.Source)
                {
                    case SkillTree.Source.Tree: sp = EditorTabs.Icon("sk_" + s.Id); break;
                    case SkillTree.Source.Manual: sp = EditorTabs.Icon(s.Id); break;
                    case SkillTree.Source.Set: if (s.SetEl != null) sp = EditorTabs.Icon("e_" + s.SetEl); break;
                    case SkillTree.Source.Weapon: if (s.Relic != null) sp = SpriteTextureLoader.getSprite("ui/Icons/items/icon_" + s.Relic); break;
                }
                if (sp == null && !string.IsNullOrEmpty(s.Cls) && Classes.Get(s.Cls) != null) sp = EditorTabs.Icon("c_" + s.Cls);
            }
            catch { }
            if (sp == null) sp = EditorTabs.Icon(s.Ult ? "star16" : "tab_skills");
            if (sp != null && sp.texture != null) sp.texture.filterMode = FilterMode.Point;
            _skillIcons[s.Id] = sp;
            return sp;
        }

        // ---------------------------------------------------------------- หน้าต่างแบบรายการ (กว้าง 178: พงศาวดาร/ยุทธภพ)
        /// <summary>การ์ดในหน้าต่างรายการ (layout ของหน้าต่างคุมขนาด): พื้นแบบช่องฝัง · ชี้แล้วสว่าง · กดได้ถ้ามี onClick</summary>
        public static Transform ListCard(Transform list, float h, string frame, Color tint, Action onClick, float w = 178)
        {
            var go = new GameObject("card", typeof(RectTransform));
            go.transform.SetParent(list, false);
            var img = go.AddComponent<Image>();
            var s = Sliced(frame, 4, 4, 4, 4);
            if (s != null) { img.sprite = s; img.type = Image.Type.Sliced; img.color = tint; }
            else img.color = new Color(tint.r * 0.3f, tint.g * 0.3f, tint.b * 0.3f, 0.22f);
            var le = go.AddComponent<LayoutElement>(); le.preferredWidth = w; le.minHeight = h; le.preferredHeight = h;
            var hl = go.AddComponent<HorizontalLayoutGroup>();
            hl.padding = new RectOffset(4, 4, 3, 3); hl.spacing = 4; hl.childAlignment = TextAnchor.MiddleLeft;
            hl.childControlWidth = false; hl.childControlHeight = false; hl.childForceExpandWidth = false; hl.childForceExpandHeight = false;
            if (onClick != null)
            {
                var b = go.AddComponent<Button>();
                b.targetGraphic = img;
                var hover = Sliced("ui_card_light", 4, 4, 4, 4);
                if (hover != null && s != null)
                {
                    b.transition = Selectable.Transition.SpriteSwap;
                    var ss = b.spriteState; ss.highlightedSprite = hover; ss.pressedSprite = Sliced("ui_card_gold", 4, 4, 4, 4); ss.selectedSprite = s; b.spriteState = ss;
                }
                else { var cb = b.colors; cb.normalColor = Color.white; cb.highlightedColor = new Color(1.6f, 1.4f, 0.8f); cb.pressedColor = new Color(0.8f, 0.8f, 0.8f); b.colors = cb; }
                b.onClick.AddListener(() => onClick());
            }
            return go.transform;
        }

        /// <summary>ข้อความในการ์ดรายการ (ความกว้างคงที่ ความสูงตามบรรทัด)</summary>
        public static Text ListText(Transform parent, float w, int size)
        {
            var t = EditorTabs.Txt(parent, w, 26, size, TextAnchor.MiddleLeft);
            var le = t.gameObject.AddComponent<LayoutElement>(); le.preferredWidth = w;
            return t;
        }

        /// <summary>ปรับความสูงการ์ดตามข้อความ (ข้อความยาวหลายบรรทัดไม่ล้นทับการ์ดถัดไป)</summary>
        public static void FitCard(Transform card, Text t, float min)
        {
            float h = Mathf.Max(min, t.preferredHeight + 8);
            var rt = t.rectTransform; rt.sizeDelta = new Vector2(rt.sizeDelta.x, h - 6);
            var le = card.GetComponent<LayoutElement>();
            if (le != null) { le.minHeight = h; le.preferredHeight = h; }
        }

        /// <summary>หัวข้อในหน้าต่างรายการ</summary>
        public static void ListHeader(Transform list, string key, float w = 178)
        {
            var sp = new GameObject("space", typeof(RectTransform));
            sp.transform.SetParent(list, false);
            var sle = sp.AddComponent<LayoutElement>(); sle.preferredHeight = 2; sle.minHeight = 2; sle.preferredWidth = w;
            Header(list, LM.Get(key), SectionIcon(key), w);
        }
    }
}
