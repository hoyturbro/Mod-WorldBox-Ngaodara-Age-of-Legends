using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using NeoModLoader.General;
using UnityEngine;

namespace NgaodaraPack
{
    /// <summary>
    /// สัตว์คู่ใจ / ภูตอัญเชิญ:
    ///   นักฝึกสัตว์ นักล่าอสูร ดรูอิด → หมาป่า (แรงค์ E) → หมี (แรงค์ B)
    ///   ผู้อัญเชิญ หมอผี → ภูตไฟ (แรงค์ C) · เนโครแมนเซอร์ → โครงกระดูก 2 ตัว (แรงค์ D)
    ///   มังกร = พลังเทพเท่านั้น
    /// สัตว์คู่ใจไม่ทำร้ายเจ้านาย/อาณาจักรเจ้านาย และถือว่าศัตรูของเจ้านายคือศัตรูของตน · เดินตามเจ้านาย ไกลเกินจะวาร์ปมาหา
    /// เจ้านายตาย: ภูตอัญเชิญสลายไป · สัตว์กลับคืนป่า · สัตว์คู่ใจตาย: เรียกตัวใหม่ได้ใน 6 เดือน
    /// </summary>
    public static class Companions
    {
        public class Kind { public string Id, Actor, Icon; public bool Summon; public int MinRank, Count = 1; }

        public static readonly Kind[] Kinds =
        {
            new Kind { Id = "wolf", Actor = "wolf", Icon = "pet_wolf", MinRank = 0 },
            new Kind { Id = "bear", Actor = "bear", Icon = "pet_bear", MinRank = 3 },
            new Kind { Id = "spirit", Actor = "fire_elemental", Icon = "pet_spirit", Summon = true, MinRank = 2 },
            new Kind { Id = "skeleton", Actor = "skeleton", Icon = "pet_skeleton", Summon = true, MinRank = 1, Count = 2 },
            new Kind { Id = "dragon", Actor = "dragon", Icon = "pet_dragon", MinRank = 99 },   // พลังเทพเท่านั้น
        };
        public static Kind GetKind(string id) => Kinds.FirstOrDefault(k => k.Id == id);

        /// <summary>ชนิดสัตว์คู่ใจตามอาชีพ+แรงค์ (null = อาชีพนี้ไม่มี)</summary>
        public static Kind NaturalKind(Actor a)
        {
            if (OwnerOf(a) != null) return null;   // สัตว์คู่ใจเองไม่มีสัตว์คู่ใจซ้อน
            string c = NgdData.GetClass(a) ?? "";
            int r = NgdData.GetRank(a);
            switch (c)
            {
                case "beast_tamer": case "monster_hunter": case "druid": return r >= 3 ? GetKind("bear") : r >= 0 ? GetKind("wolf") : null;
                case "summoner": case "shaman": return r >= 2 ? GetKind("spirit") : null;
                case "necromancer": return r >= 1 ? GetKind("skeleton") : null;
            }
            return null;
        }

        // ---------------------------------------------------------------- ข้อมูล
        public static List<Actor> PetsOf(Actor owner)
        {
            owner.data.get("ngd_pets", out string s, "");
            var r = new List<Actor>();
            if (string.IsNullOrEmpty(s)) return r;
            foreach (var p in s.Split(','))
                if (long.TryParse(p, out long id)) { try { var a = World.world.units.get(id); if (a != null && a.isAlive()) r.Add(a); } catch { } }
            return r;
        }
        static void SavePets(Actor owner, IEnumerable<Actor> pets) => owner.data.set("ngd_pets", string.Join(",", pets.Select(p => p.getID().ToString())));
        public static Actor OwnerOf(Actor pet)
        {
            pet.data.get("ngd_pet_owner", out string s, "");
            if (!long.TryParse(s, out long id)) return null;
            try { var o = World.world.units.get(id); return o != null && o.isAlive() ? o : null; } catch { return null; }
        }
        public static string KindOf(Actor pet) { pet.data.get("ngd_pet_kind", out string s, ""); return s; }

        // ---- แผนที่ สัตว์→เจ้านาย (อ่านได้จากหลายเธรด: แทนที่ทั้งก้อน) ----
        static volatile Dictionary<long, Actor> _ownerOf = new Dictionary<long, Actor>();
        public static Actor CachedOwner(BaseSimObject o)
        {
            var map = _ownerOf;
            if (map.Count == 0 || !(o is Actor a)) return null;
            return map.TryGetValue(a.getID(), out var ow) ? ow : null;
        }

