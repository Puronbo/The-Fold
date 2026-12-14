# The Fold

**Scale, twist, collapse — and what is left at the centre.**

Scaling about a datum is the one-parameter family `g_k(P) = P₀ + k(P − P₀)`. Everything in this
paper follows from one determinant, `det(g_k) = kⁿ`: heights scale like `k`, areas like `k²`,
volumes like `k³`. A real `k` changes size, an imaginary one twists, and a twist is the product of
two folds.

**The four zones.** Every claim in this corpus is labelled by how it sits against the mathematics:

- **exact** — the Fold's object is the problem's object, re-described; the statement can be checked.
- **reformulation** — the problem becomes a statement about the Fold, with nothing proved.
- **rhyme** — the same shape appears, but the objects are different.
- **false friend** — the same symbol appears, and it means something else.

A rhyme is a place to look, never a proof; a rhyme written as a proof is the one error that matters.
The full statement is in `the-fold-problems.md`, and the engineering instance is in
`the-fold-engineering.md`.

**Start here:** `the-fold-key.md` — the master key. Give it a value of `k`; it returns the stage,
the operation, what appears, what survives, and the note that proves it.

**What the corpus found.** Six results survived the zones, and each moved the argument rather than
adding a note:

- **A theorem ledger.** Of twelve theorems read for premise closure, six have every premise in the
  Fold, three are exact reformulations, and three remain rhymes; the missing premise, not the
  resemblance, is the finding (`the-fold-theorems.md`).
- **Ten words, six hosts.** The physical words the Fold cannot reach reduce to six structures —
  measure, flow, bath, cut, bundle, inertia — and the first four are the AGI's adjunctions
  (`the-fold-void.md`).
- **Probability moved first.** It was the row expected to resist, and it is the one that moved: on a
  finite `ℤ/n` the counting measure, the quotient `z(1−z)`, and the doubling action are exact; what
  remains missing is independent trials and the Born rule.
- **Doubling has two period sets.** `n ∣ 2^k − 1` returns the identity, `n ∣ 2^k + 1` reaches the fold,
  and for `n > 2` no `k` does both (`the-fold-lean.md`).
- **The minimal operation family is a cyclicity test.** Every information costs at most one scale if and
  only if `U(n)` is cyclic; the maximum cost is `rank U(n)`, which is unbounded; the fold fixes the even
  half of the character lattice and never costs zero (`the-fold-minimal-operations.md`).
- **Reuse, not citation count.** The corpus draws 387 note-to-note edges over 65 notes, 5.95 per note;
  seventeen notes are cited by nothing, thirteen of them research notes outside the zone map, and the four
  fold-note orphans are the integer line, the orifice, the seam sheet, and the value note (`the-fold-value.md`).

**Formal core:** `lake build` compiles a dependency-free Lean 4 library in `Fold/` — the fold as an
involution, its fixed set and quotient, the observer as a cut, the scale action, doubling's two period
sets, the cap/puncture ledger, the calendar arithmetic, the wheel's closure, and four finite
counterexamples. The build proves the skeleton, not the rhymes; the map is `the-fold-lean.md`.

**Matter reading:** matter is the zero at a scale — stages 0–1 of the chain. In the homothetic
family `h ∝ k`, `M ∝ h`, `A ∝ h²`, `V ∝ h³`, `S ∝ h²`, `T ∝ 1/h`, while the horizon ratio `k*`
stays constant. Shape is the aperture `θ`; turn is `arg k`. A `d`-dimensional observer measures
`h^{p−d}` — scalar, derivative, flux, density for `d = 0, 1, 2, 3`. See `the-fold-matter.md`.

**Observer:** the observer is a pair `(d, w)` — dimension and window. `d` selects the form
(`h^{p−d}`) and `w` selects the smallest resolvable feature (the Gaussian window, with semigroup
`G_{w1} * G_{w2} = G_{√(w1²+w2²)}`). The paper's table is the `w → 0` slice; "from afar" is `w` larger
than the fold's height. See `the-fold-observer.md`.

**Sampling and closure:** the observer's window has a discrete dual. An `m`-fold closure has angular
frequency `m`, and a probe with `N` samples per turn resolves it only when `N > 2m`; the Gaussian window
and the sample spacing share the half-sector cutoff `πR/m`. The crystallographic restriction limits the
object's periodic lattice, not the probe's. The horizon is the `d = n−1` observer whose window is the
causal cone. See `the-fold-sampling.md`.

**Horizon measure:** a null surface has no invariant volume — the null normal is tangent and can be
rescaled, and the induced metric is degenerate — but each cross-section has an invariant area. The area
exponent `n−2` is the mode-count exponent: in 4D, `A ∝ r²` and the modes grow as `m²`, so the pixel
count and the angular resolution are dual. Uniform angle is area-fair only on a circle; on `S²` equal `θ`
octants have ratio `1 + √2`, and the exterior projection adds a `cos α` Jacobian vanishing at the limb.
The horizon saturates the static Bekenstein bound: `S = A/4ℓ_P² = 4πGM²/(ħc)`. See `the-fold-area.md`.

**Horizon clock:** the affine parameter along a null generator is gauge; the Killing time, normalized at
infinity, is not. Its rate is the surface gravity `κ = c⁴/(4GM)`, and the Euclidean period `2πc/κ` gives
`T = ħκ/(2πck_B) = ħc³/(8πGMk_B)`. The Fold's `T ∝ 1/k` is the exponent; the coefficient is external. The
static horizon closes the clock to the area: `M = κA/(4πG)` and `dM = κ dA/(8πG)`. See
`the-fold-clock.md`.

**Observer thermometer:** an accelerated observer in the Minkowski vacuum sees a thermal bath at
`T = ħa/(2πck_B)`, with Euclidean period `2πc/a`. The detector's detailed balance is `e^{−E/(k_B T)}`,
and at `E = k_B T` the ratio is `e^{−1} = 0.367879`. The local Unruh temperature and the Tolman-redshifted
Hawking temperature agree only near the horizon: `T_U = T_H(r_s/r)²/√f` versus `T_H/√f`. The Fold's `k`
is a homothety, not a boost, so the shared object is the null crease and the `2π`, not a derivation. See
`the-fold-unruh.md`.

**Wedge entropy:** the observer's causal window is a Rindler wedge. The Minkowski vacuum restricted to it
is thermal, `ρ_W = e^{−2πK}/Z`, with `K` the unit-surface-gravity boost and modular period `2π`. The
entanglement entropy is an area law, `S_EE ~ A/ε^{n−2}`; in 4D, `S_EE ~ R²/ε²`. The exponent `n−2` is the
horizon's area exponent and the mode-count exponent. The coefficient is the cutoff's and the field
content's, not the Fold's: the `1/4` in `S_BH = A/4ℓ_P²` and the wedge's `c` share the scaling but not
the number, and the species problem is why. See `the-fold-entanglement.md`.

**Holographic coefficient:** in the AdS/CFT correspondence, the wedge's entropy is
`S_EE = A_min/(4G_N)`, the area of the minimal bulk surface divided by four times the bulk Newton
constant. This is the one case in this thread where the coefficient is exactly the Bekenstein–Hawking
`1/4G_N`; the boundary's species count `~N_c²` is tied to the bulk's `ℓ^{d−1}/G_N`. The Fold's `S ∝ A`
supplies the exponent, but the bulk geometry and the coefficient are the holographic theory's. See
`the-fold-holography.md`.

**General coefficient:** for an arbitrary diffeomorphism-invariant gravitational action, the horizon
entropy is the Noether charge of the horizon Killing field,
`S_Wald = (2π/κ)∫Q[ξ] = −2π∫(∂L/∂R_{abcd})ε_{ab}ε_{cd}√h`. It is still a codimension-two cross-section
integral, so the Fold's exponent survives; the coefficient is the action's. `A/4G` is only
Einstein–Hilbert; `f(R)` gives `f'(R)A/4G`; Gauss–Bonnet and Lovelock add intrinsic-curvature integrals.
See `the-fold-wald.md`.

**Universal logarithm:** the one term in the entanglement entropy's UV expansion that is not a power of
the cutoff is the logarithm. For a smooth sphere in even spacetime dimension `n`,
`S_EE = … + g_0 ln(ε/R) + …` with `g_0 = (−1)^{n/2} 4a_n`, the A-type conformal anomaly. One scalar gives
`g_0 = −1/3, 1/90, −1/756, 23/113400` at `n = 2, 4, 6, 8`; the coefficient of `ln(R/ε)` is `c/3` in 2D
and `−4a` in 4D. In odd dimensions the log vanishes. The Fold's `ln` height is the additive rhyme; the
coefficient is the anomaly's, not the Fold's, and the `1/2` of the critical line is a different object.
See `the-fold-logarithm.md`.

**Engineering:** the Fold is an exponent engine and a compatibility checker, not a constitutive
theory. Geometric similitude is exact (`k`, `k²`, `k³`, curvature `1/k`), and so is the square–cube
law (`mass ∝ k³`, `section ∝ k²`, `stress ∝ k`). Crease closure `m = π/α`, Nyquist `N > 2m`, and the
crystallographic restriction are exact; dynamic similitude, material laws, units, and safety factors
are external. See `the-fold-engineering.md`.

**Two nothings:** `k = 1` is the identity — nothing changed; `k = 0` is the collapse — nothing has
size. The creation loop returns the second, not the first.

**Two ledgers:** the fold ledger is additive — zero is a crease `H`, one is its unit normal `n`, and
each fold has its own pair, so `0 → 1 → 0 → 1` can be a chain of distinct terms. The scale ledger is
multiplicative — its zeros `k_t` are distinct but its one `k = 1` is unique. See `the-fold-key.md`.

