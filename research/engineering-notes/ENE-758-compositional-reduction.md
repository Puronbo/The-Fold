# ENE-758 — Compositional Reduction and Effective Laws

## 1. The central question

ENE-757 examined which properties survive when systems are connected or reorganized. This note asks a related question:

**Can a complex system be replaced by a simpler model while preserving the behavior that matters?**

A detailed physical system may contain thousands of variables, but an engineering task may require only a handful of outputs. The challenge is to reduce the model without removing mechanisms needed to predict those outputs.

For a flywheel installation, a detailed model might include rotor deformation, bearing contact, lubricant flow, electromagnetic fields, and cooling-fluid motion. A reduced model might retain only

\[
Z=(\omega,T),
\]

where \(\omega\) is rotational speed and \(T\) is a representative thermal state.

A reduced model is useful only relative to a stated task and operating domain. Simplicity alone is not evidence of adequacy.

## 2. Reduction as a mapping

Let the detailed system be

\[
\dot X=F(X,U),
\]

and define a reduced state

\[
Z=\Phi(X).
\]

The chain rule gives

\[
\dot Z=D\Phi(X)F(X,U).
\]

We seek a closed reduced law

\[
\dot Z=\bar F(Z,U).
\]

Exact closure requires

\[
\boxed{D\Phi(X)F(X,U)=\bar F(\Phi(X),U).}
\]

Equivalently, whenever two detailed states map to the same reduced state, their projected rates must agree:

\[
\Phi(X_1)=\Phi(X_2)
\implies
D\Phi(X_1)F(X_1,U)=D\Phi(X_2)F(X_2,U).
\]

If this condition fails, the chosen reduced state does not contain enough information to determine its own evolution. The remedy may be to retain more state variables, add a closure approximation, include memory, or restrict the operating domain.

This is the same structural issue encountered in task-specific recoverability and exact abstraction: a many-to-one representation is valid only for properties that factor through it.

## 3. Flywheel reduction: what can be removed?

An ideal rotational model is

\[
I\dot\omega=\tau-b\omega.
\]

A simple thermal extension is

\[
C\dot T=b\omega^2-h(T-T_a).
\]

This two-state model may be adequate for predicting average speed and bulk temperature under a calibrated operating regime.

But suppose the detailed installation has multiple thermal regions:

\[
C_i\dot T_i=P_i-\sum_j k_{ij}(T_i-T_j)-h_i(T_i-T_a).
\]

A tempting reduction is

\[
T_{\mathrm{avg}}=\frac{1}{N}\sum_iT_i.
\]

The average may not close dynamically. The total heat transfer to the environment can depend on the distribution of temperatures, not only their average, especially when the coefficients differ. And the average cannot determine a hotspot:

\[
T_{\max}=\max_iT_i.
\]

For example, the temperature profiles \((40,40,40)\) and \((20,40,60)\) have the same average, 40, but different maxima. If the safety task is hotspot prevention, average temperature is not a sufficient reduced state.

## 4. Exact reduction, approximate closure, and memory

There are three distinct cases.

### 4.1 Exact reduced dynamics

A reduced law \(\bar F\) exists and satisfies the closure identity throughout the specified domain. This is the strongest case.

### 4.2 Approximate reduced dynamics

The closure identity has a residual:

\[
r(X,U)=D\Phi(X)F(X,U)-\bar F(\Phi(X),U).
\]

If \(\|r\|\le\delta\), the reduced model has a bounded instantaneous vector-field discrepancy. A trajectory error bound requires additional assumptions, such as a Lipschitz bound on the reduced dynamics and compatible initial conditions.

For example, if \(\bar F\) is Lipschitz with constant \(L\), and the projected exact trajectory and reduced trajectory begin together, then a standard Grönwall estimate gives

\[
\|Z(t)-\bar Z(t)\|
\le
\begin{cases}
\delta t, & L=0,\\[2mm]
\dfrac{\delta}{L}(e^{Lt}-1), & L>0.
\end{cases}
\]

This bound is conservative and applies only while the assumptions and residual bound hold.

### 4.3 History-dependent closure

Sometimes the present reduced state is insufficient, but its history contains the missing information. A reduced model may then take the form

\[
\dot Z(t)=\bar F\bigl(Z(t),U(t),\mathcal M_t\bigr),
\]

