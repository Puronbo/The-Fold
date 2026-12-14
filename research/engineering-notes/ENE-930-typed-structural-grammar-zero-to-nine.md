# ENE-930 — A Typed Structural Grammar for 0–9: Separating Objects, Relations, and Operations

## 1. Purpose

ENE-929 recorded a proposed structural interpretation of the digits 0–9. The next requirement is formal discipline: a point, a line, a composition, and an operation must not be treated as the same kind of mathematical entity.

This note defines a typed grammar that can represent the proposal without prematurely deciding ambiguous meanings.

The objective is not to prove that the digits have universal geometric meanings. It is to make the hypothesis precise enough that it can be checked, revised, and connected to physical models.

## 2. Three primary types

Introduce three disjoint classes:

\[
\mathsf{Obj},\qquad \mathsf{Rel},\qquad \mathsf{Op}.
\]

- Obj contains structural objects or configurations.
- Rel contains relations between objects, such as incidence, adjacency, attachment, or opposition.
- Op contains operations that act on objects or relations.

A typed grammar may be written:

\[
\begin{aligned}
S ::= {}&
\operatorname{Empty}
\mid \operatorname{Point}(p)
\mid \operatorname{Line}(p,q)\\
&\mid \operatorname{Triangle}(p,q,r)
\mid \operatorname{Square}(p,q,r,s)\\
&\mid \operatorname{Compose}(S,S)
\mid \operatorname{Transform}(o,S).
\end{aligned}
\]

This grammar is illustrative. A complete formal language must specify which constructions are well-formed and what equality means for each object.

## 3. Typed reading of the proposed digits

| Digit | Type | Provisional constructor |
|---:|---|---|
| 0 | Object | Empty |
| 1 | Object | Point |
| 2 | Object | Line |
| 3 | Object | Triangle |
| 4 | Object | Square-like structure |
| 5 | Object/transform result | Inverse or complement of 6, awaiting definition |
| 6 | Composite object | Compose(Triangle, Line) |
| 7 | Composite object | Compose(Triangle, Square) |
| 8 | Operation | Add or compose |
| 9 | Operation/relation | Oppose, reverse, or cancel, awaiting definition |

The distinction between the digit as a label and the mathematical object it labels must be maintained. The numeral 3 is a symbol; a particular triangle is a geometric object; the constructor Triangle is a rule for producing such an object.

## 4. Construction rules

A construction rule should declare its inputs and output type.

For example:

\[
\operatorname{Join}:\mathsf{Obj}\times\mathsf{Obj}\rightarrow\mathsf{Obj}
\]

may combine two objects into an assembly.

An incidence relation can be typed as:

\[
\operatorname{Inc}:\mathsf{Point}\times\mathsf{Line}\rightarrow\mathsf{Prop}.
\]

A triangle constructor needs three points and non-collinearity:

\[
\operatorname{Triangle}(p,q,r)
\]

is valid only if p, q, and r are distinct and non-collinear in the chosen geometry.

A square constructor needs more than four points. It needs conditions such as equal side lengths, right angles, and an appropriate ordering of vertices. Other four-vertex quadrilaterals are not squares.

Thus the digit 4 can name a square-like structural class, but the construction rules determine whether a particular instance is actually a square.

## 5. Composition is not automatically addition

For physical structures, composition may mean graph union with specified identifications:

\[
G_A\cup_{\sim}G_B.
\]

Here, the relation \(\sim\) specifies which vertices or interfaces are identified.

This differs from arithmetic addition:

\[
3+2=5.
\]

It also differs from a Cartesian product:

\[
A\times B.
\]

These operations have different outputs and preserve different information.

The meanings of digits 6 and 7 should therefore be encoded provisionally as:

\[
\Phi(6)=\operatorname{Compose}(T,L),
\]

\[
\Phi(7)=\operatorname{Compose}(T,Q),
\]

where T is a triangle structure, L a line structure, and Q a square structure.

The exact composition constructor remains an open definition.

## 6. Formalizing 5 as an inverse candidate

Suppose a transformation \(I\) acts on a domain of structures:

\[
I:\mathsf S\rightarrow\mathsf S.
\]

There are several possible laws.

### Involution

\[
I(I(S))=S.
\]

### Inverse relative to composition

\[
S\oplus I(S)=E,
\]

where E is an identity or neutral structure, if such an identity exists.

### Complement relative to a universe

\[
S\cup I(S)=U,
\qquad
S\cap I(S)=\varnothing.
\]

These are not equivalent.

The current proposal that 5 is the inverse of 6 does not yet select one of these laws. A later definition must state the domain, operation, and equivalence relation under which the law holds.

## 7. Formalizing 8 and 9

Let 8 denote a binary composition operation:

\[
A\oplus B.
\]

Potential properties to test include:

