# Seam ledger

> Mined from the corpus by `python tools/seam_audit.py --mine`, then curated:
> the spine follows the creation order, and a patch is `frozen` only when it has
> a check and a counterexample. The rest are the work queue.

```seam
patch: the-fold
page: the paper: the whole argument in six pages
zone: exact
after: the-fold-initial
transition: The initial form multiplies into the paper: the zero object is the base, the six-page argument is its first multiple, and the fold notes are local models of the stages.
evidence: the-fold.pdf, the-fold.tex
breaks-if: pdflatex fails, or the paper is no longer six pages.
status: frozen
```

```seam
patch: the-fold-key
page: the master key: give `k` a value and read the stage, operation, survivor, and note
zone: exact
after: the-fold
transition: The key indexes the paper: give `k` a value and the stage, operation, survivor, and note return.
evidence: check.py
breaks-if: a backticked note path in the key stops resolving.
status: frozen
```

```seam
patch: the-fold-creation
page: the order of creation — point, scale, fold, twist, closure, horizon, observer, point; plain-language version and glossary
zone: exact
after: the-fold-key
transition: The key supplies the stage index; creation reads it as the dependency order, and the first link is exact: the datum is fixed by every non-identity scale and the doubling ladder spends `a = v2(n)` steps before the odd part survives, so the fold precedes the twist it doubles.
evidence: Fold/Basic.lean, Fold/Scale.lean, tools/first_steps.py
breaks-if: a nonzero state is fixed by every non-identity scale, or a twist is not the composite of two folds.
status: frozen
```

```seam
patch: the-fold-initial
page: the initial form — the common fixed point, the zero derivative, and the zero object
zone: rhyme
after: none
transition: The initial form is the root: the datum is the unique point fixed by every non-identity scale, and `k = 0` collapses the line onto it; the root changes as it multiplies, so every later patch is a multiple of it, and the physical reading of the collapse is the rhyme this page names.
evidence: Fold/Scale.lean, Fold/Audit.lean
breaks-if: a nonzero `x` is fixed by some `k != 1`, or `scale 0` does not collapse every point to `0`.
status: frozen
```

```seam
patch: the-fold-signature
page: the signature of zero — inertia, the forced degeneracy, the fold's split, and the ladder by stage
zone: exact
after: the-fold-initial
transition: The initial form supplies the datum and its zero linear part; the signature reads that zero as inertia `(0,0,n)`, the first scale signs it, and the fold splits the signed directions into crease and normal.
evidence: tools/signature_ladder.py, Fold/Scale.lean
breaks-if: the zero map's inertia has a signed direction, or the fold's inertia is not `(n-1,1,0)`.
status: frozen
```