**Signature of nothing:** the zero is totally null, inertia `(0,0,n)` — `n` directions, none signed.
Its scalar signature is `0`, but so is the planar fold's; the nullity is the fingerprint. A
continuous sign change must cross a degenerate form, and `k = 0` is that crossing. By stage: point
`(0,0,n)`, scale `(n,0,0)`, fold `(n−1,1,0)`, twist symplectic (`Pf=1`), horizon null. See
`the-fold-signature.md`.

**Occlusion:** the back of a surface is not a place; it is the sign of the normal that a quadratic
measurement forgets. The fold flips it, the projection drops it, and the crease is the only place the
two sides meet. Mathematics can see the axis, not both faces; the one-way surface is the horizon, not
the twist. See `the-fold-occlusion.md`.

**Critical line:** the Dirichlet term `n^{-s}` is the Fold's complex `k` at height `ln n`: modulus
`n^{-σ}`, angle `−t ln n`. The functional equation plus reality is a fold `R(s) = 1 − s̄`, and the
critical line is its crease. RH says the zeros lie on the crease — an exact reformulation, not a
proof. The primes and the zeros are dual, not illusion. See `the-fold-zeta.md`.

**Facets:** a facet is a zero of a supporting functional — codimension one. The fold's crease is a
facet; the scale's zero is a vertex; a zeta zero is a point on the critical-line facet, a facet only of
the line. The phrase "zeros as facets" is the fold ledger's sentence, not the scale's. See
`the-fold-facets.md`.

**Theta fold:** the functional equation is not an axiom. The theta identity `ϑ(1/t) = √t ϑ(t)` is a
fold in height `h = ln t`; its half-density exponent is `1/2`, and that is the real part of the
critical line. A general exponent `α` puts the axis at `Re s = α`. The fold gives the axis, not the
zeros. See `the-fold-theta.md`.

**Zero pipeline:** every stage solves a zero equation, and each solution is a different kind of zero —
a value, a vertex, a facet, a null, and an analytic point. The twist and the observer produce no zero,
which is why their invariant is not an inertia. The only pipeline that composes is analytic: theta's
fold becomes the critical line, and the zeros land on it. See `the-fold-pipeline.md`.

**Problems:** the Fold reformulates RH exactly and rhymes with a dozen other problems, but the map is
the point: positivity needs a surface, Hilbert–Pólya needs an operator, de Bruijn–Newman needs a bound,
and the explicit formula needs a parity breaker — four known walls, one crease. The hole field adds one
exact classifier — multiplicity as a residue of `d log` — and five limits: count vs placement,
coefficient vs existence, period vs parity, puncture vs singularity, flow vs map. See
`the-fold-problems.md`.

**Minimal operations:** a family of scales preserving a character is its kernel, so "how few
operations" is a question about `U(n)`. Every level of information, the constant included, costs at
most one scale exactly when `U(n)` is cyclic (`n = 1, 2, 4, p^k, 2p^k`), and the maximum cost is
`rank U(n)`, which is unbounded.
The fold is not one of the counted operations: `χ(−1) = ±1`, so it preserves exactly the even half of
the character lattice, and a faithful character is odd, so the information the fold preserves never
costs zero. Doubling's two period sets, `n ∣ 2^k − 1` and `n ∣ 2^k + 1`, are disjoint for `n > 2`. See
`the-fold-minimal-operations.md`.

**Initial form:** the initial state is the datum — the unique point fixed by every non-identity
scale; its form is
the derivative there, `Dg₀ = 0`, the null form `(0,0,n)`; and its object is the zero object, initial
and terminal at once. The form is the derivative of the state. See `the-fold-initial.md`.

**Categorical:** every object is a morphism in disguise exactly when a functor is named — the arrow
category makes it trivial, Yoneda makes it deep, duality makes it reverse. The Fold makes it concrete:
`k` is an endomorphism, the crease is an equalizer, the orbit space is a coequalizer, and the point is
a zero object. See `the-fold-categorical.md`.

**Composition:** `1_a + 1_b = 2_{ab}` reads three ways — folds add and the parameter
multiplies (the mixed law); the indicators agree on the overlap (the crease); and the reciprocals balance
when the midpoint is `1` (the identity). It is exact because it is mixed: additive in the fold ledger,
multiplicative in the scale ledger. See `the-fold-composition.md`.

**Apex:** one point extending at both sides at all angles is the pencil at the datum: rays are
`Sⁿ⁻¹`, lines and creases are `ℝPⁿ⁻¹` with the two sides identified, and the cones at all apertures
cover the space while intersecting only at the point. The point does not extend; its tangent cone does.
See `the-fold-apex.md`.

**P and NP:** `NP` is an existential projection and a solver is a section; the Fold's linear projection
is the simplest instance, and it is always split, so the hardness is the cost of the section, not its
existence. The Fold has no computational model, and every invariant it can compute is polynomial-time —
so it can map the wall but not cross it. See `the-fold-complexity.md`.

**Crease and height:** the geometric crease is always codimension one, but "height" is three coordinates with one
name: transverse in the affine fold (the offset `c` the fold flips; affine lines in the plane are a
Möbius band), longitudinal in the zeta zero (the imaginary part `t` the crease leaves free), and a scale
in matter and the Dirichlet term (`h = ln n`). The pair is a basis, not a generator: one crease and one
height give one hyperplane; the twist needs two creases, the closure their angle. See
`the-fold-crease-height.md`.

**Folded line from afar:** a sheet fold is a quotient, not the global reflection: it fixes one side and
reflects the other, so a line crossing the crease becomes a V whose vertex is on the crease. The shadow
`π_H` of the V is the crease — one line, the "singular line." The fold's height is dropped by the
projection but survives in the length at second order (`L m²` for slope `m`; `2a²/ℓ²` for pleats of
amplitude `a`). The scale `k` does not erase the fold — the shape is scale-invariant — so "from afar" is
a projection or a coarse-graining, not `k → 0`. See `the-fold-afar.md`.

**The loop:** the corpus retold as one loop — the point and its boundary, the scale and the fold, the
complexified twist, the cosmic history from inflation to the CMB, and the observer who reads the
bookmark. The loop closes in description, not in time: the observer is the zero's last witness, not its
author. The CMB enters as a rhyme; the exact physics is standard cosmology. See `the-fold-loop.md`.

**Reading paths:**

| if you want | read |
|---|---|
| the whole argument in six pages | `the-fold.pdf` |
| the lookup by value of `k` or by question | `the-fold-key.md` |
| the order of creation and the plain-language version | `the-fold-creation.md` |
| how to build a book patch by patch, with seams | `the-fold-seam.md` |
| matter as the zero at a scale | `the-fold-matter.md` |
| the signature of nothing and the fold's split | `the-fold-signature.md` |
| why the back cannot be seen | `the-fold-occlusion.md` |
| the critical line as a crease | `the-fold-zeta.md` |
| which zeros are facets | `the-fold-facets.md` |
| why the critical line is at 1/2 | `the-fold-theta.md` |
| the zeros in pipeline order | `the-fold-pipeline.md` |
| what the Fold does and does not reach | `the-fold-problems.md` |
| where the Fold starts | `the-fold-initial.md` |
| objects as disguised morphisms | `the-fold-categorical.md` |
| why one plus one is two | `the-fold-composition.md` |
| one point, both sides, all angles | `the-fold-apex.md` |
| P vs NP and why the Fold cannot separate them | `the-fold-complexity.md` |
| the crease and which height | `the-fold-crease-height.md` |
| a folded line that looks like one line from afar | `the-fold-afar.md` |
| a lattice that closes at six, and the gap it can host | `the-fold-hexagon.md` |
| every two in one place: the sign | `the-fold-sign.md` |
| the integer line bent, where two numbers meet | `the-fold-integer-line.md` |
| friction as the trade across the crease | `the-fold-friction.md` |
| the creases as a network, one charge per zero | `the-fold-crease-network.md` |
| the crease moved into the parameter: the discriminant | `the-fold-discriminant.md` |
| what "mathematics is physical" can mean | `the-fold-realization.md` |
| the gate, and what a system would have to say | `the-fold-agi.md` |
| what counts as value, and what the meters read | `the-fold-value.md` |
| which theorems already have every premise | `the-fold-theorems.md` |
| where the physical words have no object | `the-fold-void.md` |
| the observer as dimension and window | `the-fold-observer.md` |
| closure as sampling and the horizon window | `the-fold-sampling.md` |
| the horizon's area and the mode count | `the-fold-area.md` |
| the horizon's clock and the temperature law | `the-fold-clock.md` |
| the horizon as a Euclidean cone and the two-sphere at its tip | `the-fold-orifice.md` |
| the accelerated observer and the Unruh period | `the-fold-unruh.md` |
| the wedge's entropy and the area law | `the-fold-entanglement.md` |
| the holographic coefficient and the minimal surface | `the-fold-holography.md` |
| the general coefficient and the Noether charge | `the-fold-wald.md` |
| the universal logarithm and the A-type anomaly | `the-fold-logarithm.md` |
| engineering applications and the limits of transfer | `the-fold-engineering.md` |
| the whole corpus as one loop | `the-fold-loop.md` |
| the observer as a chart-maker, and why a calendar closes | `the-fold-chart.md` |
| the arithmetic of the four date labels, and why the divisor count and `mod 99` disagree | `the-fold-date-numbers.md` |
| how few operations preserve a chosen amount of information | `the-fold-minimal-operations.md` |
| the interactive models | the nine HTML files |

## Contents

