# The Fold: seams

A cover written before the pages is a promise the pages must keep; a cover written after them is a
summary they have already earned. A cover built patch by patch is neither. The unit of work is the pair
(patch, page) together with the sentence that joins it to the patch before. That sentence is the seam.

The corpus already builds this way. In an atlas a chart and its patch are made together, and the
transition maps are what let one chart be mistaken for another. The book is the descent datum: it exists
when the seams close, and it is an anthology when they do not.

## The seam sheet

Copy this for each patch:

```text
patch:        <note id: the file stem, e.g. the-fold-key>
page:         <what the page asserts, in one sentence>
zone:         exact | reformulation | rhyme | false friend | unlabelled
after:        <the patch this one attaches to, or none>
transition:   <the sentence the previous patch and this one both accept>
evidence:     <theorem | tool and test | measurement | none>
breaks-if:    <the counterexample that would split this patch, or OPEN: ...>
status:       frozen | hypothesis | open
```

- **patch** is the note that carries the page: use its file stem (`the-fold-key` for `the-fold-key.md`).
  One note is one patch.
- **page** is the local model: the one claim the reader is asked to accept there; the README description
  is its index entry.
- `zone` is one of the corpus's four labels. `unlabelled` is allowed only while the patch is `open` or
  `hypothesis`; a frozen patch needs one of the four. A seam may change the register, but it must say so.
- **after** is the patch this one attaches to; `none` roots the cover.
- **transition** is the contract. Write it before the page is frozen, and make it a sentence rather than
  a gesture: "the same `k`, read as height here and as area there."
- **evidence** is the check that can fail; `none` is allowed while the seam is `open` or `hypothesis`.
- **breaks-if** is the counterexample, named in advance. `OPEN:` means it has not been named.
- `status` is `frozen` (check and counterexample), `hypothesis` (seam stated, no check yet), or `open`
  (no seam yet), so the next patch knows its boundary.

## Rules

1. No page without a patch; a patch without a seam is open, and the ledger says so.
2. Write the seam before freezing the page. The seam is the contract, not the summary.
3. A seam that changes register without naming the change is a false friend: the change of register
   is the claim, and it is not named.
4. Freeze a patch only when its seam commutes with the earlier seams it touches. In a chain the
   overlap is empty, so the condition reduces to acyclicity, which the auditor tests. If two patches
   meet a third by different routes, the chain cannot record the second route: leave that route open
   until the ledger carries it, and do not call the agreement checked.
5. The root is a multiplier, not a surviving identity. A later patch is not the initial object at a
   later time; it is the initial object changed by the multiplication the seam names. Freeze the
   factor, not the persistence.
6. Assemble the cover from seams. Do not redraw it at the end.

## A worked seam

The formal core is the clearest example. Patch `the-fold-lean.md` (the page); its evidence is the Lean
core, `Fold/Doubling.lean` among it.

- transition: the `#check` inventory at the end of `Fold.lean`. It is executable: if a name or a
  statement changes, the build fails there before the prose can drift.
- evidence: `lake build`.
- breaks-if: a theorem stops elaborating, or the prose attributes to the page a statement the build does
  not contain.
- `zone`: the statements are `exact` against the Lean terms; the physical reading of the same statements
  is a `rhyme`, and the seam says which is which.

The inventory is the seam made into a test. That is the whole pattern: a transition a machine can check
is stronger than a transition that only reads well.

## Machine-readable handoff

`tools/seam_build.py` reads the ledger and writes the plan in reading order. Each work order carries
the page, the seam, the evidence, the counterexample, the acceptance list, and the `--record`
command. The order is the ledger's; it is not a claim that the whole chain closes. An `after` link is
a multiplication edge, not a timestamp: a later patch is a changed multiple of its parent, not the
same page surviving. `--next --offset N` lets several models take disjoint patches. Recording rewrites
one block, refuses a ledger that would not validate, and regenerates the cover and the plan. The
generated pair is checked, so the handoff cannot drift from the ledger.

## What it buys and what it costs

It buys locality. A counterexample splits one patch, and the atlas survives if the seams were explicit.
It buys an honest cover: no cover claim outruns its page. It buys a cheap audit: check the seams, not the
whole manuscript.

It costs the seam sentences, which are real work and cannot be reconstructed afterwards. It risks a
collage: patches that each hold but do not close into one thesis. The global thesis is still required;
the seam sheet is the descent datum, not the quotient. A pattern of patches with no closing seam is a
collection with a decorated cover.

## Relation to the corpus

The four zones are seam labels. The zone map is the claim ledger; `tools/seams.md` is the transition
ledger, rooted at `the-fold-initial`: the zero object is initial, the paper is its first reading, and
the signature branches from it. `tools/seam_audit.py` is the transition checker, where a chain's
cocycle condition reduces to acyclicity; `tools/seam_cover.md` is the assembled cover.
`check.py` runs the auditor, and `fold_lint.py` is the local consistency check inside a patch. The
book-as-atlas comparison is a `reformulation`: it changes the vocabulary and proves nothing. Identifying
the cover with the quotient is a `rhyme` unless the register is named, because a quotient class is not a
physical cover. The rule that matters is the corpus's own: a seam written as a proof is the error, and a
seam written as a place to look is the method.

`tools/seam_sheet.py` checks the note against the ledger it describes: the eight fields, the four labels
and three statuses, the Lean inventory, the single root and single component, every frozen entry's zone,
evidence, transition, and falsifier, every evidence path, and the generated cover's counts. It also checks
the worked example and the note's own entry. The falsifier is a seam block missing a field, a frozen entry
without evidence or a named counterexample, a second root or component, a cycle in `after`, a citation
that does not resolve, or a cover count that disagrees with the ledger.
