# Display aspect for [#55](https://github.com/vita-recomps/ss-delta/issues/55)

## Using the feature

Change **Display → Aspect ratio** and restart. Original is the default.
Set `aspect = expanded` under `[display]` in `ss-delta.ini` or pass
`--set display.aspect=expanded` for one run. The older
`--expanded-gameplay` switch also requests expansion for one run.

* **Original** fits the Vita picture into the window.
* **Expanded gameplay** widens supported real-time quest introductions,
  player arrival and gameplay on wide displays. The HUD is fitted
  separately. Books, menus, movies and unknown scenes retain their
  original framing. Supported drawable ratios range from 1.3 to 3.6.
  FSR disables expansion. Choose Bilinear and restart to enable it.
  Filter changes also require a restart while this mode is selected.
* **Stretch** uses the renderer's existing stretch setting, including
  its fullscreen pixel-perfect exception. This can distort the picture.

## HUD placement

With **Expanded gameplay** selected, choose **Display → HUD placement**
and restart. The setting applies to quests on displays wider than 16:9.
Use `hud_placement` under `[display]` or pass, for example,
`--set display.hud_placement=edges`.

| Choice | Value | Placement |
|---|---|---|
| Centered | `centered` | Keep the original HUD centered. |
| Balanced (default) | `balanced` | Use the available width up to a centered 21:9 area. |
| Screen edges | `edges` | Use the full width, including at 32:9. |

The life gauge moves left and the compass and offerings move right.
Balanced and Screen edges coincide at exactly 21:9. The artwork keeps
its proportions. World labels follow the camera, and the Black Rite
touch target retains its original position. Books and menus stay fitted.
Spell controls follow the HUD placement. Pausing keeps the offering
names and icons inside the menu frame. Save and Sacrifice stay together
in the center. Loading tips keep their proportions over the wide flash.
The journal crops the sides of the captured quest image to fit the page.

## Building and checking

Use the [normal build](BUILDING.md) and the standard
`overrides/eboot.json` for the installed region. Rebuild the eboot
when upgrading from 0.8.1 or earlier to enable expanded introductions.
A module with only `quest_aspect` still expands gameplay after arrival.
Without that feature the frontend falls back to Original. Verify
`quest_aspect` and `quest_intro_aspect` in the eboot feature list and `Expanded gameplay enabled`
when testing. These messages confirm configuration. Check presented
frames to verify the result.

The native override uses the existing module import callback. The host
advertises ASP1 in the reserved context word. Only a recognized camera
on a participating host requests the aspect, using synthetic stub
`0xfffffff0`. The host returns float bits in that word and the override
restores the capability before continuing. Older hosts initialize the
word to zero. This keeps the module layout and export list unchanged.
The renderer queues camera decisions in order. At 120 fps, two cameras
can update between display submissions, followed by a submission with
no update. Keeping just the latest aspect caused a single-frame return
to Original. The first scene now takes one decision for the entire frame,
including the HUD and presentation. An empty queue selects Original
unless the loading transition requests expanded framing. A frame drawing
the loading book stays fitted even if a camera initializes behind it.
Both overrides expire at the end of the frame.
The queue holds three decisions and drops the oldest on overflow.
Set `VITA3K_TRACE_ASPECT=1` to log the submitted aspect and drawable
ratio. A submitted aspect of zero means no camera expansion.
Check `Presentation aspect changed` for the actual framing, including
the loading effect. The logger coalesces repeated lines. See
[regional program hashes](01-research.md) and
[visual checks](02-baseline.md).

Run `python -I tools/test_override_features.py` and
`python -I tools/test_quest_aspect.py` in a developer shell. The latter
compiles the actual camera override against a small host fixture.
The fork's native resolution tests cover the regional HUD classifiers,
full-frame overlay exception, camera ordering, resize and queue drain.

## Design and verification checklist

The following checks include outstanding work. See the [plan](03-plan.md)
for current status.

## 1. Identify the camera and the layers