| file | what it is |
|---|---|
| `the-fold.pdf` | the paper, 6 pages |
| `the-fold.tex` | LaTeX source (TeX Live, `pdflatex`) |
| `the-fold.md` | Markdown source |
| `the-fold-key.md` | master key: the `k`-plane, the chain, the four laws, and an index by question |
| `j-plane.html` | 2D model: `A ∝ k²`, `h ∝ k`, the rotation `J` |
| `j-cone-3d.html` | external apex: tangent cone, dimension ladder |
| `j-collapse-3d.html` | sphere/cube collapse: rank, `Ω/4π`, observers at the centre and outside |
| `fold-closure.html` | the closure law: drag `α`, watch `D_m` appear or the orbit go dense |
| `the-fold-closure.md` | follow-up note: `closure m = π/α`, the crystallographic restriction |
| `horizon-scaling.html` | log–log chart: homothetic family vs fixed-mass collapse |
| `the-fold-horizon.md` | follow-up note: why the horizon table needs two columns |
| `fold-midpoint.html` | the midpoint map: `m_k = g_((1+k)/2)`, constant at `k = −1` |
| `the-fold-midpoint.md` | follow-up note: the crease is the midpoint locus |
| `fold-division.html` | every division point's own collapse value, `k_t = (t−1)/t` |
| `the-fold-division.md` | follow-up note: division points, two evolutions, the group law |
| `fold-invariants.html` | live audit: what scaling keeps, what folding keeps, side by side |
| `the-fold-invariants.md` | follow-up note: orbit spaces, invariant rings, `k = −1` as the meeting point |
| `cone-range-3d.html` | 3D range cone: apex at the centre, rim at the range, `θ` and `k` sliders |
| `the-fold-cone.md` | follow-up note: the range cone, its three formulas, and the fold's antipode |
| `the-fold-hexagon.md` | follow-up note: the hexagon - the last lattice closure, the honeycomb's two cosets, the Dirac mass gap, and corrugation as gauge rather than mass |
| `the-fold-sign.md` | follow-up note: the sign - every two in the corpus, the gap as twice the height, `w₁` over a base, and the hexagon's two independent characters |
| `the-fold-integer-line.md` | follow-up note: the integer line bent - crease on a number or in a gap, the two bends of the clock, and the second bit read as "two numbers on the crease" |
| `the-fold-friction.md` | follow-up note: friction - the contact as the crease, the momentum ledger versus the energy ledger, and why turning lengthens the path rather than the patch |
| `the-fold-crease-network.md` | follow-up note: the crease network - the modulus `M x Z`, six sum rules, vertices as sums, and the hexagon as the `k = 6` vertex |
| `the-fold-discriminant.md` | follow-up note: the discriminant - `x² = t`, the crease moved into the parameter, `A_k`'s `k` parameters, and the strata by collision type |
| `the-fold-realization.md` | follow-up note: realization - three readings of "mathematics is physical", the three classes, four ceilings, and the measured exact fraction |
| `the-fold-agi.md` | follow-up note: the gate - premise closure as the criterion, the four-valued type, the stages, and the four adjunctions |
| `the-fold-value.md` | follow-up note: value - physics as the model supply, seven meters, and the orphan test |
| `the-fold-theorems.md` | follow-up note: the theorem ledger - twelve theorems read for premise closure, the six that close, and what the five earlier notes actually did |
| `the-fold-void.md` | follow-up note: the void map - ten physical words, the nearest exact object, the six hosts, the order of the gaps, the probability row's first move, and one word from outside physics |
| `the-fold-creation.md` | follow-up note: the order of creation — point, scale, fold, twist, closure, horizon, observer, point; plain-language version and glossary |
| `the-fold-matter.md` | follow-up note: matter as the zero at a scale; the height law, its exponents, and the mass reading |
| `the-fold-signature.md` | follow-up note: the signature of zero — inertia, the forced degeneracy, the fold's split, and the ladder by stage |
| `the-fold-occlusion.md` | follow-up note: the back is not a place — side versus axis, the crease, and why the twist is not the ratchet |
| `the-fold-zeta.md` | follow-up note: the critical line as a crease — the Dirichlet term as `k`, the functional equation as a fold, and RH as a location |
| `the-fold-facets.md` | follow-up note: zeros as facets — codimension one versus vertex versus point, and the critical line as the facet |
| `the-fold-theta.md` | follow-up note: the theta fold — the functional equation derived, and why the critical line is at `1/2` |
| `the-fold-pipeline.md` | follow-up note: the zero pipeline — one zero equation per stage, five kinds of zero, and the two gaps |
| `the-fold-problems.md` | follow-up note: the Fold and the open problems — exact, reformulation, rhyme, false friend, the four walls, and the hole field's argument principle |
| `the-fold-initial.md` | follow-up note: the initial form — the common fixed point, the zero derivative, and the zero object |
| `the-fold-categorical.md` | follow-up note: objects as disguised morphisms — arrow category, Yoneda, duality, looping, and the Fold's universal constructions |
| `the-fold-composition.md` | follow-up note: one plus one is two — folds add, parameters multiply, and the two conditional readings |
| `the-fold-apex.md` | follow-up note: one point, both sides, all angles — the pencil, the cone family, and the tangent-cone correction |
| `the-fold-complexity.md` | follow-up note: P and NP — the projection/section diagram, three rhymes, and the wall |
| `the-fold-crease-height.md` | follow-up note: the crease and its height — transverse, longitudinal, and a basis not a generator |
| `the-fold-afar.md` | follow-up note: the folded line from afar — the V, the pleats, the singular line, and projection rather than scale |
| `the-fold-observer.md` | follow-up note: the observer as dimension and window — the form degree, the resolution, and two kinds of blindness |
| `the-fold-sampling.md` | follow-up note: sampling, closure, and the horizon window — Nyquist for `m`-fold patterns, the object/probe lattices, and the causal window |
| `the-fold-area.md` | follow-up note: the horizon's measure — area not volume, the mode-count exponent, angle versus area, and Bekenstein saturation |
| `the-fold-clock.md` | follow-up note: the horizon's clock — surface gravity, imaginary time, the `T ∝ 1/k` law, and Smarr |
| `the-fold-orifice.md` | follow-up note: black holes as imaginary orifices — the Euclidean cone, the period at the tip, the two-sphere, and the Lorentzian horizon's lack of a rim |
| `the-fold-unruh.md` | follow-up note: the observer's thermometer — Rindler acceleration, the Unruh period, detailed balance, and the homothety-versus-boost distinction |
| `the-fold-entanglement.md` | follow-up note: the wedge's entropy — the modular Hamiltonian, the area law, the mode-count exponent, and the coefficient caveat |
| `the-fold-holography.md` | follow-up note: the holographic coefficient - Ryu-Takayanagi, the minimal surface, the coefficient match, and the species relation |
| `the-fold-wald.md` | follow-up note: the general coefficient - Wald entropy, the Noether charge, the higher-curvature checks, and the first law |
| `the-fold-logarithm.md` | follow-up note: the universal logarithm - the A-type anomaly, the coefficient table, the no-log in odd dimensions, and the height rhyme |
| `the-fold-engineering.md` | follow-up note: engineering - geometric similitude, the square–cube law, crease kinematics, sampling, and the false friends |
| `the-fold-loop.md` | closing note: the corpus retold as one loop — point, boundary, scale, fold, twist, the cosmic history, the CMB, and the observer |
| `the-fold-chart.md` | follow-up note: the observer as chart-maker - the chart, the calendar as a quotient of periods, the revision loop, and the horizon detector |
| `the-fold-date-numbers.md` | follow-up note: the date numbers - the four labels, the block lemma for `mod 99`, the checksum it yields, the divisor counts `80` and `8`, and what the date does not determine |
| `the-fold-lean.md` | formal core: the Lean 4 project - involution, quotient, cut, scale, chi, the wheel, the doubling action, and the finite counterexamples |
| `the-fold-minimal-operations.md` | follow-up note: the minimal operation family - the character lattice, cost as the rank of a kernel, cyclicity as the dividing line, and the fold as the parity |
| `the-fold-seam.md` | method note: the seam sheet - patch, page, transition, evidence, counterexample, and the cocycle rule |

### Research notes

The characteristic-two and Hopf notes are indexed here but sit outside the zone map: they are research
papers with their own theorem numbering, not fold notes with zone tables.

- `the-fold-d4-characteristic-two.md` — UF-032: the characteristic-two D4 module and bracket
- `the-fold-char2-identity-kernel.md` — UF-037: the identity-linear kernel and its normal closure
- `the-fold-char2-homogeneous-space.md` — UF-038: the homogeneous space `H/U` and the class-two normal closure
- `the-fold-char2-frobenius-normal-closure.md` — UF-040: the Frobenius-kernel candidate for the infinitesimal normal closure
- `the-fold-char2-second-frobenius-closure.md` — UF-041: the second-Frobenius quotient and a canonical thickening
- `the-fold-char2-reduced-quotient-law.md` — UF-042: the explicit five-dimensional reduced quotient
- `the-fold-char2-second-frobenius-hopf-ideal.md` — UF-043: the explicit Hopf ideal and the size of the second-Frobenius candidate
- `the-fold-char2-universal-hopf-ideal.md` — UF-044: the universal Hopf-ideal characterization of the normal closure
- `the-fold-char2-fourteen-coordinate-conjugation-test.md` — UF-055: the fourteen-coordinate conjugation audit and an exact cubic test
- `the-fold-char2-full-affine-ch-coefficient.md` — UF-060: the full determinant-open affine `ch` coefficient
- `the-fold-char2-nontrivial-cocycle-hopf-structure.md` — a fifth, non-product Hopf structure on the characteristic-two Fold algebra
- `the-fold-char2-quaternion-boundary-arithmetic.md` — G-4f: arithmetic of the quaternion boundary over imperfect fields
- `the-fold-automorphic-and-hopf-galois-applicability.md` — applicability audit: automorphic methods and Galois theory for the Fold algebra

