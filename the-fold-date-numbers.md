# The date numbers

## The question

One date has four usual spellings, and each spelling is an integer:

```
10/26/2000   10262000
26/10/2000   26102000
2000-10-26   20001026
2000/26/10   20002610
```

Two number-theoretic facts hold across these four labels. All of them are `56` modulo `99`, and their
divisor counts are `80, 80, 8, 8`. The first fact is structural: it follows from the lengths of the
blocks. The second is not: it follows from where the trailing zeros fall. **The residue is a function
of the date; the divisor count is a function of the numeral.** That split is the finding.

## The four labels

| label | format | factorization | `τ` | even digit sum | odd digit sum | `mod 99` |
|---|---|---|---|---|---|---|
| 10262000 | 10/26/2000 | `2⁴ · 5³ · 7 · 733` | 80 | 6 | 5 | 56 |
| 26102000 | 26/10/2000 | `2⁴ · 5³ · 31 · 421` | 80 | 6 | 5 | 56 |
| 20001026 | 2000-10-26 | `2 · 383 · 26111` | 8 | 6 | 5 | 56 |
| 20002610 | 2000/26/10 | `2 · 5 · 2000261` | 8 | 6 | 5 | 56 |
| 10262 | 10/26/2 | `2 · 7 · 733` | 8 | — | — | 65 |
| 26102 | 26/10/2 | `2 · 31 · 421` | 8 | — | — | 65 |

The five-digit rows are the prefixes that the two year-last labels append `000` to. The factorizations
and counts are reproduced by `tools/date_numbers.py`; the concrete residues are in
`Fold/Arithmetic.lean`.

## Why `99`

Because `10² = 100 ≡ 1 (mod 99)`, the powers of ten alternate:

```
10⁰ ≡ 1,  10¹ ≡ 10,  10² ≡ 1,  10³ ≡ 10,  ...
```

So an eight-digit label `n = Σ dᵢ 10ⁱ` satisfies

```
n ≡ E + 10·O  (mod 99),      E = Σ_{i even} dᵢ,   O = Σ_{i odd} dᵢ.
```

For all four labels `E = 6` and `O = 5`, hence `6 + 50 = 56`. The split is structural: the nonzero
digits are `1, 2, 2, 6`, and in the blocks `10`, `26`, `2000` the `6` always sits in an even position
while `1, 2, 2` sit in odd positions. The zeros do not matter.

The reason the positions are stable is the block lengths:

> **Block lemma.** If a decimal number is a concatenation of blocks of even length, permuting the
> blocks preserves its residue modulo `99`.

Concatenating an even-length block shifts the digits already written by an even number of places, and
`10^{2m} ≡ 1`. So each digit keeps the parity of its position, and `E`, `O` are unchanged. All six
permutations of `10 | 26 | 2000` give `56`; the four formats use four of them.

The lemma is about blocks, not digits. Swap two digits inside a block and the residue moves:

```
10262000 ≡ 56      10622000 ≡ 92      01262000 ≡ 47
```

The hypothesis is also real. With two-digit days and months and a four-digit year, every block has even
length. Drop the padding and the parity can move: 2 January 2000 reads `02012000 ≡ 23` and
`20000201 ≡ 23` when padded, but `1202000 ≡ 41` and `2000012 ≡ 14` when not.

## Why `80` and `8`

The divisor count is multiplicative over prime powers: `τ(∏ p^e) = ∏ (e+1)`.

- `10262000 = 10262 · 1000 = (2 · 7 · 733) · (2³ · 5³)`. The exponents are `4, 3, 1, 1`, so
  `τ = 5 · 4 · 2 · 2 = 80`.
- `26102000 = (2 · 31 · 421) · (2³ · 5³)`, the same exponents, so `τ = 80`.
- `20001026 = 2 · 383 · 26111`, three distinct primes, so `τ = 2³ = 8`.
- `20002610 = 2 · 5 · 2000261`, three distinct primes, so `τ = 8`.

The two year-last labels end in `000`, so `1000 = 2³ · 5³` divides them and contributes the factor
`5 · 4 = 20` instead of `2 · 1 = 2`: a net factor `10`. In general, if `m = 2^a 5^b q` with
`gcd(q, 10) = 1`, then

```
τ(1000·m) = (a+4)(b+4)·τ(q).
```

For `m = 10262` and `m = 26102`, `a = 1`, `b = 0`, `τ(q) = 4`, so `τ(1000m) = 5 · 4 · 4 = 80`. The
`80 = 8 · 10` is therefore exact but local: the multiplier is `10` only because the prefix carries
exactly one factor of `2` and no factor of `5`.

The year-first labels have no trailing zeros. Their `2000` is internal, and the digits that follow kill
the factor `5³`; `20001026` is twice an odd number and ends in `26`, while `20002610` ends in `10` and
keeps a single `5`. Both are squarefree with three prime factors, so both have `8` divisors — for
different reasons.

## What can be used

The residue is not merely invariant. It is a checksum with a precise detection profile.

Write the eight-digit label from the right, `n = Σ dᵢ 10ⁱ`, and put

```
c(n) = E + 10·O  (mod 99),     E = Σ_{i even} dᵢ,   O = Σ_{i odd} dᵢ.
```

