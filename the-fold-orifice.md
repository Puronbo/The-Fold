# Black holes as imaginary orifices

## The claim

A black hole is sometimes called an *imaginary orifice*. The phrase joins two claims. One is the
Euclidean continuation: continuing `t → −iτ` near a static horizon turns the metric into a cone, and
the cone's opening fixes the temperature. The other is a picture: the continued geometry seems to end
at a puncture, a mouth into nothing. The first is the continued section's own geometry. The second is a
reading of a drawing that keeps only two of the four dimensions.

The distinction matters because the Lorentzian horizon has no edge. An infalling observer crosses it
without meeting a surface, and the proper distance to it is finite. The "orifice" belongs to the
`(ρ, τ)` factor of the Euclidean metric, where the origin of a disk is an interior point. In four
dimensions that point is not a hole; it is the horizon's two-sphere, carrying the horizon's area.

## The Euclidean cone

For the static spherical metric

```
ds² = −f c² dt² + f^{-1} dr² + r² dΩ²,   f = 1 − r_s/r,
```

continue `t → −iτ`:

```
ds²_E = f c² dτ² + f^{-1} dr² + r² dΩ².
```

Near `r = r_s`, write `f ≈ (r − r_s)/r_s` and set `ρ = 2√(r_s (r − r_s))`. Then

```
ds²_E ≈ dρ² + (κ ρ/c)² dτ² + r_s² dΩ²,
```

with `κ = c²/(2r_s) = c⁴/(4GM)`. The `(ρ, τ)` part is a disk only when `τ` is periodic. At radius
`ρ` the circle has circumference `κρ Δτ/c`; the ratio to the radius is `κ Δτ/c`. Regularity at the
origin requires the ratio to be `2π`, so

```
Δτ = 2πc/κ.
```

Any other period leaves a cone with deficit `2π − κ Δτ/c`; at `c = 1` that is `2π − κ Δτ`, and the
deficit is a conical singularity at the origin. The period that removes it is the inverse temperature:

```
T = ħ/(k_B Δτ) = ħκ/(2π c k_B).
```

The `2π` is the same turn that closes a full rotation. It is the crease's closure applied to a circle
of Euclidean time, with a different object on each side: a planar reflection on one, a compactified
direction on the other.

## The two-sphere at the tip

The metric above keeps the `r_s² dΩ²` term at `ρ = 0`. The Euclidean manifold is therefore
`D² × S²`, and the origin of the disk is `{0} × S²`: a two-sphere of area `4πr_s²`, which is the
horizon's area. The tip is an interior surface, not a boundary. A small circle around it shrinks to a
point in the `(ρ, τ)` factor while the `S²` factor does not shrink at all.

That is the precise sense in which the Euclidean section has an "orifice" and does not have a hole.
The puncture is codimension two in four dimensions. The Lorentzian horizon is codimension one: a null
hypersurface whose normal is null.

## The Lorentzian horizon

At `r = r_s`, `f = 0`, so the normal `n = df = f'(r_s) dr` has

```
g(n, n) = f (f')² = 0.
```

The surface is null, not timelike. Its cross-section is the same `S²` of area `4πr_s²`, and the
proper radial distance from just outside to the horizon is finite:

```
∫_{r_s}^{r_s+ε} dr/√f ≈ 2√(r_s ε) → 0.
```

In Kruskal coordinates the horizon is `U = 0` or `V = 0`, and the bifurcation surface is `U = V = 0`,
again the two-sphere. The Killing time diverges logarithmically,

```
r_* = r + r_s ln(r/r_s − 1) → −∞,
```

while the affine parameter stays finite. The horizon is a clock face with no rim.

## What the word carries

| reading | zone |
|---|---|
| Euclidean cone with period `2πc/κ` | exact: the continued section's geometry |
| tip as the horizon's `S²` | exact: the fixed set of `∂_τ` |
| Lorentzian horizon as a material opening | false friend: a null surface has no edge |
| throat or singularity as "the orifice" | false friend: different object, different topology |
| "imaginary" as unreal | false friend: it names a continuation |
| the `2π` as the crease's closure | rhyme: same period, different object |

The table separates the continued section from the picture drawn of it. The cone, the period, and the
tip are properties of the Euclidean metric. The mouth is a property of the two-dimensional sketch. A
throat and a singularity are other objects again: the throat is a minimal surface in an extended
geometry, and the singularity is where the curvature grows without bound.

## Adjacent research

The Euclidean period is Gibbons and Hawking's; the path integral is Hartle and Hawking's; the
temperature is Hawking's. The cone and its regularity condition are older than the black-hole reading
and belong to Euclidean field theory. This note borrows the arithmetic and the two-sphere at the tip.
It does not derive the radiation.