Open the HTML files directly in a browser — no build step, no dependencies.

## Build

```
pdflatex the-fold.tex
pdflatex the-fold.tex
lake build
```

### Lean from a browser

`tools/lean_bridge.py` serves the library over local HTTP, so a browser page — or a model driving one —
can typecheck snippets against the built `Fold` module:

```
python tools/lean_bridge.py             # http://127.0.0.1:8787/
python tools/lean_bridge.py --token t   # open http://127.0.0.1:8787/?token=t
```

`GET /health` reports the toolchain and `lean --version`; `GET /declarations` lists the names in
`Fold/`; `POST /check` takes `{"code": "..."}` and returns `ok`, parsed diagnostics and raw output.
The snippet runs through `lake env lean` in the repository root, and `import Fold` is prepended when
the snippet has no `import` line. The built-in editor is same-origin; to let a page from another origin
call the bridge, pass `--allow-origin https://that-origin` (or `*`). By default no CORS header is sent.
The server binds `127.0.0.1` only. It executes the snippet as Lean, so treat it as local code execution:
run it on a trusted machine, and pass `--token` if other local users can reach the port.

## Checks

```
python check.py        # 9 HTML models, 6 pages, index, links, tables, lints, seams
python fold_lint.py    # docs: zone labels; approx: tolerance-as-equality
python fold_lint.py zones
python fold_lint.py selftest
python fold_lint.py reuse   # note-to-note citations; the notes nothing cites
python tools/seam_audit.py            # the seam ledger: coverage, evidence, cycles
python tools/seam_audit.py --strict   # warnings are failures too
python tools/seam_audit.py --closed   # fails unless every seam is frozen
python tools/seam_audit.py --assemble # write tools/seam_cover.md
python tools/seam_audit.py --selftest # nine checks: valid, corrupt, split
python tools/seam_build.py            # the machine-readable build plan
python tools/seam_build.py --next     # the next ready work order
python tools/seam_build.py --next --offset 2   # the third ready patch, for a second worker
python tools/seam_build.py --sync     # regenerate cover and plan from the ledger
python tools/seam_build.py --check    # both generated files are current
python tools/seam_build.py --selftest # six checks on the build scheduler
python tools/first_steps.py           # exact doubling pushforwards on Z/n
python tools/first_steps.py --json    # the same run, machine-readable
python tools/signature_ladder.py      # exact inertia of the four linear parts
python tools/signature_ladder.py --json
python tools/height_law.py            # the exponent table, its limits, and the cone
python tools/height_law.py --json
python tools/closure_ladder.py        # integer rotations, dihedral orders, lattice survivors
python tools/closure_ladder.py --json
python tools/horizon_columns.py       # the two horizon columns and the fixed-mass values
python tools/horizon_columns.py --json
python tools/area_measure.py          # null rank, mode exponent, and Bekenstein saturation
python tools/area_measure.py --json
python tools/loop_period.py           # the winding of dk/k and the real scale's missing period
python tools/loop_period.py --json
python tools/midpoint_law.py          # the midpoint identity, the collapse, and the crease
python tools/midpoint_law.py --json
python tools/division_law.py          # division points, the ownership map, and the two evolutions
python tools/division_law.py --json
python tools/invariant_ring.py        # the orbit meeting point, the ring, and the cross-ratio
python tools/invariant_ring.py --json
python tools/cone_range.py            # the sector formulas, the chart, the overlap, and the fold group
python tools/cone_range.py --json
python tools/hexagon_gap.py           # the dihedral group, the pyramid defect, and the Dirac spectrum
python tools/hexagon_gap.py --json
python tools/initial_parameters.py    # the root: dimension, datum, and scale, with checks
python tools/initial_parameters.py --json
python tools/sign_table.py            # the dihedral characters, the kernels, the gap, and w1
python tools/sign_table.py --json
python tools/integer_bend.py          # the bent line, the clock's two bends, and the tent map
python tools/integer_bend.py --json
python tools/friction_ledger.py       # the contact laws, the two ledgers, and the spin integrals
python tools/friction_ledger.py --json
python tools/crease_network.py        # zeros of Re(z^k), the hexagon, splitting, and the sum rules
python tools/crease_network.py --json
python tools/discriminant_ladder.py   # x^2 = t, the A_k parameters, and the collision strata
python tools/discriminant_ladder.py --json
python tools/realization_limits.py    # the measured table and the four ceilings
python tools/realization_limits.py --json
python tools/premise_gate.py          # premise closure, the four values, the stages, the adjunctions
python tools/premise_gate.py --json
python tools/value_meters.py          # completeness, the seven meters, the citation count
python tools/value_meters.py --json
python tools/theorem_ledger.py        # the twelve rows, the six that close, and the numbers
python tools/theorem_ledger.py --json
python tools/void_map.py              # the ten words, the six hosts, the death split
python tools/void_map.py --json
python tools/occlusion.py             # the fold, the projection, the metric, the twist
python tools/occlusion.py --json
python tools/zeta_crease.py           # the term, the fold, the zeros, the formula
python tools/zeta_crease.py --json
python tools/facet_count.py           # the codimension of each zero
python tools/facet_count.py --json
python tools/theta_fold.py            # the modular relation, the Mellin shadow, the exponent 1/2
python tools/theta_fold.py --json
python tools/pipeline_zeros.py        # the eight stages, five kinds, two gaps
python tools/pipeline_zeros.py --json
python tools/problem_map.py           # the four zones, the finite rows, and the hole field
python tools/problem_map.py --json
python tools/categorical_map.py       # the arrow category, Yoneda, duality, looping, and the Fold
python tools/categorical_map.py --json
python tools/composition_law.py       # folds add, parameters multiply, and the two conditions
python tools/composition_law.py --json
python tools/apex_map.py              # the pencil, the cone family, the orbit, and the null cone
python tools/apex_map.py --json
python tools/complexity_map.py        # the projection, the section, the ledgers, and the wall
python tools/complexity_map.py --json
python tools/crease_height.py         # the affine crease, the two heights, and the stage table
python tools/crease_height.py --json
python tools/afar_shadow.py           # the V, the pleats, the singular line, and the projection
python tools/afar_shadow.py --json
python tools/sampling_dual.py         # the alias, the Nyquist bound, the window, and the horizon
python tools/sampling_dual.py --json
python tools/clock_law.py             # surface gravity, the Euclidean period, and the k-law
python tools/clock_law.py --json
python tools/orifice_cone.py           # the Euclidean cone, the tip, and the null horizon
python tools/orifice_cone.py --json
python tools/unruh_thermometer.py     # acceleration, the Unruh period, and the equivalence split
python tools/unruh_thermometer.py --json
python tools/wedge_entropy.py         # the wedge, the modular flow, the area law, and the mode count
python tools/wedge_entropy.py --json
python tools/holographic_rt.py        # the dimension count, the shared 1/4G_N, and the species scaling
python tools/holographic_rt.py --json
python tools/wald_entropy.py         # the Noether charge, the Einstein-Hilbert normalization, and f(R)
python tools/wald_entropy.py --json
python tools/log_coefficient.py      # the sign law, the scalar table, and the height
python tools/log_coefficient.py --json
python tools/engineering_scale.py    # similitude, the square-cube law, and the closure
python tools/engineering_scale.py --json
python tools/chart_loop.py           # the calendar, the chart, and the revision loop
python tools/chart_loop.py --json
python tools/seam_sheet.py           # the ledger's fields, root, evidence, and cover counts
python tools/seam_sheet.py --json
python tools/zenodo_record.py         # the external record's manifest and citations
python tools/zenodo_record.py --json
python tools/zenodo_record.py --fetch # compare the manifest with the live Zenodo API
```

`tools/seams.md` is the transition ledger: one record per note, with the page, the seam sentence, the
evidence, and the counterexample that would split the patch. `tools/seam_audit.py` checks coverage
against the README, dead `after` links, cycles, missing evidence, and frozen seams with no falsifier;
`--assemble` writes the cover in seam order, so the cover is read off the ledger rather than kept as a
separate artifact. The ledger is rooted at `the-fold-initial.md`, the zero object: the paper attaches
after it, and the signature branches from it. `the-fold-seam.md` states the method; the ledger is its
first application.

`tools/seam_build.py` turns that ledger into a build protocol for another model. It emits a stable
JSON plan (`tools/build_plan.json`, schema `tools/seam_build.schema.json`): every patch in reading
order, its page, zone, seam, evidence, counterexample, status, and whether it is ready. `--next`
returns one work order with a plain-text prompt, an acceptance list, and a `--record` command;
`--next --offset N` hands out a different ready patch, so several workers can take disjoint pages.
`--record` writes only the named seam block, refuses a ledger that would not validate, and regenerates
the cover and plan in one step. Both generated files are checked by `check.py`, so a model that edits
the ledger without syncing fails the gate. A seam is local: a patch may be frozen while an earlier
one is still a hypothesis, and the plan never pretends the chain is a proof of the whole.

`tools/first_steps.py` runs the finite probability model from `the-fold-lean.md`: the uniform counting
measure on `Z/n`, pushed through repeated doubling, kept in integers so no rounding enters. For odd
`n` the measure stays uniform. For `n = 2^a m` with `m` odd, the first `a` steps halve the support and
double the maximum weight; then the action is a bijection on the odd part, and the distribution is
uniform on the surviving subgroup with period the multiplicative order of `2` mod `m`. The distance
that does not depend on the resolution is the one on the odd part: conditioned on the image it is
exactly zero at every step. Total variation on `Z/n` climbs to `1 - m/n` and is the observer's number,
not the system's, so the tool reports both and the selftest pins the difference.