        /// <summary>เป็นพวกเดียวกันเพราะความสัมพันธ์สัตว์คู่ใจ (เจ้านาย ↔ สัตว์ · สัตว์ ↔ อาณาจักรเจ้านาย · สัตว์ ↔ สัตว์เจ้านายเดียวกัน)</summary>
        public static bool Friendly(BaseSimObject x, BaseSimObject y)
        {
            if (x == null || y == null) return false;
            var ox = CachedOwner(x); var oy = CachedOwner(y);
            if (ox == null && oy == null) return false;
            BaseSimObject sx = ox ?? x, sy = oy ?? y;
            if (sx == sy) return true;
            var kx = sx.kingdom; var ky = sy.kingdom;
            if (kx != null && kx == ky) return true;
            return kx != null && ky != null && !kx.isEnemy(ky) && (ox != null || oy != null) && kx.isCiv() && ky.isCiv();
        }

        public static void Rebuild()
        {
            var m = new Dictionary<long, Actor>();
            // เจ้านายถือรายชื่อสัตว์ของตัวเอง (กันกรณีสัตว์เพิ่งเกิดยังไม่อยู่ในรายชื่อยูนิต)
            foreach (var o in World.world.units)
                if (o != null && o.isAlive()) foreach (var p in PetsOf(o)) m[p.getID()] = o;
            foreach (var u in World.world.units)
            {
                if (u == null || !u.isAlive()) continue;
                var o = OwnerOf(u);
                if (o != null) m[u.getID()] = o;
            }
            _ownerOf = m;
        }

        // ---------------------------------------------------------------- เรียก/ปล่อย
        public static List<Actor> Summon(Actor owner, Kind k, bool announce = false)
        {
            var made = new List<Actor>();
            if (owner == null || !owner.isAlive() || k == null || AssetManager.actor_library.get(k.Actor) == null) return made;
            var keep = PetsOf(owner).Where(p => KindOf(p) == k.Id).ToList();
            foreach (var p in PetsOf(owner).Where(p => KindOf(p) != k.Id).ToList()) Release(owner, p, false);
            for (int i = keep.Count; i < k.Count; i++)
            {
                var t = NearTile(owner.current_tile, 2) ?? owner.current_tile;
                Actor pet = null;
                try { pet = World.world.units.spawnNewUnit(k.Actor, t, false, false, 0f, null, false, true); } catch (Exception e) { NgdMod.LogOnce("pet spawn " + k.Actor + ": " + e.Message); }
                if (pet == null) continue;
                pet.data.set("ngd_pet_owner", owner.getID().ToString());
                pet.data.set("ngd_pet_kind", k.Id);
                try { pet.data.name = string.Format(LM.Get("ngd_pet_name"), owner.getName(), LM.Get("ngd_pet_" + k.Id)); } catch { }
                Progression.Awaken(pet, false);
                NgdData.SetRank(pet, Math.Max(0, NgdData.GetRank(owner) - 2));
                NgdData.SetStar(pet, NgdData.GetStar(owner));
                pet.setStatsDirty();
                try { Fx.Teleport(pet); } catch { }
                made.Add(pet);
            }
            SavePets(owner, keep.Concat(made));
            Rebuild();
            // ตัวที่เพิ่งเกิดยังไม่อยู่ในรายชื่อยูนิตของเกมจนกว่าจะถึงเฟรมถัดไป: ใส่ในแผนที่ตรง ๆ
            var m = new Dictionary<long, Actor>(_ownerOf);
            foreach (var p in keep.Concat(made)) m[p.getID()] = owner;
            _ownerOf = m;
            if (made.Count > 0) Bio.AddKey(owner, "ngd_bio_ev_pet", LM.Get("ngd_pet_" + k.Id));
            if (announce && made.Count > 0)
                Jianghu.Event(string.Format(LM.Get("ngd_pet_ev_summon"), owner.getName(), LM.Get("ngd_pet_" + k.Id)), owner);
            return made;
        }

        public static void Release(Actor owner, Actor pet, bool rebuild = true)
        {
            if (pet == null) return;
            var k = GetKind(KindOf(pet));
            pet.data.set("ngd_pet_owner", "");
            pet.data.set("ngd_pet_kind", "");
            if (k != null && k.Summon && pet.isAlive()) { try { Fx.Teleport(pet); pet.die(false, AttackType.Divine, false, false); } catch { } }
            if (owner != null) SavePets(owner, PetsOf(owner).Where(p => p != pet));
            if (rebuild) Rebuild();
        }

        public static void ReleaseAll(Actor owner) { foreach (var p in PetsOf(owner).ToList()) Release(owner, p, false); Rebuild(); }

        static WorldTile NearTile(WorldTile c, int r)
        {
            if (c == null) return null;
            for (int i = 0; i < 12; i++)
            {
                var t = World.world.GetTile(c.x + UnityEngine.Random.Range(-r, r + 1), c.y + UnityEngine.Random.Range(-r, r + 1));
                if (t != null && t.cur_tile_type != null && t.cur_tile_type.ground && !t.cur_tile_type.liquid && !t.cur_tile_type.lava) return t;
            }
            return null;
        }

