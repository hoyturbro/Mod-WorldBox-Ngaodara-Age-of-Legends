using System;
using System.Collections.Generic;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// คาราวานการค้าเดินทางจริงบนแผนที่ (เมือง → เมือง ในอาณาจักรเดียวกัน หรืออาณาจักรที่มีสนธิสัญญาการค้า)
    ///   ถึงปลายทาง = เมืองปลายทางได้ทอง · ระหว่างทางอาจถูกโจรปล้น (มีผู้คุ้มกันจากกิลด์ = ปลอดภัยกว่า) → กิลด์ต้นทางตั้งเควสปราบโจร
    /// ค่าหัวเมือง: เมืองที่มีกิลด์และทองพอ ตั้งค่าหัวมอนสเตอร์แรงค์สูงที่อยู่ใกล้ด้วยทองของตัวเอง
    /// </summary>
    public static class Caravans
    {
        public class Caravan { public City From, To; public Vector3 A, B; public float T, Dur; public int Value; public bool Escort, Checked; }
        public static readonly List<Caravan> Active = new List<Caravan>();
        public const int MaxActive = 16;

        public static void MonthlyTick(List<City> cities)
        {
            Active.RemoveAll(c => c.From == null || c.To == null || !c.From.isAlive() || !c.To.isAlive());
            foreach (var k in Realm.Kingdoms())
            {
                if (Active.Count >= MaxActive) break;
                if (UnityEngine.Random.value > 0.35f) continue;
                var mine = k.getCities().Where(c => c != null && c.isAlive()).ToList();
                // ปลายทาง: เมืองในอาณาจักรเดียวกัน หรือเมืองของอาณาจักรที่มีสนธิสัญญา
                var partners = mine.ToList();
                foreach (var o in Realm.Kingdoms()) if (o != k && Realm.HasTreaty(k, o)) partners.AddRange(o.getCities());
                if (mine.Count == 0 || partners.Count < 2) continue;
                var from = mine[UnityEngine.Random.Range(0, mine.Count)];
                var to = partners.Where(c => c != from).OrderBy(_ => UnityEngine.Random.value).FirstOrDefault();
                Spawn(from, to);
            }
            try { CityBounties(cities); } catch (Exception e) { NgdMod.LogOnce("city bounty: " + e.Message); }
        }

        public static Caravan Spawn(City from, City to)
        {
            var ta = from?.getTile(false); var tb = to?.getTile(false);
            if (ta == null || tb == null) return null;
            float dist = Vector2.Distance(new Vector2(ta.x, ta.y), new Vector2(tb.x, tb.y));
            if (dist < 8f || dist > 220f) return null;
            bool escort = GuildSystem.HasGuild(from) && Forge.Residents(from).Any(Progression.Official) && UnityEngine.Random.value < 0.6f;
            var cv = new Caravan
            {
                From = from, To = to, A = ta.posV3, B = tb.posV3, Dur = Mathf.Clamp(dist * 0.9f, 20f, 160f),
                Value = Mathf.Clamp(Economy.Gold(from) / 12, 5, 80) + 10, Escort = escort,
            };
            Active.Add(cv);
            return cv;
        }

        /// <summary>เดินหน้า (เรียกทุกเฟรมด้วยเวลาในเกม)</summary>
        public static void Advance(float dt)
        {
            for (int i = Active.Count - 1; i >= 0; i--)
            {
                var c = Active[i];
                c.T += dt / c.Dur;
                if (!c.Checked && c.T >= 0.5f)
                {   // กลางทาง: โจรดักปล้น
                    c.Checked = true;
                    float risk = c.Escort ? 0.03f : 0.12f;
                    if (UnityEngine.Random.value < risk) { Robbed(c); Active.RemoveAt(i); continue; }
                }
                if (c.T >= 1f) { Arrive(c); Active.RemoveAt(i); }
            }
        }

        static void Arrive(Caravan c)
        {
            if (c.To == null || !c.To.isAlive()) return;
            try { c.To.addResourcesToRandomStockpile("gold", c.Value); } catch { }
            Economy.Set(c.To, "trade_in", Economy.Get(c.To, "trade_in") + c.Value);
        }

        static void Robbed(Caravan c)
        {
            GuildSystem.Announce(string.Format(LM.Get(c.Escort ? "ngd_cv_ev_robbed_escort" : "ngd_cv_ev_robbed"), c.From.name, c.To.name, c.Value));
            if (GuildSystem.HasGuild(c.From)) try { QuestBoard.Post(c.From, "bandit"); } catch { }
        }

        // ---------------------------------------------------------------- ค่าหัวเมือง
        static void CityBounties(List<City> cities)
        {
            foreach (var c in cities)
            {
                if (!GuildSystem.HasGuild(c) || Economy.Gold(c) < 300 || UnityEngine.Random.value > 0.1f) continue;
                if (QuestBoard.Load(c).Any(q => q.Type == "bounty" && (q.Status == "open" || q.Status == "taken"))) continue;
                var ct = c.getTile(false); if (ct == null) continue;
                var mon = World.world.units.Where(u => u != null && u.isAlive() && GuildSystem.IsMonster(u) && NgdData.GetRank(u) >= 3)
                                           .FirstOrDefault(u => u.current_tile != null && Vector2.Distance(new Vector2(u.current_tile.x, u.current_tile.y), new Vector2(ct.x, ct.y)) < 45f);
                if (mon == null) continue;
                int pay = Mathf.Min(Economy.Gold(c) / 4, 200 + NgdData.GetRank(mon) * 60);
                var q = QuestBoard.Post(c, "bounty", Mathf.Clamp(NgdData.GetRank(mon) - 1, 0, 7));
                var l = QuestBoard.Load(c);
                var mine = l.LastOrDefault(x => x.Type == "bounty" && x.Status == "open");
                if (mine == null) continue;
                try { c.takeResource("gold", pay); } catch { }
                mine.Reward += pay; mine.Note = "city"; QuestBoard.Save(c, l);
                GuildSystem.Announce(string.Format(LM.Get("ngd_cv_ev_bounty"), c.name, pay, mon.getName()));
            }
        }
    }

    /// <summary>วาดคาราวานบนแผนที่ (ซ่อนเมื่อซูมออกไกลมาก)</summary>
    public class CaravanMarkers : MonoBehaviour
    {
        readonly List<SpriteRenderer> _pool = new List<SpriteRenderer>();
        Sprite _sp;

        void LateUpdate()
        {
            try
            {
                if (World.world == null) return;
                try { Caravans.Advance(World.world.elapsed); } catch { }
                var cam = World.world.camera;
                int n = 0;
                if (cam != null && cam.orthographicSize < 140f)
                {
                    if (_sp == null) { _sp = EditorTabs.Icon("caravan"); if (_sp?.texture != null) _sp.texture.filterMode = FilterMode.Point; }
                    if (_sp != null)
                        foreach (var c in Caravans.Active)
                        {
                            while (_pool.Count <= n)
                            {
                                var go = new GameObject("ngd_caravan"); go.transform.SetParent(transform, false);
                                var r = go.AddComponent<SpriteRenderer>(); r.sortingOrder = 31800;
                                int id = SortingLayer.NameToID("EffectsTop"); if (SortingLayer.IsValid(id)) r.sortingLayerID = id;
                                _pool.Add(r);
                            }
                            var sr = _pool[n++];
                            sr.sprite = _sp;
                            float size = Mathf.Clamp(cam.orthographicSize * 0.035f, 1.2f, 5f);
                            float sc = size / Mathf.Max(0.01f, _sp.bounds.size.x);
                            bool left = c.B.x < c.A.x;
                            sr.transform.localScale = new Vector3(left ? -sc : sc, sc, 1f);
                            var pos = Vector3.Lerp(c.A, c.B, Mathf.Clamp01(c.T));
                            pos.y += Mathf.Sin(c.T * 120f) * 0.15f;   // ล้อกระเด้ง
                            sr.transform.position = new Vector3(pos.x, pos.y, 0f);
                            sr.color = c.Escort ? Color.white : new Color(1f, 0.92f, 0.85f, 0.95f);
                            if (!sr.gameObject.activeSelf) sr.gameObject.SetActive(true);
                        }
                }
                for (int i = n; i < _pool.Count; i++) if (_pool[i].gameObject.activeSelf) _pool[i].gameObject.SetActive(false);
            }
            catch (Exception e) { NgdMod.LogOnce("caravans: " + e.Message); }
        }
    }
}