`tools/signature_ladder.py` diagonalizes the four linear parts - the zero, the fold, the identity, and
the point reflection - by exact rational congruence, so the inertias are computed rather than restated.
The zero is `(0,0,n)`, the fold `(n-1,1,0)`, the two ends `(n,0,0)` and `(0,n,0)`. The scalar signature
cannot tell the zero from the planar fold; the tool checks that collision too.

`tools/height_law.py` holds the exponent table in one place and checks its arithmetic: `p_A = 2p_h`,
`p_V = 3p_h`, `p_S = p_A`, `p_T = -p_h`, `p_rho = p_M - p_V`, `p_k* = 0`. It evaluates the homothetic
ratios exactly, prints the `k -> 0` limits (positive exponents vanish, negative ones diverge, zero
survives), and checks the 60-degree cone, where `Omega = pi`, `V = pi h^3/3` and
`A = pi h^2 (1 + sqrt(3)/2)`.

`tools/closure_ladder.py` checks the lattice half of `the-fold-closure.md` with integer matrices. For
each of the five survivors it builds a `2 x 2` integer rotation, verifies its order by repeated
multiplication, finds an integer reflection that conjugates it to its inverse, and counts the dihedral
group by closure; every rotation in that group is also exhibited as a product of two reflections. The
non-survivors are separated by the trace: a real `2 x 2` rotation has trace in `{-2,-1,0,1,2}`, and
each trace gives one of `n = 1, 2, 3, 4, 6`. The irrational orbit is a float witness, not the
structural argument.

`tools/horizon_columns.py` checks the two columns of `the-fold-horizon.md` as exponent pairs in `k`
and as fixed-mass values. In the homothetic family `M ∝ k`, so `r_H/R` is constant; in the collapse
`M` is fixed and `R ∝ k`, so the ratio falls as `1/k` and formation is `r_H/R = 1` at `k* = r_s/R`.
The tool checks `r_H = 2GM/c²`, `A_H = 4πr_H²`, `S = A_H/4ℓ_P²`, `T ∝ 1/M`, `V = 4πR³/3`, and
`T dS = dM` in both columns, then reproduces the Sun, Earth, and 70 kg water sphere values from the
formulas.

`tools/area_measure.py` checks the measure of `the-fold-area.md`. The induced form on a null
hypersurface `x⁰ = x¹` is degenerate with rank `n−2` and signature `(n−2, 0, 1)`, so it has no
volume form; the rank is the area exponent. The mode count on `S^{n−2}` is a polynomial in `m` of
degree `n−2`, the same exponent, giving `4, 9, 36, 121` on `S²`. It recomputes the sphere octant
ratio `1 + √2`, the `a = 1, b = 2` spheroid band ratio `3.391933`, the exterior solid angle `5.061%`
at `D = 2.281 r`, and the limb value `1/2`; then it verifies `S = S_B` at `R = r_s` for the three
bodies and that the bound is slack by exactly a factor of two at `2 r_s`.

`tools/loop_period.py` checks the exact algebra behind `the-fold-loop.md`, whose loop is a closure of
description rather than a physical cycle. On `k = r e^{iθ}`, `dk/k = i dθ`, so `∮ dk/k = 2πi` at
every radius; the tool samples `r = 0.25, 1, 7` to show the winding does not depend on the radius.
The residues of `dk/k` are `+1` at `0` and `−1` at `∞`, summing to zero. The real scale `x ↦ kx` has
no period except `k = 1`; the complexified scale `e^{t+iθ}` returns only in its twist, after `2π`, at
fixed modulus. The pipeline order is a single eight-stage cycle. The winding is therefore a
topological number of the description, not a length or an age.

`tools/midpoint_law.py` checks `the-fold-midpoint.md` in rational arithmetic. The midpoint of `P`
and its image `g_k(P)` is `g_((1+k)/2)(P)`, so the map `m_k` is a scale by `(1+k)/2` with
determinant `((1+k)/2)^n`; the tool verifies both on a rational grid with zero remainder. The
determinant vanishes only at `k = -1`, where the map sends every point to the datum. For a
reflection `σ_H`, the midpoint map is the orthogonal projection onto the crease, of rank `n-1`; the
tool checks that its image lies in `H`, that `P - σ_H(P)` is the normal component, and that half the
separation is the distance to `H`. It also checks that the midpoint of any antipodal pair is the
datum for real and imaginary `k` with `|k| = 1`, and that `k = 1/2` and `k = 2` read the same
segment from either end.

`tools/division_law.py` checks `the-fold-division.md`, again in rational arithmetic. The general
division `q_t(P) = (1-t)P + t g_k(P)` is the scale `g_φ` with `φ = 1 - t + tk`, and the tool verifies
this, `det q_t = φ^n`, on a rational grid. The collapse value `k_t = (t-1)/t` is unique; every
`k != 1` is owned by `t = 1/(1-k)` and the round trip closes; the pairing `t ↔ 1-t` sends
`k ↔ 1/k`. The collapse midpoint factor is `1 - 1/(2t)`, so `k = -3` at `t = 1/4` is the one whose
midpoint map is the fold `g_{-1}`, while `t = 1/2` gives the constant map. The tool also checks the
two evolutions E1 (`m_k^n = g_{f^n}`) and E2 (`f_n = 1 + (k-1)/2^n`), the composition law
`m_a · m_b = m_c`, and that a homothety preserves the cross-ratio.

`tools/invariant_ring.py` checks `the-fold-invariants.md` in rational arithmetic. The scaling group
`{kI}` is orthogonal exactly when `k^2 = 1`, so it meets the fold group only in `{I, -I}`. A
degree-`d` monomial scales by `k^d`, so only constants are polynomial invariants while `x/y`
survives; the tool checks both. A scaling multiplies lengths by `k` (relative change `|k-1|`), fixes
`cos^2`, and keeps or reverses direction by the sign of `k`. A reflection is an isometry, reverses
its normal component, and fixes `(n·P)^2` and the tangential part. The division family's cross-ratio
`t(1-s)/(s(1-t))` is independent of `k`, and at the collapse the map is constant so the cross-ratio
has a zero denominator.

`tools/cone_range.py` checks `the-fold-cone.md` at seven apertures. It re-derives `Ω = 2π(1-cos θ) =
4π sin²(θ/2)`, `V = (R³/3)Ω`, `A = R²(Ω + π sin θ)`, the ratio `V/A`, the deficit `δ = 2π(1-sin θ)`,
the mirror `δ(θ) = Ω(90°-θ)` and the meeting at `45°`, and the doubling chart `z(2θ) = 4z(1-z)` with
`z = Ω/4π`. It checks the overlap `max(0, -cos θ)`, the `5.06% → d = 2.281 r` inversion, and the cap
recovery. On sampled points it verifies that a fold plane containing the axis fixes the sector, that
a tilted plane moves it, and that a twist about the axis maps the sector to itself.

`tools/hexagon_gap.py` checks `the-fold-hexagon.md`. It builds `D_6` as pairs `(r^k s^j)` and verifies
order 12, the `D_3` subgroup of index 2, and `2cos(60°) = 1`. It computes the regular-pyramid defect
at `n = 6` and shows it tends to the circular deficit only as `n → ∞`, matching the note's four-row
table. It enumerates `Hom(D_6, Z/2)`, finding four characters with three index-2 kernels, and
`Hom(D_3, Z/2)`, finding only the determinant. For the honeycomb it verifies `f(K) = 0`, the gradient
components `−3/2` and `3i/2`, the isotropic coefficient `3/2` (the Euclidean norm is `3√2/2`), and
the mass gap `2|m|`, while a gauge shift `q → q − A` moves the Dirac point and leaves the spectrum
gapless.

`tools/initial_parameters.py` records the root building block's parameters and checks them against
`the-fold-initial.md` and `Fold/Scale.lean`. The minimal data is a dimension `n` and a centre `P0`,
plus the family parameter `k`. The tool verifies `g_k(P0) = P0` for every `k`, that the datum is the
only fixed point for `k != 1`, `det g_k = k^n`, `Dg_k = kI` with `Dg_0 = 0` of rank 0, and that the
annihilators separate the zero map, the neutral element, the point reflection, and the fold. It also
records the two registers (geometric `R^n`, integral `Z`) and the five near-misses that are not
parameters.

`tools/sign_table.py` checks `the-fold-sign.md`. It enumerates the characters `χ(r^k s^j) = (−1)^(ak+bj)`
and confirms the count is `2` for odd `m` and `4` for even `m`, matching the note's `m = 3..8` table. For
even `m` it verifies the three kernels are `⟨r⟩`, `⟨r², s⟩`, and `⟨r², rs⟩` — the determinant, the
sublattice bit, and their product — so a second sign label exists exactly when `m` is even, making `m = 6`
the last crystallographic lattice with two independent signs. For the spectral fold it checks
`h² = (v²q² + m²)I`, `tr h = 0`, the two bands, the gap `2|m|`, and the touching at `m = 0`; for the sign
line it checks that a global section exists for monodromy `+1` and not `−1`, while squaring always removes
the obstruction (`2w₁ = 0`).

`tools/integer_bend.py` checks `the-fold-integer-line.md`. It verifies `h(n) = h(m)` when `n = m` or
`n + m = 2c`, so an integer crease fixes one number and a half-integer crease pairs every number. On the
clock it confirms the two canonical bends fix `2` numbers in total for every `n ≥ 2`, that the second
bend has `ceil(n/2)` orbits, and that `n = 2` degenerates to one map fixing both and one fixing none. It
also checks that the reflections form one conjugacy class for odd `n` and two for even `n`, that the
character `(1,0)` exists when `n` is even and reads `+1` / `−1` on the two creases, and that the V is
unit-speed with turning `π − 2β`. Finally it confirms the tent map is `fold ∘ double` and that doubling,
not the bend, leaves `ℤ`.

