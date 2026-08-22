# MARKET BODY — AI reconstruction file

Purpose: a single self-contained document from which an AI system can understand the entire
project and rebuild it, or read any body and narrate it accurately. Where this file references
a numbered invariant it is authoritative; the per-topic files (`MARKET_BODY.md`, amendments,
part specs) hold the fuller prose but nothing here depends on them.

Scope: United States, 1900–present. Static geometry (Rhino/Grasshopper). No animation, no
forecasting.

===============================================================================
## 0. WHAT IT IS
===============================================================================

A relational instrument. The US economy at a chosen time window is rendered as one anatomical
figure: head + chest + four limbs. Each segment encodes three statistical moments in static
geometry; colour encodes economic function. The purpose is to read cross-asset relationships —
especially *divergences*, where parts that normally co-move come apart — at a glance. The body
shows co-movement, never causation.

Reading contract, three questions:
1. What matters here?  → segment WIDTH (structural weight)
2. What changed?       → segment TAPER (standardised change over the window)
3. What disagrees?     → segments whose taper diverges from their historical companions

===============================================================================
## 1. INVARIANTS (I1–I20) — never violate
===============================================================================

I1  Ratios, never nominal. Denominator = nominal GDP. Head is the exception: percentage points
    (rates are already unit-free).
I2  Three moments, one grammar: width=level, taper=standardised change, thickness=volatility.
I3  Fixed frame. Total extent per part is constant; only proportions move.
I4  Provenance over completeness. Never fabricate; blank+flag beats a guess.
I5  Flags are data: data | fresh(sourced, edge-of-record) | interp(gap≤2) | sparse(gap>2) |
    reconstructed(weak deep-history proxy) | clamp(outside) | thin | absent | immaterial.
    Emitted per segment.
I6  No reciprocals/derived siblings. Excluded as segments: velocity=1/(M2/GDP); real rate=
    crown−waist; long yield=crown+neck. They remain readings, not segments.
I7  No double-counting across parts. Each quantity belongs to exactly one part. Gross federal
    debt=chest.hips; public-held Treasuries=bond limb; credit spread=head.jaw but MIRRORS the
    bond limb (flag, never sum).
I8  Shared adaptive window. One events.csv drives every part.
I9  Emergence is legible. Null-then-present = an asset being born; never backfill zeros.
I10 Annual is a rollup; finer is the record (2008 annual inflation +3.8% vs Dec +0.1%).
I11 Standardise against window-matched history. sigma = (change − μ_w)/σ_w where μ_w,σ_w are
    over ALL historical changes of the SAME window length w. Makes different window lengths
    comparable; prevents long-window saturation.
I12 Normalisation domains are FROZEN, never per-frame (domains.csv).
I13 One channel, one question: width=level at `end`; taper=change across start→end;
    thickness=volatility over a FIXED trailing period (default 10y), not the display window.
I14 Beyond ~3 years, render a STRIP (small multiples), not one averaged body.
I15 Absolute render bounds by REMAP, never truncation: x'=MIN+x·(MAX−MIN). clamp flattens
    ties; remap preserves ordering.
I16 Domains must RESOLVE ordinary variation. Percentile cores + soft-compressed tails; enforce
    IQR ≥ 0.30 of the normalised band at build time.
I17 Structure dates, dynamics do not. Identify a year by absence/pinning/structural ratios
    first; use tapers only to pick within a bracket.
I18 Angular slots FROZEN at birth. Ring of SLOT_COUNT (constant, not child count); a branch
    never gives up its slot. 3D analogue of I12.
I19 Limbs branch freely; anatomy is not a constraint. Taxonomy IS topology. Dash=same axis
    (subdivision); circle=new axis (branch); which one is derived from volume reconciliation.
I20 Colour = economic FAMILY, fixed value + discrete TWO-ENDED confidence tier. Families:
    heat=red(acute)/pink(soft), leverage=purple, claims=blue, policy/activity=yellow. Anchored
    exceptions: heart red 255,0,0 · labor blue 0,144,173 · crown yellow 255,204,51. No adjacent
    repeats. Confidence fill (orthogonal, discrete, brighter=more real), 5 tiers:
    colour=sourced(data) > 180grey=fresh(sourced,edge-of-record) > 128grey=estimated(interp/
    sparse) > 80grey=reconstructed > black=absent(clamp/absent/immaterial). fresh != absent --
    different darknesses (unsettled-but-real vs never-measured). An all-absent limb still
    renders as a black scaffold stub, never disappears. See AMENDMENT_06 (revised).

