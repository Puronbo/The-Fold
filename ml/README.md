# The Fold in machine learning, and in four other fields

The corpus's transferable content is not the physics. It is one operation
plus one habit. The operation is the fold: an involution `sigma` with
`sigma(sigma x) = x`, its fixed set (the crease), and the average over an
orbit. The habit is the zone label: every statement says whether it is
exact, a reformulation, a rhyme, or a false friend.

This folder carries both into machine learning and four neighbouring
fields. The arithmetic is exact (`fractions.Fraction`), so "exact" means
`==` and never a tolerance. That is the same rule `fold_lint.py` enforces
on the corpus's own Python.

`ml/fold_ml.py` is the implementation. `tests/test_fold_ml.py` is the test
file. Nothing here needs a dependency.

## The exact part

Average a function over a two-element orbit and the result is the
Reynolds projection

```
P = (1 + sigma) / 2,      P o P = P,      P o sigma = P.
```

Three statements follow, and all three are exact for rational input:

| statement | why it is exact |
|---|---|
| `P` is a projection | `sigma^2 = id` gives `P^2 = (1 + 2 sigma + sigma^2)/4 = P` |
| the image of `P` is the crease | `P x = x` means `x = (x + sigma x)/2`, so `sigma x = x` |
| the averaged predictor is invariant | `P (sigma x) = P x`, term by term |

The same holds for a finite group: `R = (1/g) sum_g g` is a projection for
exactly the same reason. In machine learning this is test-time
augmentation with a mean over the augmentation group. It is called a
projection only when the augmentations really do form a group. A set that
is not closed under composition is not an orbit, and the average over it
is only an average. That is a reformulation, and the module says so.

## The measured experiment

One linear classifier, fitted by exact least squares on four points, then
averaged over the coordinate swap. The label rule `sign(x + y)` is
invariant under the swap, so the swap preserves the label.

```
weights (bias first): (1/12, 5/18, 11/36)
averaged scores invariant under the swap: True
accuracy, trained model:  7/8
accuracy, averaged model: 1
weights from the orbit-expanded sample: (13/179, 52/179, 52/179)
those weights are fixed by the swap: True
their score is invariant with no averaging: True
accuracy, augmented fit: 1
```

Read that table carefully. The invariance is a theorem about the
operator, and the test re-derives it. The two accuracies are
**measurements on one hand-made sample of eight points**. They are exact
rational numbers, because an accuracy is a count, but they are not a law.
On this sample the average removed one wrong prediction; on another sample
it can remove a right one. The module prints both numbers and claims
neither.

That distinction is the corpus's whole argument, applied to a field that
usually blurs it: *the predictor is invariant* is exact, *the average is
better* is measured.

## Two routes to the same invariance

The module has two, and they are not the same operation.

| route | operation | why it is exact |
|---|---|---|
| average the fitted model | project the answer: `P w` | `P` is a projection and it kills the antisymmetric part |
| fit the orbit-expanded sample | project the data: train on `{(g x, t)}` | the normal equations commute with a group of coordinate permutations, so the solution is fixed by the group |

The second route is what data augmentation does. The fitted weights come
out equal on the swapped coordinates (`52/179` twice, above), so the score
is invariant before any averaging at test time. A test re-derives both
statements with `==`.

What the two routes do *not* share is the accuracy. Averaging the model
and augmenting the sample give different weights, hence different numbers
on the sample, and neither is a law. The module reports each and claims
neither.

## The false friend in this field

The average of the scores is a projection. The average of the
**accuracies** is not a projection, and it is not the accuracy of the
average. The module's counterexample is two points with scores `+3` and
`-3` under the swap:

| quantity | value |
|---|---|
| accuracy of the model | 1/2 |
| accuracy of the swapped model | 1/2 |
| mean of those two accuracies | 1/2 |
| accuracy of the averaged score | 1 |

The last row is 1 only because a zero score falls to the tie rule. The
point is not which row wins. The point is that the four numbers come from
two different objects: a mean over models, and one model. A paper that
writes "averaging improved accuracy by x%" is reporting the fourth row as
if it were the third. `Claim` refuses to carry that sentence in the
`exact` zone, and the ledger's `false friend` entry names it.

## Other fields

Each row names the operation, what stays exact, what does not, and the
zone.

| field | operation | exact | not exact | zone |
|---|---|---|---|---|
| machine learning | average the model over a label-preserving symmetry | the averaged predictor is invariant | the averaged accuracy follows | exact for the predictor, false friend for the accuracy |
| machine learning | ensemble by the mean of the members' scores | the mean is a projection when the members are one group orbit | an arbitrary ensemble is a projection | exact for an orbit, rhyme otherwise |
| statistics | average a statistic over a group of relabellings | equivariance, and unbiasedness if each member has it | a variance reduction with no model | reformulation |
| measurement | fuse two mirrored sensors into one reading | the fused reading is the crease projection of the pair | the fused noise is the arithmetic mean's | exact for the geometry, external for the noise |
| control | symmetrise a controller over a state reflection | the symmetrised loop commutes with the reflection | the stability margin survives | exact for the commutation, false friend for the margin |
| engineering | scale a model by `k` | `k`, `k^2`, `k^3` similitude | a dynamic similitude | exact for geometry, external for the physics |

The statistics row is the one worth reading twice. An average over a group
of relabellings is a projection on the space of functions, and that part
is exact. A smaller variance is a statement about a model of the noise,
and that part is not in the fold. The two are easy to write as one
sentence, and that sentence is the false friend.

## What this does not claim

- No claim about neural networks as such. The experiment is a linear
  classifier with an exact fit, chosen because its numbers can be checked
  by hand.
- No claim about gradient training, generalisation, or scaling.
- No claim that a given augmentation set is a group. The code checks the
  two-element case and averages over an explicit group; it does not
  discover groups.
- No tolerance anywhere. If a statement needs a tolerance, it is not
  exact here, and the zone says so.
- The accuracy numbers are one sample. They are reported as measurements
  and are not a result about learning.

## Run it

```
python3 -m ml.fold_ml            # the report: numbers, zones, field map
python3 -m unittest tests.test_fold_ml   # 30 tests, exact assertions only
```
