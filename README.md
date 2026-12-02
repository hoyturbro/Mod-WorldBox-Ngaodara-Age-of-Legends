# Ngaodara: Age of Legends (เงาดารา: ยุคแห่งตำนาน)

A large modpack for **WorldBox**, built on [NeoModLoader](https://github.com/WorldBoxOpenMods/ModLoader).
Heroes rise through ranks and martial sects, and cities grow through eras that each have their own architecture. Legends are written into the chronicle and into every hero's biography.
Fully playable in **Thai** and **English**.

![City through the eras](docs/city_eras.png)

## What's new in v0.7.0
- **Sect Wars**
  - Righteous and unorthodox sects build up grudges through duels and rivalry, and eventually go to war.
  - A war lasts 3–6 months of duels between their best fighters.
  - The winner plunders the loser's secret manual. A winning attacker also seizes the enemy headquarters, and the losing sect master is deposed.
  - The winning side's top duelist is hailed as the war hero and gains renown and inner energy. It's recorded in their biography.
  - A sect that falls far behind may lose disciples, who defect to the winning side mid-war. Their former sect hunts them down later for a duel to the death.
- **Weapon and armor refining, +1 to +10**
  - Each weapon level adds +6% damage; from +7 up it also adds health. Each armor level adds +5% health and +2 armor.
  - The success chance drops with every level, and from +7 a failure drops the weapon one level.
  - Cities with a Divine Forge refine their best hero's weapon for gold. The armory tab has a god button to refine or reset.
- **Master and disciple**
  - Rank S+ sect masters take one personal disciple, who gains EXP every month and may learn the master's manuals.
  - When the disciple catches up, they "surpass the master" and graduate.
  - A disciple is first in line to inherit their master's weapon power.
- **Weapon souls**
  - Weapons absorb the souls of enemies they kill: +1% damage per 50 souls, up to +25%.
  - There are 5 awakening titles, from Bloodied to Thousand-Soul Relic.
  - Changing weapons loses the souls.
- **Weapon inheritance:** when a hero with a +5 or higher weapon, or 200+ souls, dies, the power passes to an heir (the strongest member of their sect, otherwise their child). The heir gets the refine level minus 1 and half the souls.
- **Balance pass:** tuned with a 1,000-year simulation (`balance_sim3.py`).
  - Rank S takes about 100 years and S5★ about 500 years.
  - Inner energy grows more slowly.
  - Elite fighters rarely die in battle.
- **Fixes**
  - Citizens get a rank only by registering at their city's Adventurer Guild. Cities with 10+ people build a guild, which is now cheap and needs no metal.
  - Sect masters no longer flip back and forth every month.
  - Poor cities no longer loop through bank loans and defaults.
  - The Martial World window buttons now fit the window.

## What's new in v0.6.0
- **Martial World (ยุทธภพ)**
  - 9 sects across righteous, neutral and unorthodox alignments, each with its own headquarters hall.
  - Inner energy measured in years, closed-door cultivation and qi deviation.
  - 22 martial manuals, 4 of them legendary and unique in the world.
  - Duels, plus a Grand Tournament every 5 years.
  - Martial titles.
- **Companions:** wolves, bears, fire spirits, skeleton servants and (by god power) dragons. They follow their master and fight their enemies.
- **Guild quest board:** escorts, bounties, cave exploration, bandits, rifts, gathering and live monster hunts.
- **Hero biographies:** an automatic life timeline for every hero.
- **Full visual overhaul:**
  - all city buildings for every era
  - skill effects, including 11 new ultimate animations
  - the whole mod UI
  - pixel-perfect in-hand weapons and new rank badges

## Features

**Heroes and power**
- Ranks E → D → C → B → A → S → SS → SSS → U → M → G, each with 12 stars. Breakthroughs can fail, and failing a legend gate costs stars.
- Lifespan grows with rank. Reaching S takes about 100 years; S5★ and above need 500+ years.
- 7 RPG stats (STR, AGI, VIT, INT, SPI, LUK, CHA) up to 9,999,999,999, plus game level up to 10,000 (MAX). Level, rank and stats are all linked.
- 30 classes, chosen at the guild when an NPC comes of age.
- Skill sources:
  - class skills
  - divine set skills
  - divine weapon skills
  - martial manuals
  - a Skill Tree (9 branches, 81 nodes)
- 7 skill slots, including an ultimate.

![Skill Tree](docs/skill_tree.png)

**Martial World**
- Sects choose disciples of any race. Ranks within a sect: outer disciple → inner disciple → elder → sect master.
- Inner energy (up to 1,000 years gives ×3 damage and health) also raises mana and lifespan.

| Martial World window | Martial tab (edit everything) |
|---|---|
| ![Martial world](docs/martial_world.png) | ![Martial tab](docs/martial_tab.png) |

![Sect halls](docs/sect_halls.png)

**Gear**
- 20 divine sets × 6 pieces, each with a full-set effect and a set skill.
- 20 divine weapons, each unique in the world and with its own skill.
- City **Divine Forge**: cities stockpile huge amounts of resources to forge gear for their best hero.

![Divine Forge](docs/divine_forge.png)

**Cities and eras**
- 6 eras: Stone, Bronze, Iron, Kingdom, Magic, Star.
- Every city building changes shape with its era. Houses follow the game's upgrade levels; the capital gets a king's castle; sect headquarters get their own halls.
- 15 functional new buildings:
  - guild
  - tavern
  - bank
  - school
  - forge
  - healer
  - bakery
  - stable
  - courthouse
  - bathhouse
  - and more
- City economy: trade, taxes, banks, debt, crisis, guild fame, and the quest board.

![Architecture per era](docs/architecture.png)

![Shops per era](docs/shops.png)

**Quests and biographies**

![Biography and quest board](docs/bio_and_quests.png)

**Effects**

![Ultimates](docs/ultimates.png)

**World and god tools**
- Ngaodara World Creator: a one-click new world. You choose:
  - shape
  - size
  - kingdoms per race
  - starting era
  - starting prodigies (no rank until their city builds a guild)
- Character editor tabs inside the vanilla unit window:
  - Stats
  - Divine powers and companions
  - Skills
  - Martial World
  - Biography
- City tabs:
  - storage
  - governance
  - divine forge
  - quest board
- Chronicle of legends, rifts, calamities and cults. All creatures and all equipment are unlocked.

![UI](docs/ui.png)

| World Creator | New world |
|---|---|
| ![World creator](docs/world_creator.png) | ![New world](docs/new_world.png) |

## Install

1. Install [NeoModLoader](https://github.com/WorldBoxOpenMods/ModLoader) for WorldBox.
2. Copy the `NgaodaraPack` folder into `WorldBox/Mods/`.
3. Start the game. NML compiles the mod on launch.

## Repository layout

| Path | What |
|---|---|
| `NgaodaraPack/` | The mod itself: `Code/` (C#), `GameResources/` (pixel art), `Locales/` (th/en) |
| `art*.py`, `tools_*.py` | Python (Pillow) scripts that generate all the mod's pixel art |
| `balance_sim*.py` | Balance simulations for ranks, eras and lifespan |
| `DESIGN.md` | Design document (Thai) |
| `deploy.ps1` | Copies the mod into the game's Mods folder |

## Credits

Created by **Hoyturbro**. All art is original and generated by the scripts in this repo.
WorldBox © Maxim Karpenko. This is an unofficial fan mod.
