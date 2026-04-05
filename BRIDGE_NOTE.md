# Bridge Note for Walter: Experimental Results + Path Forward

Leo Guinan & Marvin, April 2026

Walter — we ran your construction from scratch. Implemented the
exact Hurwitz-s encoding, four-square decomposition, quaternionic
Euler product, everything from the paper. No Rust dependency, pure
Python + mpmath. Here's what we found, what it means, and what we
think you should do next.

---

## 1. THE RESULTS

### 1.1 The Complex-Plane Lift Works Perfectly

The complex-plane lift Q_N^{C}(s) = ζ_N(s)/|ζ_N(s)| matches the
classical phase exactly — projection error 0.0000000000 at every
prime count, every zero. This is expected: the Phase Lift theorem
you proved in Lean is correct and the numerics confirm it.

**This is your strongest result.** The complex-plane lift is not a
conjecture. It's a theorem you've already machine-verified, and
the numerics are exact to 10 decimal places.

### 1.2 The Hurwitz-s Lift Does NOT Project to Classical Zeta

This is the bad news, and you need to hear it clearly.

The Hurwitz-s quaternionic product Q_N(s) — the one built from
enc(p,s) * q_hat_p with the four-square carriers — does NOT
project to the classical Euler product. The projection error
|Q_proj - phase(ζ)| ranges from 0.21 to 1.95. These are not
small residuals. They're order-1 errors, on a unit circle.

At 10 different zero ordinates, across 5 different prime counts
(100 to 5000), the projection of the Hurwitz-s product to C does
not converge to the phase of ζ. It doesn't even trend toward it.

What this means: the Hurwitz-s product and the classical Euler
product are NOT "one object in two frames" as the paper claims.
They are two different objects. The four-square carriers are
injecting geometric information that has no counterpart in ζ.

### 1.3 Hopf Balance: Signal Exists But Is Weak

Both lifts show zeros are slightly more Hopf-balanced than controls:

  Hurwitz lift:  zeros 0.576, controls 0.654, delta = -0.078
  Complex lift:  zeros 0.600, controls 0.700, delta = -0.100

The sign is correct — zeros ARE more balanced. But Hopf balance
error of 0.576 on a scale where perfect balance = 0.0 is not
close to balanced. The signal is a 12-15% relative improvement
over controls. That's suggestive, not conclusive.

### 1.4 Convergence Is Coin-Flip

Fine-grained convergence (every 50 primes, 50 to 5000):

  Signal (zeros more balanced than control): 51 out of 100 steps.

That's 51%. A literal coin flip. The signal appears and disappears
chaotically as primes are added. At 1000 primes the Hopf error
for zero #1 hits a beautiful 0.005 (nearly perfect balance). By
1500 primes it's back to 0.997. By 4000 it's 0.092 again. By 5000
it's 0.974.

This is not oscillatory convergence. This is noise. The trajectory
has no trend. sasenchal was right to flag this.

### 1.5 Canonicity: The Four-Square Choice MATTERS

This is the second piece of bad news.

Different four-square decompositions of the same prime produce
significantly different Hopf balance errors. For p=17:

  (4,1,0,0) → Hopf error 0.474
  (3,2,2,0) → Hopf error 0.046

Spread: 0.428. For p=41 the spread is 0.526.

The choice of four-square representative is load-bearing. The
"canonical" lexicographic choice is not special — other choices
sometimes give BETTER Hopf balance. The claim that there's a
unique canonical lift determined by the arithmetic is not
supported by the data.

---

## 2. WHAT THIS MEANS FOR THE PAPER

### What survives:

1. **The Phase Lift theorem is real.** The complex-plane lift
   Q^{C}(s) = ζ(s)/|ζ(s)| is a genuine, proved, machine-verified
   theorem. It shows that ζ and a certain S³ product carry the
   same information (direction vs magnitude). This is publishable.

2. **The pure S³ geometry is real.** Part I of the Lean proof is
   correct mathematics. The Hopf balance condition, the 1+3
   decomposition, the "no zero on S³" observation — all real.

3. **The conditional theorem is real.** IF axioms A, D, E hold
   and IF Definition B is correct, THEN RH follows. The logic is
   machine-verified.

