# ENE-931 — Composition, Identity, Inverse, and Opposition: Testing the Algebra Behind the 0–9 Structural Grammar

## 1. From a vocabulary to an algebra

ENE-929 recorded the proposed meanings of digits 0–9. ENE-930 separated structural objects, relations, and operations. This note asks whether the proposed operations can be given consistent algebraic laws.

The key distinction is between naming an operation and specifying its behavior. Calling 8 “adding” does not yet tell us whether it is arithmetic addition, graph composition, physical assembly, or another operation. Calling 9 “opposite” does not establish that it is an inverse.

We therefore introduce candidate laws and test them on concrete structures.

## 2. Composition as a partial or typed operation

Let \(\mathsf S\) be a class of structural objects. A composition operation may be:

\[
\oplus:\mathsf S\times\mathsf S\rightharpoonup\mathsf S.
\]

The partial arrow indicates that not every pair of structures can necessarily be composed. For example, two mechanical ports may require compatible geometry or physical variables before they can be connected.

Alternatively, a typed composition can be written:

\[
\oplus_{A,B}: \mathsf S_A\times\mathsf S_B\rightarrow\mathsf S_C.
\]

The output type C depends on the input types and construction rule.

This matters for the proposed 6 and 7:
- 6 may be a composition of a triangle structure and a line structure;
- 7 may be a composition of a triangle structure and a square-like structure.

The exact output depends on whether composition means attachment, union, product, overlay, or an ordered relation.

## 3. Candidate algebraic laws

For a composition operation \(\oplus\), test the following properties independently.

### Closure

\[
A,B\in\mathsf S\implies A\oplus B\in\mathsf S.
\]

If composition can produce an invalid or undefined structure, closure does not hold globally. A typed or partial operation may still be valid.

### Associativity

\[
(A\oplus B)\oplus C=A\oplus(B\oplus C).
\]

Associativity may hold for ordinary addition and some forms of union. It need not hold for physical assembly when the order of construction changes constraints, interfaces, or boundary conditions.

### Commutativity

\[
A\oplus B=B\oplus A.
\]

This may hold for set union, but not for ordered attachment or noncommuting transformations.

### Identity

An identity element E satisfies:

\[
A\oplus E=A,\qquad E\oplus A=A.
\]

The empty structure can serve as an identity for some union operations, but not automatically for every physical composition.

These laws must be tested rather than assumed from the digit label.

## 4. The meaning of zero

The proposal calls 0 “nothing.” There are several distinct mathematical realizations:

- Empty set \(\varnothing\): no elements.
- Zero vector \(0_V\): additive identity in a vector space.
- Zero scalar: numerical value with additive identity behavior.
- Null object or absent component: a modeling convention.
- Empty graph: a graph with no vertices, depending on convention.

These objects have different types and properties.

For set union:

\[
A\cup\varnothing=A.
\]

For vector addition:

\[
v+0_V=v.
\]

But the empty set is not a point, and it is not automatically the identity for every structural composition.

The hypothesis becomes stronger when it specifies which notion of “nothing” is intended for each operation.

## 5. The 5–6 inverse question

Suppose the structure represented by 6 is \(S_6\), and 5 represents an inverse-like structure \(I(S_6)\).

There are at least three candidate definitions.

### 5.1 Involution

\[
I(I(S))\simeq S.
\]

This describes reversal that undoes itself. Reflection is a familiar example: reflecting a geometric object twice across the same line returns the original object.

### 5.2 Inverse relative to composition

\[
S\oplus I(S)\simeq E.
\]

This requires a composition operation and an identity object E. Not every structural object has such an inverse.

### 5.3 Complement in a universe

\[
S\cup I_U(S)=U,\qquad S\cap I_U(S)=\varnothing.
\]

This requires a specified universe U. Complements depend on that universe and are not the same as algebraic inverses.

The three candidates can produce different answers for the same structure. The 5–6 relation remains open until one is selected or a different law is supplied.

## 6. The 8–9 opposition question

If 8 is addition and 9 is its opposite, a natural candidate is an inverse operation.

For a group-like structure:

\[
A\oplus A^{-1}=E.
\]

For vector forces:

\[
\mathbf F+(-\mathbf F)=\mathbf 0.
\]

But opposition may instead mean orientation reversal:

\[
R^{-1}=R^T
\]

