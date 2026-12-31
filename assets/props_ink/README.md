# Coach Universe — comic-INK prop kit (GPT image, 2026-12-13; Kai: "nailed the style")

31 transparent PNGs cut from `research/assets/gpt-refs/INK_full_kit_sheet_LOVED.webp` (white key + flood fill + edge
un-mixing, 3× Lanczos upscale; source cells were ~150–450 px, so keep display size ≤ ~3× the source cell).
Re-cut: `python3 -I _cut_from_sheet.py` (paths inside point to the scratchpad copy).

| Video | Files |
|---|---|
| 1 Travel | boot_open, boot_closed (swap open→closed + CLACK!), stamp_no_extra_stops, ticket_travel_agency (BREAKFAST INCLUDED — save for a later episode) |
| 2 Express | track_out_for_delivery → track_delivery_failed → track_delivered (same card, 3 states), parcel, stamp_delivered, stamp_returned |
| 3 Crime scene | tape_crime_scene (long strip, tile/stretch), cone_1, cone_2, cone_3, tag_shoe, stamp_case_open, stamp_case_closed |
| 4 LeBron | jar_lebron_pay_me (EMPTY), moth_wings_up / moth_wings_down (flap by swapping), stamp_still_unpaid, badge_parody |
| Universal | sfx_clack, sfx_thud, sfx_swish, sfx_ding, burst, ui_elevator_going_up, ui_battery_defense_0, ui_player2_disconnected, banner_ankles_offline |

Motion: arrival (slam/slide + squash), reaction (shake, state swap on the real event frame), exit. Add our own soft
shadow in code. Pair hits with real SFX from scripts/vfx/sfx/.