===============================================================================
## 2. DATA MODEL
===============================================================================

Shared files (one copy, used by every part):
  denominator.csv    year, nominal_gdp, cpi, population
  events.csv         event, type, start, end, key_date, source, window
  domains.csv        key, space(linear|log), lo, hi, t_lo, t_hi, p_lo, p_hi, n, freq   [frozen]
  sigma_tables.csv   key, window, mu, sigma, n                                          [frozen]
  colors.csv         role, r, g, b   [Amendment 06 v2 RGBs -- see Sec 5]
  segment_roles.csv  key, role       [Amendment 06 assignments -- see Sec 5]
  confidence_tiers.csv flag, tier, r, g, b   [Amendment 06 Sec 2 revised, 5-tier two-ended;
                     -1,-1,-1 = use function colour]
  anchors.csv        key, fact, from, to, type(pinned|absence)
  render_limits.csv  part, strip, w_min, w_max, t_min, t_max   -- strip is load-bearing
                     (Amendment 02 Sec 4's raised-floor row set for strip_n>1)

Per-part files (swap <name>):
  part_<name>_dataset.xlsx    README·Annual·Event_Monthly·Sources·Formulas  (source of truth)
  part_<name>.csv             flat annual interface
  part_<name>_monthly.csv     event-window resolution, fractional-year keys
  taxonomy_<name>.csv         key, parent, relation, birth, slot, depth      (limbs only)
  part_<name>_gh.py           generator (numeric resolver, no geometry)

CSV schema (per part):
  period, part_total, seg_<a>, seg_<b>, …, seg_<a>_share, …, confidence
  - period: int year or fractional (2008.6667 ≈ Sep 2008)
  - seg_*: ÷GDP×100 for limbs; percentage points for head
  - part_total & seg_*_share meaningful ONLY for limbs (segments sum to a quantity); chest and
    head leave part_total blank, no share columns
  - blank = not measured, NEVER 0

Definitions:
  ratio       = series ÷ nominal_gdp × 100
  share       = segment ÷ part_total × 100
  change      = (v_end / v_start − 1) × 100
  sigma       = (change − μ_w) / σ_w                      [I11, window-matched]
  volatility  = stdev over fixed trailing period (10y); <24 obs → flag `thin`   [I13]
  window w    = clamp(W_MIN + W_K·d, W_MIN, W_MAX), d = yrs to nearest event; W_MIN 3 W_MAX 13 W_K 0.6
  labor_util  = 100 − unemployment
  inflation   = December year-over-year

Resolution tiers:
  modern ~1990→ daily/weekly · mid 1945–1990 monthly · long 1926–1945 annual+event-months ·
  deep 1900–1926 annual ratios only.

===============================================================================
## 3. THE PARTS
===============================================================================

CHEST  (built, frozen) — 5 linear segments, top→bottom:
  labor       100−unemployment            role money(blue)
  shoulders   M2/GDP                       role money(blue)
  heart       M2 growth YoY                role risk(red)
  waist       inflation Dec YoY            role risk(red)
  hips        gross federal debt/GDP       role leverage(violet)
  Data 1929–2021 (BEA/Treasury/BLS); M2 from FRED M2SL 1959+ / Friedman-Schwartz pre-59.
  Real GDP base = chained 2012$.

HEAD  (built, frozen) — 4 linear segments, superior→inferior:
  crown   policy rate (FEDFUNDS, from 1954)         role risk(red)
  eyes    implied volatility (VIXCLS, from 1990)    role pump(pink)
  jaw     credit stress BAA−AAA (from 1919)         role risk(red)   [mirrors bond limb, I7]
  neck    yield slope GS10−TB3MS (from 1953)        role leverage(violet)
  Units = percentage points (I1 exception). part_total blank. Honest depth: full from 1990,
  partial to 1953, jaw-only to 1919, nothing before. For 1929 the head is one segment (jaw).

BONDS  (built) — right leg, branching tree. Volume = debt securities outstanding/GDP.
  Amendment 06 (supersedes Amendment 05's all-leverage monochrome reading): POLYCHROME by
  credit type -- treasuries/agency_debt=leverage(purple), municipals=activity(yellow),
  corporate=pump(pink), agency_mbs/private_label_mbs/abs=money(blue). Reads as
  diversification as it branches.
  Tree (proximal→distal; ○=branch/new axis, else dash):
    treasuries ├ nominal ├ tips(1997,subdivision)
    agency_debt · municipals
    corporate  ├ investment_grade ├ high_yield(1983, subdivision→branch, ambiguous)
    ○ agency_mbs(1973, BRANCH; first material securitised volume -- the 1970 agency-MBS
      programme predates a reconciling series, see BUILD.md patch_04 log)  └ ○ private_label_mbs
      (node only, no data source found -- absent by I4)
    ○ abs(1987, BRANCH) ├ auto_card ├ clo(node only, no reconciling volume source found --
      absent by I4; SIFMA's CLO data is partial/recent and doesn't reconcile at annual
      frequency for the full span)
  Source: Fed Financial Accounts 1945+, SIFMA 1980+ detail; public-held Treasuries only (I7).
  Pre-1945 = single unsegmented chain (honest: market not yet differentiated).
  Grey junctions (Amendment 05 Sec 4): mechanism implemented and verified against synthetic
  data, but no real bonds year currently renders one -- treasuries.tips never reaches
  MATERIAL_MIN (0.10) of (nominal+tips) at real-world TIPS share (~8% max), and
  corporate.high_yield is modeled as a branch, not a same-chain subdivision dash, so it
  isn't a junction candidate under this build's topology either. Documented, not a bug.

FUTURE LIMBS (specced defaults, confirm per segment when built):
  equities (arm)    total market cap/GDP ("Buffett indicator"); role money(blue); wall ~1926.
  commodities (arm) SPECIAL: no outstanding stock (a barrel is consumed). Width = real price
                    level (deep history, honest as input-cost flow); investable AUM = emergent
                    finger (index funds ~1991, ETFs ~2004). Width NOT commensurable with other
                    limbs — declare wherever read. role activity(yellow); gold→money(blue).
  realestate (leg)  household+commercial value/GDP (Fed B.101, 1945+); REITs born 1960. No true
                    high-frequency print — REITs the only sub-annual proxy, flag it. role
                    leverage(violet); reits→money(blue).
  Emergence law: new assets appear at the speculative fingertip on the nearest familiar limb,
  then differentiate (own structure) or stay a permanent toe. Crypto currently fails the
  independence test → long finger on the equities arm until data shows decoupling (testable).

===============================================================================
## 4. COMPONENT ARCHITECTURE
===============================================================================

Two-stage, engine factored out:

lib/bodylib.py — the only place engine logic lives:
  load_series, resolve(series,t)->(value,flag), window(t,events), slope_std,
  standardise(change,history)->sigma, normalise(level,domain)->0..1 [percentile+soft tails],
  allocate_thickness(shares,n,T_MIN,T_MAX)->list [water-filling, sums to 1], emit(...)

Generators  parts/<name>/part_<name>_gh.py — config block + bodylib call. Emit numbers under
  keys `<part>.<segment>.<field>`, field ∈ {level, sigma, top, bottom, thickness} plus topology
  {chain,index,parent_chain,slot,depth,relation,birth}. Outputs: keys, values, flags, segments,
  json. NO geometry. Orientation: top=superior/proximal, bottom=inferior/distal; +sigma ⇒
  bottom wider (rising toward the extremity).

Renderer  render/body_renderer_gh.py — part-agnostic; decodes topology → geometry. Linear
  chain = degenerate tree, so chest/head render unchanged.
  Segment = lofted frustum of revolution (top/bottom are radii).
  Joint   = sphere at a branch (I18 frozen slot; child_dir = parent rotated by branch_angle
            about a deterministic slot-rotated perpendicular).
  Spacer/junction = thin cylinder disc: 'structure' role by default, 'junction' role (grey,
    bigger, offset) at a contested sibling-subdivision boundary — see §5 grey rule.
  Inputs: keys/values/topology, plane, scale, length, branch_angle, joint_factor,
    joint_r_min/max, spacer_t, spacer_offset(additive: r_spacer = r1 + spacer_offset, NOT a
    multiplier — spacer_overhang is retired), seg_r_min, strip_n(default 1),
    branch_len_factor 0.6, depth_falloff 0.85, phase 0, spread 0.6, eps_deg 2,
    material_min 0.10, contest_max 0.85, t_junc_min 1.0, t_junc_max 6.0, offset_max 8.0,
    colors(role-keyed, Amendment 06 v2 RGBs), segment_roles(key→role map),
    confidence_tiers(flag→tier→rgb, Amendment 06 Sec 2, optional -- unwired keeps every
    segment at its function colour regardless of flag, the pre-06 behaviour).
    equalize_tips/lock_length are SPECCED, NOT BUILT — no toggle exists in the renderer, so
    branch_len_factor/depth_falloff always apply; nothing today defers to them.
    Outputs: leg_segments, branches, joints, spacers, spacer_roles, spacer_colors, keys,
    colors, planes, flags, hip_plane, root_r_first, root_r_last, data_fraction(warn>0.35).
    (The single `breps` output named in earlier drafts of this file was split before
    Amendment 04a landed — see BUILD.md's session logs. `hip_plane` is the limb's own
    base attachment point/axis, for
    orienting it against whatever it attaches to.)
    Branch length = Σ(seg extents)·branch_len_factor·depth_falloff^depth (root exempt).
    Branch ring angle theta = phase + spread·(slot/SLOT_COUNT)·360 + slot·eps_deg·(1−spread);
    slot is the FROZEN taxonomy integer (I18) — never a child count.
  Normalisation math (in bodylib, applied by generator):
    w = clamp((level−lo)/(hi−lo),0,1) via percentile+soft-tail normalise (I16)
    h = TAPER_GAIN·clamp(sigma,−SIGMA_CLAMP,SIGMA_CLAMP);  top=clamp(w−h,0,1); bottom=clamp(w+h,0,1)
    then REMAP into visible band: x'=W_MIN+x·(W_MAX−W_MIN)  [I15, order matters: taper then remap]
    thickness via allocate_thickness on fixed-trailing-period volatility shares [I13]
    constants: TAPER_GAIN 0.06 · SIGMA_CLAMP 3.0 · MIN_T 0.05 · TRAIL_YEARS 10 · MIN_OBS 24

===============================================================================
## 5. COLOUR (I20) — Amendment 06 palette v2 + confidence
===============================================================================

Role → RGB (colors.csv, AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 1 -- supersedes Amendment 05's
table below the line):
  structure  black  0,0,0        joints, axis, separators, and the lowest confidence tier
  junction   grey   128,128,128  a live subdivision boundary (conditional, disc geometry)
  leverage   purple 167,46,191   debt / claims on the base
  money      blue   0,144,173    money & ownership claims
  activity   yellow 255,204,51   policy / administered price / real activity
  pump       pink   255,115,115  softer heat: fear, inflation
  risk       red    255,0,0      acute heat: money-growth, credit stress

Rule BENT on purpose: strict one-function-one-colour is relaxed to a FAMILY rule, so three
user-set anchors (heart=red, labor=blue, crown=yellow) fit alongside a no-adjacent-repeat rule
(chest.shoulders is now leverage/purple, not money; chest.waist is now pump/pink, not risk;
head.crown is now activity/yellow, not risk). Cross-body reading holds at the family level
(all heat is warm, all leverage is purple), not exact hue. Segment→role via segment_roles.csv;
missing key for a PRESENT segment = build error, never default to black.

Bond leg is deliberately POLYCHROME by credit type (treasuries/agency_debt=leverage purple,
municipals=activity yellow, corporate=pump pink, agency_mbs/abs=money blue) — reads as
diversification as it branches, not as one monochrome violet limb (Amendment 05's original
design, since retired).

Confidence — a SECOND, orthogonal, DISCRETE dimension (confidence_tiers.csv, flag→tier→rgb),
revised to a TWO-ENDED 5-tier ladder (01_MILESTONES/AB_A6_confidence):
  sourced        data                     function colour (role rgb above)
  fresh          fresh                    180,180,180 — real & sourced, but edge-of-record,
                                           near-solid. Computed: fresh iff flag==data AND
                                           year >= series_max_year − FRESH_WINDOW(default 2)
  estimated      interp, sparse           128,128,128 — filled/interpolated from real points
  reconstructed  reconstructed            80,80,80 — a distant/weak deep-history proxy
  absent         clamp/absent/immaterial  0,0,0 — no data exists, load-bearing shape only
Brighter = more real; no smooth fades, exactly 5 possible fills per segment. `fresh` and `absent`
are DIFFERENT darknesses on purpose (the correction this revision makes) -- unsettled-but-real
(this year) must not read the same as never-measured (e.g. pre-1945 bonds). Multi-flag segments
(e.g. sparse,thin) use the DARKEST tier present (absent>reconstructed>estimated>fresh>sourced);
`thin` itself doesn't affect colour. `absent`→black and emergence reinforce each other: a finger
turns from black to its function colour the moment real data starts. junction (128,128,128) and
estimated (128,128,128) share the SAME rgb by design — disc vs trapezoid geometry disambiguates
them, not colour. `reconstructed` is defined in confidence_tiers.csv but nothing in this codebase
currently emits that flag (known gap, not fabricated -- see validate.py).

An all-absent limb STILL RENDERS: if every segment of a root/trunk chain resolves absent (e.g.
bonds pre-1945), render/body_renderer_gh.py synthesises one black scaffold-stub segment at
seg_r_min spanning the chain's normal length, rather than the limb disappearing. This closed a
real, previously undiagnosed bug -- the reported "bond leg renders only at 1944" was never
year-specific; any fully-absent-root year vanished, and pre-1945 (no reconciling bond source) is
exactly that state for every year in that range.

Grey junctions are CONDITIONAL — render between two sibling subdivisions IFF both present, both
material (≥0.10 of parent), and contested (|share_a−share_b|<0.85). Otherwise no grey. When
drawn, thickness = size of contested boundary, offset = signed window-matched z-score of the
share-difference change (drifts toward the winning sibling). Separate extent budget; counted in
data_fraction. Trivial/lopsided splits render adjacent with no grey. (Mechanism unchanged from
Amendment 05; only the colour table above it changed.)

End-radius outputs (Amendment 06 Sec 3): renderer also emits root_r_first/root_r_last -- the
root/trunk chain's proximal-top and distal-bottom radii, model units post-scale/post-remap, for
aligning a limb to a socket or capping its tip. Root chain only; if the taxonomy-final segment
is absent, these reflect the last present one and `info` says so.

===============================================================================
## 6. STORYTELLING PROTOCOL (reading a body)
===============================================================================

Input: this file + a SNAPSHOT. Snapshot MUST carry: window(start,end,resolution),
render(per-part scale+height), camera(view direction for 3D), data_frac; then per segment
key·level·sigma·top·bottom·thickness·flag; then overlapping events. Blank = not measured.

Reading order: (1) frame it — window, resolution, weakest flag; (2) head first (prices
everything); (3) chest (the medium); (4) limbs by width then taper; (5) find the DIVERGENCE —
the segment whose taper disagrees with its usual companions; (6) match an archetype; (7) state
what you cannot say.

DATING order (I17, distinct from reading): absence → pinning → structural ratios (debt/GDP runs
≈16→106→32→55→105→128 across the century) to BRACKET the era, then dynamics to pick the year.
Report bracket AND year. Cross-check anchors.csv and events.csv.

Archetypes:
  Liquidity rally     head easing; chest shoulders+heart flaring; ALL limb tapers positive.
  Supply shock        commodity arm tapers hard positive IN ISOLATION; waist lags.
  Deleveraging        bond leg SPLITS: treasuries+ / high-yield collapses; head jaw wide;
                      real-estate leg negative. (2008.)
  Bubble inflation    one segment's WIDTH growing vs its own history; rest unremarkable.
  Bubble burst        that segment's taper collapses, width shrinks; labour lags; head eases.
  Stagflation         waist wide, labour narrowing, commodity arm wide, bond leg taper neg.
  Debasement          gold+crypto+equities flare + shoulders widen; check crown−waist (real rate) neg.
  Administered prices a segment near-zero variance while neighbours are loud (heart flares,
                      waist flat) → policy suppression, not calm; violent catch-up on release.

Guardrails: describe then interpret, kept separable · co-movement ≠ causation · no prediction
(final vintages; NBER dates as-revised) · respect flags (name sparse/clamp/thin before using) ·
commodity-arm width not comparable across limbs · a violent taper on a narrow finger is a small
event loudly drawn · absence is information · NO WINDOW → interpret levels only (taper is
undefined without a window) · don't compare widths across parts without render scales · one new
parameter must not invert a reading · the body cannot distinguish administered prices from
genuine disinflation, only show the contradiction.

===============================================================================
## 7. ENVIRONMENT FACTS
===============================================================================

- recalc.py/LibreOffice unusable on target (LibreOffice absent; Python 3.7 vs 3.9+ hints).
  Never depend on Excel formula eval — read literal cells with openpyxl, compute in Python.
- openpyxl.save() can corrupt xl/styles.xml (cellStyles xfId past compacted cellStyleXfs) →
  every later load_workbook throws IndexError. Fix = zip-level xfId remap. Cosmetic; data fine.
- Grasshopper path inputs: absolute, include filename, Item access. Panel-of-text or folder
  path both fail.
- FRED CSV: https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>. Used: M2SL, GFDEBTN, GDP,
  CPIAUCSL, POPTHM, FEDFUNDS, VIXCLS, AAA, BAA, GS10, TB3MS.
- I run in a sandbox with no network to the user's machine or GitHub; files reach a reviewing
  AI only by upload. Version control + validate.py-in-loop is the intended optimisation.

===============================================================================
## 8. STATUS & OPEN QUESTIONS
===============================================================================

Built & frozen: chest, head. Built: bonds (branching test bed — TIPS=subdivision,
MBS=branch, high-yield=ambiguous; 2008 leg-split partially passes, see Known gaps below).
Amendment 04/04a/05 (branching, branch controls, palette) all implemented and passing in
validate.py. Not built: real estate, equities, commodities, and the emergent fingers
(crypto, HY, MBS, REITs).

Limb schedule (one-new-problem-per-limb, risk-retired order; see BUILD.md §5c):
  1 bonds       — branching machinery (done)
  2 real estate — low-frequency/REIT-proxy; reuses branching; completes both legs
  3 equities    — pre-1926 wall + first emergent finger (crypto); unlocks full-body read
  4 commodities — stock/flow mismatch, price-vs-AUM; most bespoke, hence last
  Refactor gate between 1 and 2: bodylib.py must be the single engine before real estate
  copies anything. Phased checks: bonds→2008 leg-split; +real estate→both legs 2007–09;
  +equities→full 2006/2009/2015; +commodities→1973–74 supply shock.
NOTE: GUIDE_HUMAN.md's 2006/2009/2015 worked example is aspirational until equities (step 3).

Open: (1) commodities "volume" definition — price level vs AUM (partly resolved: both, one as
width one as finger); (2) gold → commodity arm or monetary chest/head?; (3) crypto decoupling
test that would promote it from finger to limb; (4) head before or after limbs (done: head
built first); (5) whether the four limbs sum to a meaningful "total marketable assets/GDP" and
what is deliberately excluded (private equity, FX, collectibles); (6) equalize_tips on/off;
(7) strip sub-window sigma: against sub-window length (frame-honest) or full span (frame-
comparable) — currently the former.

Resolved: the reported "bond leg renders only at 1944" bug — fixed via the render_limits.csv
bonds row (it was missing entirely, silently falling back to an unbounded w_min=0.0/t_max=1.0
default); verified by sweeping the resolver across 1943–2020, renders correctly throughout.

===============================================================================
## 9. FILE INDEX
===============================================================================

MARKET_BODY.md              normative master (invariants, architecture, storytelling)
BUILD.md                    folder layout, migration map, ordered tasks
PART_HEAD.md                head spec (built)
PART_BONDS.md               bond limb spec (built)
AMENDMENT_02_RENDER_LIMITS  absolute bounds by remap; thickness water-filling (built)
AMENDMENT_03_RESOLUTION…    percentile domains, resolution test, dating protocol, anchors (built)
AMENDMENT_04_BRANCHING      frozen slots, generator/renderer split, geometry (built)
AMENDMENT_04a_BRANCH_CONTROLS branch length (per-chain) + placement (phase/spread) (built)
AMENDMENT_05_PALETTE        junction geometry mechanism (built; colour TABLE superseded by 06;
                             no real bonds year currently triggers a junction -- Sec 3 notes)
AMENDMENT_06_PALETTE_CONFID palette v2 (exact RGB, the bend), 5-tier TWO-ENDED confidence
                             (fresh vs absent), end-radii, all-absent-limb-renders fix (built)
GUIDE_HUMAN.md              plain-language companion + worked 2006/2009/2015 comparison
GUIDE_AI.md                 this file
(archive: CLAUDE.md, CLAUDE_PATCH.md, METHOD.md, MARKET_BODY_v1_backup.md — superseded)
