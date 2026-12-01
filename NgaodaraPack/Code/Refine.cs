using System.Collections.Generic;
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

        public static int Level(Actor a) { if (a == null) return 0; a.data.get("ngd_refine", out int v, 0); return v; }
        public static void Set(Actor a, int v) { a.data.set("ngd_refine", Mathf.Clamp(v, 0, Max)); a.setStatsDirty(); }
        public static string Tag(Actor a) { int l = Level(a); return l > 0 ? " <color=" + (l >= 7 ? "#ff9a3c" : "#ffd76a") + ">+" + l + "</color>" : ""; }
        public static int Cost(int lv) => 40 * (lv + 1) * (lv + 1);

        /// <summary>ลองตีบวก 1 ครั้ง · คืนค่า: 1 สำเร็จ · 0 ล้มเหลว (ไม่เสียขั้น) · -1 ล้มเหลวตกขั้น · -2 ตีต่อไม่ได้</summary>
        public static int Try(Actor a)
        {
            int l = Level(a);
            if (a == null || l >= Max || a.equipment?.weapon?.getItem() == null) return -2;
            if (Random.value < Chance[l]) { Set(a, l + 1); return 1; }
            if (l >= 7) { Set(a, l - 1); return -1; }
            return 0;
        }

        public static void Apply(Actor a, BaseStats s)
        {
            int l = Level(a);
            if (l <= 0 || a.equipment?.weapon?.getItem() == null) return;
            s["damage"] *= 1f + 0.06f * l;
            if (l >= 7) s["health"] *= 1f + 0.03f * (l - 6);
        }

        /// <summary>เมืองที่มีโรงตีเหล็กเทพ: 4%/เดือน ตีบวกอาวุธให้ฮีโร่ที่เก่งสุดในเมือง (แรงค์ C ขึ้นไป)</summary>
        public static void MonthlyTick(List<City> cities)
        {
            foreach (var c in cities)
            {
                if (!Forge.HasForge(c) || Random.value > 0.04f) continue;
                var h = Forge.BestHero(c, 2);
                if (h == null || Level(h) >= Max || h.equipment?.weapon?.getItem() == null) continue;
                int cost = Cost(Level(h));
                if (c.getResourcesAmount("gold") < cost * 2) continue;   // เก็บทองไว้ใช้อย่างอื่นด้วย
                c.takeResource("gold", cost);
                int before = Level(h), r = Try(h);
                if (r == 1 && Level(h) >= 7)
                {
                    Bio.AddKey(h, "ngd_rf_bio", Level(h));
                    GuildSystem.Announce(string.Format(LM.Get("ngd_rf_ev_up"), h.getName(), c.name, Level(h)));
                    try { Fx.Ultimate(h, "star"); } catch { }
                }
                else if (r == -1) GuildSystem.Announce(string.Format(LM.Get("ngd_rf_ev_down"), h.getName(), before, Level(h)));
            }
        }
    }
}