| topic | reference | link |
|---|---|---|
| Euclidean horizon | Gibbons & Hawking, *Cosmological event horizons, thermodynamics, and particle creation*, Phys. Rev. D 15 (1977) 2738 | [DOI](https://doi.org/10.1103/PhysRevD.15.2738) |
| path integral | Hartle & Hawking, *Path-integral derivation of black-hole radiance*, Phys. Rev. D 13 (1976) 2188 | [DOI](https://doi.org/10.1103/PhysRevD.13.2188) |
| temperature | Hawking, *Particle creation by black holes*, Commun. Math. Phys. 43 (1975) 199–220 | [DOI](https://doi.org/10.1007/BF02345020) |
| Unruh effect | Unruh, *Notes on black-hole evaporation*, Phys. Rev. D 14 (1976) 870 | [DOI](https://doi.org/10.1103/PhysRevD.14.870) |
| maximal extension | Kruskal, *Maximal extension of Schwarzschild metric*, Phys. Rev. 119 (1960) 1743 | [DOI](https://doi.org/10.1103/PhysRev.119.1743) |

## Checks

| check | value |
|---|---|
| `κ Δτ/c` at `Δτ = 2πc/κ` | `2π` |
| deficit at `Δτ = (1+ε) 2πc/κ` | `−2πε` |
| Sun `r_s = 2GM/c²` | `2.953e3 m` |
| Sun `κ = c⁴/(4GM)` | `1.522e13 m/s²` |
| Sun period `2πc/κ` | `1.238e−4 s` |
| Sun `T = ħκ/(2πck_B)` | `6.170e−8 K` |
| Earth `r_s`, `κ`, period, `T` | `8.870e−3 m`, `5.066e18 m/s²`, `3.718e−10 s`, `2.054e−2 K` |
| 70 kg `r_s`, `κ`, period, `T` | `1.040e−25 m`, `4.322e41 m/s²`, `4.358e−33 s`, `1.753e21 K` |
| `T·M`, all three | `1.2269e23 K·kg` |
| Euclidean tip at `ρ = 0` | `S²`, area `4πr_s²` |
| tip area / horizon area | `1` |
| `T S/(M c²)` | `1/2` |
| null normal `g(n,n)` at `r_s` | `0` |
| tortoise `r_*` at `r_s + δ` | `→ −∞` |
| proper distance to `r_s` | `→ 0` |

The three body rows are the clock note's numbers. The new checks are the cone ratio, the deficit, the
tip's area, and the null normal. The tortoise and the proper distance are the two halves of the
horizon's lack of a rim: the Killing time runs away while the affine distance closes.

`tools/orifice_cone.py` rebuilds the finite parts: the cone's circumference ratio and deficit, the
three bodies' radii, surface gravities, periods, and temperatures, the constant product `T·M`, the
tip's `S²` and its area, the null normal, the tortoise, the proper distance, and the Kruskal product. It
also checks the fifteen rows of the table. The falsifier is a cone ratio other than `2π`, a nonzero
deficit at `2πc/κ`, a tip that is a point rather than `S²`, a tip area other than the horizon area, a
null normal with nonzero norm, a proper distance that does not vanish, or a temperature that does not
satisfy `T = ħ/(k_B Δτ)`.

## What this does and does not say

- It **does** read the Euclidean section as a cone and fixes the period `2πc/κ`.
- It **does** identify the tip with the horizon's `S²` and show the tip area equals the horizon area.
- It **does** show the Lorentzian horizon is null and has finite proper distance.
- It **does** show `T ∝ 1/M` and hence `T ∝ 1/k` in the homothetic family.
- It **does not** claim the horizon is a material opening or a throat.
- It **does not** derive the `1/8π` coefficient or the radiation; the Fold supplies the `2π`.
- It **does not** treat rotating or charged horizons; those add `ΩJ` and `ΦQ`.
- It **does not** claim "imaginary" means unreal; it names the continuation.

## The one sentence

**The Euclidean horizon is a cone whose period `2πc/κ` fixes `T = ħκ/(2πck_B)`, and its tip is the
horizon's `S²`, not a mouth; the Lorentzian horizon has no edge, and the Fold supplies the `2π`, not
the coefficient.**

## Files

`the-fold-orifice.md` (this note). The clock and the temperature law are in `the-fold-clock.md`; the
area and its measure are in `the-fold-area.md`; the horizon laws are in `the-fold-horizon.md`; the
accelerated observer's version is in `the-fold-unruh.md`; the causal window is in
`the-fold-sampling.md`; the null signature is in `the-fold-signature.md`; the open-problem boundaries
are in `the-fold-problems.md`; the lookup is `the-fold-key.md`.
