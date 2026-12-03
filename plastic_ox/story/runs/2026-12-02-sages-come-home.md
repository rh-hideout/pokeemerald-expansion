# 2026-12-02 — Sages come home when beaten; front-office stair unblocked

**Scope:** the legendary sages were not seen returning to the Ecruteak sage office, so the Tin Tower (Moltres) never opened.

## Found
- `EcruteakCity_SageOffice1_hns`: one of three identical old men stood on `(16,2)`, the only tile in front of the stair `(16,1)` to the back office. The back office (returned sages, keeper, Bellchime Trail door) was unreachable on foot. The harnesses warped straight into the back office and never noticed.
- Sages only went home once their legendary was **caught**, not once the sage was beaten.

## Done
- Front office: the third sage stands aside at `(17,3)`; the three use different sprites.
- `pox_legendary_sage`: a beaten sage leaves (fade, `removeobject`); the legendary stays and offers the capture alone. `sage_stays=1` keeps MORTY beside SUICUNE until the catch.
- `FLAG_POX_BEAT_<X>_SAGE`: names for the sages' existing trainer-win flags (no new IDs). They are the on-site sage's hide flag and what the office and the keeper count. Radio Tower and Ilex (temp-flag sites) hide the beaten sage on transition.
- Office: the roof (Moltres) sage comes home too at `(6,6)`; he is not one of the door's five. Keeper has a line for it.
- Bible ("Entei" section), `ecruteakcity-hns`, `tintower-roofday-hns` notes updated.

## Open
- `test_meteor_falls.py::test_wild_tables` fails on the B1F 2R level range (Lv 46 vs table 48-52). Wild tables are untouched here; not checked against master.
- The front-office sages' "after" lines still have all three present while one says "the two have gone".
