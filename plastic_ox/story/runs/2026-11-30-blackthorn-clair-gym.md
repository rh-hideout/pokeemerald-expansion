# 2026-11-30 — Blackthorn: Clair's Gym, town music, Meteor Falls people

Follow-up to PR #80 (Blackthorn audit). Notes: `blackthorncity-hns`, `meteorfalls-1f-1r`.

## Done

- **Clair's Gym is the HNS Blackthorn Gym.** `PlasticOx_ClairGym` now uses the donor's
  `LAYOUT_BLACKTHORN_CITY_GYM_HNS` (41 × 60 lava hall; tilesets were already in the tree),
  imported by `plastic_ox/alpha/import_blackthorn_interiors.py`. `build_story.room()` gained
  `boss_xy`/`greeter_xy` overrides and a per-guide arrival tile; the hall has its own door at
  `(20,58)` and no exit attendant.
- **Bridge puzzle**: four trigger rows each lower the next bridge (donor metatiles),
  `VAR_POX_BLACKTHORN_GYM_STATE` (0x4091, unused in both Emerald and FRLG var tables) keeps
  them down across re-entries. Registered in `plastic_ox/story/triggers.py`.
- **Five Gym trainers**, ids 987–991, win flags in `POX_KANTO_TRAINER_FLAGS`; OU parties Lv 54–57
  via `apply_trainer_teams_v2.py` (fixed late salts). Two statues; dragons on the ledges.
- **Sprites**: HNS Clair (own palette tag) and HNS cooltrainer M overworld sprites from the donor.
- **Music**: town `MUS_RG_ROUTE11` → `MUS_RG_FUCHSIA`; Gym `MUS_GYM` → `MUS_RG_GYM`
  (RG mapping per IMPORT_GUIDE; HG tracks are not in this ROM).
- **Cozmo** unhidden (`region_v7` no longer hides him) with two lines about water and his notebooks.
- **Meteor Falls 1F 2R**: Nicolas and John & Jay rescaled to Lv 52–54, rematch/match-call
  plumbing dropped, dialogue rewritten from the note's voice guidance.

## Verification

- `plastic_ox/demo/test_blackthorn_gym.py` (new), `test_blackthorn.py`, `test_gym_rules.py`;
  `test_review_fixes.py` passes its Blackthorn steps (fails later on the Ecruteak east road, as on master).
- `make pox-check-static`.

## Open

- Clair's own pre-battle/badge lines are still generic.
- The dead villain objects and item-flag mismatches in Meteor Falls 1F 1R.
