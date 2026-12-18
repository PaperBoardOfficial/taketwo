# Editorial data graphics

Choose a graphic by the question: **how much compared with what**, **how many out
of a whole**, **what changed over time**, or **where and how connected**. A chart
should make a relationship easier to understand than the spoken number alone.

## Prepare the evidence

Freeze the values, units, dates, source and calculation in a local data file before
rendering. Keep the displayed rounding separate from the values used for geometry.
Use a common denominator for a comparison: a total fund, an estimated individual
payment and an individual maximum are not interchangeable bars. A highlight or
narration should follow the data, not a prewritten dramatic conclusion.

The practice kits contain historical and illustrative claims. Reverify any that
will appear in a new public video. Their formulas and animation are reusable;
their settlement eligibility, payouts, deadlines and political commentary are not
automatically current. The chart kit even pairs 411 of 650 seats with language
about nobody reaching a majority. Recompute the takeaway: 411 exceeds 326. Reading
a polished prompt does not validate its story.

## Marker bar chart

**Visual construction:** warm paper; strong editorial headline; a yellow sweep
behind one meaningful phrase; restrained deck/source; crisp axes; one hero bar and
muted comparables. Roughen fill edges and add fine speckle inside the bars. Keep
axis positions, gridlines, labels and numerals stable.

For nonnegative values, a zero-based linear scale is
`width(value) = plot_width * value / axis_max`, with a common positive axis maximum
covering the data. A zero-only dataset needs an explicit domain; the old port's
logarithm-based automatic tick step does not handle it. Negative values need a
proper diverging axis rather than this simple width formula. Allocate room for the
largest value label outside the bar. Measure actual font bounds after loading the
font; do not assume an average character width proves a label fits.

An archival 30 fps choreography, useful as a starting example:

| Event | Start frame | Action |
|---|---:|---|
| Headline | 6 | Reveal to a stable readable position |
| Deck | 12 | Establish metric and scope |
| Grid / axis | 24 | Establish the comparison scale |
| Phrase highlight | 30 | Sweep over about 34 frames |
| Bars | 40, then 8-frame stagger | Grow each over about 46 frames |
| Value count-up | Near each bar's landing | Resolve to the exact displayed value |
| Takeaway | After the comparison reads | State the relationship, not another unrelated fact |

Synchronize the important value with its spoken cue. If the narration says the
number before the count-up finishes, show the true value early or retime the reveal.
Do not leave an intermediate animated count where viewers can mistake it for the
final fact. Reflow the plot to the current aspect ratio and row count; a landscape
chart shrunk into portrait often wastes space and makes the labels unreadable.

For an SVG marker edge, use seeded turbulence as a displacement input with a small
amplitude and a padded filter region. Inspect the **rendered** stroke at final size.
The kit requested `baseFrequency=5`; the later port found approximately `0.028`
worked in its coordinate space. Those values are not interchangeable across filter
units, scales and output sizes. Tune the effect by visible edge roughness, not by
copying a magic number. Texture should not materially change apparent bar length.

## Dot population / parliament

The chart kit's semicircle uses a **straight XY lattice clipped to a half-disc**,
not concentric rings. Generate a regular grid, keep centers inside the semicircle,
then adjust spacing/boundary allocation to obtain the intended count. Count the
actual displayed dots. If one dot represents multiple people, state that unit;
do not imply an exact one-person count with an approximate decorative cloud.

Use one deterministic order for both category assignment and reveal. The kit
sorts by angle for a left-to-right sweep; separately sorting color groups and
animation indices would create misleading temporary groupings. Keep group counts
and the final legend consistent. A majority threshold is derived from the actual
total; a line through a graphic only works if the viewer can interpret it correctly.

Reveal with a short spring at each dot and a wave across the array. The source
uses damping 19, stiffness 280, mass 0.6, starting at frame 40 over a roughly
100-frame wave. These are settings in that renderer, not portable physical units.
Preserve a crisp final circle, avoid clipping overshoot, then reveal the annotation
or isolated dot after the whole has become understandable. Tiny repeated dots must
survive final-resolution encoding without flicker or moiré.