`tools/friction_ledger.py` checks `the-fold-friction.md`. It verifies the plastic law `A = N/p*` with
`μ = τ/p*` independent of load, the Hertz exponents `a ∝ N^{1/3}` and `A ∝ N^{2/3}`, and the
exponential-asperity model where both area and load fall as `e^{−d/λ}` so their ratio is constant. It
confirms that a static contact has zero power with nonzero force, that two overlapping balls meet on a
codimension-one circle, and that `μ` survives the root's scaling `g_k` because `N`, `A`, and `F` all
scale by `k²`. For spin it evaluates the integrals `M = (2/3)μNa` on a uniform disc and
`M = (3π/16)μNa` on a Hertzian one, giving the superlinear `M ∝ N^{4/3}`, and it checks the `√A` and
`A^{3/2}` scalings.

`tools/crease_network.py` checks `the-fold-crease-network.md`. It verifies that `Re(z^k)` vanishes on
`2k` rays forming `k` unoriented creases at equal angles `π/k`, that a `k`-fold zero splits into `k`
simple zeros with total charge `k` and root sum `0`, and that `Re(z⁶)` has creases at
`15°, 45°, …, 165°`. It confirms the rotation action (`30°` negates, `60°` preserves, `90°` negates),
the two orbits of three under `60°`, and the `15°` shift onto the gaps. It also checks the sum rules in
toy models: the argument principle and residues give `3`, Gauss–Bonnet gives `4π` for the cube and
tetrahedron, Poincaré–Hopf gives `2` and `0`, the Lefschetz index on the circle is `−1`, the Berry
phase is `πk mod 2π`, the cone charge is `1 − sin θ`, and two hyperplanes meet with codimension two.

`tools/discriminant_ladder.py` checks `the-fold-discriminant.md`. It verifies the real fibre counts of
`x² = t` (two, one, none), the complex lift `e^{iθ/2}` with monodromy `(−1)ⁿ`, and the deck
transformation `x ↦ −x`. It confirms that `A_k` has order `k + 1` and `k` parameters, that the `A₂`
discriminant is the cusp `4a³ + 27b² = 0` with `a = −3t²`, `b = 2t³`, and that a double root of the
quartic leaves a two-parameter surface. It also checks the collision strata against the nontrivial
partitions of `n`, their codimension `n − #parts`, and the link `m = 6` ↔ order `6` = `A₅`.

`tools/realization_limits.py` checks `the-fold-realization.md`. It recomputes the measured table: nine
readings whose count rises from `105` to `154` (`49` in eight reads), each fraction equal to its count
over its total, a mean of `0.692 ± 0.011`, a slope of `−0.002` inside the spread, and the first seven at
`0.693 ± 0.010`. It rebuilds each ceiling in a toy: no injection `n + 1 → n`, Cantor's diagonal escaping
every list, the compactness gap (each finite subset has a finite model, the whole set does not), and the
undecidability diagonal. It also checks that `ℤ/n` and `D₃` act on themselves with no fixed point under a
nontrivial element.

`tools/premise_gate.py` checks `the-fold-agi.md`. It verifies that the four-value type is a set of size
four, that only the top value passes without a named premise, and that two claims sharing a confidence
but not a value make any decode of the confidence ambiguous. It re-reads the stage-1 ledger (twelve
theorems at `6 / 3 / 3`), the stage table (`0–2` done, `6` partial, `3–5` not started), and the four
adjunctions (measure, flow, bath, observer) with distinct survivors. It also rebuilds the measure row's
`ℤ/n` shadow (uniform weight sums to `1`, doubling well defined), checks the void map's six hosts, and
recomputes the corpus's `64` notes, `203` table claims and `257` prose labels rather than quoting them.

`tools/value_meters.py` checks `the-fold-value.md`. It verifies completeness in a toy (a satisfiable
clause set has a model, the contradictory pair has none) and the asymmetry (the at-least theory has the
natural numbers as a model but no finite one). It reads the four readings of the physics sentence, the
seven meters in order, and the prompt-closure and redemption fractions. Most of it is recomputation: it
reruns `fold_lint`'s reuse map for `387` edges over `65` notes (`5.95` per note), the `17` uncited notes
(thirteen research, four fold notes), and the sign's `6` inbound citations from three field notes, then
checks that the theorem ledger names the four dependencies.

`tools/theorem_ledger.py` checks `the-fold-theorems.md`. It parses the twelve rows and confirms the
`6 / 3 / 3` tally, that the six closing rows name a Fold object and the other three name none, then
rebuilds each number: `2π sin 45° + 2π(1 − sin 45°) = 2π`, `∮ dz/z = 2πi`, Morse `1 + 1 = 2` and
`1 − 2 + 1 = 0`, the mod-2 Lefschetz congruences, Riemann–Hurwitz, the fold pairing `h(n) = h(2c − n)`,
Euler homogeneity, Noether's `ι_Xω = 1`, the argument principle's `ord(z³) = 3`, an integer Ward winding,
the `g_k`-invariant KMS and Carnot ratios, and the optical theorem in partial waves. It also checks the
dependency table's three dependencies and one decoration.