By the block lemma, `c` is unchanged when even-length blocks are permuted, so it survives every
change of date format. It also detects errors:

- **Single-digit error.** Changing `dᵢ` by `δ ∈ {1, …, 9}` changes `n` by `δ·10ⁱ`. Since
  `gcd(10, 99) = 1`, `99 ∣ δ·10ⁱ` only if `99 ∣ δ`, impossible for a nonzero digit change. So `c`
  moves.
- **Transposition.** Swapping digits `a, b` at positions `i < j`, distance `d = j − i`, changes `n` by
  `(a − b)·10ⁱ·(10^d − 1)`. If `d` is even then `10^d ≡ 1`, so the change is `0 mod 99` and the swap
  is invisible. If `d` is odd, write `10^d − 1 = 9·R_d` with `R_d = 1 + 10 + … + 10^{d−1}`; modulo
  `11` the sum alternates, and `R_d ≡ 1`. So `99` divides the change only if `11 ∣ (a − b)`, which
  distinct decimal digits cannot satisfy. The swap is detected.

So `c` catches every single-digit mistake and every transposition between positions of opposite
parity, and it is blind to every same-parity transposition. That is what it reads: a linear
combination of the two parity sums, not the order inside either class.

The usable form is therefore: store `c` once, reformat the label freely by even-length blocks, and the
checksum still verifies. It catches a mistyped digit and any opposite-parity transposition; it does
not catch `10262000 → 10202600`, which swaps two same-parity digits and is still `56`. Nor can it
resolve the convention: `10/26/2000` and `26/10/2000` have the same `c` by design. It verifies the
date's digits, not the spelling.

That is what the number theory gives: a format-independent checksum on a fixed-width decimal label.
The divisor count gives no such thing.

The tool runs the check on any label:

```
python tools/date_numbers.py 10262000 56     # E = 6, O = 5, c = 56, ok
python tools/date_numbers.py 10262000 92     # mismatch: computed 56
```

It reads the digits and takes the width from the label, so the padding has to be fixed before the
checksum is stored — the unpadded `1202000` is `41`, not `56`.

For this label the four claims of the paragraph above are also compiled: `date_checksum_agrees`,
`date_checksum_single_digit`, `date_checksum_odd_transposition`, and
`date_checksum_even_transposition` in `Fold/Arithmetic.lean`.

## What cannot be used

The divisor count is not an invariant. The four labels denote the same date, and

```
10262000  τ = 80       20001026  τ = 8
```

So "the date determines its divisor count" is false. `τ` reads the factorization, which the format
changes by moving zeros. The residue, by contrast, is date-level; the divisor count is numeral-level.
This is not a defect of the date. It is what the two functions read.

The calendar's own exact content is elsewhere: the closure is the least common multiple
(`146097 = 3³ · 7 · 773` days, and `7 ∣ 146097`), and the leap rule is the fold. Nothing in that
structure is counted by `τ`. The divisor lattice of a label is not the arithmetic of the calendar;
the chart note is `the-fold-chart.md`.

## The zones

| claim | zone | what it rests on |
|---|---|---|
| the four labels are all `56 mod 99`, with `E = 6` and `O = 5` | exact | `10² ≡ 1 (mod 99)` and the digit split |
| permuting even-length decimal blocks preserves the residue modulo `99` | exact | each block shifts the existing digits by an even number of places |
| `τ(10262000) = τ(26102000) = 80` and `τ(20001026) = τ(20002610) = 8` | exact | the factorizations and `τ(∏p^e) = ∏(e+1)` |
| any permutation of the digits preserves the residue | false friend | `10622000 ≡ 92` and `01262000 ≡ 47` |
| the date determines its divisor count | false friend | the same date is `80` in one format and `8` in another |
| the divisor count measures the date | rhyme | `τ` tracks trailing zeros, and the calendar has no such count; this is not a derivation |
| the date's integer is the calendar | false friend | the calendar is a quotient of periods with a closure; the integer is a decimal label |

## What is missing

**A formal block lemma.** `Fold/Arithmetic.lean` now carries the checksum as a function of a digit
list, proves that the four formats share it (`date_checksum_agrees`), and closes the detection profile
on this label: every single-digit change moves it, every opposite-parity transposition moves it, every
same-parity transposition does not. What is not in Lean is the general statement — arbitrary block
lengths, arbitrary labels. That needs a formalization of decimal blocks and their positions, and the
prose proof above is two lines while the library has the instances.

**A calendar meaning for `τ`.** None is claimed. The divisor count is a property of the numeral and
changes under a change of notation that preserves the date, so it cannot be an invariant of the
calendar.

**A reason for base ten.** The modulus is `99 = 10² − 1`, which is an accident of ten fingers. In base
`b` the same argument gives invariance modulo `b² − 1` for even-length blocks. The exact object is the
pair (label, base); the date supplies the label, and the culture supplies the base.

## The finding in one sentence

**The date is invariant under format, and so is its residue modulo `99` when every block has even
length, because `10² ≡ 1`; its divisor count is not, because `τ` reads the numeral's factorization and
the same date is `80` when the year is last and `8` when it is first.**