Use the [camera findings](01-research.md#camera-aspect-and-projection)
to instrument a local build. Log frame, caller, camera pointer, mode,
FOV, aspect and output matrix at entry and exit of `0x81815d22`.
Correlate these with GXM targets, shader pairs, viewport, clip region,
texture sources and draw order. Capture a stationary quest, a pan, lock-on,
pause, results, Librom opening, a page turn, episode playback and the
return to combat. Compare the same route at stock settings in Vita3K.

**Hypothesis** — a stable game task or camera owner distinguishes the
quest view. Prove it across reloads and regions. A perspective camera
can also draw a curled page, character preview or shadow map. A 960×544
draw could be the world, a composite or the HUD. Neither property alone
is a safe selector. Identify the transition *before* its first visible
frame. If reliable selection fails, keep that whole sequence original.

## 2. Prove the geometry in one quest

Use actual drawable width W and height H. Let A = W/H and B = 960/544.
Use the original output aspect even at 640×368 or with padded surfaces.
At zero extent suspend updates. Start at 3440×1440, then 5120×1440.

* For A ≥ B keep vertical FOV v and set aspect to A (Hor+). For A < B
  preserve horizontal coverage by setting v′ = 2 atan(tan(v/2) B/A)
  and aspect A (Vert+). Confirm radians and the FOV convention first.
  At 4:3 this adds about 32% vertical span. Test the ceiling and ground.
  Recompute from each original camera update so zoom and shake survive.
* Apply to the identified camera before **both** matrix and bounds
  calculations. Restore original inputs after use if they persist.
  Verify CPU visibility by panning an enemy and scenery across the old
  edge. Check particles, shadows, LOD, aiming and lock-on independently.
  Keep simulation and target selection unchanged. Do not patch all six
  constants. Verify offsets separately on Asia. For an AOT override,
  gate on the matching feature bit, run `tools/test_override_features.py`
  and fall back to Original for unsupported modules or JIT paths.
* **Hypothesis** — a fixed-size intermediate can carry the wider view
  compressed horizontally, then present it across W×H. This avoids
  changing guest allocations. The camera corrects world proportions.
  The HUD needs the inverse compensation below. At 5120×1440 this gives
  roughly half the original horizontal samples per degree near center.
  Measure detail and frame time at several render scales. If inadequate,
  investigate host-side scaling of matching color, depth, resolve and
  sampled views together. Check aliasing and readbacks before shipping.
  Preserve the [guest graphics budget](01-research.md#the-graphics-pool-and-the-journal-crash-local-2026-11-25).

## 3. Compose by purpose

Compute a centered UI rectangle R of size (960s, 544s), with
s = min(W/960, H/544). For a fixed intermediate the corresponding
normalized width and height are min(1,B/A) and min(1,A/B). At 5120×1440,
R is about 2541×1440. At 1440×1080 it is 1440×816.

| Content | Proposed treatment |
| --- | --- |
| Quest scenery and world effects | Use the full drawable. Check depth of field, fog, Mind's Eye, bloom and distortion for edge seams and elliptical radii. |
| Fixed HUD, prompts, subtitles and tutorial art | Transform into R. Intersect transformed guest clips with R. Restore viewport and scissor after the group. |
| Enemy markers, damage numbers and target rings | Compare with projected world points during a pan. Keep anchors in world screen coordinates and scale glyphs uniformly about each anchor. Check off-screen arrows separately. |
| Fades, flashes and screen tints | Cover the entire output, including the first and last transition frames. Clear unused margins on every fitted frame. |
| Journal, page shadows, book mesh, illustrations, text, movies and loading art | Fit the whole original scene into R once. Keep intermediate page textures, masks, UVs and animation distances intact. |
| Pause over combat | Keep the world stable and fit the panel. If the menu uses a captured background, preserve its capture geometry. Use original framing for an inseparable sequence. |

[The Android report](https://github.com/vita-recomps/ss-delta/issues/28)
describes broken page animation. **Hypothesis** — content parked outside
the Vita rectangle becomes visible early. Centering alone cannot hide it.
Clip at the final page composite, including any blur or shadow. Avoid
clipping an intermediate texture needed by a later fold. Test forward,
reverse, rapid cancel, skip, chapter boundaries and quest return with
frame sequences. Fail on any stray page pixel in the margins, missing
fold, double scaling, stale world strip or one-frame framing jump.

## 4. Wire presentation and input together

In the pinned Vita3K tree under `vita3k/`, keep scene selection in
`games/ss-delta/`. Pass an optional layout with the submitted frame so
queued frames retain their own policy. Leave other games unchanged.

* Inspect `renderer/src/vulkan/sync_state.cpp` for flat and real viewports
  and region clipping. Apply UI transforms only to proven draw groups.
  If world and HUD are already merged at presentation, move upstream
  to the HUD submission. A final filter cannot separate them.
* Share geometry across both paths in `renderer/src/vulkan/screen_filters.cpp`
  and the touch viewport in `renderer/src/vulkan/renderer.cpp`. The current
  stretch option also changes touch mapping. Preserve Original's special
  fullscreen pixel-perfect behavior. Check 1920×1080 explicitly.
* Map physical UI touches through R, rejecting starts outside it before
  unsigned conversion in `touch/src/touch.cpp`. Preserve front/rear ranges.
  Keep Android `TouchTargetMap.java` and `OnScreenControls.java` in sync
  with R. Allow separate camera swipes and virtual controls in the margins.
  Keep pointer ownership through release or cancellation. Test Black Rite,
  journal drags, mouse, multitouch, cutouts, resize and resume. Cancel
  active gestures on geometry changes. Check for controls obscuring HUD.

## 5. Acceptance

1. Unit-test rectangles, round trips, boundaries and FOV at native,
   narrower, wider, odd and zero sizes. Run Android `TouchLayoutTest`.
   Compare matched camera landmarks with Original inside R. The center
   composition should agree within rounding, with extra scenery outside.
2. Record both guest frames and actual presented output with controls.
   At 960×544 and with the option off, require unchanged presentation
   and input. Test 16:9, 16:10, 4:3, 19.5:9, 20:9 and the
   [desktop requests](https://github.com/vita-recomps/ss-delta/issues/32)
   at 2560×1080, 3440×1440, 5120×2160, 3840×1080 and 5120×1440.
3. Use isolated saves. Sweep maps with `tools/map-sweep.ps1`, then play
   a quest through results into a journal chapter repeatedly. Track pool
   headroom, GPU memory and frame times. Cover all four native resolutions,
   US/EU and Asia, 30 and 60 fps, desktop Vulkan and physical Android.
   Confirm 32:9 on hardware with the volunteer from #55. Keep unverified
   scene types fitted and document remaining bars before enabling broadly.