`tools/void_map.py` checks `the-fold-void.md`. It confirms the ten-word table and the six-host compression
(the hosts' words cover the ten), the forced order `measure → flow → bath → cut` with
`measure + flow → inertia`, and the probability row's statuses. It recomputes the doubling pushforward:
uniform on `ℤ/n` for odd `n`, two-to-one at `0` for even `n`. It also checks the death split `n = 2ᵃm`
(support `n → m`, `a` bits lost, kernel `2ᵃ`, period `ord_m(2)`), the parity falsifier, the three shared
words, and the Zenodo manifest's DOI, version, date and licence.

`tools/occlusion.py` checks `the-fold-occlusion.md`. It rebuilds the fold `σ_H`, the projection `π_H`, and
the metric `Q` for `n = 2, 3, 4`, confirming that the fold is an involution with `det = −1` and trace
`n − 2`, that the projection is idempotent with rank `n − 1`, and that `Q(σP) = Q(P)` while
`s(σP) = −s(P)` — the metric is even, the side is odd. It also checks the view's three signs, the twist's
`det = +1` and `J² = −I`, the Pfaffian, the null horizon's dimension, the `d`-form kernel `n − d`, the
six operations, and the three residual rows in the note's table.

`tools/zeta_crease.py` checks `the-fold-zeta.md`. It rebuilds the Dirichlet term `n^{-s}` as the Fold's
complex `k` at height `ln n`, the fold `R(s) = 1 − s̄` with fixed set `Re s = 1/2`, and the two `ξ`
symmetries. It confirms the first five zeros sit on the line, and the explicit formula at `x = 20`
approaches `ψ(20) = 19.265658...` as the number of zeros grows (`0.490 → −0.003`). It needs `mpmath`.

`tools/facet_count.py` checks `the-fold-facets.md`. It counts the codimension of each row: the fold's
crease is codimension one (dimension `n−1`, signature `(n−1,1,0)`), the scale's image is a point
(codimension `n`, signature `(0,0,n)`), and a zeta zero is codimension two in the plane but codimension
one on the critical line. It verifies the square's four facets and four vertices and the cube's six and
eight, each vertex the meeting of `n` facets, and distinguishes a supporting functional (nonnegative,
zero on its face) from a zero that cuts the interior. It also checks that a linear and a quadratic form
can both give codimension one.

`tools/theta_fold.py` checks `the-fold-theta.md`. It rebuilds the theta sum, the modular relation
`ϑ(1/t) = √t ϑ(t)` at the note's four values, the height form `ϑ(e^{−h}) = e^{h/2} ϑ(e^{h})`, and the
modular exponent `1/2` from the log ratio. It recomputes the Mellin integral from the split formula and
matches `π^{−s/2}Γ(s/2)ζ(s)`, then checks the reflection `I(s) = I(1−s)` and the exponent and constant
symmetries. For a general exponent `α` it verifies the axis `Re s = α` and recovers the note's constant
at `α = 1/2`. It also checks the invariant measure `dt/t` and the heat asymptotics `√t ϑ(t) → 1`. It
needs `mpmath`.

`tools/pipeline_zeros.py` checks `the-fold-pipeline.md`. It parses the eight-stage table and confirms
that only the twist and the observer produce no zero, and that the first and last stages are the same
datum. It rebuilds every equation: the scale's `det(kI) = kⁿ` and collapse at `k = 0`, the fold's
`rank(σ_H − I) = 1` with fixed dimension `n−1`, the twist's `det(J − I) = 2` and `J² + I = 0`, the
closure's `cos(2π/m)` values with the zero at `m = 4`, the horizon's null vector and degenerate induced
form, and the Hodge star's `⋆² = (−1)^{d(n−d)}`. It also re-reads the codimension and degree columns and
checks the two real equations at the first zeta zero.

`tools/problem_map.py` checks `the-fold-problems.md`. It parses the map's tables and rebuilds the
finite claims: Simpson's reversal, the tolerance counterexample, contraposition, Monty Hall, the fold
and Hodge inertias, the hole field's period, the argument principle, the Markoff and Fricke algebra,
the Joukowski quotient, and the three-fold codimension table. It also checks the map's zone tally and
that every cited note resolves.

`tools/categorical_map.py` checks `the-fold-categorical.md`. It parses the readings and the two
tables, verifies the arrow category on a finite category, the Yoneda bijection for a finite presheaf
category, the finite Stone and Pontryagin dualities, the loop shift on a finite chain complex, and the
Fold's endomorphism, equalizer, coequalizer, and zero-object claims. It also rebuilds the four rows
of the note's checks table and confirms that the cited notes resolve.

`tools/composition_law.py` checks `the-fold-composition.md`. It rebuilds the reflection and rotation
matrices, the quotient fold's fiber counts, the dihedral group and the crystallographic restriction,
the indicator identity with its symmetric-difference term, and the reciprocal condition with Vieta's
sum. It also reads the note's readings and mixed-law tables and checks the seven rows of its numeric
table.

`tools/apex_map.py` checks `the-fold-apex.md`. It rebuilds the reflection and its fixed hyperplane,
the antipodal quotient, the pencil's intersection and union, the cone family and its aperture
coordinate, the orbit of one ray under rotations and flips, and the Minkowski null cone with its two
nappes. It reads the note's phrase and correction tables and checks the eight rows of its numeric
table. It needs `NumPy`.

`tools/complexity_map.py` checks `the-fold-complexity.md`. It rebuilds the finite projection and the
relation/section diagram, the two ledger closures, the reversible maps and the null normal, the
alternating sequence, the wall's counting, and the arithmetic of the SAT and closed-form tables. It
also checks the P vs NP correction in `the-fold-problems.md`. It needs `NumPy` and `sympy`.

`tools/crease_height.py` checks `the-fold-crease-height.md`. It rebuilds the affine fold and its fixed
crease, the Möbius holonomy, the projection and section, the zeta fold on the critical line, the theta
height form, and the stage table. It checks the twelve rows of the numeric table. It needs `NumPy` and
`mpmath`.

`tools/afar_shadow.py` checks `the-fold-afar.md`. It rebuilds the sheet fold and its quotient, the V's
angle and length, the triangle wave and its blur, the three readings of the singular set, the scale
check, Whitney's fold and its fibers, the sphere's apparent contour, the dihedral quotient, the
1-Lipschitz bound, the random-phase variance, the Airy scaling, the doublet criterion, and the
homogenized density. It checks the thirty rows of the checks table. It needs `NumPy` and `mpmath`.

`tools/sampling_dual.py` checks `the-fold-sampling.md`. It rebuilds the alias formula and the Nyquist
threshold, the Gaussian attenuation and the half-sector value, the crystallographic restriction and the
two lattices, the quasicrystal probe, the sphere's area ratio, the horizon signature, and the retarded
support. It checks the eight rows of the checks table. It needs `NumPy`.

`tools/clock_law.py` checks `the-fold-clock.md`. It recomputes `r_s`, `κ`, `T`, and `2πc/κ` for Earth,
the Sun, and a 70 kg sphere; it verifies the constant `T·M`, the Euclidean period, Smarr, the first law
by finite differences, and the period/area tie. It checks the ten rows of the checks table. It needs no
dependencies beyond the standard library.

`tools/orifice_cone.py` checks `the-fold-orifice.md`. It rebuilds the cone's circumference ratio and
deficit, the three bodies' radii, surface gravities, periods, and temperatures, the constant `T·M`, the
tip's `S²` and its area, the null normal, the tortoise coordinate, the proper distance, the Kruskal
product, and the two signatures. It checks the fifteen rows of the checks table. It needs no
dependencies beyond the standard library.

`tools/unruh_thermometer.py` checks `the-fold-unruh.md`. It recomputes the Rindler period and the
acceleration table, the detector's detailed balance, the Sun's horizon and surface temperatures, the
equivalence-principle split and its product form, the homothety's divergence, and the four `2π` rows. It
checks the fourteen rows of the checks table. It needs no dependencies beyond the standard library.

`tools/wedge_entropy.py` checks `the-fold-entanglement.md`. It rebuilds the Rindler wedge and its null
boundary, the modular flow's period, the Gibbs entropy relation, the area-law exponents, the mode counts
and their `4π` limit, the sphere's octant ratio, and the coefficient split. It checks the ten rows of the
checks table. It needs `NumPy`.

`tools/holographic_rt.py` checks `the-fold-holography.md`. It rebuilds the dimension count, the
codimension-two match, the shared `1/4G_N`, the whole-boundary identification with the horizon, the AdS₃
central charge and log, the species scaling, and the quantum correction. It checks the nine rows of the
checks table. It needs no dependencies beyond the standard library.

`tools/wald_entropy.py` checks `the-fold-wald.md`. It rebuilds the binormal's normalization, the
Einstein–Hilbert derivative and its `A/(4G)` contraction, the `f(R)` factor, the Gauss–Bonnet coefficient
in `n = 5` and its topological `n = 4` shift, the Lovelock truncation, the Schwarzschild first law, and
Smarr. It checks the thirteen rows of the checks table. It needs `NumPy`.

`tools/log_coefficient.py` checks `the-fold-logarithm.md`. It rebuilds the power sum, the sign law and the
four scalar coefficients, the `ln(R/ε)` coefficient, the two- and four-dimensional forms, the
odd-dimension cancellation, the height's additivity, the theta comparison, and the AdS₃ charge. It checks
the fourteen rows of the checks table. It needs no dependencies beyond the standard library.

`tools/engineering_scale.py` checks `the-fold-engineering.md`. It rebuilds the homothety's distance and
volume laws, the three time columns of the exponent table, the square–cube and similarity rows, the
closure and the quaternion product, the two length penalties, the Nyquist and crystallographic
conditions, the visibility and horizon limits, the `J` and Jones matrices, and the entropy comparisons.
It checks the thirteen rows of the checks table. It needs no dependencies beyond the standard library.

`tools/chart_loop.py` checks `the-fold-chart.md`. It rebuilds the Gregorian cycle and its 97 leap days,
the four date labels and their residues, the chart and its domain, the stable point and the two-cycle, the
three grades, the three detector signals, and the shared closure, sampling, and lattice conditions. It
checks the thirteen-row zones table. It needs no dependencies beyond the standard library.

`tools/seam_sheet.py` checks `the-fold-seam.md` against the ledger: the template's fields, the single root,
every frozen entry's evidence and counterexample, the worked Lean seam, and the generated cover's counts.
It checks the ledger's structure through `tools/seam_audit.py`. It needs no dependencies beyond the
standard library.

`tools/zenodo_record.py` holds the identity of the external record cited in `the-fold-void.md`: the
DOI and concept DOI, version, date, licence, creator, the three file names with their sizes and md5
hashes, and the exact phrases the citation relies on. The offline selftest checks the manifest's
arithmetic and that both the README and the void note carry the DOI and title; `--fetch` compares the
same fields with the live Zenodo API, including a hash of the description, so an edited record is not
mistaken for the one that was read.

`check.py` is the single gate: it runs the structural checks, the linter, and the seam audit. `fold_lint.py` can
also be run alone. It is the corpus's two transferable habits, mechanized. It checks that every table
with a `zone` column uses `exact`, `reformulation`, `rhyme`, or `false friend`; that a `rhyme` row or
sentence carries no proof claim; and that a prose "false friend" names the claim. On the Python side
it rejects a class with an approximate `__eq__` and an exact `__hash__`, a `cmp_to_key` comparator
that uses a tolerance, and `@total_ordering` on an approximate `__eq__`, because each assumes a
quotient that a tolerance does not have. The five fixtures in `tools/fixtures/` make the rules
non-vacuous.

`zones` is the map rather than the gate. It separates three things that look alike: a **claim** in a
zone table, an **inline label** beside a claim, and the **legend** that defines the vocabulary. A
definition is not a claim, so the legend is counted apart rather than inflating the map. It then
counts the **prose attributions**, because that is how most of the corpus actually labels.

```
zone map: 14 files with zone tables of 66
     exact           149
     reformulation    10
     rhyme            25
     false friend     18
     the absence       1
     without tables    52
     legend (definitions, not claims)    11

prose attributions: 54 files of 66
     exact           179
     reformulation    12
     rhyme            25
     false friend     41
     total           257
```

The tables are the formal layer and cover fourteen files. The prose is where the corpus actually works:
fifty-four of sixty-six files label their comparisons in the predicative form - a noun phrase
then `is exact`, `remains a rhyme`, `is a false friend` — as in "the quotient statement is exact" or
"`height` is a false friend unless the register is named". The detector is deliberately narrow: it
skips the maxims ("a rhyme written as a proof"), skips negated rejections ("this is not exact"), reads
the negation only inside the clause the verb sits in, and reads a whole paragraph so a sentence
wrapped across lines is not cut in two. It reads the definite form too — "… is the false friend" —
but not "is the exact opposite", which is a noun phrase rather than a label. `--show` prints every
attribution, so the rule can be audited rather than trusted.

A third idiom marks a claim's status without naming a zone: "a reading, not a derivation", "an input,
not a result", "a statement about the lattice, not about the probe". That is the same discipline, one
step short of a label — it says what the claim is *not* without saying which of the four it is.

```
status markers (marked by contrast, zone not named): 31 files of 66
     total            58
     derivation       20
     about             8
     proof             6
     identity          7
     boost             2
     theorem           6
     other             9
     no zone language     9
```

The objects are the finding. Twenty say "not a derivation", six "not a proof", six "not a theorem",
and one "not a reduction": thirty-three point at proof. One of those is not a claim — "the Fold is a
dictionary, not a proof engine" - and one "not the identity" is a list of what a point is not, so the
fifty-eight marked sentences carry fifty-six claims, and thirty-two of them say that nothing was proved.
That is the corpus's own definition of **reformulation**, yet the word appears as a label twenty times,
ten in tables and ten in prose. The middle zone is not scarce; it is unnamed, and the corpus says it
with a contrast instead of a noun.

The remaining objects do different work. "Not an identity", "not about", "not a boost" use one word
in two senses, which is false-friend work rather than a zone; "not a law", "not a model", "not a
result" separate a description from a mechanism.

With that count the map closes on fifty-six of the sixty-six files: the nine research notes listed
above carry no zone language at all. The three notes that looked silent in the first two counts —
`the-fold-closure.md`, `the-fold-division.md`, `the-fold-horizon.md` — mark exactly once each, and each
mark is the one that matters:

| note | the mark |
|---|---|
| closure | the crystallographic restriction is a statement about the lattice, not about the probe's `N` |
| division | the crease stiffness `κ` is an input, not a result |
| horizon | this is a reading, not a derivation; the Fold supplies the ratio, not the metric |

An earlier version of this section said those three notes named no foreign object. That was wrong,
and measuring it showed the error: all three name one — the crystallographic restriction, the crease
stiffness, the metric — and each flags the borrow at the point it is made. The zone vocabulary is a
scale for comparisons, so the note that compares once is labelled once.

### The lint turned on code it was not written for

The tolerance half was run over installed packages, none of them written for this corpus:

```
sympy   1532 files   0 findings
numpy    407 files   0 findings
scipy    973 files   1 warning
```

The one warning was scipy's `test_filter_design.py:3610`, and it was the linter's mistake, not
scipy's: `abs_tol=5e-16 if not DEFAULT_F32 else 1e-7` is not a literal, and the check was reading an
unreadable tolerance as the default `0.0`, then reporting an exact comparison the source never makes.
That is the rule's own failure — a tolerance treated as a value when it is unknown. It now treats an
unparseable argument as unknown, and `tools/fixtures/approx_good.py` pins the case. After the fix:
2,912 files, 0 findings.

A fourth corpus, the standard library's own equality machinery — `unittest`, `statistics`, `fractions`,
`decimal`, `dataclasses`, `enum` — is 18 files and 0 findings. The rule looks for a tolerance where a
quotient is assumed, and the code that defines equality most carefully does not make that assumption.

The measured result is worth stating plainly: in three mature numerical libraries, `__eq__` with a
tolerance plus a separate `__hash__` does not occur at the top level of the source, because the
libraries that care have already made equality exact. The bug this rule looks for lives in
application classes, not in the scientific stack.

## Measured values quoted in the paper

Silhouette change of a cube twisted about a face axis: 0.0% at 0°/90°/180°/270°, 1.4% at 30°,
**12.3% at 45°**; sphere 0.0% at every angle.

Solid angle seen by an exterior point, `Ω/4π`: 5.060% at `k = 1`, 1.216% at `k = 0.5`, 0.301% at
`k = 0.25`. At the centre of the body it is exactly 100% for every `k > 0`.

Horizon formation, `k* = 2GM/(c²R)`: Earth `1.4 × 10⁻⁹`, Sun `4.3 × 10⁻⁶`, a 70 kg sphere of water
`4 × 10⁻²⁵`.

Recomputed from the formulas, the list reproduces: Earth `1.392 × 10⁻⁹`, the water sphere
`4.067 × 10⁻²⁵`; the three solid angles from `d = 2.281 r` (`1.2158%` and `0.3012%`); the cube
silhouette from the model's own `rotY`/`rotCam` (`1.41%` at 30°, `12.33%` at 45°, `0.00%` at
90°/180°/270°); the cone's `Ω = 3.1416`, `V = 1.0472`, `A = 5.8623`, `V/A = 0.17863`; and the exact
overlap `−cos 120° = 0.5`. The Sun's two values are the same law twice: the paper prints
`4.3 × 10⁻⁶` and `the-fold-horizon.md` prints `4.245 × 10⁻⁶`, and each is right for its own input.
The rounded `M_⊙ = 2.0 × 10³⁰ kg` gives `4.270 × 10⁻⁶`, which prints as `4.3`; the notes'
`1.988 × 10³⁰ kg` gives `4.245 × 10⁻⁶`, which prints as `4.2`. That is a reformulation, not a
disagreement: one law through two values of `M_⊙`, with the last digit recording which value was used.