for a rotation matrix R, or a reflection operator whose square is the identity.

In a physical system, opposing forces may cancel in the resultant while still producing internal stress, deformation, and energy dissipation. Therefore cancellation of an observable is not equivalent to disappearance of the interacting systems.

## 7. A concrete graph test

Represent a line as a graph with two vertices and one edge:

\[
L=K_2.
\]

Represent a triangle as:

\[
T=K_3.
\]

Represent a square cycle as:

\[
Q=C_4.
\]

Different composition rules produce different outcomes.

- Disjoint union \(T\sqcup L\) creates two disconnected components.
- Vertex identification can attach L to T at a chosen vertex.
- Edge addition can add a relation between existing vertices.
- Cartesian product creates a new graph with a different vertex set and adjacency rule.

These are not interchangeable. They should not all be called the same composition without recording which rule was used.

A graph-level implementation makes the proposal testable: count vertices and edges, compute connected components, inspect degrees, and calculate spectra only after the graph is precisely defined.

## 8. Physical test: modular frame assembly

Construct a small modular frame from rods and joints.

Compare:
1. A triangular cell.
2. A square cell.
3. A triangular cell attached to a line-like member.
4. A triangular cell connected to a square cell.
5. The same assemblies with one connection reversed or removed.

Measure stiffness, displacement under a controlled load, and failure or buckling behavior within a safe test range.

The abstract graph specifies connectivity. Geometry, material properties, and joint stiffness specify the physical realization.

A structural composition law is useful only if it predicts which properties are preserved and which change.

## 9. Invariants and equivalence

To say that an inverse or composition “returns the same structure,” define equivalence first.

Possible equivalences include:

- Graph isomorphism.
- Geometric congruence.
- Similarity up to scale.
- Equality of selected mechanical response functions.
- Equality of spectra for a chosen operator.

A reflection can preserve distances while changing orientation. A graph isomorphism preserves abstract adjacency but not physical dimensions. Spectral equality does not guarantee graph isomorphism.

Thus the inverse law must name the equivalence relation under which it is intended to hold.

## 10. USRT representation

A candidate algebraic layer for USRT is:

\[
\mathfrak A=(\mathsf S,\oplus,E,I,\simeq,\mathcal D),
\]

where:
- \(\mathsf S\): typed structural objects;
- \(\oplus\): declared composition operation;
- E: identity, if one exists;
- I: candidate inverse or reversal;
- \(\simeq\): chosen structural equivalence;
- \(\mathcal D\): domain and compatibility conditions.

The digit map can then refer to this algebra:

\[
\Phi(8)=\oplus,\qquad \Phi(9)=I\ \text{or another opposition operator}.
\]

This is a candidate formalization, not a claim that every structural system forms a group or monoid.

## 11. Falsifiable tests

1. Test closure on all declared compatible input types.
2. Test associativity with explicit triples of structures.
3. Test commutativity by swapping inputs.
4. Search for a two-sided identity and determine whether it is unique.
5. Test each proposed inverse law on representative structures and counterexamples.
6. Compare graph-level predictions with physical measurements.
7. Check whether claimed invariants survive the chosen equivalence transformations.

A single counterexample is enough to refute a universal law such as associativity or involution on the declared domain.

## 12. Illustrative Lean target

This is a specification sketch, not compiled or verified:

\`\`\`lean
structure StructuralAlgebra where
  Structure : Type
  compose : Structure → Structure → Structure
  equivalent : Structure → Structure → Prop
  identity : Structure
  inverse : Structure → Structure

  identity_left :
    ∀ a, equivalent (compose identity a) a

  identity_right :
    ∀ a, equivalent (compose a identity) a

  inverse_left :
    ∀ a, equivalent (compose (inverse a) a) identity
\`\`\`

This structure assumes total composition and a left inverse law. Those assumptions may be too strong for physical structural composition. A more general development should make composition partial or typed and should prove only the laws justified by the chosen construction.

## 13. Current status

The 0–9 sequence now has:
- a proposed digit-to-structure mapping;
- a typed distinction between objects and operations;
- candidate algebraic laws for composition, identity, inverse, and opposition;
- graph and physical tests that can distinguish competing interpretations.

No universal algebra has yet been established. The next step is to select one concrete composition rule and one concrete opposition rule, then test their laws on finite graphs before attempting a broader physical interpretation.
