# About this fork

This is just my own fork of `pokeemerald-expansion` to customise a QoL build to my own taste, all credit for the original source goes to **RHH (Rom Hacking Hideout)** [![](https://img.shields.io/github/all-contributors/rh-hideout/pokeemerald-expansion/upcoming)](CREDITS.md) 


This is just my own fork of `pokeemerald-expansion` to customise a build to my own taste. All credit goes to the original creators of this decompilation.

### The following are enabled by using flags that are already built into pokeemerald-expansion

* **Battle & Mechanics:**
  * Always show move type-effectiveness indicators in battle (`B_SHOW_EFFECTIVENESS = SHOW_EFFECTIVENESS_ALWAYS`).
  * Gen 6+ party-wide Exp. Share toggleable via Key Item (`I_EXP_SHARE_ITEM = GEN_LATEST`), enabled by default on a new save.
  * Reusable TMs (`I_REUSABLE_TMS = TRUE`).
  * Use held evolution items (e.g., Electirizer, Magmarizer) directly from the bag to evolve Pokémon (`I_USE_EVO_HELD_ITEMS_FROM_BAG = TRUE`).
  * Allow Pokémon to forget HM moves without needing the Move Deleter (`P_CAN_FORGET_HIDDEN_MOVE = TRUE`).
  * Badge-based hard level cap system configured (`B_EXP_CAP_TYPE = EXP_CAP_HARD`, `B_LEVEL_CAP_TYPE = LEVEL_CAP_FLAG_LIST`, `B_RARE_CANDY_CAP = TRUE`), gated behind a custom toggle so it stays `OFF` by default until switched on via `L + R`.
* **Overworld & UI:**
  * HGSS-style overworld follower Pokémon with bobbing animations and matching Poké Ball release animations (`OW_FOLLOWERS_ENABLED = TRUE`, `OW_FOLLOWERS_BOBBING = TRUE`, `OW_FOLLOWERS_POKEBALLS = TRUE`).
  * View exact IV and EV numbers directly on the Pokémon Summary Screen (`P_SUMMARY_SCREEN_IV_EV_INFO = TRUE`, `P_SUMMARY_SCREEN_IV_EV_TILESET = TRUE`, `P_SUMMARY_SCREEN_IV_EV_VALUES = TRUE`).
  * Summary Screen Move Relearner (`P_SUMMARY_SCREEN_MOVE_RELEARNER` in `include/config/summary_screen.h`, already enabled by default in `pokeemerald-expansion`).
* **Debug Menu:**
  * Overworld Debug Menu enabled and accessible directly from the Start Menu (`DEBUG_OVERWORLD_MENU = TRUE`, `DEBUG_OVERWORLD_IN_MENU = TRUE`).
  * Unlocked built-in Debug Menu toggles (all `OFF` by default until toggled): Wild Encounters (`WE_FLAG_NO_ENCOUNTER`), Catching (`WE_FLAG_NO_CATCHING`), Collision (`OW_FLAG_NO_COLLISION`), and Trainer Sight (`OW_FLAG_NO_TRAINER_SEE`).

### Additional edits are contained as much as possible to separate customisation files, with minimal changes to existing files to preserve the source as much as possible and make it easier to merge any future upstream updates

* **Custom QoL Module (`include/00_custom_qol.h` & `src/00_custom_qol.c`):**
  * **New Game Starter Kit:** Automatically adds 999× Rare Candies and 99× of every Nature Mint to the PC, adds the Exp. Share and Linking Cord to the bag, and unlocks Running Shoes (`FLAG_SYS_B_DASH`) on a new save.
  * **Auto-Run Toggle (`L` Button):** Tap and release `L` in the overworld to toggle Auto-Run on or off, displaying a compact, non-blocking corner pop-up notification (`Auto-Run: ON` / `OFF`) that automatically dismisses after 1.5 seconds.
  * **Level Cap Toggle (`L + R` Combo):** Press `L + R` together in the overworld to toggle the badge-based level cap on or off (defaults to `OFF` on a new save), displaying a compact, non-blocking corner pop-up notification (`Level Cap: ON` / `OFF`).
  * **HM-less Field Moves:** Pokémon can use overworld field moves (Cut, Flash, Rock Smash, Strength, Surf, Fly, Dive, and Waterfall) directly from the overworld without needing to learn the move, provided the corresponding HM is in the bag and the Pokémon is capable of learning it. Only **Fly** and **Flash** are added to the Party Menu action list to keep menus clean and uncluttered.
* **Item Data (`src/data/items.h`):**
  * Moved the **Linking Cord** to the Key Items pocket (`POCKET_KEY_ITEMS`) and marked it reusable (`.importance = 1`) so trade-evolution Pokémon can evolve anytime without consuming the item.

---

---


# About `pokeemerald-expansion`

![Gif that shows debugging functionality that is unique to pokeemerald-expansion such as rerolling Trainer ID, Cheat Start, PC from Debug Menu, Debug PC Fill, Pokémon Sprite Visualizer, Debug Warp to Map, and Battle Debug Menu](https://github.com/user-attachments/assets/cf9dfbee-4c6b-4bca-8e0a-07f116ef891c) ![Gif that shows overworld functionality that is unique to pokeemerald-expansion such as indoor running, BW2 style map popups, overworld followers, DNA Splicers, Gen 1 style fishing, OW Item descriptions, Quick Run from Battle, Use Last Ball, Wild Double Battles, and Catch from EXP](https://github.com/user-attachments/assets/383af243-0904-4d41-bced-721492fbc48e) ![Gif that shows off a number of modern Pokémon battle mechanics happening in the pokeemerald-expansion engine: 2 vs 1 battles, modern Pokémon, items, moves, abilities, fully customizable opponents and partners, Trainer Slides, and generational gimmicks](https://github.com/user-attachments/assets/50c576bc-415e-4d66-a38f-ad712f3316be)

<!-- If you want to re-record or change these gifs, here are some notes that I used: https://files.catbox.moe/05001g.md -->

**`pokeemerald-expansion`** is a GBA ROM hack base that equips developers with a comprehensive toolkit for creating Pokémon ROM hacks. **`pokeemerald-expansion`** is built on top of [pret's `pokeemerald`](https://github.com/pret/pokeemerald) decompilation project. **It is not a playable Pokémon game on its own.**

# [Features](FEATURES.md)

**`pokeemerald-expansion`** offers hundreds of features from various [core series Pokémon games](https://bulbapedia.bulbagarden.net/wiki/Core_series), along with popular quality-of-life enhancements designed to streamline development and improve the player experience. A full list of those features can be found in [`FEATURES.md`](FEATURES.md).

# [Credits](CREDITS.md)

 [![](https://img.shields.io/github/all-contributors/rh-hideout/pokeemerald-expansion/upcoming)](CREDITS.md)

If you use **`pokeemerald-expansion`**, please credit **RHH (Rom Hacking Hideout)**. Optionally, include the version number for clarity.

```
Based off RHH's pokeemerald-expansion 1.17.2 https://github.com/rh-hideout/pokeemerald-expansion/
```

Please consider [crediting all contributors](CREDITS.md) involved in the project!

# Choosing `pokeemerald` or **`pokeemerald-expansion`**

- **`pokeemerald-expansion`** supports multiplayer functionality with other games built on **`pokeemerald-expansion`**. It is not compatible with official Pokémon games.
- If compatibility with official games is important, use [`pokeemerald`](https://github.com/pret/pokeemerald). Otherwise, we recommend using **`pokeemerald-expansion`**.
- **`pokeemerald-expansion`** incorporates regular updates from `pokeemerald`, including bug fixes and documentation improvements.

# [Getting Started](INSTALL.md)

❗❗ **Important**: Do not use GitHub's "Download Zip" option as it will not include commit history. This is necessary if you want to update or merge other feature branches.

If you're new to Git and GitHub, [Team Aqua's Asset Repo](https://github.com/TeamAquasHideout/Team-Aquas-Asset-Repo) has a [guide to forking and cloning the repository](https://github.com/TeamAquasHideout/Team-Aquas-Asset-Repo/wiki/The-Basics-of-GitHub) using GitHub Desktop. If you'd prefer to use the command line, you can alternatively use [Lunos's guide on PokéCommunity](https://www.pokecommunity.com/showthread.php?t=432321). Afterwards, you can follow one of the following guides:

## 📥 [Installing **`pokeemerald-expansion`**](INSTALL.md)
## 🏗️ [Building **`pokeemerald-expansion`**](INSTALL.md#Building-pokeemerald-expansion)
## 🚚 [Migrating from **`pokeemerald`**](INSTALL.md#Migrating-from-pokeemerald)
## 🚀 [Updating **`pokeemerald-expansion`**](INSTALL.md#Updating-pokeemerald-expansion)

# [Documentation](https://rh-hideout.github.io/pokeemerald-expansion/)

For detailed documentation, visit the [pokeemerald-expansion documentation page](https://rh-hideout.github.io/pokeemerald-expansion/).

# [Contributions](CONTRIBUTING.md)
If you are looking to [report a bug](CONTRIBUTING.md#Bug-Report), [open a pull request](CONTRIBUTING.md#Pull-Requests), or [request a feature](CONTRIBUTING.md#Feature-Request), our [`CONTRIBUTING.md`](CONTRIBUTING.md) has guides for each.

# [Community](https://discord.gg/6CzjAG6GZk)

[![](https://dcbadge.limes.pink/api/server/6CzjAG6GZk)](https://discord.gg/6CzjAG6GZk)

Our community uses the [ROM Hacking Hideout (RHH) Discord server](https://discord.gg/6CzjAG6GZk) to communicate and organize. Most of our discussions take place there, and we welcome anybody to join us!
