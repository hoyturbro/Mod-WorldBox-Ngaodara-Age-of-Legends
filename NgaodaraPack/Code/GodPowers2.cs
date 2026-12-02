using System;
using System.Linq;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// พลังเทพชุด 2 (กดบนแผนที่ ใช้กับเมืองที่ใกล้ที่สุด):
    ///   สร้างกิลด์ทันที · ประกาศเควสเทพ (รางวัล ×3) · เร่งยุคเมือง
    /// </summary>
    public static class GodPowers2
    {
        public static City NearestCity(WorldTile tile, float maxDist = 60f)
        {
            if (tile == null) return null;
            City near = null; float best = maxDist;
            foreach (var c in World.world.cities)
            {
                var ct = c?.getTile(false);
                if (ct == null || !c.isAlive()) continue;
                float d = Vector2.Distance(new Vector2(ct.x, ct.y), new Vector2(tile.x, tile.y));
                if (d < best) { best = d; near = c; }
            }
            return near;
        }

        /// <summary>สร้างกิลด์ทันที: สร้างเสร็จในพริบตา (ถ้ากำลังสร้างอยู่ก็ทำให้เสร็จ)</summary>
        public static bool InstantGuild(WorldTile tile, string power)
        {
            var c = NearestCity(tile);
            if (c == null) { GodMenu.Tip("ngd_pw_no_city"); return false; }
            if (GuildSystem.HasGuild(c)) { GodMenu.Tip("ngd_pw_guild_have"); return false; }
            var b = c.buildings?.FirstOrDefault(x => x != null && x.isAlive() && x.asset?.id == "ngd_guild");
            if (b == null)
            {
                var asset = AssetManager.buildings.get("ngd_guild");
                var cost = asset.cost;
                try
                {
                    asset.cost = new ConstructionCost(0, 0, 0, 0);   // พรของเทพ: ไม่ใช้วัตถุดิบ
                    b = ai.behaviours.CityBehBuild.tryToBuild(c, asset);
                }
                catch (Exception e) { NgdMod.LogOnce("instant guild: " + e.Message); }
                finally { asset.cost = cost; }
            }
            if (b == null) { GodMenu.Tip("ngd_pw_guild_nospace"); return false; }
            try { if (b.isUnderConstruction()) b.completeConstruction(); } catch { }
            GuildSystem.Announce(string.Format(LM.Get("ngd_pw_guild_ev"), c.name));
            return true;
        }

        /// <summary>ประกาศเควสเทพ: เควสแรงค์สูงรางวัล ×3 บนกระดานของเมืองที่มีกิลด์</summary>
        public static bool DivineQuest(WorldTile tile, string power)
        {
            var c = NearestCity(tile);
            if (c == null) { GodMenu.Tip("ngd_pw_no_city"); return false; }
            if (!GuildSystem.HasGuild(c)) { GodMenu.Tip("ngd_pw_need_guild"); return false; }
            int top = Forge.Residents(c).Select(NgdData.GetRank).DefaultIfEmpty(0).Max();
            var q = QuestBoard.Post(c, null, Mathf.Clamp(top, 0, 7));
            if (q == null) return false;
            var l = QuestBoard.Load(c);
            var mine = l.LastOrDefault(x => x.Status == "open");
            if (mine != null) { mine.Reward *= 3; mine.Exp *= 3; mine.Note = "divine"; QuestBoard.Save(c, l); }
            GuildSystem.Announce(string.Format(LM.Get("ngd_pw_quest_ev"), c.name));
            return true;
        }

        /// <summary>เร่งยุคเมือง: แต้มวิจัยของเมืองขึ้นถึงเกณฑ์ยุคถัดไป (ยังห่างยุคโลกได้ไม่เกิน 1 ยุค)</summary>
        public static bool CityEraUp(WorldTile tile, string power)
        {
            var c = NearestCity(tile);
            if (c == null) { GodMenu.Tip("ngd_pw_no_city"); return false; }
            int e = Eras.CityEra(c);
            if (e + 1 >= Eras.ResearchNeeded.Length) { GodMenu.Tip("ngd_pw_era_max"); return false; }
            Economy.Set(c, "research", Math.Max(Eras.Research(c), Eras.ResearchNeeded[e + 1]));
            if (Eras.CityEra(c) == e) { GodMenu.Tip("ngd_pw_era_world"); return false; }
            GuildSystem.Announce(string.Format(LM.Get("ngd_news_city_era"), c.name, Eras.Name(Eras.CityEra(c))));
            return true;
        }
    }
}
