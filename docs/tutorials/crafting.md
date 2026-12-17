# Crafting

The player receives the Craft Bundle at the start of a new game. Use it from
the Key Items pocket to open the crafting menu anywhere. The menu lets the
player choose up to four items from the Bag. Items are consumed only when the
exact ingredient set matches an available recipe.

For a fixed crafting location instead, point a sign, object, or other map event
at the reusable `Crafting_EventScript_CraftTable` script in
`data/scripts/crafting.inc`.

## Adding recipes

Add entries to `gCraftingRecipes` in `src/crafting.c`:

```c
{
    .ingredients = {ITEM_ORAN_BERRY, ITEM_ORAN_BERRY},
    .ingredientCount = 2,
    .resultItem = ITEM_BERRY_JUICE,
    .resultCount = 1,
    .requiredFlag = 0,
},
```

Ingredient order does not matter, but the ingredient count and quantities must
match exactly. `requiredFlag = 0` makes the recipe always available. Set it to
an event flag (for example, `FLAG_DEFEATED_ROXANNE`) to keep the recipe hidden
until that flag is set.

The default recipes include:

- Oran Berry + Oran Berry -> Berry Juice
- Pecha, Cheri, Rawst, Aspear, Chesto, or Lum Berry + Potion -> the matching
  status remedy (Antidote, Paralyze Heal, Burn Heal, Ice Heal, Awakening, or
  Full Heal)
- 3 Potions -> Super Potion; 3 Super Potions -> Hyper Potion; 3 Hyper Potions
  -> Max Potion
- 3 Repels -> Super Repel; 3 Super Repels -> Max Repel
- Poke Ball + Max Repel -> Smoke Ball
- 3 Poke Balls -> Great Ball; 3 Great Balls -> Ultra Ball
- Leppa Berry + Potion -> Ether; 3 Ethers -> Max Ether
- Leppa Berry + Ether -> Elixir; 3 Elixirs -> Max Elixir

Key items cannot be selected as ingredients. If the Bag has no room for the
result, crafting fails without consuming the ingredients.