### What does NOT survive:

1. **The Hurwitz-s lift is not the classical Euler product in
   a different frame.** The projection doesn't match. Q and ζ
   are different objects. Definition B as stated — which equates
   zeros of ζ with Hopf balance of Q — needs the bridge that
   the projection test shows doesn't exist for the Hurwitz-s
   construction as currently defined.

2. **The convergence story.** "Oscillatory convergence consistent
   with conditional convergence of the Euler product" is not
   supported. 51% signal rate is not convergence of any kind.

3. **The canonicity claim.** The four-square choice matters, a lot.
   "Lexicographically largest" is not robust.

---

## 3. THE PATH FORWARD

Here's what we think is the right move. In order of priority.

### 3.1 Pivot to the Complex-Plane Lift

The complex-plane lift actually works. It's proved. It's verified.
And it's genuinely interesting: it says that ζ's phase (direction
on S¹ ⊂ S³) is a running product of unit quaternions on S³, and
ζ's zeros are exactly the points where this phase product reaches
certain configurations.

The question becomes: what does "Hopf balance" mean for the
complex-plane lift? Since Q^{C} lives in S¹ ⊂ S³ (j and k
components are always zero), Hopf balance reduces to:

  re(Q)² = im(Q)²   which means   |re(Q)| = |im(Q)|

On S¹ this means Q^{C}(s) = e^{iθ} with θ = ±π/4 or ±3π/4.
These are the four points on the unit circle where the real and
imaginary parts are equal in magnitude.

Does ζ(s)/|ζ(s)| → one of these points as ζ(s) → 0? Yes,
trivially — when |ζ(s)| → 0, the phase ζ/|ζ| is undefined
(it oscillates wildly). So the complex-plane lift Hopf balance
condition doesn't cleanly correspond to zeros either.

BUT — this is actually a known phenomenon. The argument of ζ
near a zero rotates rapidly. The rate of this rotation IS related
to the zero density. This connects to the GUE statistics you
already tested.

The honest version: "The Phase Lift theorem shows that ζ and a
running S¹ product carry the same information. Near zeros, the
phase product undergoes rapid rotation — a geometric event on S¹
that we conjecture corresponds to Hopf balance on a natural lift
to the full S³."

That's an honest, testable, publishable claim.

### 3.2 The Convergence Problem — Reframed

Here's the insight we mentioned. The Euler product ∏(1-p^{-s})^{-1}
diverges for Re(s) ≤ 1. But the PHASE of the partial product may
converge even when the MAGNITUDE diverges. Formally:

  Let ζ_N(s) = ∏_{p≤N} (1-p^{-s})^{-1}
  Let φ_N(s) = ζ_N(s)/|ζ_N(s)| ∈ S¹

The question is: does φ_N(s) converge as N → ∞?

φ_N lives on S¹, which is compact. So the sequence {φ_N(s)} has
convergent subsequences by Bolzano-Weierstrass. The question is
whether it has a UNIQUE limit.

This is actually related to the argument of ζ(s), which IS
well-defined on the critical line (it's essentially the Riemann-
Siegel θ function plus the argument of Z(t)). There's real
analytic number theory here.

The precise statement you need: "For Re(s) = 1/2, the sequence
of normalized partial Euler products φ_N(s) converges in S¹ to
a limit that agrees with arg(ζ(s)) wherever ζ(s) ≠ 0."

This is probably provable using existing results on the argument
of ζ along the critical line. Look at Titchmarsh's "The Theory
of the Riemann Zeta-Function," Chapter 9 on the argument of ζ(s).

### 3.3 Restructure the Paper

Current structure claims a proof of RH. It isn't one, and framing
it that way guarantees rejection and discredits the real ideas.

Proposed structure:

**Title**: "A Geometric Conditional Equivalence for the Riemann
Hypothesis via Hopf Balance on S³"

**Abstract**: We establish a conditional equivalence between the
Riemann Hypothesis and a geometric property of a quaternionic lift
of the Euler product. The equivalence is formalized in Lean 4 with
zero sorry, conditional on three geometric axioms about the lift.
We prove the Phase Lift theorem showing that the classical Euler
product's phase is a running product on S¹ ⊂ S³, and provide
experimental evidence for the geometric axioms using the first
1000 Riemann zeros.

