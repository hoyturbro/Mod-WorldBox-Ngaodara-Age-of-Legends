using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// ตีบวกอาวุธ +1 → +10 (เก็บที่ตัวฮีโร่ ติดตัวแม้เปลี่ยนอาวุธ):
    ///   ดาเมจ +6% ต่อขั้น · +7 ขึ้นไปได้เลือดเพิ่มด้วย
    ///   โอกาสสำเร็จลดลงทุกขั้น · ตั้งแต่ +7 ถ้าล้มเหลวจะตกลง 1 ขั้น
    ///   เมืองที่มีโรงตีเหล็กเทพตีบวกให้ฮีโร่เก่งสุดเองเป็นครั้งคราว (จ่ายทอง)
    /// </summary>
    public static class Refine
    {
        public const int Max = 10;
        public static readonly float[] Chance = { 1f, 1f, 1f, 0.8f, 0.7f, 0.55f, 0.4f, 0.3f, 0.2f, 0.12f };

        // armor = true → ตีบวกเกราะ (เลือด +5% และเกราะ +2 ต่อขั้น)
        static string K(bool armor) => armor ? "ngd_refine_a" : "ngd_refine";
        static bool Has(Actor a, bool armor) => (armor ? a?.equipment?.armor?.getItem() : a?.equipment?.weapon?.getItem()) != null;
        public static int Level(Actor a, bool armor = false) { if (a == null) return 0; a.data.get(K(armor), out int v, 0); return v; }
        public static void Set(Actor a, int v, bool armor = false) { a.data.set(K(armor), Mathf.Clamp(v, 0, Max)); a.setStatsDirty(); }
        public static string Tag(Actor a, bool armor = false) { int l = Level(a, armor); return l > 0 ? " <color=" + (l >= 7 ? "#ff9a3c" : "#ffd76a") + ">+" + l + "</color>" : ""; }
        public static int Cost(int lv) => 40 * (lv + 1) * (lv + 1);

        /// <summary>ลองตีบวก 1 ครั้ง · คืนค่า: 1 สำเร็จ · 0 ล้มเหลว (ไม่เสียขั้น) · -1 ล้มเหลวตกขั้น · -2 ตีต่อไม่ได้</summary>
        public static int Try(Actor a, bool armor = false)
        {
            int l = Level(a, armor);
            if (a == null || l >= Max || !Has(a, armor)) return -2;
            if (Random.value < Chance[l]) { Set(a, l + 1, armor); return 1; }
            if (l >= 7) { Set(a, l - 1, armor); return -1; }
            return 0;
        }

        // ---------------------------------------------------------------- วิญญาณอาวุธ
        // อาวุธดูดวิญญาณศัตรูที่มันสังหาร: ทุก 50 ศพ ดาเมจ +1% (สูงสุด +25%) · เปลี่ยนอาวุธ = วิญญาณหาย
        public static readonly int[] SoulTiers = { 50, 200, 500, 900, 1250 };
        static string WeaponId(Actor a) => a?.equipment?.weapon?.getItem()?.getAsset()?.id;
        public static int Souls(Actor a)
        {
            var w = WeaponId(a); if (w == null) return 0;
            a.data.get("ngd_wsoul_w", out string sw, ""); if (sw != w) return 0;
            a.data.get("ngd_wsoul", out int v, 0); return v;
        }
        public static int SoulTier(int souls) { int t = 0; foreach (var x in SoulTiers) if (souls >= x) t++; return t; }
        public static string SoulTag(Actor a) { int t = SoulTier(Souls(a)); return t > 0 ? " <color=#c58cff>" + LM.Get("ngd_ws_t" + t) + "</color>" : ""; }
        public static void AddSoul(Actor a, int n = 1)
        {
            var w = WeaponId(a); if (w == null) return;
            a.data.get("ngd_wsoul_w", out string sw, "");
            int v = sw == w ? Souls(a) : 0;
            int t0 = SoulTier(v); v += n;
            a.data.set("ngd_wsoul_w", w); a.data.set("ngd_wsoul", v);
            if (v % 50 == 0) a.setStatsDirty();
            int t1 = SoulTier(v);
            if (t1 > t0 && NgdData.GetRank(a) >= 2)
            {
                Bio.AddKey(a, "ngd_ws_bio", LM.Get("item_" + w), LM.Get("ngd_ws_t" + t1));
                GuildSystem.Announce(string.Format(LM.Get("ngd_ws_ev"), a.getName(), LM.Get("item_" + w), LM.Get("ngd_ws_t" + t1), v));
                try { Fx.Ultimate(a, "dark"); } catch { }
            }
        }

        // ---------------------------------------------------------------- สืบทอดอาวุธ
        /// <summary>ฮีโร่ที่อาวุธ +5 ขึ้นไปหรือวิญญาณ 200+ ตาย → ส่งพลังต่อให้ทายาท (ศิษย์สำนักเดียวกันที่เก่งสุด ไม่งั้นลูก)
        /// ทายาทได้ขั้นตีบวก -1 และวิญญาณครึ่งหนึ่ง (ผูกกับอาวุธของทายาท)</summary>
        public static Actor Inherit(Actor dead)
        {
            if (dead == null || !dead.isAlive()) return null;
            dead.data.get("ngd_inherited", out int done, 0); if (done > 0) return null;
            int lv = Level(dead), so = Souls(dead);
            if (lv < 5 && so < 200) return null;
            dead.data.set("ngd_inherited", 1);
            Actor heir = Mentor.DiscipleOf(dead);   // ศิษย์สายตรงได้สิทธิ์ก่อน
            if (heir != null && !Has(heir, false)) heir = null;
            string sect = Jianghu.GetSect(dead);
            if (heir == null && sect != "") heir = Jianghu.Members(sect).Where(x => x != null && x != dead && x.isAlive() && Has(x, false)).OrderByDescending(NgdData.CombatPower).FirstOrDefault();
            if (heir == null) try { heir = dead.getChildren(false).Where(x => x != null && x.isAlive() && x.isAdult() && Has(x, false)).OrderByDescending(NgdData.CombatPower).FirstOrDefault(); } catch { }
            if (heir == null) return null;
            if (lv - 1 > Level(heir)) Set(heir, lv - 1);
            if (so / 2 > Souls(heir)) { heir.data.set("ngd_wsoul_w", WeaponId(heir)); heir.data.set("ngd_wsoul", so / 2); heir.setStatsDirty(); }
            Bio.AddKey(heir, "ngd_ih_bio", dead.getName());
            GuildSystem.Announce(string.Format(LM.Get("ngd_ih_ev"), dead.getName(), heir.getName(), Level(heir), Souls(heir)));
            return heir;
        }

        public static void Apply(Actor a, BaseStats s)
        {
            int so = Souls(a);
            if (so >= 50) s["damage"] *= 1f + Mathf.Min(25, so / 50) * 0.01f;
            int l = Level(a);
            if (l > 0 && Has(a, false))
            {
                s["damage"] *= 1f + 0.06f * l;
                if (l >= 7) s["health"] *= 1f + 0.03f * (l - 6);
            }
            int la = Level(a, true);
            if (la > 0 && Has(a, true)) { s["health"] *= 1f + 0.05f * la; s["armor"] += 2 * la; }
        }

        /// <summary>เมืองที่มีโรงตีเหล็กเทพ: 4%/เดือน ตีบวกอาวุธให้ฮีโร่ที่เก่งสุดในเมือง (แรงค์ C ขึ้นไป)</summary>
        public static void MonthlyTick(List<City> cities)
        {
            foreach (var c in cities)
            {
                if (!Forge.HasForge(c) || Random.value > 0.04f) continue;
                var h = Forge.BestHero(c, 2);
                if (h == null) continue;
                // ตีชิ้นที่ขั้นต่ำกว่า (อาวุธหรือเกราะ)
                bool ar = Has(h, true) && (!Has(h, false) || Level(h, true) < Level(h, false));
                if (Level(h, ar) >= Max || !Has(h, ar)) continue;
                int cost = Cost(Level(h, ar));
                if (c.getResourcesAmount("gold") < cost * 2) continue;   // เก็บทองไว้ใช้อย่างอื่นด้วย
                c.takeResource("gold", cost);
                int before = Level(h, ar), r = Try(h, ar);
                if (r == 1 && Level(h, ar) >= 7)
                {
                    Bio.AddKey(h, ar ? "ngd_rf_bio_a" : "ngd_rf_bio", Level(h, ar));
                    GuildSystem.Announce(string.Format(LM.Get(ar ? "ngd_rf_ev_up_a" : "ngd_rf_ev_up"), h.getName(), c.name, Level(h, ar)));
                    try { Fx.Ultimate(h, "star"); } catch { }
                }
                else if (r == -1) GuildSystem.Announce(string.Format(LM.Get("ngd_rf_ev_down"), h.getName(), before, Level(h, ar)));
            }
        }
    }
}
