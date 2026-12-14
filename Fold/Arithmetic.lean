/-
  Fold/Arithmetic.lean

  The exact arithmetic of the calendar and the date formats.

  Four spellings of the same day, all congruent to `56` modulo `99`,
  and a checksum `E + 10·O` that survives the change of format; the
  Gregorian cycle `146097 = 3³ · 7 · 773`; the Unix epoch as `1608`
  whole weeks; the weekday as a `ℤ/7` coordinate.  These are
  computations, not interpretations: `decide` closes each one.
-/
import Init

namespace Fold

/-- The four date formats agree modulo `99`. -/
theorem formats_mod_99 :
    (10262000 : Nat) % 99 = 56 ∧
    (26102000 : Nat) % 99 = 56 ∧
    (20001026 : Nat) % 99 = 56 ∧
    (20002610 : Nat) % 99 = 56 := by
  decide

/-- The four formats are pairwise distinct labels. -/
theorem formats_distinct :
    (10262000 : Nat) ≠ 26102000 ∧
    (10262000 : Nat) ≠ 20001026 ∧
    (10262000 : Nat) ≠ 20002610 ∧
    (26102000 : Nat) ≠ 20001026 ∧
    (26102000 : Nat) ≠ 20002610 ∧
    (20001026 : Nat) ≠ 20002610 := by
  decide

/-! ### The checksum

The residue modulo `99` is a usable checksum: it survives a change of
format, it catches a mistyped digit, and it catches a transposition
between positions of opposite parity.  The general statements are
proved in `the-fold-date-numbers.md`; here `decide` verifies them on
the label `10/26/2000`, whose block lengths are the format's. -/

/-- The even and odd digit sums, read from the right. -/
def digitSums (d : List Nat) : Nat × Nat :=
  (List.range d.length).foldl
    (fun acc i =>
      let v := d.getD (d.length - 1 - i) 0
      if i % 2 = 0 then (acc.1 + v, acc.2) else (acc.1, acc.2 + v))
    (0, 0)

/-- The checksum `E + 10 * O` modulo `99`. -/
def labelChecksum (d : List Nat) : Nat :=
  let s := digitSums d
  (s.1 + 10 * s.2) % 99

/-- Exchange two positions of a label. -/
def swapDigits (d : List Nat) (i j : Nat) : List Nat :=
  (d.set i (d.getD j 0)).set j (d.getD i 0)

/-- The eight digits of `10/26/2000`. -/
def dateDigits : List Nat := [1, 0, 2, 6, 2, 0, 0, 0]

/-- The four formats of the date share the checksum. -/
theorem date_checksum_agrees :
    labelChecksum [1, 0, 2, 6, 2, 0, 0, 0] = 56 ∧
    labelChecksum [2, 6, 1, 0, 2, 0, 0, 0] = 56 ∧
    labelChecksum [2, 0, 0, 0, 1, 0, 2, 6] = 56 ∧
    labelChecksum [2, 0, 0, 0, 2, 6, 1, 0] = 56 := by
  decide

/-- On this label, every single-digit change moves the checksum. -/
theorem date_checksum_single_digit (i : Fin 8) (v : Fin 10)
    (h : v.val ≠ dateDigits.getD i.val 0) :
    labelChecksum (dateDigits.set i.val v.val) ≠ 56 := by
  revert i v h
  decide

/-- On this label, a transposition between opposite-parity positions
moves the checksum. -/
theorem date_checksum_odd_transposition (i j : Fin 8)
    (hij : i.val < j.val) (hpar : (j.val - i.val) % 2 = 1)
    (hne : dateDigits.getD i.val 0 ≠ dateDigits.getD j.val 0) :
    labelChecksum (swapDigits dateDigits i.val j.val) ≠ 56 := by
  revert i j hij hpar hne
  decide

/-- On this label, a transposition between same-parity positions leaves
the checksum where it was. -/
theorem date_checksum_even_transposition (i j : Fin 8)
    (hij : i.val < j.val) (hpar : (j.val - i.val) % 2 = 0) :
    labelChecksum (swapDigits dateDigits i.val j.val) = 56 := by
  revert i j hij hpar
  decide

/-- The Gregorian cycle, exactly. -/
theorem gregorian_cycle : (146097 : Nat) = 27 * 7 * 773 := by
  decide

/-- The Unix epoch `972518400` is `1608` whole weeks. -/
theorem unix_weeks : (972518400 : Nat) = 1608 * 604800 := by
  decide

/-- `1608` weeks is `5` modulo `7`: the weekday is a residue, not an
absolute. -/
theorem unix_week_residue : (1608 : Nat) % 7 = 5 := by
  decide

/-- The Julian day number `2451844` is `3` modulo `7`. -/
theorem jdn_residue : (2451844 : Nat) % 7 = 3 := by
  decide

/-- The calendar check, in one statement. -/
theorem calendar_structure :
    (10262000 : Nat) % 99 = 56 ∧
    (26102000 : Nat) % 99 = 56 ∧
    (20001026 : Nat) % 99 = 56 ∧
    (20002610 : Nat) % 99 = 56 ∧
    (146097 : Nat) = 27 * 7 * 773 ∧
    (972518400 : Nat) = 1608 * 604800 :=
  ⟨formats_mod_99.1, formats_mod_99.2.1, formats_mod_99.2.2.1,
   formats_mod_99.2.2.2, gregorian_cycle, unix_weeks⟩

end Fold