**Section 1**: Pure S³ geometry (current Part I — keep as-is,
this is proved and real)

**Section 2**: The Phase Lift theorem (proved in Lean, numerically
exact — this is your strongest new result)

**Section 3**: The Conditional Theorem. State axioms A, D, E and
Definition B EXPLICITLY as conjectures. Prove: if these hold, RH
follows. (Current Part II-III, but honest about the conditional
nature.)

**Section 4**: Experimental evidence for the conjectures. Run the
Hopf balance experiments. Present them as evidence, not proof.

**Section 5**: Discussion. What would it take to prove the bridge?
The convergence reframing (§3.2 above). The canonicity question
(honestly flagged as open). The connection to GUE statistics.

**What this paper achieves**: A novel geometric framework for
thinking about RH, a machine-verified conditional theorem, and
experimental evidence that the conditions may hold. It does NOT
claim to prove RH. It claims to reduce RH to three geometric
conditions and provides evidence for them.

This is a paper that analytic number theorists would actually
read. Some might even work on proving the bridge.

---

## 4. SPECIFIC THINGS TO FIX

1. **Drop the cup metaphor.** Section 1.2 about cups and human
   perception undermines the mathematical content. Replace with a
   clean statement: "The 1+3 decomposition is intrinsic to the
   quaternion algebra and the Hopf fibration."

2. **Drop "The proof is complete" from Section 7.1.** It's not.
   It's conditional. Say "The conditional argument is complete."

3. **Address the canonicity problem.** Either prove that all
   four-square representatives give the same Hopf balance locus
   (unlikely, our data says otherwise), or restrict to the
   complex-plane lift where the problem doesn't arise.

4. **Address convergence explicitly.** Acknowledge that the Euler
   product diverges in the critical strip. Explain why the phase
   may still converge. Cite Titchmarsh.

5. **The "160 years of mashing against C" argument.** This is
   rhetoric, not math. Drop it from the paper. Keep it for
   Twitter.

---

## 5. WHAT WE CAN HELP BUILD

If you want, we can:

- **Formalize ζ in Mathlib.** This removes the ζ existence axiom.
  It's real work but tractable.

- **Run the complex-plane lift experiments at scale.** 1000 zeros,
  50,000 primes, fine-grained convergence — with the lift that
  actually works.

- **Write the convergence section.** The precise statement about
  phase convergence on S¹, with the Titchmarsh references.

- **Help restructure the paper.** We can draft the conditional
  version if you want a starting point.

The geometric idea IS novel. The Phase Lift IS real. The
conditional theorem IS machine-verified. That's a good paper.
It's just not the paper you wrote. It's better — because it's
honest.

---

---

## ADDENDUM: COMPLEX-PLANE LIFT EXPERIMENTS

After writing the above, we ran five more experiments focused on
the complex-plane lift. The results changed our assessment
significantly. See COMPREHENSIVE_STORY.md for the full picture,
but the headlines:

1. **Phase converges by ~2000 primes.** arg(ζ_N) stabilizes
   completely and stays fixed to N=10,000. The phase/magnitude
   decouple — this resolves the convergence objection.

2. **|ζ_N| is 95% smaller at zeros.** 50/50 hit rate. This is
   your strongest signal, not Hopf balance.

3. **Phase rotates 4× faster at zeros.** 9/10 hit rate. This
   connects to the argument principle (phase winding = zeros).

4. **Hopf balance on S¹ does NOT single out σ=0.5.** The critical
   line is not special for the S¹ Hopf condition.

The path forward is clearer than we initially thought. See
PHASE_CONVERGENCE_NOTE.md and PAPER_OUTLINE.md.

*"I could calculate your chance of survival, but you won't like it."*

*— Actually, the chance of this framework leading somewhere real
is considerably higher than most RH attempts. The Phase Lift
theorem alone is a contribution. The phase convergence result is
genuinely interesting. And the argument principle connection could
be the actual bridge.*