## Line chart with an editorial trace

Freeze arrays locally; never fetch live data while evaluating frames. State whether
time means calendar dates or days since a common threshold. The kit aligns each
series to its first day at or above 100 and uses a logarithmic vertical scale with
1–2–5 ticks. That choice serves relative growth; use it only if the explanation and
labels make it understandable. Log scales cannot represent zero or negative data.

Reveal all series by the **same x/time progress**, using a moving clip boundary or
time-based partial geometry. Equal percentages of each path's total length do not
correspond to equal dates: the steep, long path would advance at a different time
than the flat one. Keep endpoint labels attached to the active visible point.
Resolve collisions by separating labels vertically and drawing leaders back to
their series; don't move the actual data to create space.

For subtle hand-drawn boil, use two seeded, centered displacement fields and blend
between them. If independent equal-variance fields use weights `a` and `b`, divide
their weighted sum by `sqrt(a*a + b*b)` to avoid variance falling at the midpoint.
This is a texture technique, not a data transformation: keep amplitude small and
leave axes/labels alone. A simple discontinuous seed swap creates a jump; gradual
crossfades preserve a hand-rendered edge. Inspect the trace with treatment off as
well, to ensure the numerical relationship remains accurate.

## Move from one graphic to the next

For a chart-to-map handoff, keep a shared visual ground and make the incoming
graphic answer the next part of the explanation. The Empire inflation/debt scene
draws a chart, slides it aside, introduces a map while that exit is still in
progress, then brings the total into the foreground. Its local frame schedule is
chart draw 30–150, chart exit 150–185, map arrival 165–210 and headline 190–240.
The overlap connects ideas without requiring a dissolve or a fake chart-to-map
morph. Adjust the schedule to the new voice. The outgoing and incoming graphics
must remain distinguishable during the overlap; never sacrifice the final chart
reading merely to keep everything moving.

## Map flyover from vector geometry

Build geographic shapes once from suitable GeoJSON/TopoJSON and freeze the geometry
and provenance. Use a single projection for the map, route and markers. A plausible
silhouette or a reviewer's description is not geographic validation. An archived
state-map output has actual state geometry even though one generated description
calls it a rectangle.

A useful sequence establishes context, travels to the region, draws/highlights its
boundary, then reveals the local point and explanatory label. Keep camera states
explicit: center, zoom, tilt, visible extent and focus. For a flat projected point
`(x, y)` and camera scale `s`, translation
`(screen_center_x - s*x, screen_center_y - s*y)` centers that point. Fit bounds to
the usable viewport, leaving room for labels. Derive centers and marker positions
from geometry or verified coordinates, not guesses made for visual balance.

For a tabletop perspective, transform the map within a clipped viewport. Moving a
large unbounded plane under perspective can expose empty corners or cause it to
leave the scene. End one segment with the same camera state that begins a continuous
next segment. A purposeful hard cut may change the state; a supposed continuous
handoff should not reset it invisibly.

The local port moves from the lower 48 to Washington, outlines the state, then
reveals a county marker. Its late close-up has a very large soft outline/pin halo.
Use it to study the move, not to copy that blur. A map-space stroke or glow grows
with camera zoom: put labels/pins in screen space, use non-scaling strokes where
supported, or compensate sizes by scale. Review the largest zoom, not just the
overview. Make exclusions such as Alaska/Hawaii clear when they matter to the claim.

Routes, ships, flags and aircraft can be still sprites moving along paths, with
orientation following the tangent. Tie an interruption or barrier to a visible
cause. These mechanisms come from the map kit; geopolitical claims and imagery
remain source-specific. Smoke, trails and ripples can be code-drawn for an
image-only build. Do not quietly import the kit's keyed explosion/ocean videos
when the brief excludes footage.
