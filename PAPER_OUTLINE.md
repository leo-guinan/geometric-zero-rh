# Proposed Paper Restructure

## Current title:
"A Geometric Definition of Zero: Closure Events on S³ and the
Riemann Hypothesis"
→ Claims to prove RH. Will be rejected immediately.

## Proposed title:
"Phase Geometry of the Euler Product: Convergence, Winding, and
a Conditional Path to the Riemann Hypothesis"

## Proposed structure:

---

### Abstract (rewrite)

The Euler product ∏(1-p^{-s})^{-1} diverges for Re(s) ≤ 1, but
its phase — the normalized product ζ_N(s)/|ζ_N(s)| — converges
rapidly on the critical line. We prove the Phase Lift Theorem,
showing that the phase of the partial Euler product is a running
product on S¹ ⊂ S³ (formalized in Lean 4, zero sorry). We provide
experimental evidence that: (1) the phase converges by ~2000 primes,
(2) the magnitude |ζ_N| at zero ordinates is 95% smaller than at
controls (50/50 hit rate), and (3) the phase rotation rate at
zeros is 4× faster than at controls (9/10 hit rate), consistent
with the argument principle's prediction of phase winding at zeros.

We establish a conditional equivalence: if three geometric axioms
about a quaternionic lift of the Euler product hold, the Riemann
Hypothesis follows. The equivalence is machine-verified in Lean 4.
The axioms are stated as explicit conjectures with experimental
evidence for each.

---

### Section 1: Introduction

- The Euler product and its convergence boundary
- The phase/magnitude decomposition: ζ = |ζ| × e^{iθ}
- Key observation: phase converges where magnitude diverges
- The Phase Lift: phase = running product on S¹

Keep it mathematical. Drop the cup metaphor. Drop "the correct
geometry." Replace with: "a natural geometric framework."

### Section 2: The Phase Lift Theorem (PROVED)

- Theorem: ∏(f_n/|f_n|) = (∏f_n)/|∏f_n| (proved in Lean)
- Applied to Euler product: Q^C_N(s) = ζ_N(s)/|ζ_N(s)|
- Machine verification against Mathlib 4.29
- THIS IS THE HEADLINE RESULT. It's novel, proved, and useful.

### Section 3: Pure Geometry of S³ (PROVED)

Current Part I, essentially unchanged. All proved, zero axioms.
- 1+3 eigenspace decomposition
- Hopf balance condition
- hopf_balance_iff_half theorem
- No zero on S³

### Section 4: Experimental Evidence

Reorganized from current paper + our new experiments.

**4.1 Phase convergence.** arg(ζ_N) stabilizes by ~2000 primes.
Show the convergence trajectory for 4 zeros. Std = 0 in last 80%
of trajectory. THIS IS NEW and strong.

**4.2 Magnitude signal.** |ζ_N| at zeros vs controls. Mean 0.12
vs 2.25. 50/50 hit rate. Partial products DO approach zero at
zero ordinates.

**4.3 Phase rotation rate.** |d arg/dt| is 4× faster at zeros.
9/10 hit rate. Connect to argument principle: phase winding = zero.

**4.4 GUE statistics.** Keep current GUE experiment. KS 0.111
vs 0.322. But be honest about the p-value (0.0045 actually rejects
GUE at α=0.01).

**4.5 Hopf balance signal.** Keep the Hopf balance comparison but
present it honestly: delta = -0.078 to -0.100. Signal exists but
is weak. The magnitude signal (§4.2) is much stronger.

### Section 5: A Conditional Equivalence (PROVED, conditional)

**5.1** State the three axioms (A, D, E) EXPLICITLY as conjectures.
For each, state:
- What it claims
- Why it's geometrically plausible
- What experimental evidence supports it
- What would falsify it

**5.2** Prove: if the conjectures hold, RH follows.
(Current Part II-III proof, machine-verified.)

**5.3** Definition B — state as a conjecture, not a definition.
"We conjecture that the classical zeros of ζ correspond to Hopf
closure events on a natural quaternionic lift." Present Phase Lift
as partial evidence.

### Section 6: The Canonicity Problem (HONEST)

Address sasenchal's critique head-on:
- Different four-square decompositions give different Q
- Our experimental data: spreads of 0.2-0.5
- Lexicographic choice is not demonstrably canonical
- Open question: does there exist a canonical lift for which
  Definition B holds?
- Partial result: the complex-plane lift IS canonical (it's
  unique), but lives in S¹ not full S³

### Section 7: Connections

**7.1** Phase winding and the argument principle.
Walter's "closure event" may be a geometric restatement of the
argument principle. The connection: phase completing a full circuit
near a zero = ∮ ζ'/ζ ds counting zeros.

**7.2** Berry-Keating and semiclassical phase.
The running product accumulating phase over primes parallels the
Gutzwiller trace formula's sum over prime "periodic orbits."

**7.3** Montgomery-Odlyzko GUE.
The derivation from Haar measure on SU(2) ≅ S³.

### Section 8: Open Problems

Stated honestly:
1. Prove Phase Convergence (§4.1 is evidence, not proof)
2. Prove Definition B or a suitable replacement
3. Resolve the canonicity problem
4. Prove Axiom D (uniqueness per fiber)
5. Connect phase winding to Hopf balance rigorously

### Section 9: Conclusion

"We have established a novel geometric framework connecting the
Euler product to the geometry of S³ via the Phase Lift Theorem.
Within this framework, the Riemann Hypothesis reduces to three
geometric conjectures about a quaternionic lift. Experimental
evidence supports the framework across multiple independent tests.
The reduction, if the conjectures can be proved, would constitute
a proof of the Riemann Hypothesis."

Honest. Precise. Publishable.

---

## What this paper achieves:

1. A PROVED result (Phase Lift Theorem) that's novel
2. A machine-verified conditional equivalence (RH ⟺ axioms)
3. Five independent experimental tests with quantitative results
4. An honest statement of what remains to be proved
5. Connections to established mathematics (argument principle,
   Berry-Keating, GUE)

## What it does NOT claim:

1. That RH is proved
2. That ℂ is "wrong"
3. That S³ is "correct"
4. That Definition B is established

## Target venues:

- **Experimental Mathematics** (perfect fit for novel framework +
  extensive numerical evidence)
- **Journal of Number Theory** (conditional result + Phase Lift)
- **arXiv math.NT** (preprint first, get community feedback)

NOT the Annals. Not yet. Build credibility with the conditional
result, get peer review on the framework, then aim higher if the
bridge gets proved.
