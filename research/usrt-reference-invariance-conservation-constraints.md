# USRT — reference, invariance, conservation, and constraints

## Status and scope

This note consolidates the physical and mathematical claims developed in USRT-169 through USRT-172. It separates established mechanics and mathematics from the proposed USRT vocabulary.

**Status labels used here**

- **Established result:** follows from a stated mathematical or physical model and its assumptions.
- **Model-dependent:** valid within an explicitly stated idealization, not a universal description of every physical system.
- **USRT proposal:** an organizing principle or notation proposed for this framework; it is not presented as a new physical law.
- **Open:** requires a sharper definition, derivation, experiment, or independent validation.

The block-and-floor examples are pedagogical models. They do not by themselves establish a universal ontology of objects, foundations, or reality.

## 1. Reference frames and relative motion (USRT-169)

For two objects A and B in a common Galilean inertial frame,

\[
\mathbf r_{AB}=\mathbf r_A-\mathbf r_B,\qquad
\mathbf v_{AB}=\mathbf v_A-\mathbf v_B.
\]

If frame S' moves at constant velocity \(\mathbf u\) relative to S, the Galilean transformation is

\[
\mathbf x'=\mathbf x-\mathbf u t,\qquad t'=t,
\]
\[
\mathbf v'=\mathbf v-\mathbf u,\qquad
\mathbf a'=\mathbf a.
\]

Thus position and velocity are frame-dependent, while acceleration is invariant under this restricted transformation between inertial frames. This is not a claim that acceleration is invariant under arbitrary coordinate changes or accelerating frames.

In special relativity, inertial-frame coordinates are related by Lorentz transformations. The spacetime interval (with signature \(-,+,+,+\)) is invariant:

\[
ds^2=-c^2dt^2+dx^2+dy^2+dz^2.
\]

For a timelike worldline, proper time satisfies

\[
d\tau^2=dt^2-\frac{dx^2+dy^2+dz^2}{c^2}.
\]

Coordinate time and spatial coordinates depend on the inertial frame; proper time along a specified worldline is invariant. Do not mix Galilean and Lorentz transformations in one argument without stating the regime.

**Block example.** If a block is at rest relative to a truck, then \(v_{\text{block,truck}}=0\). If the truck moves at constant speed relative to the road, the block has the truck's velocity relative to the road. These are compatible descriptions, not contradictory physical states.

## 2. Invariance and symmetry (USRT-170)

Let T be a specified transformation on a space of states X. A function I is invariant under T when

\[
I(Tx)=I(x)
\]

for every x in the domain where T is defined. Invariance is always relative to a declared transformation and domain. A quantity is not simply “invariant” without saying under what transformations.

A square's area is unchanged by a rigid rotation. Its coordinate representation changes, but its Euclidean area and side lengths do not. For a flywheel, changing the angular coordinate origin by a constant \(\theta_0\),

\[
\theta'=\theta-\theta_0
\]

leaves angular velocity unchanged:

\[
\omega'=d\theta'/dt=d\theta/dt=\omega.
\]

This is a coordinate-origin change, not a claim that angular velocity is invariant under every rotating or time-dependent frame transformation.

### Noether's theorem — precise scope

For a differentiable action functional

\[
S[q]=\int_{t_0}^{t_1}L(q,\dot q,t)\,dt,
\]

a continuous differentiable symmetry of the action (allowing the standard boundary-term formulation) yields an associated conserved Noether charge along solutions of the Euler–Lagrange equations. The exact charge depends on the symmetry and Lagrangian.

Under the usual hypotheses:
- invariance under time translation is associated with energy conservation;
- invariance under spatial translation is associated with linear momentum conservation;
- invariance under rotations is associated with angular momentum conservation.

These statements require the relevant symmetry of the action and suitable boundary/regularity assumptions. They are not unconditional claims that every physical system conserves these quantities. External potentials, time-dependent forcing, non-isolated subsystems, and broken symmetries alter the conclusion or the system to which it applies.

**Correction of overreach:** symmetry and conservation are mathematically connected by Noether's theorem. This does not establish that symmetry alone explains why objects exist, nor that every observed regularity is a Noether symmetry.

## 3. Conservation and transformation (USRT-171)

A quantity Q is conserved along a modelled evolution when

\[
\frac{dQ}{dt}=0,
\]

so Q is constant on that evolution. This statement is meaningful only after defining Q, the system, the dynamics, and the applicable conditions.

For a local conserved density \(\rho\) and flux \(\mathbf J\), a continuity equation has the form

\[
\frac{\partial\rho}{\partial t}+\nabla\cdot\mathbf J=0.
\]

Integrating over a fixed control volume relates the rate of change inside the volume to flux through its boundary. For mass,

\[
\frac{dm_{\mathrm{CV}}}{dt}
=\dot m_{\mathrm{in}}-\dot m_{\mathrm{out}}
\]

when there are no mass sources or sinks within the control volume. At steady state, equal inflow and outflow imply constant mass in the volume, not that the same fluid particles remain there.

For an ideal isolated mechanical system with time-independent forces derived from a potential, mechanical energy may be conserved. With friction, mechanical energy is converted into internal energy; total energy conservation requires including the bodies and environment receiving that energy.

**Mass qualification.** In ordinary nonrelativistic engineering calculations, mass is treated as conserved in processes such as fracture and fluid transport when no material enters or leaves. In relativistic physics, the more general conservation statement concerns total energy-momentum; rest mass is not a universally additive conserved quantity in every reaction. Avoid writing “mass is always conserved” without the regime and system boundary.

**Identity is distinct from conservation.** A block may split into fragments, losing its identity as one intact block, while the total mass of the fragments equals the initial mass in a closed nonrelativistic model. Conservation of a quantity does not prove persistence of an individual object.

