using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// แม่น้ำ (ตัวสร้างแผนที่ของเกมไม่มี): หลังสร้างโลก ขุดแม่น้ำจากที่สูง (เนิน/เชิงเขา) ไหลลงที่ต่ำจนถึงทะเล/ทะเลสาบ
    /// ทางน้ำกว้าง 1–2 ช่องเป็นน้ำตื้น (ข้ามได้ด้วยเรือ เป็นแหล่งปลา)
    /// </summary>
    public static class Rivers
    {
        public static int CountFor(string template)
        {
            switch (template)
            {
                case "ngd_world_realistic": return 16;
                case "ngd_world_pangaea": return 10;
                case "ngd_world_highlands": case "ngd_world_lakeland": return 8;
                case "ngd_world_continents": return 7;
                case "ngd_world_archipelago": return 2;
                default: return 0;
            }
        }

        static bool IsHigh(WorldTile t) { var id = t?.main_type?.id; return id == "hills" || id == "soil_high"; }
        static bool IsMountain(WorldTile t) { var id = t?.main_type?.id; return id == "mountains" || id == "summit"; }

        public static int Carve(int count)
        {
            if (count <= 0) return 0;
            var shallow = AssetManager.tiles.get("shallow_waters");
            if (shallow == null) { NgdMod.LogOnce("rivers: no shallow_waters tile"); return 0; }
            var all = World.world.tiles_list;
            // จุดเริ่ม: ที่สูงที่อยู่ติดภูเขา (ต้นน้ำ) ไม่งั้นที่สูงทั่วไป
            var sources = all.Where(t => IsHigh(t) && t.neighbours.Any(IsMountain)).ToList();
            if (sources.Count < count) sources.AddRange(all.Where(IsHigh));
            if (sources.Count == 0) return 0;
            int made = 0;
            var used = new List<Vector2>();
            for (int tries = 0; made < count && tries < count * 6; tries++)
            {
                var start = sources[UnityEngine.Random.Range(0, sources.Count)];
                var sp = new Vector2(start.x, start.y);
                if (used.Any(u => Vector2.Distance(u, sp) < 25f)) continue;   // แม่น้ำไม่เบียดกัน
                var path = Trace(start);
                if (path == null) continue;
                foreach (var t in path)
                {
                    Dig(t, shallow);
                    if (UnityEngine.Random.value < 0.55f)   // กว้าง 1–2 ช่อง
                    {
                        var side = t.neighbours[UnityEngine.Random.Range(0, t.neighbours.Length)];
                        if (side != null && !side.is_liquid && !IsMountain(side)) Dig(side, shallow);
                    }
                }
                used.Add(sp);
                made++;
            }
            try { World.world.redrawMiniMap(true); } catch { }
            return made;
        }

        static void Dig(WorldTile t, TileType water)
        {
            if (t == null || t.is_liquid || t.zone?.city != null) return;
            try { MapAction.terraformMain(t, water, AssetManager.terraform.get("flash"), false); }
            catch { try { MapAction.terraformMain(t, water, true); } catch { } }
        }

        /// <summary>เดินลงที่ต่ำ (สุ่มเล็กน้อย) จนเจอน้ำ · ยาว 25–400 ช่อง ไม่งั้นทิ้ง</summary>
        static List<WorldTile> Trace(WorldTile start)
        {
            var path = new List<WorldTile>();
            var seen = new HashSet<WorldTile>();
            var cur = start;
            Vector2 drift = UnityEngine.Random.insideUnitCircle.normalized;
            for (int i = 0; i < 400; i++)
            {
                path.Add(cur); seen.Add(cur);
                if (cur.neighbours.Any(n => n != null && n.is_liquid)) return path.Count >= 25 ? path : null;
                WorldTile best = null; float bestScore = float.MaxValue;
                foreach (var n in cur.neighbours)
                {
                    if (n == null || seen.Contains(n) || IsMountain(n)) continue;
                    // ต่ำกว่าดีกว่า · ไหลไปทางเดิมต่อ · สุ่มให้คดเคี้ยว
                    float s = n.Height - Vector2.Dot(new Vector2(n.x - cur.x, n.y - cur.y), drift) * 3f + UnityEngine.Random.value * 6f;
                    if (s < bestScore) { bestScore = s; best = n; }
                }
                if (best == null) return null;
                cur = best;
            }
            return null;
        }
    }
}