where \(\mathcal M_t\) summarizes relevant past behavior.

A finite-dimensional memory variable can sometimes approximate this dependence. For example,

\[
\dot q=\beta(\omega^2-q)
\]

acts as an exponentially weighted history of squared speed. But this variable should not be introduced merely because a simpler model has residual error. It must be distinguished experimentally from omitted spatial states, unmeasured temperature gradients, or time-varying parameters.

## 5. Effective laws and physical interpretation

An effective law is a simplified relationship that describes selected behavior over a defined range.

Examples include:

- Effective damping for a bearing assembly.
- Effective thermal conductivity for a composite.
- Effective stiffness for a complicated support structure.
- Effective viscosity for a fluid mixture.
- Lumped capacitance for a body whose internal temperature gradients are negligible for the task.

These laws are not necessarily fundamental laws. Their coefficients may depend on scale, operating regime, geometry, temperature, or the details eliminated during reduction.

A model that is effective at one scale may fail at another.

For thermal lumping, the Biot number

\[
Bi=\frac{hL_c}{k}
\]

compares internal conductive resistance with surface convective resistance. A small Biot number (often \(Bi<0.1\) as an engineering rule of thumb) supports a lumped-temperature approximation for suitable geometries and boundary conditions. It is not a universal guarantee for every hotspot or transient question.

Likewise, continuum descriptions rely on scale separation. The Knudsen number

\[
Kn=\frac{\lambda}{L}
\]

compares molecular mean free path \(\lambda\) with a characteristic length \(L\). When \(Kn\) is not sufficiently small, a conventional continuum model may require correction or replacement.

The lesson is that effective laws have validity envelopes.

## 6. Reduction and composition do not always commute

Suppose two detailed subsystems have states \(X_A,X_B\), and each is reduced:

\[
Z_A=\Phi_A(X_A),\qquad Z_B=\Phi_B(X_B).
\]

One route is to compose the detailed systems first and then reduce:

\[
(X_A,X_B)\xrightarrow{\text{compose}}X_{AB}
\xrightarrow{\Phi_{AB}}Z_{AB}.
\]

Another route is to reduce each subsystem first and then compose:

\[
X_A\xrightarrow{\Phi_A}Z_A,\qquad
X_B\xrightarrow{\Phi_B}Z_B,\qquad
(Z_A,Z_B)\xrightarrow{\text{compose}}\bar Z_{AB}.
\]

These routes need not produce equivalent models. Reduction can discard interface variables needed to describe the coupling. Therefore,

\[
\boxed{\text{reduce then compose}\ne\text{compose then reduce}}
\]

in general.

A safe compositional reduction must preserve the variables required by the interface contracts. For example, reducing a bearing to a scalar damping coefficient may be reasonable for a low-frequency speed-decay calculation, but not if the coupled rotor-bearing system has important lateral vibration modes.

## 7. A practical criterion: preserve the task, not every detail

Let \(Q(X)\) be the quantity required by an engineering task. The reduced state \(Z=\Phi(X)\) is exactly sufficient for this task if there exists a function \(q\) such that

\[
Q(X)=q(\Phi(X)).
\]

Equivalently,

\[
\Phi(X_1)=\Phi(X_2)
\implies Q(X_1)=Q(X_2).
\]

For approximate sufficiency, specify a metric and tolerance:

\[
d_Q\bigl(Q(X_1),Q(X_2)\bigr)\le\epsilon
\quad\text{whenever}\quad
\Phi(X_1)=\Phi(X_2),
\]

over the domain of interest.

This criterion is task-specific. A two-state flywheel model may be sufficient for estimating average rotational decay but insufficient for predicting bearing fatigue, local temperature peaks, or torsional resonance.

## 8. USRT proposal: a reduction record

The following is a proposed USRT abstraction, not an established physical law.

Represent a reduction by

\[
\mathcal R=
(\mathcal X,\mathcal Z,\Phi,\mathcal D,\mathcal Q,\epsilon,\mathcal V),
\]

where:

- \(\mathcal X\): detailed state space.
- \(\mathcal Z\): reduced state space.
- \(\Phi\): reduction map.
- \(\mathcal D\): validity domain.
- \(\mathcal Q\): preserved task quantities.
- \(\epsilon\): permitted discrepancy.
- \(\mathcal V\): validation evidence and method.