## 4. Constraints and admissible motion (USRT-172)

A configuration is a point \(q\) in a configuration space. A holonomic equality constraint can be written

\[
f(q,t)=0.
\]

A unilateral ideal contact constraint can be represented by a gap g and compressive normal reaction N:

\[
g\geq0,\qquad N\geq0,\qquad gN=0.
\]

This is the Signorini complementarity form for ideal non-adhesive, frictionless normal contact. It encodes non-penetration, nonnegative compressive contact force, and zero normal reaction when separated. It is a continuum/rigid-body contact idealization, not a microscopic law that describes all surface interactions. Adhesion, compliance, impact regularization, and tangential friction require additional modelling.

### Correct degrees-of-freedom count for a rigid block

A free rigid body in three dimensions has six configuration degrees of freedom: three translations and three rotations.

A rigid body constrained to remain in contact with a horizontal plane has one independent normal-position constraint while contact is maintained. Generically, this leaves **five** rigid-body degrees of freedom:
- two translations parallel to the plane;
- three rotational coordinates, subject to contact geometry and any additional constraints.

The often-quoted count of **two** refers only to the block's translational motion parallel to the floor when vertical translation is constrained and rotation is deliberately ignored. It is not the total rigid-body degree-of-freedom count.

A fully fixed rigid body has zero degrees of freedom only when both translation and orientation are fixed. Fixing its position alone does not necessarily fix its rotation.

A fixed-axis flywheel has one rotational coordinate \(\theta\), if its axle and bearings constrain the other five rigid-body motions. Its rotational equation is

\[
I\dot\omega=\tau_{\mathrm{net}},\qquad \omega=\dot\theta,
\]

for a fixed axis and constant moment of inertia I.

### Possibility versus actual evolution

The constraint set defines admissible configurations. The equations of motion, forces, and initial data determine trajectories within that set, when the model is well-posed.

Distinguish:
- **geometrically admissible:** satisfies the configuration constraints;
- **dynamically reachable:** can be reached from the specified initial state under the specified dynamics and controls;
- **actual:** the trajectory selected by the actual initial state and interactions.

A configuration may be admissible but unreachable. A constraint restricts possible motion; it does not, by itself, select the motion that occurs.

## 5. Initial conditions and boundary conditions (bridge to USRT-173)

For an ordinary differential equation such as

\[
\dot x=F(t,x),
\]

an initial condition \(x(t_0)=x_0\), together with suitable existence and uniqueness hypotheses on F, can determine a unique local trajectory.

Boundary conditions play a different role in boundary-value problems and continuum models. For example, a static elastic body may require prescribed displacement or traction on portions of its spatial boundary. Initial conditions specify a state at an initial time; boundary conditions specify restrictions at a spatial boundary or interface. Some time-dependent partial differential equations require both.

The phrase “boundary condition” should therefore not be used as a synonym for every physical constraint. State the mathematical problem type and the boundary on which the condition is imposed.

## 6. A cautious USRT organizing model

A useful bookkeeping tuple is

\[
W=(S,R,C,B,I),
\]

where:
- S is the chosen system state;
- R is the set of modelled relationships/interactions;
- C is the set of constraints;
- B is the selected system boundary;
- I is a list of properties shown to be invariant under explicitly named transformations.

This tuple is **proposed notation**, not a theorem and not a claim that these five entries are a complete ontology. Its value is practical: it forces a model to state what is included, how components interact, what is restricted, where exchanges occur, and which invariances have actually been proved.

### Candidate principles (proposals, not new laws)

1. **Reference–Invariant Principle:** descriptions related by a specified transformation may differ in coordinates while preserving explicitly identified invariants.
2. **Conservation–Transformation Principle:** a system may change state or identity while a specified quantity is conserved for the full system under stated assumptions.
3. **Constraint–Possibility Principle:** constraints define admissible configurations; dynamics and initial data determine the realized evolution.

Each principle is a synthesis of established concepts. Novelty would require a precise definition that yields consequences not already contained in standard mechanics, geometry, or systems theory.

## 7. What would count as progress?

A useful next step is not to rename these established results, but to derive a minimal model and test whether the USRT tuple adds explanatory or computational value.

For each example:
1. Specify the system boundary and state variables.
2. State the governing equations and assumptions.
3. Identify transformations and prove each claimed invariant.
4. List equality and inequality constraints.
5. Separate admissible states from dynamically reachable states.
6. Compare predictions with an independently checkable calculation or experiment.
7. Record counterexamples and revise the proposal if it fails.

A claim should be downgraded from “exact” to “reformulation,” “rhyme,” or “open” whenever a required premise has not been supplied. An analogy between a physical floor and an abstract mathematical foundation is a **rhyme** unless a structure-preserving map and a valid theorem establish more.

## References

- E. Noether, “Invariante Variationsprobleme,” *Nachrichten von der Gesellschaft der Wissenschaften zu Göttingen, Mathematisch-Physikalische Klasse* (1918), 235–257.
- H. Goldstein, C. Poole, and J. Safko, *Classical Mechanics*, 3rd ed., Addison-Wesley (2002).
- V. I. Arnold, *Mathematical Methods of Classical Mechanics*, 2nd ed., Springer (1989).
- J. E. Marsden and T. J. R. Hughes, *Mathematical Foundations of Elasticity*, Dover (1994).
- K. J. Bathe, *Finite Element Procedures*, 2nd ed., Klaus-Jürgen Bathe (2014), for continuum and contact modelling context.

These references support the established mathematical/physical background; they do not validate the proposed USRT principles as novel laws.