The midpoint map: `m_k(P) = ½(P + g_k P) = g_((1+k)/2)(P)` to `4.6 × 10⁻¹⁶`, with
`det m_k = ((1+k)/2)ⁿ` exact and rank 0 only at `k = −1`. For a fold `σ_H`, `½(I + σ_H)` is the
projection onto the crease (rank `n − 1`): the midpoint set lies in `H` to `2.2 × 10⁻¹⁶`.

Division points: `q_t = (1 − t + tk)P`, collapsing at `k_t = (t − 1)/t` — ¼ ↦ −3, ⅓ ↦ −2, ½ ↦ −1,
2 ↦ ½. Every `k ≠ 1` is owned by exactly one `t = 1/(1−k)` (round trip `1.8 × 10⁻¹⁵`), and
`t ↔ 1−t` pairs `k` with `1/k` to `2.2 × 10⁻¹⁶`. Map iteration is `m^n = g_(f^n)` exactly; repeated
bisection is `f_n = 1 + (k − 1)/2ⁿ`, converging to the identity for every `k`.

Invariants: a scaling changes every distance by `|k|` (relative `0.850` at `k = 1.85`) and holds
direction at `0°`; a fold holds distances at `0`, radius at `2.2 × 10⁻¹⁶`, and moves direction by
`87°`. `k = −1` is both — an isometry that reverses direction by `180°`. The cross-ratio of four
division points is `t(1−s)/(s(1−t))`, independent of `k` to `4.4 × 10⁻¹⁶`.

Range cone (a spherical sector, not a Euclidean cone): `Ω = 2π(1 − cos θ)`, `V = (R³/3)Ω`,
`A = R²(Ω + π sin θ)`. At `θ = 60°` and `R = 1`: `Ω = 3.1416`, `V = 1.0472`, `A = 5.8623`,
`V/A = 0.1786`, and `(V/A)/k = 0.17863` constant across `k`. `Ω` agrees with Monte Carlo to
`3.5 × 10⁻³` or better. The fold fixes the sector only at `θ = 180°`; otherwise it sends it to its
antipode, the overlap with which is `max(0, −cos θ)` of the ball (`0.50113` measured at `θ = 120°`
against `0.5`).

The observer table is that formula at three apertures: `180°` at the centre, `90°` on the surface,
`arcsin(r/d)` outside. Inverting the paper's `5.060%` gives `d = 2.281 r`, and that one ratio
reproduces `1.216%` and `0.301%` at `k = 0.5, 0.25`. A cone's fold group is the planes through its
axis (residual `0.0`), not the point reflection; a turn about that axis is the *identity* on the
body, so the twist is exact `0.0%` at every angle for a cone as for a sphere — only the cube's
finite symmetry shows it (`12.3%` at `45°`). Collapsing the family leaves the aperture intact as a
limit of directions (`60.0000°` at `k = 1`, `10⁻³`, `10⁻⁶` alike while the range falls six orders),
and the cap alone yields `R = √(A_cap/Ω)`, `θ = 2 arcsin √(Ω/4π)` to `10⁻¹⁵`.

## Structure

0. Summary — the one determinant
1. The scale factor and the datum — area and height cannot share a law
2. Two regimes — sphere (interior apex) and cone (boundary apex)
3. The twist — `J² = −I`, and `U(1)/Sym(B)` as the observable quotient
4. The fold, completed — two folds at `α` give a rotation by `2α`; `(σ₂σ₁)⁴ = I`
5. The horizon — two laws: the homothetic family (`M ∝ k`) and the fixed-mass collapse
6. Zero as the point — rank drops from `n` to 0 in one step
7. What an observer can see — dimension fixes the observable
8. Devices — one bench-top instance per step
9. The one sentence

## Related repository

The executable counterpart of the descent in `Fold/Basic.lean` lives in a
separate repository. `model/fold.py` implements the Joukowski quotient
`q(x) = x + 1/x` and `fold_preimages`; `model/fold_corpus.py` makes the
homothety, fold, cap/puncture ledger, solid angle, and closure checks runnable.
The mapping, including the numerical audit of the theta and calendar notes, is
in [FOLD_CORPUS.md](https://github.com/Puronbo/Universal-Theory-Informata/blob/main/FOLD_CORPUS.md).

## Related record

[Informational Foundations of Physics](https://doi.org/10.5281/zenodo.24902804) is a separate preprint
by Yaoharee Lahtee (v3.8.1, 6 December 2026, CC-BY-4.0). It is not a publication of the Fold, and no
claim here depends on it. It is cited because it keeps the same kind of ledger: its finite checks are
labelled as finite diagnostics, its frozen failures are kept, and its release notes say what is not
claimed. Its objects are not the Fold's - the record's carrier is a finite graph with a retained
register and an append-only Tape, while the Fold's is a Euclidean scale family - so the shared words
*record*, *observer*, and *zero* name different structures. `the-fold-void.md` maps the overlap and
names what would have to exist for it to be more than a shared discipline. `tools/zenodo_record.py`
holds the record's identity (DOI, version, date, licence, file hashes) and checks that this README and
the void note cite it; `--fetch` compares the manifest with the live Zenodo API.

## What the Fold is for

The corpus says what it is not — not a proof engine, not a constitutive theory, not a computational
model — but not what it is for. It is for this:

> The Fold is a vocabulary for placing a zero, a crease, a scale, and an observer in one diagram, and
> for saying which of those statements are exact and which are only shaped alike. It is a map of where
> the walls are, not a key through them.

Everything else is an entry in that map. The determinant gives the exponents, the fold gives the
split, the twist gives the period, the closure gives the pattern, the horizon gives the edge, and the
observer gives the reading. The four zones are the map's legend.