A reduction should also record which interface variables remain explicit. This prevents a subsystem from being simplified in a way that destroys information required by its neighbors.

A useful status vocabulary is:

- **EXACT:** closure and task preservation established mathematically on the stated domain.
- **APPROXIMATE:** an explicit residual or error tolerance is provided.
- **EMPIRICAL:** supported by calibration and validation data in a stated regime.
- **UNSUPPORTED:** required closure or validation evidence is missing.
- **OUT_OF_DOMAIN:** the operating point lies outside the validated envelope.

These labels should not be confused with formal proof of the physical model.

## 9. Eigenprime connection

Eigenprime Theory can examine selected spectral properties of a detailed or reduced operator, provided the operator, field, domain, and meaning of its eigenvalues are specified.

For a linear detailed model

\[
\dot X=AX,
\]

a linear reduction \(Z=PX\) has an exact closed dynamics \(\dot Z=\bar A Z\) only if

\[
PA=\bar A P.
\]

This is an intertwining condition. If \(P\) is invertible, it is a similarity transformation and preserves the full spectrum. If \(P\) is non-invertible, spectral preservation is not automatic; modes may be lost or altered.

Thus, a reduced model's spectrum should not be assumed to equal the detailed model's spectrum.

For Eigenprime Theory,

\[
EPr(A)=\operatorname{Spec}(A)\cap\mathbb P
\]

is meaningful only when the eigenvalues can be compared with the integers in the chosen field. Prime membership is not a stability criterion and does not certify that a reduced model preserves physical behavior.

The productive question is whether the reduction preserves the particular modes relevant to the task, and whether that claim can be checked independently.

## 10. Lean formalization target

A minimal task-preservation definition can be expressed as:

    def TaskPreserved
        {X Z Q : Type}
        (encode : X → Z)
        (observe : X → Q)
        (reducedObserve : Z → Q) : Prop :=
      ∀ x, observe x = reducedObserve (encode x)

For a discrete transition system, one could define a transition relation on detailed states and require that the reduction map sends each detailed transition to a compatible reduced transition. A stronger theorem would establish that every permitted detailed execution has a reduced execution with the same task observations.

Continuous-time dynamics require additional formal machinery for derivatives, solutions, domains, and error bounds.

These are formalization targets, not claims of an executed or kernel-verified Lean proof.

## 11. Practical flywheel reduction experiment

Compare three candidate models.

**Model A — lumped mechanical**

\[
I\dot\omega=\tau-b\omega.
\]

**Model B — lumped mechanical-thermal**

\[
I\dot\omega=\tau-b(T)\omega,
\qquad
C\dot T=b(T)\omega^2-h(T-T_a).
\]

**Model C — spatial thermal network**

\[
C_i\dot T_i=P_i-\sum_jk_{ij}(T_i-T_j)-h_i(T_i-T_a),
\]

with friction and mechanical losses depending on relevant local temperatures.

For each model:

1. State the prediction task and operating envelope.
2. Identify retained and eliminated variables.
3. Calibrate parameters on one data set.
4. Validate on separate operating conditions.
5. Compare speed, local temperature, and energy-balance residuals.
6. Check whether prediction errors remain within declared tolerances.
7. Record conditions where the model fails.

A more complex model is not automatically better. It is better only when its added detail improves the required predictions enough to justify its cost and uncertainty.

## 12. Main conclusion

Reduction is not simply deleting variables. It is constructing a representation that retains the information needed for a defined purpose.

\[
\boxed{\text{A good reduced model is simpler without becoming misleading.}}
\]

The full chain is:

\[
\text{Detailed dynamics}
\longrightarrow
\text{Reduction map}
\longrightarrow
\text{Effective law}
\longrightarrow
\text{Task-specific validation}.
\]

The most important remaining issue is how to choose the variables and parameters that must survive reduction when multiple scales, uncertainty, and interfaces are present.

**Next: ENE-759 — Closure Relations and Missing Variables: How to Identify What a Reduced Model Must Retain.**

---

## Research status and limitations

This note combines established mathematical tools (state-space reduction, invariant/task sufficiency conditions, Lipschitz error estimates, dimensionless analysis, and operator intertwining) with a proposed USRT bookkeeping structure. The proposed status vocabulary and reduction record are organizational conventions, not standard physical laws. No new physical law, universal reduction method, or formal Lean verification is claimed.
