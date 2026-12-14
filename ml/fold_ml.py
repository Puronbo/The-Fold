"""The Fold in machine learning.

The Fold's exact core is one operation: an involution `sigma` with
`sigma(sigma x) = x`, its fixed set (the crease), and the average over an
orbit.  Written as an operator on scores, that average is the Reynolds
projection

    P = (1 + sigma) / 2,      P^2 = P,      P o sigma = P.

This module carries three things into machine learning and keeps them
apart, which is the corpus's whole discipline:

1. the arithmetic is exact (`fractions.Fraction`), so "exact" means
   `==` and never a tolerance;
2. every claim carries a zone (exact / reformulation / rhyme / false
   friend) in a ledger that refuses an `exact` claim with no check;
3. the one false friend in this field is named: averaging scores is a
   projection, averaging *correctness* is not.  Error is linear in the
   scores, accuracy is a sign count, and a mean of accuracies is not the
   accuracy of the mean.

Run `python3 -m ml.fold_ml` for the report.

Standard library only, like the rest of the corpus.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Callable, Iterable, Sequence

ZONES = ("exact", "reformulation", "rhyme", "false friend")

__all__ = [
    "ZONES",
    "Claim",
    "Ledger",
    "ZoneError",
    "Permutation",
    "identity",
    "compose",
    "is_involution",
    "apply",
    "reynolds",
    "group_average",
    "fixed_set",
    "solve_exact",
    "fit_linear",
    "augment",
    "fit_group_invariant",
    "sign",
    "accuracy",
    "run_experiment",
    "FIELD_MAP",
]


# ------------------------------------------------------------------ ledger


class ZoneError(ValueError):
    """A claim broke the zone discipline."""


@dataclass(frozen=True)
class Claim:
    """One statement, its zone, and the evidence for it.

    `check` is a zero-argument callable that re-derives the claim.  An
    `exact` claim must have one and it must return True.  A `rhyme` or a
    `false friend` must not claim a proof.
    """

    name: str
    zone: str
    statement: str
    evidence: str
    check: Callable[[], bool] | None = None

    def __post_init__(self) -> None:
        if self.zone not in ZONES:
            raise ZoneError(f"{self.name}: unknown zone {self.zone!r}")
        if self.zone == "exact":
            if self.check is None:
                raise ZoneError(
                    f"{self.name}: an exact claim needs a check that re-derives it"
                )
            if not self.check():
                raise ZoneError(f"{self.name}: the check for an exact claim failed")
        if self.zone in ("rhyme", "false friend"):
            lowered = self.statement.lower()
            for word in ("proved", "proves", "q.e.d.", "therefore true"):
                if word in lowered:
                    raise ZoneError(
                        f"{self.name}: a {self.zone} must not carry a proof claim"
                    )


@dataclass
class Ledger:
    """A list of claims that refuses to be silent about a zone."""

    claims: list[Claim] = field(default_factory=list)

    def add(self, claim: Claim) -> Claim:
        self.claims.append(claim)
        return claim

    def by_zone(self) -> dict[str, int]:
        counts = {zone: 0 for zone in ZONES}
        for claim in self.claims:
            counts[claim.zone] += 1
        return counts


# ------------------------------------------------------------- permutations

Permutation = tuple[int, ...]


def identity(n: int) -> Permutation:
    return tuple(range(n))


def compose(left: Permutation, right: Permutation) -> Permutation:
    """`left` after `right`."""
    if len(left) != len(right):
        raise ValueError("permutations must have the same size")
    return tuple(left[right[i]] for i in range(len(left)))


def is_involution(sigma: Permutation) -> bool:
    return compose(sigma, sigma) == identity(len(sigma))


def apply(values: Sequence[Fraction], sigma: Permutation) -> list[Fraction]:
    if len(values) != len(sigma):
        raise ValueError("values and permutation must have the same size")
    return [values[sigma[i]] for i in range(len(values))]


# --------------------------------------------------------------- averaging


def reynolds(values: Sequence[Fraction], sigma: Permutation) -> list[Fraction]:
    """`P = (1 + sigma) / 2` on a finite index set.

    The result is exact for rational input.  `sigma` must be an
    involution; a map that is not one has no crease to project onto.
    """
    if not is_involution(sigma):
        raise ValueError("sigma must be an involution")
    moved = apply(values, sigma)
    return [(a + b) / 2 for a, b in zip(values, moved)]


def group_average(values: Sequence[Fraction], group: Iterable[Permutation]) -> list[Fraction]:
    """The average over a finite group of permutations.

    For a group of order `g` this is `R = (1/g) sum_g g`, and it is a
    projection for exactly the same reason as the two-element case.
    """
    elements = list(group)
    if not elements:
        raise ValueError("the group must be non-empty")
    size = len(values)
    totals = [Fraction(0) for _ in range(size)]
    for sigma in elements:
        if len(sigma) != size:
            raise ValueError("every permutation must have the same size")
        for i, value in enumerate(apply(values, sigma)):
            totals[i] += value
    weight = Fraction(1, len(elements))
    return [total * weight for total in totals]


def fixed_set(sigma: Permutation) -> tuple[int, ...]:
    """The crease: the indices the fold leaves in place."""
    return tuple(i for i in range(len(sigma)) if sigma[i] == i)


# ---------------------------------------------------------------- algebra


def solve_exact(matrix: Sequence[Sequence[Fraction]], rhs: Sequence[Fraction]) -> list[Fraction]:
    """Gaussian elimination over the rationals.  Raises on a singular system."""
    n = len(matrix)
    if n == 0 or len(rhs) != n or any(len(row) != n for row in matrix):
        raise ValueError("expected a square system")
    rows = [[Fraction(value) for value in row] + [Fraction(rhs[i])] for i, row in enumerate(matrix)]
    for column in range(n):
        pivot = next((r for r in range(column, n) if rows[r][column] != 0), None)
        if pivot is None:
            raise ValueError("singular system")
        rows[column], rows[pivot] = rows[pivot], rows[column]
        scale = rows[column][column]
        rows[column] = [value / scale for value in rows[column]]
        for r in range(n):
            if r == column:
                continue
            factor = rows[r][column]
            if factor:
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[column])]
    return [rows[i][n] for i in range(n)]


def fit_linear(
    points: Sequence[Sequence[Fraction]], labels: Sequence[Fraction]
) -> tuple[Fraction, ...]:
    """Exact least squares on the affine features `(1, x_0, x_1, ...)`.

    Returns the weight vector including the bias as its first entry.
    """
    if len(points) != len(labels):
        raise ValueError("one label per point")
    features = [[Fraction(1), *[Fraction(v) for v in point]] for point in points]
    width = len(features[0])
    gram = [[Fraction(0) for _ in range(width)] for _ in range(width)]
    target = [Fraction(0) for _ in range(width)]
    for row, label in zip(features, labels):
        for i in range(width):
            target[i] += row[i] * label
            for j in range(width):
                gram[i][j] += row[i] * row[j]
    return tuple(solve_exact(gram, target))


def augment(
    points: Sequence[Sequence[Fraction]],
    labels: Sequence[Fraction],
    group: Iterable[Permutation],
) -> tuple[list[tuple[Fraction, ...]], list[Fraction]]:
    """Expand a sample to its orbit under a group of coordinate permutations."""
    elements = list(group)
    if not elements:
        raise ValueError("the group must be non-empty")
    width = len(points[0])
    if any(len(sigma) != width for sigma in elements):
        raise ValueError("a permutation must act on the feature list")
    out_points: list[tuple[Fraction, ...]] = []
    out_labels: list[Fraction] = []
    for sigma in elements:
        for point, label in zip(points, labels):
            out_points.append(tuple(Fraction(point[sigma[i]]) for i in range(width)))
            out_labels.append(Fraction(label))
    return out_points, out_labels


def fit_group_invariant(
    points: Sequence[Sequence[Fraction]],
    labels: Sequence[Fraction],
    group: Iterable[Permutation],
) -> tuple[Fraction, ...]:
    """Fit on the orbit-expanded sample.

    For a group of coordinate permutations the normal equations commute
    with the group, so the fitted weights lie in the fixed space of that
    action.  This is the second way to invariance, and it is not the same
    operation as averaging the fitted model: one projects the data, the
    other projects the answer.
    """
    expanded_points, expanded_labels = augment(points, labels, group)
    return fit_linear(expanded_points, expanded_labels)


def sign(value: Fraction) -> int:
    if value > 0:
        return 1
    if value < 0:
        return -1
    return 0


def accuracy(predicted: Sequence[int], labels: Sequence[int]) -> Fraction:
    """A count, so it is exact, not approximate."""
    if len(predicted) != len(labels) or not labels:
        raise ValueError("one prediction per label, and at least one label")
    hits = sum(1 for p, t in zip(predicted, labels) if p == t)
    return Fraction(hits, len(labels))


# ------------------------------------------------------------ the experiment


def _score(weights: Sequence[Fraction], point: Sequence[Fraction]) -> Fraction:
    total = weights[0]
    for weight, value in zip(weights[1:], point):
        total += weight * value
    return total


def run_experiment() -> dict[str, object]:
    """Train one linear classifier, then fold-average it and measure.

    The symmetry is the swap of the two coordinates, and the label rule
    `sign(x_0 + x_1)` is invariant under it, so the symmetry preserves
    the label.  The trained weights are not symmetric, because the
    training sample is finite; that gap is what the average removes.
    """
    swap = (1, 0, 3, 2, 5, 4, 7, 6)  # one pair of test points per entry
    train = [
        (Fraction(1), Fraction(1)),
        (Fraction(3), Fraction(1)),
        (Fraction(-2), Fraction(-1)),
        (Fraction(-1), Fraction(-3)),
    ]
    train_labels = [1, 1, -1, -1]
    test = [
        (Fraction(2), Fraction(1)),
        (Fraction(1), Fraction(2)),
        (Fraction(-1), Fraction(-2)),
        (Fraction(-2), Fraction(-1)),
        (Fraction(4), Fraction(-1)),
        (Fraction(-1), Fraction(4)),
        # The trained weights are not symmetric, so this pair is where the
        # plain model and the averaged model disagree.  With weights
        # (1/12, 5/18, 11/36), 36 times the plain score is `3 + 10x + 11y`,
        # which is -1 here and says -1; 36 times the averaged score is
        # `6 + 21(x + y)`, which is 27 here and says +1.  The label rule
        # `sign(x + y)` agrees with the average, on this sample.
        (Fraction(15), Fraction(-14)),
        (Fraction(-14), Fraction(15)),
    ]
    test_labels = [1, 1, -1, -1, 1, 1, 1, 1]

    weights = fit_linear(train, [Fraction(t) for t in train_labels])
    plain = [_score(weights, point) for point in test]
    # The swap acts on the test list as a permutation of indices.
    pooled = [(a + _score(weights, test[swap[i]])) / 2 for i, a in enumerate(plain)]
    # Invariance is a statement about the pooled score at x and at sigma x,
    # so both are computed and compared.  Nothing here is a tolerance.
    invariant = all(pooled[i] == pooled[swap[i]] for i in range(len(pooled)))

    # The second route: fit on the orbit-expanded sample.  The weights come
    # out fixed by the swap, and the score is then invariant with no
    # averaging at test time.
    group = (identity(2), (1, 0))
    augmented = fit_group_invariant(train, [Fraction(t) for t in train_labels], group)
    augmented_scores = [_score(augmented, point) for point in test]
    augmented_invariant = all(
        augmented_scores[i] == augmented_scores[swap[i]] for i in range(len(augmented_scores))
    )

    return {
        "weights": weights,
        "invariant": invariant,
        "pooled_scores": pooled,
        "accuracy_plain": accuracy([sign(v) or 1 for v in plain], test_labels),
        "accuracy_pooled": accuracy([sign(v) or 1 for v in pooled], test_labels),
        "weights_augmented": augmented,
        "augmented_invariant": augmented_invariant,
        "accuracy_augmented": accuracy(
            [sign(v) or 1 for v in augmented_scores], test_labels
        ),
    }


def accuracy_gap_counterexample() -> dict[str, object]:
    """Find a tiny case where the mean of accuracies is not the accuracy of the mean.

    This is the field's false friend.  Error is linear in the score;
    correctness is a sign count.  A mean of two accuracies is a number
    about two models, and the accuracy of the averaged score is a number
    about one model.  They differ whenever the two models are wrong on
    different points and right by different margins.
    """
    # The setting is the module's own: one model, a swap, and the pooled
    # score.  Two test points whose scores cancel make the pooled model
    # decide by its tie rule, while each member is right on one point.
    scores = [Fraction(3), Fraction(-3)]
    labels = [1, 1]
    swap = (1, 0)
    left = [sign(v) or 1 for v in scores]
    right = [sign(scores[swap[i]]) or 1 for i in range(len(scores))]
    mean_accuracy = (accuracy(left, labels) + accuracy(right, labels)) / 2
    pooled = [(scores[i] + scores[swap[i]]) / 2 for i in range(len(scores))]
    pooled_accuracy = accuracy([sign(v) or 1 for v in pooled], labels)
    if mean_accuracy == pooled_accuracy:
        raise AssertionError("the counterexample disappeared")
    return {
        "scores": scores,
        "labels": labels,
        "mean_of_accuracies": mean_accuracy,
        "accuracy_of_mean": pooled_accuracy,
        "pooled_scores": pooled,
        "note": (
            "the two members are right on one point each; the pooled score is "
            "zero on both, so the result depends on the tie rule"
        ),
    }


FIELD_MAP: tuple[tuple[str, str, str, str, str], ...] = (
    (
        "machine learning",
        "average the model over a label-preserving symmetry (test-time augmentation)",
        "the averaged predictor is invariant, exactly",
        "the invariance of the averaged accuracy",
        "exact for the predictor, false friend for the accuracy",
    ),
    (
        "machine learning",
        "ensemble by the mean of the members' scores",
        "the mean is a projection only when the members form a group orbit",
        "an arbitrary ensemble is a projection",
        "exact for an orbit, rhyme otherwise",
    ),
    (
        "statistics",
        "average a statistic over a group of relabellings",
        "the averaged estimator is equivariant and unbiased if each member is",
        "a variance reduction with no model",
        "reformulation",
    ),
    (
        "measurement",
        "two mirrored sensors, one reading each",
        "the fused reading is the crease projection of the pair",
        "the fused noise is the arithmetic mean's",
        "exact for the geometry, external for the noise",
    ),
    (
        "control",
        "symmetrise a controller over a reflection of the state",
        "the symmetrised loop commutes with the reflection, exactly",
        "the stability margin is preserved",
        "exact for the commutation, false friend for the margin",
    ),
    (
        "engineering",
        "scale a model by `k`",
        "`k`, `k^2`, `k^3` similitude",
        "a dynamic similitude",
        "exact for geometry; external for the physics",
    ),
)


def build_ledger(result: dict[str, object]) -> Ledger:
    """The claims of this module, each with its zone and its evidence."""
    ledger = Ledger()

    sigma = (1, 0)
    ledger.add(
        Claim(
            "reynolds_is_a_projection",
            "exact",
            "P = (1 + sigma)/2 with sigma^2 = id satisfies P^2 = P and P o sigma = P.",
            "Fraction arithmetic, two points, no tolerance",
            check=lambda: (
                reynolds(reynolds([Fraction(3), Fraction(5)], sigma), sigma)
                == reynolds([Fraction(3), Fraction(5)], sigma)
                and reynolds(apply([Fraction(3), Fraction(5)], sigma), sigma)
                == reynolds([Fraction(3), Fraction(5)], sigma)
            ),
        )
    )
    ledger.add(
        Claim(
            "crease_is_the_image",
            "exact",
            "For an involution, P x = x exactly when sigma x = x.",
            "checked on every rational point of a small grid",
            check=lambda: all(
                (reynolds([a, b], sigma) == [a, b]) == ([a, b] == apply([a, b], sigma))
                for a in (Fraction(-2), Fraction(0), Fraction(1))
                for b in (Fraction(-2), Fraction(0), Fraction(1))
            ),
        )
    )
    ledger.add(
        Claim(
            "fold_averaged_predictor_is_invariant",
            "exact",
            "If the swap preserves the label, then the averaged score is invariant under the swap.",
            f"run_experiment(): invariant = {result['invariant']} on exact rational scores",
            check=lambda: bool(result["invariant"]),
        )
    )
    ledger.add(
        Claim(
            "augmented_fit_is_group_invariant",
            "exact",
            "Fitting the orbit-expanded sample gives weights fixed by the group, so the score is invariant with no averaging at test time.",
            "the fitted weights are equal on the swapped coordinates, exactly",
            check=lambda: bool(
                result["weights_augmented"][1] == result["weights_augmented"][2]
                and result["augmented_invariant"]
            ),
        )
    )
    ledger.add(
        Claim(
            "mean_accuracy_is_not_accuracy_of_mean",
            "exact",
            "The mean of two accuracies and the accuracy of the averaged score are different objects.",
            "a three-point counterexample, exact",
            check=lambda: accuracy_gap_counterexample()["mean_of_accuracies"]
            != accuracy_gap_counterexample()["accuracy_of_mean"],
        )
    )
    ledger.add(
        Claim(
            "averaging_removes_error",
            "false friend",
            "The averaged predictor is not the better predictor: invariance is not accuracy.",
            "measured, not proved; see the numbers in ml/README.md",
        )
    )
    ledger.add(
        Claim(
            "augmentation_is_a_group",
            "reformulation",
            "A set of augmentations behaves like a projection only when it is closed under composition.",
            "the group-average code path; no claim that any given augmentation set is a group",
        )
    )
    return ledger


def main() -> int:
    result = run_experiment()
    ledger = build_ledger(result)

    print("fold in machine learning")
    print(f"  weights (bias first): {tuple(str(w) for w in result['weights'])}")
    print(f"  averaged scores invariant under the swap: {result['invariant']}")
    print(f"  accuracy, trained model:  {result['accuracy_plain']}")
    print(f"  accuracy, averaged model: {result['accuracy_pooled']}")
    print(f"  weights from the orbit-expanded sample: {tuple(str(w) for w in result['weights_augmented'])}")
    print(f"  those weights are fixed by the swap: {result['weights_augmented'][1] == result['weights_augmented'][2]}")
    print(f"  their score is invariant with no averaging: {result['augmented_invariant']}")
    print(f"  accuracy, augmented fit: {result['accuracy_augmented']}")
    gap = accuracy_gap_counterexample()
    print(f"  mean of accuracies {gap['mean_of_accuracies']} vs accuracy of mean {gap['accuracy_of_mean']}")
    print("  zones:", ledger.by_zone())
    print()
    print("other fields, with the zone of each row:")
    for field_name, operation, exact, not_exact, zone in FIELD_MAP:
        print(f"  {field_name}: {operation}")
        print(f"    exact:     {exact}")
        print(f"    not exact: {not_exact}")
        print(f"    zone:      {zone}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