        // ---------------------------------------------------------------- รายเดือน: ได้สัตว์คู่ใจตามอาชีพ · เจ้านายตาย
        public static void MonthlyTick()
        {
            foreach (var a in World.world.units.ToList())
            {
                if (a == null || !a.isAlive()) continue;
                // สัตว์ที่เจ้านายตายแล้ว
                a.data.get("ngd_pet_owner", out string ow, "");
                if (!string.IsNullOrEmpty(ow) && OwnerOf(a) == null)
                {
                    var k = GetKind(KindOf(a));
                    a.data.set("ngd_pet_owner", ""); a.data.set("ngd_pet_kind", "");
                    if (k != null && k.Summon) { try { a.die(false, AttackType.Divine, false, false); } catch { } }
                    continue;
                }
                var nk = NaturalKind(a);
                if (nk == null) continue;
                a.data.get("ngd_pet_cd", out int cd, 0);
                if (cd > 0) { a.data.set("ngd_pet_cd", cd - 1); continue; }
                var pets = PetsOf(a);
                if (pets.Count >= nk.Count && pets.All(p => KindOf(p) == nk.Id)) continue;
                if (pets.Count == 0) a.data.get("ngd_pets", out string had, "");
                Summon(a, nk, NgdData.GetRank(a) >= 3);
                a.data.set("ngd_pet_cd", 6);
            }
            Rebuild();
        }
    }

    /// <summary>สัตว์คู่ใจเดินตามเจ้านาย (ทุก 1 วินาที) · ไกลเกิน 10 ช่องวาร์ปมาหา</summary>
    public class CompanionFollow : MonoBehaviour
    {
        float _t, _rb;
        void Update()
        {
            if (World.world == null) return;
            _t += Time.unscaledDeltaTime; _rb += Time.unscaledDeltaTime;
            if (_rb > 10f) { _rb = 0; try { Companions.Rebuild(); } catch { } }
            if (_t < 1f) return;
            _t = 0;
            try
            {
                bool paused = false; try { paused = World.world.isPaused(); } catch { }
                if (paused) return;
                foreach (var u in World.world.units)
                {
                    if (u == null || !u.isAlive()) continue;
                    var o = Companions.CachedOwner(u);
                    if (o == null || !o.isAlive()) continue;
                    float d = Vector2.Distance(u.current_position, o.current_position);
                    if (d > 10f)
                    {
                        var t = o.current_tile; if (t == null) continue;
                        try { u.cancelAllBeh(); u.setCurrentTilePosition(t); Fx.Teleport(u); } catch { }
                    }
                    else if (d > 3f && !u.isFighting())
                    {
                        try { u.goTo(o.current_tile, false, false, false, 0); } catch { }
                    }
                }
            }
            catch (Exception e) { NgdMod.LogOnce("companion follow: " + e.Message); }
        }
    }

    /// <summary>
    /// ตัดสินว่าจะโจมตีได้ไหม: areFoes สั้นมากจนเกมฝัง (inline) ไว้ในที่เรียก แพตช์ไม่ติด
    /// จึงแพตช์ canAttackTarget แทน (เกมใช้ตัวนี้ตอนหาเป้า)
    /// </summary>
    [HarmonyPatch(typeof(BaseSimObject), "canAttackTarget")]
    public static class Patch_CompanionAttack
    {
        public static bool Prefix(BaseSimObject __instance, BaseSimObject pTarget, ref bool __result)
        {
            try
            {
                if (Companions.Friendly(__instance, pTarget)) { __result = false; return false; }
            }
            catch { }
            return true;
        }
    }

    /// <summary>มิตร/ศัตรูของสัตว์คู่ใจ = ของเจ้านาย</summary>
    [HarmonyPatch(typeof(BaseSimObject), "areFoes")]
    public static class Patch_CompanionFoes
    {
        public static void Postfix(BaseSimObject __instance, BaseSimObject pTarget, ref bool __result)
        {
            try
            {
                var oa = Companions.CachedOwner(__instance);
                var ob = Companions.CachedOwner(pTarget);
                if (oa == null && ob == null) return;
                BaseSimObject sa = oa ?? __instance, sb = ob ?? pTarget;
                if (sa == sb || (oa != null && pTarget == oa) || (ob != null && __instance == ob)) { __result = false; return; }
                var ka = sa.kingdom; var kb = sb.kingdom;
                __result = ka != null && kb != null && ka != kb && ka.isEnemy(kb);
            }
            catch { }
        }
    }
}