- Closure: \(A\oplus B\) is a valid structure.
- Associativity: \((A\oplus B)\oplus C=A\oplus(B\oplus C)\).
- Identity: there exists E with \(A\oplus E=A\).
- Commutativity: \(A\oplus B=B\oplus A\).

None should be assumed for structural composition without proof. For example, ordered attachment can be noncommutative.

Let 9 denote a candidate opposition operation \(O\). Its law depends on interpretation.

If it is an additive inverse, then:

\[
A\oplus O(A)=E.
\]

If it reverses orientation, it may instead satisfy:

\[
O(O(A))=A.
\]

If it models physical opposition, such as force balance, the relevant rule is vector addition:

\[
\mathbf F+\left(-\mathbf F\right)=\mathbf 0.
\]

The force vectors cancel in the resultant, but the physical interactions and their sources remain present.

## 8. A physical realization: modular frame

Consider a modular frame assembled from point joints and line-like members.

- Joints are modeled as vertices.
- Members are modeled as edges.
- Triangular bracing introduces a closed three-member cell.
- Four-member arrangements can form square cells.
- Adding a brace changes the graph and may change stiffness.
- Removing or reversing a load changes the mechanical response but does not necessarily invert the structure.

The same abstract grammar can describe multiple physical frames, while material properties and geometry determine their actual engineering behavior.

A useful experiment would compare a square frame with and without diagonal bracing under controlled lateral loading. Measure displacement and stiffness. The test would examine whether the proposed structural constructors correspond to physically distinguishable configurations.

## 9. Invariants and equivalence

A structural classification needs a rule for deciding when two constructed objects count as the same.

Possible equivalence notions include:

- Graph isomorphism: same abstract connectivity.
- Geometric congruence: same shape and size up to rigid motion.
- Similarity: same shape up to scale and rigid motion.
- Functional equivalence: same selected input-output behavior.
- Spectral equivalence: same spectrum for a chosen operator.

These equivalences are not interchangeable.

Two frames can be graph-isomorphic but have different dimensions and stiffness. Two non-isomorphic graphs can be cospectral. Two machines can be functionally equivalent over one operating range but differ under faults.

The structural digit system must specify which equivalence is intended at each level.

## 10. USRT and Eigenprime integration

A typed grammar can serve as a representation layer within USRT:

\[
\mathcal U_{\mathrm{grammar}}=
(\mathsf{Obj},\mathsf{Rel},\mathsf{Op},\mathsf{Rules},\simeq).
\]

A physical realization then maps the abstract structure into states, parameters, interfaces, and governing equations.

Eigenprime Theory can analyze an operator generated from a realized graph or dynamical model. It should not be used to infer the meaning of the constructors themselves.

The pipeline is:

\[
\text{Digit label}
\rightarrow
\text{Typed constructor}
\rightarrow
\text{Abstract structure}
\rightarrow
\text{Physical realization}
\rightarrow
\text{Measured operator}.
\]

Each arrow requires its own definition and validation.

## 11. Falsifiable research program

1. **Grammar validation:** Reject any expression that applies an operation to an input of the wrong type.
2. **Construction validation:** Check geometric conditions for each point, line, triangle, and square instance.
3. **Composition validation:** Compare competing definitions of Compose, such as graph union, attachment, and Cartesian product.
4. **Inverse validation:** Test whether the selected 5–6 law holds for all structures in its declared domain.
5. **Opposition validation:** Distinguish additive cancellation from orientation reversal and physical counteraction.
6. **Realization validation:** Construct physical specimens and test whether the abstractly different structures produce the predicted measurable differences.
7. **Invariance validation:** Identify which properties survive graph isomorphism, rigid motion, scaling, and functional abstraction.

## 12. Illustrative Lean target

The following Lean-style sketch expresses the separation between objects and operations. It is a design target, not a compiled or verified proof.

\`\`\`lean
inductive Structure
  | empty
  | point
  | line
  | triangle
  | square
  | compose (left right : Structure)

inductive Operation
  | add
  | oppose
  | inverse

def applyUnary (op : Operation) (s : Structure) : Structure :=
  match op with
  | Operation.inverse => s
  | Operation.add => s
  | Operation.oppose => s
\`\`\`

This sketch is intentionally incomplete: it illustrates types, but the placeholder evaluator does not yet implement the intended algebraic laws. A proper development should use typed signatures for unary and binary operations, define well-formed geometric constructors, and prove the selected inverse or opposition properties.

## 13. Current status

The structural grammar is a formalization proposal. The digit assignments are retained as hypotheses, not established universal meanings.

The next decisive task is to select exact definitions for:

- the composition used by 6 and 7;
- the inverse or complement represented by 5;
- the operation represented by 8;
- the opposing operation represented by 9.

Once those definitions are fixed, the system can be tested for closure, associativity, identities, inverses, invariants, and physical realizability.