```seam
patch: the-fold-lean
page: the Lean 4 project - involution, quotient, cut, scale, chi, the wheel, the doubling action, and the finite counterexamples
zone: exact
after: the-fold-signature
transition: The signature and the fold are the first statements the Lean core checks; `#check` is the seam made executable.
evidence: Fold/Audit.lean, Fold.lean, Fold/Doubling.lean
breaks-if: a `#check` name or statement stops elaborating, or `lake build` fails.
status: frozen
```

```seam
patch: the-fold-matter
page: matter as the zero at a scale; the height law, its exponents, and the mass reading
zone: exact
after: the-fold-lean
transition: The Lean core supplies the formal involution and scale; matter reads the zero at `k = 0` as the residue and `det g_k = k^n` as the exponent, so every dimensional quantity is a power of the height.
evidence: tools/height_law.py, Fold/Scale.lean
breaks-if: a nonzero point is fixed by a non-identity scale, or a dimensional quantity's exponent is not the degree of `det g_k`.
status: frozen
```

```seam
patch: the-fold-observer
page: the observer as dimension and window — the form degree, the resolution, and two kinds of blindness
zone: exact
after: the-fold-matter
transition: The matter patch supplies the exponent that makes the observer a form degree, `d` selecting `h^{n-d}`; the window `w` adds the smallest feature resolved, and on a grid of `2^a m` states the discrete window is the valuation `a`, so the transient lasts `a` steps and an odd resolution sees none.
evidence: tools/first_steps.py, Fold/Doubling.lean
breaks-if: an odd-resolution grid (`n` odd) shows a transient, or an even grid's transient is not `v2(n)`.
status: frozen
```

```seam
patch: the-fold-closure
page: `closure m = π/α`, the crystallographic restriction
zone: exact
after: the-fold-observer
transition: The observer supplies the window; closure reads its period as `m = pi/alpha`, and the lattice restriction is the integrality of the twist's trace: the five integer-trace rotations are exactly `n = 1, 2, 3, 4, 6`.
evidence: tools/closure_ladder.py, Fold/Wheel.lean
breaks-if: an integer 2x2 matrix of finite order with a trace outside {-2,-1,0,1,2}, or a periodic lattice carrying a rotation of order 5, 8, 10, or 12.
status: frozen
```

```seam
patch: the-fold-horizon
page: why the horizon table needs two columns
zone: exact
after: the-fold-closure
transition: The closure supplies the crease algebra; the horizon takes the null-normal limit of that crease and separates the homothetic family (`M` proportional to `k`) from the fixed-mass collapse (`M` fixed), so each quantity has two columns.
evidence: tools/horizon_columns.py, tools/height_law.py
breaks-if: a quantity whose homothetic and fixed-mass exponents agree where the mass is held fixed, or a fixed-mass row whose `k*` is not `r_s/R`.
status: frozen
```

```seam
patch: the-fold-area
page: the horizon's measure — area not volume, the mode-count exponent, angle versus area, and Bekenstein saturation
zone: exact
after: the-fold-horizon
transition: The horizon supplies the null-normal limit; the area is what survives it: the induced form is degenerate with rank `n-2`, that rank is both the area exponent and the mode-count exponent, and at `R = r_s` the static Bekenstein bound is saturated.
evidence: tools/area_measure.py, tools/horizon_columns.py
breaks-if: a null cross-section whose induced rank is not `n-2`, or a mode count whose polynomial degree differs from the area exponent.
status: frozen
```

```seam
patch: the-fold-loop
page: the corpus retold as one loop — point, boundary, scale, fold, twist, the cosmic history, the CMB, and the observer
zone: rhyme
after: the-fold-area
transition: The area supplies the horizon's measure; the loop reads it back through the same scale and closes as a description - the period of `dk/k` is the winding `2 pi i` of `C*`, not the age of the universe.
evidence: tools/loop_period.py
breaks-if: a real scale factor `k != 1` that returns after finitely many multiplications, or a winding of `dk/k` that changes with the contour radius.
status: frozen
```

```seam
patch: the-fold-midpoint
page: the crease is the midpoint locus
zone: exact
after: the-fold-loop
transition: The loop closes on the point as its centre; the midpoint law says why - `m_k = g_((1+k)/2)`, so `k = -1` is the one constant member and the fold's crease is the fixed set of the midpoint map.
evidence: tools/midpoint_law.py, fold-midpoint.html
breaks-if: a rational `k != -1` where `det m_k` vanishes, or a reflection whose midpoint map leaves the crease (rank below `n-1`).
status: frozen
```

```seam
patch: the-fold-division
page: division points, two evolutions, the group law
zone: exact
after: the-fold-midpoint
transition: The midpoint is the case `t = 1/2`; the division law runs `t` over every fraction and finds the owner `k_t = (t-1)/t`, so each division point is one collapse and only `t = 1/4` has the fold as its midpoint map.
evidence: tools/division_law.py, fold-division.html
breaks-if: a rational `t != 0, 1` whose owner `t = 1/(1-k)` does not return `k`, or a second division point whose collapse midpoint factor is `-1`.
status: frozen
```

```seam
patch: the-fold-invariants
page: orbit spaces, invariant rings, `k = −1` as the meeting point
zone: exact
after: the-fold-division
transition: The division family freezes its cross-ratio; the invariants say why - the scaling and fold groups meet only in `{I, -I}`, so what survives is the orbit space, and the polynomial ring of the scaling group is just the constants.
evidence: tools/invariant_ring.py, fold-invariants.html
breaks-if: a degree-`d > 0` monomial fixed for every `k`, or a scaling that changes the squared cosine.
status: frozen
```

```seam
patch: the-fold-cone
page: the range cone, its three formulas, and the fold's antipode
zone: exact
after: the-fold-invariants
transition: The invariants say shape survives and size does not; the cone makes that concrete - the aperture `theta` is the invariant, `R` is the coordinate, and the fold `k = -1` carries the sector to its antipode with the same aperture.
evidence: tools/cone_range.py, cone-range-3d.html
breaks-if: an aperture where `Omega = 2 pi (1 - cos theta)` and `4 pi sin^2(theta/2)` disagree, or a point of the sector that a fold plane containing the axis does not preserve.
status: frozen
```

```seam
patch: the-fold-hexagon
page: the hexagon - the last lattice closure, the honeycomb's two cosets, the Dirac mass gap, and corrugation as gauge rather than mass
zone: exact
after: the-fold-cone
transition: The cone gives the continuous aperture and its antipode; the hexagon closes the discrete ladder at `m = 6` - `D_6` of order 12 with `D_3` of index 2 - and hosts a Dirac mass gap whose mass is the sublattice splitting, not the corrugation.
evidence: tools/hexagon_gap.py, tools/closure_ladder.py
breaks-if: a character of `D_6` beyond the four, or a pyramid defect equal to the circular deficit away from `90` degrees.
status: frozen
```

```seam
patch: the-fold-sign
page: the sign - every two in the corpus, the gap as twice the height, `w₁` over a base, and the hexagon's two independent characters
zone: exact
after: the-fold-hexagon
transition: The hexagon supplies `D_6` with `D_3` of index 2 and a single coset; the sign resolves that coset into two independent characters - the determinant `(0,1)` and the sublattice bit `(1,0)` - reads the hosted gap as twice the height, and names `w_1` as the obstruction to a global choice.
evidence: tools/sign_table.py, tools/hexagon_gap.py
breaks-if: a nontrivial character with `a = 1` at odd `m`, or a global nonzero section of the Mobius sign line, or a gap at `q = 0` other than `2` times the height.
status: frozen
```

```seam
patch: the-fold-integer-line
page: the integer line bent - crease on a number or in a gap, the two bends of the clock, and the second bit read as "two numbers on the crease"
zone: exact
after: the-fold-sign
transition: The sign separates the two `Z/2` characters; the bent integer line gives the second one, `(1,0)`, a concrete reading on the clock - whether the crease holds a number or a gap - and shows that the fold alone, not the doubling, is what the integers carry.
evidence: tools/integer_bend.py, tools/sign_table.py
breaks-if: a half-integer crease with a fixed integer, two clock bends whose fixed counts do not add to `2`, a character `(1,0)` at odd `n`, or a doubling that stays inside `Z`.
status: frozen
```

```seam
patch: the-fold-friction
page: friction - the contact as the crease, the momentum ledger versus the energy ledger, and why turning lengthens the path rather than the patch
zone: exact
after: the-fold-integer-line
transition: The integer line supplies the fold as a crease on a set; friction makes the contact that set - codimension one, shared by two bodies - and separates the momentum ledger (always on) from the energy ledger (only on slip), leaving the scale-free ratio `mu = tau/p*` invariant under the root's `g_k`.
evidence: tools/friction_ledger.py, tools/initial_parameters.py
breaks-if: a plastic junction whose `F/N` depends on `N`, an exponential asperity model whose `A/N` drifts with separation, a spin moment off `2/3` or `3 pi/16`, or a `g_k` that changes `mu`.
status: frozen
```

```seam
patch: the-fold-crease-network
page: the crease network - the modulus `M x Z`, six sum rules, vertices as sums, and the hexagon as the `k = 6` vertex
zone: exact
after: the-fold-friction
transition: Friction makes the contact a crease; the network makes that crease a zero of a height and every connection a sum over zeros - the hexagon becomes the `k = 6` vertex, whose six lines split into the two `D_6/D_3` orbits already named by the sign.
evidence: tools/crease_network.py, tools/hexagon_gap.py
breaks-if: a `k`-fold zero that splits to a total charge other than `k`, a `Re(z^6)` crease off the six-line set, a `60` degree rotation that makes three orbits instead of two, or a Berry phase off `pi k`.
status: frozen
```

```seam
patch: the-fold-discriminant
page: the discriminant - `x² = t`, the crease moved into the parameter, `A_k`'s `k` parameters, and the strata by collision type
zone: exact
after: the-fold-crease-network
transition: The network sums the charges at a vertex; the discriminant moves the vertex into the parameter space - the crease of `x^2 = t` is where the number of solutions changes, `A_k` carries `k` parameters for order `k + 1`, and the network's strata are the collision partitions.
evidence: tools/discriminant_ladder.py, tools/crease_network.py
breaks-if: a real 2:1 cover at `t = 0`, a `k`-fold zero with other than `k` parameters, an `A_2` point off `4a^3 + 27b^2 = 0`, or a collision stratum whose codimension is not `n - #parts`.
status: frozen
```

```seam
patch: the-fold-realization
page: realization - three readings of "mathematics is physical", the three classes, four ceilings, and the measured exact fraction
zone: exact
after: the-fold-discriminant
transition: The discriminant locates where the number of solutions changes; realization asks which of those structures a physical system can carry - the finite ones with nothing, the infinite ones as limits, the rest with a substance - and turns the corpus's own growth into a measured row.
evidence: tools/realization_limits.py, tools/discriminant_ladder.py
breaks-if: a row whose fraction is not its count over its total, a mean or spread off the quoted values, an injection from `n + 1` into `n`, or a finite model of the whole at-least set.
status: frozen
```

```seam
patch: the-fold-agi
page: the gate - premise closure as the criterion, the four-valued type, the stages, and the four adjunctions
zone: exact
after: the-fold-realization
transition: The realization note prices each structure; the gate turns that price list into a test - every claim carries a value and, when it is not the top value, the premise that would move it, and the corpus scores itself against it.
evidence: tools/premise_gate.py, tools/realization_limits.py
breaks-if: a ledger tally other than `6 / 3 / 3`, a stage out of order, an adjunction that does not name its premise, or a claim whose value is recoverable from its confidence alone.
status: frozen
```

```seam
patch: the-fold-value
page: value - physics as the model supply, seven meters, and the orphan test
zone: exact
after: the-fold-agi
transition: The gate scores each claim by its value and its missing premise; value supplies the test of whether a scored claim is taken up at all - a citation is attention, and only a dependent later note is evidence.
evidence: tools/value_meters.py, tools/premise_gate.py
breaks-if: a toy theory that is consistent with no model, an uncited research note that a fold note in fact cites, a citation count off the meter, or a dependency the ledger does not name.
status: frozen
```

```seam
patch: the-fold-theorems
page: the theorem ledger - twelve theorems read for premise closure, the six that close, and what the five earlier notes actually did
zone: exact
after: the-fold-value
transition: Value turns a citation into a dependence test; the theorem ledger applies that test to twelve theorems at once and finds the six that close, the three that only reformulate, and the three that rhyme - with the dependency table saying which earlier note each row needed.
evidence: tools/theorem_ledger.py, tools/value_meters.py
breaks-if: a row whose value contradicts its Fold object, a number off the printed value, or a dependency the ledger does not name.
status: frozen
```

```seam
patch: the-fold-void
page: the void map - ten physical words, the nearest exact object, the six hosts, the order of the gaps, and the probability row's first move
zone: exact
after: the-fold-theorems
transition: The ledger finds what the Fold already has; the void map reads the other side - ten words physics cannot do without, each with its nearest exact object and its missing structure - and compresses the ten gaps to six hosts, four of them the adjunctions the gate already names.
evidence: tools/void_map.py, tools/theorem_ledger.py
breaks-if: a word with no nearest object, a host whose words do not cover the ten, a doubling that is uniform at `0` for even `n`, or a death split whose support does not drop to `m`.
status: frozen
```

```seam
patch: the-fold-occlusion
page: the back is not a place — side versus axis, the crease, and why the twist is not the ratchet
zone: exact
after: the-fold-void
transition: The void map names what each word lacks; the occlusion takes one of those words apart and shows that the back is not a region behind the front but the sign of the normal - a quadratic measurement is even in it, so the missing structure is an axis, not a place.
evidence: tools/occlusion.py, tools/void_map.py
breaks-if: a fold that keeps `s`, a projection that is not idempotent, a metric that sees the sign, or a twist with `det = -1`.
status: frozen
```

```seam
patch: the-fold-zeta
page: the critical line as a crease — the Dirichlet term as `k`, the functional equation as a fold, and RH as a location
zone: exact
after: the-fold-occlusion
transition: The occlusion makes a crease the sign a quadratic form forgets; the zeta note applies that crease to an external object and finds the critical line: the Dirichlet term is the complex `k` at height `ln n`, `R(s) = 1 - conj(s)` is the fold, and RH is the statement that the zeros lie on its crease - a reformulation, not a proof.
evidence: tools/zeta_crease.py, tools/occlusion.py
breaks-if: a term whose modulus or angle is not `n^-sigma`, `-t ln n`; a fold whose fixed set is not `Re s = 1/2`; a `xi` that fails either symmetry; a listed zero off the line; or a partial sum that does not approach `psi(20)`.
status: frozen
```

```seam
patch: the-fold-facets
page: zeros as facets — codimension one versus vertex versus point, and the critical line as the facet
zone: exact
after: the-fold-zeta
transition: The zeta note supplies the critical line as the crease of `R` and calls it a reformulation; this note supplies the codimension count that decides which zeros are facets - the crease is codimension one, the scale's image is codimension `n`, a zeta zero is codimension two in the plane and one on the line - so the phrase is true one dimension down.
evidence: tools/facet_count.py, tools/zeta_crease.py
breaks-if: a row whose codimension is wrong, a crease that is not codimension one, a scale whose image is not a point, a vertex that is not the meeting of `n` facets, or a zeta zero that is not isolated in the plane.
status: frozen
```

```seam
patch: the-fold-theta
page: the theta fold — the functional equation derived, and why the critical line is at `1/2`
zone: exact
after: the-fold-facets
transition: The facets note supplies the crease as a codimension-one facet and the zeros as points on it; this note supplies the crease's position - the theta modular factor `t^(1/2)` is the exponent `alpha`, the Mellin transform turns the height fold `h -> -h` into `s -> 2 alpha - s`, so the axis is `Re s = 1/2` - while leaving the zeros where they were.
evidence: tools/theta_fold.py, tools/zeta_crease.py
breaks-if: a modular residual above working precision, a height form with the factor on the wrong side, a Mellin integral off the closed form, a reflection that fails, or a general axis not at `Re s = alpha`.
status: frozen
```

```seam
patch: the-fold-pipeline
page: the zero pipeline — one zero equation per stage, five kinds of zero, and the two gaps
zone: exact
after: the-fold-theta
transition: The theta note supplies the one analytic pipeline (theta -> Mellin -> xi -> facet -> zeros) where the arrows compose; this note supplies the eight-stage list behind it, shows that the Fold's zero changes kind at every stage, and marks the twist and the observer as the two gaps where the invariant stops being an inertia.
evidence: tools/pipeline_zeros.py, tools/theta_fold.py
breaks-if: a stage that produces a zero at the twist or the observer, a fold with a kernel instead of a fixed hyperplane, a twist with a nonzero fixed point, a closure angle not at `m = 4`, a horizon point off the null cone, or a star whose square is not a sign.
status: frozen
```

```seam
patch: the-fold-problems
page: the Fold and the open problems - exact, reformulation, rhyme, false friend, the four walls, and the hole field's argument principle
zone: exact
after: the-fold-pipeline
transition: The pipeline note supplies the zero types and the split between codimension and multiplicity; this note contracts to use them as a map, not a route: the four zones are labels, the four walls are the missing surface, operator, bound, and parity breaker, and the hole field adds one classifier (multiplicity) with five named limits.
evidence: tools/problem_map.py, Fold/Problems.lean, Fold/Examples.lean
breaks-if: a zone tally other than `5 / 4 / 4 / 4 / 1`, a pooled Simpson comparison that does not reverse, a tolerance relation that is transitive, a contraposition row that fails, a fold inertia that differs from the negative Hodge form at some `n`, or a hole-field residue that is not `1, -1`.
status: frozen
```

```seam
patch: the-fold-categorical
page: objects as disguised morphisms - arrow category, Yoneda, duality, looping, and the Fold's universal constructions
zone: rhyme
after: the-fold-problems
transition: From `the-fold-problems.md`: the map records the missing functor; this patch supplies the four categorical readings and identifies the Fold's objects as universal constructions, leaving the zeta exchange as a rhyme.
evidence: tools/categorical_map.py, the-fold-categorical.md
breaks-if: a finite presheaf `F` on `0 -> 1` with `|Nat(h_A,F)| != |F(A)|`, a finite Stone or Pontryagin dual pair whose arrows do not reverse, a crease whose kernel has dimension other than `n-1`, or a similarity action with more than one orbit.
status: frozen
```

```seam
patch: the-fold-composition
page: one plus one is two — folds add, parameters multiply, and the two conditional readings
zone: exact
after: the-fold-categorical
transition: From `the-fold-categorical.md`: the categorical reading makes two folds two morphisms; this patch computes their composite as a rotation by twice the angle and separates the indicator and reciprocal readings as the crease and the midpoint.
evidence: tools/composition_law.py, the-fold-composition.md
breaks-if: a reflection whose square is not the identity, a composite with determinant other than `+1`, a quotient fold with one preimage off the crease, an indicator pair that agrees off the overlap, a midpoint pair whose harmonic mean differs from the product, or an integer rotation at a non-crystallographic angle.
status: frozen
```

```seam
patch: the-fold-apex
page: one point, both sides, all angles — the pencil, the cone family, and the tangent-cone correction
zone: exact
after: the-fold-composition
transition: From `the-fold-composition.md`: composition composes two folds into a rotation; this patch turns to a single apex, reads its folds as the pencil `RP^(n-1)`, and gives the point's extensions as the cone family rather than a growing point.
evidence: tools/apex_map.py, the-fold-apex.md
breaks-if: a crease whose two normals give different reflections, a point other than the apex lying on every crease through it, an aperture coordinate that does not reproduce a constructed cone point, an orbit under rotations and flips that leaves the double cone, or a null vector whose boost changes the sign of `t`.
status: frozen
```

```seam
patch: the-fold-complexity
page: P and NP — the projection/section diagram, three rhymes, and the wall
zone: exact
after: the-fold-apex
transition: From `the-fold-apex.md`: the apex's projection onto the crease is always split; this patch reads NP as an existential projection and a solver as a section, then shows why the linear split leaves only the cost of the section and why every Fold invariant maps the wall rather than crossing it.
evidence: tools/complexity_map.py, the-fold-complexity.md
breaks-if: a finite relation with a nonempty fiber and no section, a projection that is not idempotent, a ledger whose stage times do not add or whose branch counts do not multiply, a reversible map that fails to invert, a table row whose arithmetic does not close, or a polynomial-time invariant that separates a language from its complement without deciding it.
status: frozen
```

```seam
patch: the-fold-crease-height
page: the crease and its height — transverse, longitudinal, and a basis not a generator
zone: exact
after: the-fold-complexity
transition: From `the-fold-complexity.md`: the complexity wall leaves an instance and a witness; this patch names that pair as a crease and its height, separates the transverse, longitudinal, and scale registers, and reads the stage table as a basis rather than a generator.
evidence: tools/crease_height.py, the-fold-crease-height.md
breaks-if: a crease whose two normals give different lines, a fold that does not fix the crease, a holonomy that returns the height after one turn, a theta or xi residual above its bound, a zeta zero off `Re s = 1/2`, or a stage table row that treats one crease and one height as generating the Fold.
status: frozen
```

```seam
patch: the-fold-afar
page: the folded line from afar — the V, the pleats, the singular line, and projection rather than scale
zone: exact
after: the-fold-crease-height
transition: From `the-fold-crease-height.md`: one crease and one transverse height give a hyperplane; this patch folds a line across that crease, reads the image as a V in the sheet-fold quotient, treats many folds as a triangle wave whose mean is the crease and whose variance is the height, and shows that from afar is a projection or a blur rather than a shrinking scale.
evidence: tools/afar_shadow.py, the-fold-afar.md
breaks-if: a V whose vertex leaves the crease, a sheet fold that is not the quotient or fails to be a retraction, a triangle wave whose variance is not `a^2/3`, a blur whose first mode does not damp as `exp(-pi^2 w^2/(2 l^2))`, a projection that increases a distance, a sphere contour with the wrong second derivative, or a table row whose arithmetic does not close.
status: frozen
```

```seam
patch: the-fold-sampling
page: sampling, closure, and the horizon window — Nyquist for `m`-fold patterns, the object/probe lattices, and the causal window
zone: exact
after: the-fold-afar
transition: From `the-fold-afar.md`: the blur and the projection drop the transverse height; this patch makes the probe discrete, reads the closure `m` and the sample count `N` as dual with the Nyquist bound `N > 2m`, and finds the same half-sector cutoff in the Gaussian window and the horizon's causal cone.
evidence: tools/sampling_dual.py, the-fold-sampling.md
breaks-if: a sampled sequence that differs from its alias, `N = 2m` that resolves a wave, a window attenuation other than `exp(-pi^2/2)` at `sigma = pi/m`, an integer `2 cos(2 pi/n)` outside `n = 1,2,3,4,6`, a sphere octant area ratio other than `1 + sqrt(2)`, a horizon signature other than `(2,0,1)`, or a retarded value outside the cone.
status: frozen
```

```seam
patch: the-fold-clock
page: the horizon's clock — surface gravity, imaginary time, and the k-law
zone: exact
after: the-fold-sampling
transition: From `the-fold-sampling.md`: the horizon is the causal window; this patch reads its rate as the surface gravity of the Killing clock, closes the Euclidean period into the temperature `T = hbar kappa/(2 pi c k_B)`, gets `T ~ 1/M` and hence the Fold's `T ~ 1/k`, and ties the clock back to the area through Smarr and the first law.
evidence: tools/clock_law.py, the-fold-clock.md
breaks-if: a product `T M` that varies with mass, a period other than `2 pi c/kappa` or a Euclidean tip ratio other than `2 pi`, a Smarr ratio other than `1`, a first-law ratio away from `1`, or a period that does not scale as `A^(1/(n-2))`.
status: frozen
```

```seam
patch: the-fold-orifice
page: black holes as imaginary orifices - the Euclidean cone, the period at the tip, the two-sphere, and the null horizon
zone: false friend
after: the-fold-clock
transition: From `the-fold-clock.md`: the Killing clock has the Euclidean period `2 pi c/kappa`; this patch reads the continued section as a cone whose tip is the horizon's `S^2`, separates that tip from the Lorentzian horizon, which has no edge, and keeps the Fold's `2 pi` as the crease's closure rather than a coefficient.
evidence: tools/orifice_cone.py, the-fold-orifice.md
breaks-if: a cone ratio other than `2 pi` at the regular period, a nonzero deficit at `2 pi c/kappa`, a tip that is a point rather than `S^2`, a tip area other than the horizon area, a null normal with nonzero norm, a proper distance that does not vanish, or a temperature that does not satisfy `T = hbar/(k_B Delta tau)`.
status: frozen
```

```seam
patch: the-fold-unruh
page: the observer's thermometer — acceleration, the Unruh period, and the same 2π
zone: exact
after: the-fold-clock
transition: From `the-fold-clock.md`: the horizon's Killing clock gives a temperature; this patch gives the accelerated observer the same thermal reading, closes the Rindler wedge into the period `2 pi c/a`, separates the local Unruh temperature from the Tolman-redshifted Hawking bath, and shows that the Fold's `k` is a homothety rather than a boost.
evidence: tools/unruh_thermometer.py, the-fold-unruh.md
breaks-if: a Rindler period other than `2 pi c/a`, a detailed-balance ratio away from `exp(-E/(k_B T))`, a product `T_U (r/r_s)^2 sqrt(f)` away from `T_H`, a boost that fails to preserve `t^2 - x^2`, a scale map with zero divergence, or a Sun surface-to-horizon ratio away from `(r_s/R)^2`.
status: frozen
```

```seam
patch: the-fold-entanglement
page: the wedge's entropy — the observer's causal window and the area law
zone: exact
after: the-fold-unruh
transition: From `the-fold-unruh.md`: the accelerated observer's thermal window is the Rindler wedge; this patch reads the wedge's reduced state as `rho_W = e^{-2 pi K}/Z`, gets the entropy `S = 2 pi <K> + ln Z`, shows that the area law's exponent `n-2` is the horizon's and the mode count's, and separates that exponent from the cutoff-dependent coefficient.
evidence: tools/wedge_entropy.py, the-fold-entanglement.md
breaks-if: a wedge that leaves the null cone, a modular flow whose imaginary period is not `1`, a Gibbs entropy that misses `2 pi <K> + ln Z`, an area-law exponent other than `n-2`, a mode ratio that does not approach `4 pi`, or a coefficient that does not separate `c` from `1/4`.
status: frozen
```

```seam
patch: the-fold-holography
page: the holographic coefficient — Ryu–Takayanagi and the minimal surface
zone: exact
after: the-fold-entanglement
transition: From `the-fold-entanglement.md`: the area law's coefficient is the cutoff's; this patch gives the one setting where it is fixed, `S_EE = A_min/(4G_N)`, checks the dimension count and the codimension-two match, relates the boundary species to the bulk coupling, and separates the holographic case from the Fold's exponent-only contribution.
evidence: tools/holographic_rt.py, the-fold-holography.md
breaks-if: a dimension count that leaves `A_min/G_N` with units, a minimal surface of the wrong codimension, a coefficient other than `1/4G_N`, an AdS3 charge other than `3 ell/(2G_N)`, a log coefficient other than `ell/(2G_N)`, or a species scaling that fails to track `N_c^2`.
status: frozen
```

```seam
patch: the-fold-wald
page: the general coefficient — Wald entropy and the Noether charge
zone: exact
after: the-fold-holography
transition: From `the-fold-holography.md`: the holographic case fixed the coefficient as `1/4G_N` on a minimal surface; this patch gives the general statement, `S_Wald = -2 pi int (dL/dR_abcd) eps_ab eps_cd`, reads `A/4G` as the Einstein-Hilbert normalization, derives `f'(R)A/4G` and the Gauss-Bonnet/Lovelock cross-section integrals, and ties the `2 pi` and the first law to the clock.
evidence: tools/wald_entropy.py, the-fold-wald.md
breaks-if: a binormal contraction other than `-2`, a derivative contraction other than `-1/(8 pi G)`, an `f(R)` factor other than `f'(R)`, a Gauss-Bonnet coefficient other than `1 + 12 alpha/r^2` in five dimensions, a Lovelock sum that does not stop at `q = floor(n/2)`, a first-law ratio away from `1`, or a Smarr quotient away from `M`.
status: frozen
```

```seam
patch: the-fold-logarithm
page: the universal logarithm — the A-type anomaly, the coefficient table, and the height
zone: exact
after: the-fold-wald
transition: From `the-fold-wald.md`: the general coefficient is the action's; this patch isolates the one term the cutoff does not set, identifies `g_0 = (-1)^(n/2) 4 a_n` as the A-type anomaly, gives the scalar table and the two- and four-dimensional forms, and reads the Fold's `ln` as the additive height rather than the coefficient.
evidence: tools/log_coefficient.py, the-fold-logarithm.md
breaks-if: a power sum that does not stop at `n-2`, a sign law other than `(-1)^(n/2) 4 a_n`, a coefficient of `ln(R/eps)` away from `-g_0`, a two-dimensional value away from `c/3`, a logarithm in an odd dimension, a height map that fails to add, or an AdS3 charge other than `3 ell/(2 G_N)`.
status: frozen
```

```seam
patch: the-fold-engineering
page: the Fold in engineering — similitude, the square-cube law, and the limits of transfer
zone: exact
after: the-fold-logarithm
transition: From `the-fold-logarithm.md`: the universal log is the anomaly's; this patch turns the exponent engine onto design, reads the homothety's similitude and the square-cube law, separates geometric from dynamic similarity, carries the crease closure, Nyquist, lattice, and visibility laws into engineering, and marks the material, dynamic, and control objects as external.
evidence: tools/engineering_scale.py, the-fold-engineering.md
breaks-if: a distance that does not scale with `|k|`, an angle that moves, a square-cube stress other than `k`, a Froude/Reynolds/Mach row that fails its formula, a closure other than `m = pi/alpha`, a Nyquist bound other than `N > 2m`, an integer `2cos(2 pi/n)` at `n = 5`, a Gaussian cutoff away from `e^(-pi^2/2)`, a beam exponent away from `2` or `-1`, a `J` that is not a complex structure, or a Jones square that is `-I`.
status: frozen
```

```seam
patch: the-fold-chart
page: the observer as chart-maker — the chart, the calendar, and the revision loop
zone: exact
after: the-fold-engineering
transition: From `the-fold-engineering.md`: the observer is a pair `(d, w)`; this patch adds the chart `C` that the observer writes, reads a calendar as a quotient of periods with a leap-rule fold and a 400-year closure, turns generality into the revision loop `F: (C, D) -> (C', D')`, and names the horizon detector's three signals.
evidence: tools/chart_loop.py, the-fold-chart.md
breaks-if: a Gregorian cycle that is not 146,097 days or `7 x 20,871`, a leap count other than `97`, a mean year other than `365.2425`, a date label whose residue is not `56`, a divisor count other than `80` or `8`, a domain whose boundary is not the horizon, a revision map with no fixed point or cycle, a detector missing a signal, or a closure other than `m = pi/alpha`.
status: frozen
```

```seam
patch: the-fold-date-numbers
page: the date numbers - the four labels, the block lemma for `mod 99`, the checksum it yields, the divisor counts `80` and `8`, and what the date does not determine
zone: exact
after: the-fold-chart
transition: The date labels are a finite arithmetic test of the same quotient discipline: `mod 99` and the divisor count `80` disagree, and `tools/date_numbers.py` prints both.
evidence: tools/date_numbers.py, Fold/Arithmetic.lean
breaks-if: a checksum theorem in `Fold/Arithmetic.lean` stops elaborating, or a label's residue or `tau` leaves the table.
status: frozen
```

```seam
patch: the-fold-minimal-operations
page: the minimal operation family - the character lattice, cost as the rank of a kernel, cyclicity as the dividing line, and the fold as the parity
zone: exact
after: the-fold-date-numbers
transition: The cost question is the same parity: the fold fixes the even half of the character lattice, and `tools/minimal_operations.py` enumerates `U(n)`.
evidence: tools/minimal_operations.py, Fold/Doubling.lean
breaks-if: a period statement in `Fold/Doubling.lean` stops elaborating, or a rank or cost in the table changes.
status: frozen
```

```seam
patch: the-fold-seam
page: the seam sheet — patch, page, transition, evidence, counterexample, and the cocycle rule
zone: false friend
after: the-fold-minimal-operations
transition: From `the-fold-minimal-operations.md`: the corpus has a minimal operation family; this patch states the seam sheet as the method that joins patches, names the eight fields, and makes the auditor its own first check.
evidence: tools/seam_sheet.py, tools/seam_audit.py, the-fold-seam.md
breaks-if: a seam block missing a field, a frozen entry without evidence or a named counterexample, a root other than `the-fold-initial`, a cycle in `after`, a second component, an evidence path that does not resolve, or a cover count that disagrees with the ledger.
status: frozen
```

```seam
patch: the-fold-d4-characteristic-two
page: UF-032: the characteristic-two D4 module and bracket
zone: exact
after: the-fold-seam
transition: From `the-fold-seam.md`: a branch may attach without pretending the whole is proved; this page takes the integral D4 action and two-step bracket of the characteristic-zero branch, reduces both modulo two, and records that the action factors through `C2` while the bracket keeps a two-dimensional image.
evidence: tools/fold_d4_modular_center.py, the-fold-d4-characteristic-two.md
breaks-if: a D4 action that does not reduce to `C2` over `F2`, a module decomposition other than `3J2 + J1`, a bracket table with any fifth nonzero entry, a bracket that fails alternation or equivariance, or a radical rank other than five in characteristic two.
status: frozen
```

```seam
patch: the-fold-char2-identity-kernel
page: UF-037: the identity-linear kernel and its normal closure
zone: exact
after: the-fold-d4-characteristic-two
transition: From `the-fold-d4-characteristic-two.md`: the characteristic-two reduction is nonsemisimple but keeps its bracket image; this page reduces the integral UF-026 family modulo two, identifies the identity-linear kernel with `A^10`, cuts out the seven-dimensional flat subgroup by three linear equations, and proves that subgroup is not normal.
evidence: tools/fold_char2_identity_kernel.py, tools/fold_char2_law_check.py, the-fold-char2-identity-kernel.md
breaks-if: a kernel of dimension other than ten, flat-subgroup equations other than `F = 0`, `H = A`, `B + G + I = 0`, a `U` normal in `H`, a normal closure of dimension other than eight, or a quotient `H/N` other than `G_a^2`.
status: frozen
```

```seam
patch: the-fold-char2-homogeneous-space
page: UF-038: the homogeneous space `H/U` and the class-two normal closure
zone: exact
after: the-fold-char2-identity-kernel
transition: From `the-fold-char2-identity-kernel.md`: `U` is a seven-dimensional subgroup that is not normal in `H` but lies in an eight-dimensional normal closure `N`; this page computes the `N` composition law and proves `N/U` is the additive line, `Z(N) = [N,N] = G_a^2`, and `H/U` is an affine three-space.
evidence: tools/fold_char2_homogeneous_space.py, tools/fold_char2_law_check.py, the-fold-char2-homogeneous-space.md
breaks-if: a composition law whose `lambda = B + G + I` fails to be a homomorphism, an `N/U` other than `G_a`, a center or derived group other than `G_a^2`, a nilpotency class other than two, or quotient coordinates that do not make `H/U` an affine three-space.
status: frozen
```

```seam
patch: the-fold-char2-frobenius-normal-closure
page: UF-040: the normal closure read as a first-Frobenius preimage, stated as a candidate with its extension and minimality gaps
zone: reformulation
after: the-fold-char2-homogeneous-space
transition: From `the-fold-char2-homogeneous-space.md`: the reduced quotient `Q = A_red/N` is five-dimensional; this page re-reads the eight-dimensional normal closure as the reduced part of a first-Frobenius preimage, changing the register from dimension count to kernel description while leaving the extension to the full scheme and the minimality of the thickening open.
evidence: tools/char2_frobenius_closure.py, the-fold-char2-frobenius-normal-closure.md
breaks-if: a quotient dimension other than five, a first-Frobenius kernel with anything other than five square-zero local coordinates, a tangent space other than sixteen, a semidirect-product toy that is not associative, or a proof that claims the candidate while the extension or minimality gap is still open.
status: frozen
```

```seam
patch: the-fold-char2-second-frobenius-closure
page: UF-041: the second relative Frobenius gives a canonical normal thickening with reduced support N, tangent dimension sixteen, and the proved bound `K` inside `K_2`
zone: exact
after: the-fold-char2-frobenius-normal-closure
transition: From `the-fold-char2-frobenius-normal-closure.md`: the first-Frobenius candidate left the extension gap open; this page shifts to the second Frobenius, where the fourth-power relations kill the whole nilradical, so the kernel has reduced support N and tangent dimension sixteen and yields the proved bound `K` inside `K_2`, with equality still open.
evidence: tools/char2_second_frobenius.py, the-fold-char2-second-frobenius-closure.md
breaks-if: an element of the maximal ideal whose fourth power is nonzero, a first Frobenius that already kills the nilradical, a second-Frobenius kernel with reduced support other than N or tangent dimension other than sixteen, a local length other than 1024, or a claim of `K = K_2` while the note leaves the equality open.
status: frozen
```

```seam
patch: the-fold-char2-reduced-quotient-law
page: UF-042: the explicit five-dimensional reduced quotient
zone: exact
after: the-fold-char2-second-frobenius-closure
transition: From `the-fold-char2-second-frobenius-closure.md`: the quotient `Q = A_red/N` is five-dimensional; this page computes it explicitly, gives the `B` group law and action on `H/N`, and records the semidirect-product law of `Q` and its consequence for UF-041.
evidence: tools/fold_char2_law_check.py, the-fold-char2-reduced-quotient-law.md
breaks-if: a `B` group law other than `(a1 a2, a2 b1 + b2 d1, d1 d2)`, an `H/N` coordinate law that disagrees, a reduced quotient of dimension other than five, or a semidirect-product law that fails on a tested pair.
status: frozen
```

```seam
patch: the-fold-char2-second-frobenius-hopf-ideal
page: UF-043: the explicit fourth-power Hopf ideal of the second-Frobenius candidate and its rank 16384 over the reduced support N
zone: exact
after: the-fold-char2-reduced-quotient-law
transition: From `the-fold-char2-second-frobenius-closure.md`: the second-Frobenius kernel is a normal thickening with reduced support N; this page writes its global Hopf ideal as five fourth powers, computes length 1024, and multiplies by the sixteen ambient nilpotent directions to get rank 16384 over N.
evidence: tools/char2_hopf_ideal_length.py, tools/fold_char2_law_check.py, the-fold-char2-second-frobenius-hopf-ideal.md
breaks-if: a fourth-power identity that fails over F2, a quotient ring whose monomial count is not 1024, a unit `a` or `d` that is not invertible, an ambient length other than sixteen, a candidate rank other than 16384, or a claim that the rank settles the minimal normal closure.
status: frozen
```

```seam
patch: the-fold-char2-universal-hopf-ideal
page: UF-044: the universal Hopf-ideal characterization of the normal closure
zone: unlabelled
after: the-fold-char2-second-frobenius-hopf-ideal
transition: OPEN: no sentence links this page to an earlier patch.
evidence: none
breaks-if: OPEN: no counterexample registered.
status: open
```

```seam
patch: the-fold-char2-fourteen-coordinate-conjugation-test
page: UF-055: the fourteen-coordinate conjugation audit and an exact cubic test
zone: exact
after: the-fold-char2-universal-hopf-ideal
transition: From `the-fold-char2-universal-hopf-ideal.md`: the normal closure is characterized inside the full automorphism Hopf algebra; this page fixes that automorphism's target coordinates, counts fourteen nonconstant functions plus two constants, and runs the cubic-translation conjugation test exactly.
evidence: tools/fold_char2_conjugation_audit.py, the-fold-char2-fourteen-coordinate-conjugation-test.md
breaks-if: a target-coordinate count other than fourteen nonconstant functions plus two constants, a nilpotent subset other than `{c, d0, h}`, a binomial identity other than `(x + c)^3 = x^3 + c x^2 + c^2 x + c^3`, or a cubic-translation conjugation that fails.
status: frozen
```

```seam
patch: the-fold-char2-full-affine-ch-coefficient
page: UF-060: the full determinant-open affine `ch` coefficient
zone: exact
after: the-fold-char2-fourteen-coordinate-conjugation-test
transition: From `the-fold-char2-fourteen-coordinate-conjugation-test.md`: the conjugation audit fixes the sixteen target coordinates; this page composes the full affine family with the flat subgroup, derives the determinant-open `ch` coefficient, and specializes it to the degeneracy locus and the first-order nilpotent map.
evidence: tools/fold_char2_conjugation_audit.py, the-fold-char2-full-affine-ch-coefficient.md
breaks-if: a determinant inverse identity other than `(r t + b h r^2 t^2)(a i + b h) = 1`, a composition law that fails on substitution, a degeneracy locus that does not make the mixed direction vanish, or a first-order rank minor other than `A^2 a t C`.
status: frozen
```

```seam
patch: the-fold-char2-nontrivial-cocycle-hopf-structure
page: a fifth, non-product Hopf structure on the characteristic-two Fold algebra
zone: exact
after: the-fold-char2-full-affine-ch-coefficient
transition: From `the-fold-char2-full-affine-ch-coefficient.md`: the affine coordinates of the algebra `k[x,z]/(x^4,z^2)` are fixed; this page keeps the same algebra and replaces the coproduct on `z` by `z tensor 1 + 1 tensor z + x^2 tensor x^2`, verifying a fifth, non-product Hopf structure.
evidence: tools/fold_char2_cocycle_hopf.py, the-fold-char2-nontrivial-cocycle-hopf-structure.md
breaks-if: a coproduct that fails coassociativity, a counit or antipode identity that fails, a primitive subspace of dimension other than two with basis `x, x^2`, or a structure isomorphic to one of the four product Hopf structures.
status: frozen
```

```seam
patch: the-fold-char2-quaternion-boundary-arithmetic
page: G-4f: arithmetic of the quaternion boundary over imperfect fields
zone: exact
after: the-fold-char2-nontrivial-cocycle-hopf-structure
transition: OPEN: no sentence links this page to an earlier patch.
evidence: none
breaks-if: OPEN: no counterexample registered.
status: open
```

```seam
patch: the-fold-automorphic-and-hopf-galois-applicability
page: applicability audit: automorphic methods and Galois theory for the Fold algebra
zone: exact
after: the-fold-char2-quaternion-boundary-arithmetic
transition: OPEN: no sentence links this page to an earlier patch.
evidence: none
breaks-if: OPEN: no counterexample registered.
status: open
```

```seam
patch: the-fold-origin
page: the starting objects - the datum, the scale family, the fold, and the derivation rebuilt without later applications
zone: exact
after: the-fold-initial
transition: From `the-fold-initial.md`: the zero object is the fixed point of a scale; this page rebuilds the same argument from the datum and the scale family, separates the collapse from the involution, and admits no later application as a premise.
evidence: none
breaks-if: OPEN: no counterexample registered.
status: hypothesis
```

```seam
patch: the-fold-synchronization
page: synchronized arrival - one destination and one time at unequal rates, the level set, and what the model does not imply
zone: exact
after: the-fold-origin
transition: From `the-fold-origin.md`: the scale family is a one-parameter family of paths; this page fixes one destination and one arrival time and reads "everything arrives at once at different speeds" as a level set of trajectories, with the rate left free.
evidence: Fold/Synchronization.lean, the-fold-synchronization.md
breaks-if: a path that misses the destination at time `T`, a one-tick displacement that does not equal the chosen rate, distinct rates that produce the same trajectory, or a claim that the model synchronizes arbitrary systems.
status: frozen
```

```seam
patch: the-fold-np-zero
page: the zero-residual question - the residual `NP \ P`, the collapse criterion, and what a zero convention still does not prove
zone: exact
after: the-fold-complexity
transition: From `the-fold-complexity.md`: `P` and `NP` are classes rather than numbers; this page names the residual `NP \ P` so that `NP = 0` has a set-valued reading, and records that the equivalence decides no lower bound.
evidence: Fold/Complexity/ZeroResidual.lean, Fold/Complexity/Completeness.lean, the-fold-np-zero.md
breaks-if: a residual that is empty while `P != NP`, a nonempty residual with `P = NP`, a collapse criterion that holds without closure of `P` under polynomial-time reductions, or a claim that the equivalence decides the open problem.
status: frozen
```

```seam
patch: the-fold-pnp-restricted
page: the restricted track - 3-colourability on bounded treewidth, the matching dynamic program and verifier, and the unrestricted problem left open
zone: exact
after: the-fold-np-zero
transition: From `the-fold-np-zero.md`: the residual separates the classes but does not decide them; this page restricts the task to 3-colourability on bounded treewidth and states only the restricted equality `P_1 = NP_1`.
evidence: agi/restricted_three_colouring.py, agi/test_restricted_three_colouring.py, the-fold-pnp-restricted.md
breaks-if: an instance accepted by the verifier but rejected by the dynamic program (or the reverse), a decomposition with a bag of size five, a dynamic program that does not run in polynomial time in the encoding, or any claim of unrestricted `P = NP`.
status: frozen
```

```seam
patch: the-fold-prime-afterimage
page: the prime spiral as afterimage - the primes, the spiral embedding, the fading memory path, and the interpretation kept separate from a law
zone: reformulation
after: the-fold-observer
transition: From `the-fold-observer.md`: an observation is a window on a process; this page keeps the primes, their spiral placement, and the ordered history as three objects, and calls the retained history an afterimage rather than a law.
evidence: tools/prime_afterimage.py, the-fold-prime-afterimage.md
breaks-if: a memory state whose length differs from its step, a state that is not a prefix of the next, an afterimage that includes the current point under its own convention, a selector that fails to reconstruct a representative, or any claim that the construction proves a prime-distribution law.
status: frozen
```

```seam
patch: DEPLOY
page: deployment - the two workflows, the one-time settings, the local commands, and what each tool needs
zone: unlabelled
after: the-fold-lean
transition: From `the-fold-lean.md`: the formal core is checked by a build; this page records the two workflows that run that build and the gate on every push, and the one-time settings they need.
evidence: none
breaks-if: OPEN: no counterexample registered.
status: hypothesis
```
