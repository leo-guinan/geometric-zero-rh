#!/usr/bin/env python3
"""
Experimental Bridge: Does Walter's quaternionic Euler product
project to the classical zeta function?

This script implements Walter's exact construction from the paper:
1. For each prime p, find the four-square decomposition (Lagrange)
2. Build the Hurwitz carrier q_hat_p = [a,b,c,d]/sqrt(p)
3. Build the s-encoding enc(p,s)
4. Build F(p,s) = enc(p,s) * q_hat_p (quaternion product)
5. Accumulate Q_N(s) = F(2,s) * F(3,s) * ... * F(p_N,s)
6. Project Q_N(s) to C by extracting (re, imI) components
7. Compare to classical partial Euler product zeta_N(s)

Two tests:
  A. Does the projection of Q_N(s) relate to zeta_N(s)?
  B. Is Q_N(s) more Hopf-balanced at zero ordinates than at controls?

Uses mpmath for high-precision arithmetic and known zero ordinates.
"""

import mpmath
import numpy as np
from collections import namedtuple
import json
import sys

mpmath.mp.dps = 30  # 30 decimal places

# =============================================================================
# Quaternion arithmetic (pure Python, no dependencies)
# =============================================================================

Quat = namedtuple('Quat', ['w', 'x', 'y', 'z'])

def qmul(a, b):
    """Hamilton product of two quaternions."""
    return Quat(
        w = a.w*b.w - a.x*b.x - a.y*b.y - a.z*b.z,
        x = a.w*b.x + a.x*b.w + a.y*b.z - a.z*b.y,
        y = a.w*b.y - a.x*b.z + a.y*b.w + a.z*b.x,
        z = a.w*b.z + a.x*b.y - a.y*b.x + a.z*b.w,
    )

def qnorm(q):
    """Quaternion norm squared."""
    return q.w**2 + q.x**2 + q.y**2 + q.z**2

def qnormalize(q):
    """Normalize to unit quaternion."""
    n = float(qnorm(q)) ** 0.5
    if n < 1e-30:
        return Quat(1.0, 0.0, 0.0, 0.0)
    return Quat(q.w/n, q.x/n, q.y/n, q.z/n)

def hopf_balance_error(q):
    """
    |W^2 - RGB^2| where W = re(q), RGB^2 = imI^2 + imJ^2 + imK^2.
    For a unit quaternion, Hopf balance means W^2 = RGB^2 = 1/2.
    """
    w2 = q.w ** 2
    rgb2 = q.x**2 + q.y**2 + q.z**2
    return abs(w2 - rgb2)

# =============================================================================
# Four-square decomposition (Lagrange)
# =============================================================================

def four_square_canonical(n):
    """
    Find the lexicographically largest (a >= b >= c >= d >= 0)
    decomposition of n = a^2 + b^2 + c^2 + d^2.
    This is Walter's canonical choice.
    """
    import math
    max_a = int(math.isqrt(n))
    for a in range(max_a, -1, -1):
        rem_a = n - a*a
        if rem_a < 0:
            continue
        max_b = min(a, int(math.isqrt(rem_a)))
        for b in range(max_b, -1, -1):
            rem_b = rem_a - b*b
            if rem_b < 0:
                continue
            max_c = min(b, int(math.isqrt(rem_b)))
            for c in range(max_c, -1, -1):
                rem_c = rem_b - c*c
                if rem_c < 0:
                    continue
                d_sq = rem_c
                d = int(math.isqrt(d_sq))
                if d*d == d_sq and d <= c:
                    return (a, b, c, d)
    return None  # Should never happen by Lagrange's theorem

# =============================================================================
# Prime generation
# =============================================================================

def sieve_primes(limit):
    """Sieve of Eratosthenes up to limit."""
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False
    for i in range(2, int(limit**0.5) + 1):
        if is_prime[i]:
            for j in range(i*i, limit + 1, i):
                is_prime[j] = False
    return [i for i in range(2, limit + 1) if is_prime[i]]

# =============================================================================
# Walter's construction
# =============================================================================

def hurwitz_carrier(p):
    """
    The Hurwitz carrier: q_hat_p = [a,b,c,d]/sqrt(p)
    where p = a^2 + b^2 + c^2 + d^2 (canonical decomposition).
    """
    a, b, c, d = four_square_canonical(p)
    sp = float(p) ** 0.5
    return Quat(a/sp, b/sp, c/sp, d/sp)

def s_encoding(p, sigma, t):
    """
    Walter's s-encoding of prime p at s = sigma + it:
    enc(p,s) = (p^{-sigma}, sqrt(1-p^{-2sigma})*sin(-t*ln(p)),
                sqrt(1-p^{-2sigma})*cos(-t*ln(p)), 0)
    """
    p_neg_sigma = float(p) ** (-sigma)
    p_neg_2sigma = p_neg_sigma ** 2
    rgb_magnitude = (1.0 - p_neg_2sigma) ** 0.5 if p_neg_2sigma < 1.0 else 0.0
    phase = -t * np.log(float(p))
    return Quat(
        w = p_neg_sigma,
        x = rgb_magnitude * np.sin(phase),
        y = rgb_magnitude * np.cos(phase),
        z = 0.0
    )

def euler_factor(p, sigma, t):
    """
    Hurwitz-s Euler factor: F(p,s) = enc(p,s) * q_hat_p
    """
    enc = s_encoding(p, sigma, t)
    carrier = hurwitz_carrier(p)
    return qmul(enc, carrier)

def quaternionic_euler_product(primes, sigma, t):
    """
    Q_N(s) = F(p_1,s) * F(p_2,s) * ... * F(p_N,s)
    Running product on S^3.
    """
    Q = Quat(1.0, 0.0, 0.0, 0.0)  # identity
    for p in primes:
        F = euler_factor(p, sigma, t)
        Q = qmul(Q, F)
        # Renormalize periodically to prevent floating point drift
        Q = qnormalize(Q)
    return Q

def classical_partial_euler(primes, s):
    """
    Classical partial Euler product: zeta_N(s) = prod_p (1 - p^{-s})^{-1}
    Returns a complex number (using mpmath for precision).
    """
    result = mpmath.mpf(1) + mpmath.mpf(0)*1j
    for p in primes:
        factor = 1 / (1 - mpmath.power(p, -s))
        result *= factor
    return result

def complex_plane_lift_product(primes, s):
    """
    The complex-plane lift from the paper:
    Q_N^{C}(s) = prod_p (1-p^{-s})^{-1} / |(1-p^{-s})^{-1}|
    = zeta_N(s) / |zeta_N(s)|
    
    This is the simpler lift (lives in S^1 subset S^3).
    """
    Q = Quat(1.0, 0.0, 0.0, 0.0)
    for p in primes:
        factor = 1 / (1 - mpmath.power(p, -s))
        magnitude = abs(factor)
        if magnitude > 1e-30:
            normalized = factor / magnitude
            re_part = float(mpmath.re(normalized))
            im_part = float(mpmath.im(normalized))
            q_factor = Quat(re_part, im_part, 0.0, 0.0)
            Q = qmul(Q, q_factor)
            Q = qnormalize(Q)
    return Q

# =============================================================================
# EXPERIMENT 1: Projection comparison
# =============================================================================

def experiment_projection(num_zeros=20, prime_counts=[100, 500, 1000, 5000]):
    """
    For each zero ordinate t_n:
    - Compute Q_N(1/2 + i*t_n) via Hurwitz-s construction
    - Project to C: take (re, imI) components
    - Compute zeta_N(1/2 + i*t_n) classically
    - Compute zeta_N/|zeta_N| (the phase)
    - Compare: does projection of Q converge to phase of zeta?
    
    Also compute for the complex-plane lift for comparison.
    """
    print("=" * 70)
    print("EXPERIMENT 1: PROJECTION COMPARISON")
    print("Does the Hurwitz-s Q_N(s) project to the classical zeta?")
    print("=" * 70)
    
    all_primes = sieve_primes(60000)
    
    results = []
    
    for n in range(1, num_zeros + 1):
        t = float(mpmath.im(mpmath.zetazero(n)))
        s = mpmath.mpf(0.5) + t * 1j
        
        print(f"\nZero #{n}: t = {t:.6f}")
        print(f"  {'Primes':>8} | {'|Q_proj - phase(zeta)|':>22} | {'|Q_cp - phase(zeta)|':>22} | {'Hopf err (Hurwitz)':>18} | {'Hopf err (CP)':>14}")
        print(f"  {'-'*8}-+-{'-'*22}-+-{'-'*22}-+-{'-'*18}-+-{'-'*14}")
        
        for N in prime_counts:
            primes = all_primes[:N]
            
            # Hurwitz-s quaternionic product
            Q_hurwitz = quaternionic_euler_product(primes, 0.5, t)
            
            # Complex-plane lift
            Q_cp = complex_plane_lift_product(primes, s)
            
            # Classical partial Euler product
            zeta_N = classical_partial_euler(primes, s)
            zeta_mag = abs(zeta_N)
            
            if zeta_mag > 1e-30:
                zeta_phase = zeta_N / zeta_mag
                phase_re = float(mpmath.re(zeta_phase))
                phase_im = float(mpmath.im(zeta_phase))
            else:
                # At a zero, the magnitude → 0, phase is undefined
                phase_re = 0.0
                phase_im = 0.0
            
            # Projection of Hurwitz Q to C: (w, x) components
            proj_re = Q_hurwitz.w
            proj_im = Q_hurwitz.x
            
            # Distance between projection and phase of zeta
            hurwitz_proj_error = ((proj_re - phase_re)**2 + (proj_im - phase_im)**2) ** 0.5
            
            # Distance between complex-plane lift and phase of zeta
            cp_proj_error = ((Q_cp.w - phase_re)**2 + (Q_cp.x - phase_im)**2) ** 0.5
            
            # Hopf balance errors
            hopf_hurwitz = hopf_balance_error(Q_hurwitz)
            hopf_cp = hopf_balance_error(Q_cp)
            
            print(f"  {N:>8} | {hurwitz_proj_error:>22.10f} | {cp_proj_error:>22.10f} | {hopf_hurwitz:>18.10f} | {hopf_cp:>14.10f}")
            
            results.append({
                'zero_n': n, 't': t, 'N_primes': N,
                'hurwitz_proj_error': hurwitz_proj_error,
                'cp_proj_error': cp_proj_error,
                'hopf_hurwitz': hopf_hurwitz,
                'hopf_cp': hopf_cp,
                'zeta_magnitude': float(zeta_mag),
                'Q_hurwitz': {'w': Q_hurwitz.w, 'x': Q_hurwitz.x, 'y': Q_hurwitz.y, 'z': Q_hurwitz.z},
                'Q_cp': {'w': Q_cp.w, 'x': Q_cp.x, 'y': Q_cp.y, 'z': Q_cp.z},
                'zeta_phase': {'re': phase_re, 'im': phase_im},
            })
    
    return results

# =============================================================================
# EXPERIMENT 2: Hopf balance at zeros vs controls
# =============================================================================

def experiment_hopf_balance(num_zeros=100, num_controls=100, N_primes=5000):
    """
    Walter's central claim: Q(s) is more Hopf-balanced at zero ordinates
    than at control points.
    
    Test for BOTH the Hurwitz-s lift and the complex-plane lift.
    """
    print("\n" + "=" * 70)
    print("EXPERIMENT 2: HOPF BALANCE AT ZEROS VS CONTROLS")
    print(f"Using {N_primes} primes, {num_zeros} zeros, {num_controls} controls")
    print("=" * 70)
    
    all_primes = sieve_primes(60000)
    primes = all_primes[:N_primes]
    
    # Get zero ordinates
    zeros_t = []
    for n in range(1, num_zeros + 1):
        t = float(mpmath.im(mpmath.zetazero(n)))
        zeros_t.append(t)
    
    # Generate control points (midpoints between consecutive zeros)
    controls_t = []
    for i in range(min(num_controls, len(zeros_t) - 1)):
        mid = (zeros_t[i] + zeros_t[i+1]) / 2.0
        controls_t.append(mid)
    
    # Measure Hopf balance at zeros
    print("\nComputing Hopf balance at zero ordinates...")
    zero_hopf_hurwitz = []
    zero_hopf_cp = []
    for i, t in enumerate(zeros_t):
        if (i+1) % 20 == 0:
            print(f"  ...zero {i+1}/{num_zeros}")
        s = mpmath.mpf(0.5) + t * 1j
        Q_h = quaternionic_euler_product(primes, 0.5, t)
        Q_c = complex_plane_lift_product(primes, s)
        zero_hopf_hurwitz.append(hopf_balance_error(Q_h))
        zero_hopf_cp.append(hopf_balance_error(Q_c))
    
    # Measure Hopf balance at controls
    print("Computing Hopf balance at control points...")
    ctrl_hopf_hurwitz = []
    ctrl_hopf_cp = []
    for i, t in enumerate(controls_t):
        if (i+1) % 20 == 0:
            print(f"  ...control {i+1}/{len(controls_t)}")
        s = mpmath.mpf(0.5) + t * 1j
        Q_h = quaternionic_euler_product(primes, 0.5, t)
        Q_c = complex_plane_lift_product(primes, s)
        ctrl_hopf_hurwitz.append(hopf_balance_error(Q_h))
        ctrl_hopf_cp.append(hopf_balance_error(Q_c))
    
    # Statistics
    mean_zh = np.mean(zero_hopf_hurwitz)
    mean_ch = np.mean(ctrl_hopf_hurwitz)
    mean_zc = np.mean(zero_hopf_cp)
    mean_cc = np.mean(ctrl_hopf_cp)
    
    std_zh = np.std(zero_hopf_hurwitz)
    std_ch = np.std(ctrl_hopf_hurwitz)
    std_zc = np.std(zero_hopf_cp)
    std_cc = np.std(ctrl_hopf_cp)
    
    print(f"\n{'':>30} | {'Mean':>10} | {'Std':>10} | {'Delta':>10}")
    print(f"  {'-'*30}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}")
    print(f"  {'Hurwitz lift - zeros':>30} | {mean_zh:>10.6f} | {std_zh:>10.6f} |")
    print(f"  {'Hurwitz lift - controls':>30} | {mean_ch:>10.6f} | {std_ch:>10.6f} | {mean_zh - mean_ch:>+10.6f}")
    print(f"  {'Complex lift - zeros':>30} | {mean_zc:>10.6f} | {std_zc:>10.6f} |")
    print(f"  {'Complex lift - controls':>30} | {mean_cc:>10.6f} | {std_cc:>10.6f} | {mean_zc - mean_cc:>+10.6f}")
    
    print(f"\n  Hurwitz lift: zeros {'MORE' if mean_zh < mean_ch else 'LESS'} balanced than controls (delta = {mean_zh - mean_ch:+.6f})")
    print(f"  Complex lift: zeros {'MORE' if mean_zc < mean_cc else 'LESS'} balanced than controls (delta = {mean_zc - mean_cc:+.6f})")
    
    return {
        'hurwitz': {'zero_mean': mean_zh, 'zero_std': std_zh, 'ctrl_mean': mean_ch, 'ctrl_std': std_ch},
        'complex': {'zero_mean': mean_zc, 'zero_std': std_zc, 'ctrl_mean': mean_cc, 'ctrl_std': std_cc},
    }

# =============================================================================
# EXPERIMENT 3: Fine-grained convergence diagnostic
# =============================================================================

def experiment_convergence(zero_n=1, prime_steps=range(50, 5001, 50)):
    """
    sasenchal's question: shouldn't the signal get stronger with more primes?
    
    Measure Hopf balance error at a single zero ordinate as we add primes,
    every 50 primes from 50 to 5000. Plot the trajectory.
    """
    print("\n" + "=" * 70)
    print(f"EXPERIMENT 3: CONVERGENCE TRAJECTORY (zero #{zero_n})")
    print("Hopf balance error vs number of primes, fine-grained")
    print("=" * 70)
    
    t = float(mpmath.im(mpmath.zetazero(zero_n)))
    s = mpmath.mpf(0.5) + t * 1j
    
    # Also pick a control point (midpoint to next zero)
    t_next = float(mpmath.im(mpmath.zetazero(zero_n + 1)))
    t_ctrl = (t + t_next) / 2.0
    s_ctrl = mpmath.mpf(0.5) + t_ctrl * 1j
    
    all_primes = sieve_primes(60000)
    
    print(f"\n  Zero ordinate: t = {t:.6f}")
    print(f"  Control point: t = {t_ctrl:.6f}")
    print(f"\n  {'N primes':>10} | {'Hopf err (zero)':>16} | {'Hopf err (ctrl)':>16} | {'Delta':>10} | {'Signal?':>8}")
    print(f"  {'-'*10}-+-{'-'*16}-+-{'-'*16}-+-{'-'*10}-+-{'-'*8}")
    
    trajectory = []
    
    for N in prime_steps:
        primes = all_primes[:N]
        
        Q_zero = quaternionic_euler_product(primes, 0.5, t)
        Q_ctrl = quaternionic_euler_product(primes, 0.5, t_ctrl)
        
        he_zero = hopf_balance_error(Q_zero)
        he_ctrl = hopf_balance_error(Q_ctrl)
        delta = he_zero - he_ctrl
        signal = "YES" if delta < 0 else "no"
        
        trajectory.append({'N': N, 'hopf_zero': he_zero, 'hopf_ctrl': he_ctrl, 'delta': delta})
        
        if N % 500 == 0 or N <= 100:
            print(f"  {N:>10} | {he_zero:>16.10f} | {he_ctrl:>16.10f} | {delta:>+10.6f} | {signal:>8}")
    
    # Summary
    neg_count = sum(1 for t in trajectory if t['delta'] < 0)
    total = len(trajectory)
    print(f"\n  Signal (delta < 0) in {neg_count}/{total} steps ({100*neg_count/total:.1f}%)")
    
    return trajectory

# =============================================================================
# EXPERIMENT 4: The canonicity question
# =============================================================================

def experiment_canonicity(test_primes=[5, 7, 11, 13, 17, 29, 37, 41], zero_n=1, N_primes=500):
    """
    sasenchal's question: different four-square decompositions give different Q.
    Does Hopf balance depend on which decomposition we use?
    
    For small primes with multiple decompositions, try ALL decompositions
    and see if the Hopf balance error changes significantly.
    """
    import math
    
    print("\n" + "=" * 70)
    print("EXPERIMENT 4: CANONICITY — DOES THE FOUR-SQUARE CHOICE MATTER?")
    print("=" * 70)
    
    t = float(mpmath.im(mpmath.zetazero(zero_n)))
    
    def all_four_square(n):
        """Find ALL decompositions n = a^2+b^2+c^2+d^2 with a>=b>=c>=d>=0."""
        results = []
        max_a = int(math.isqrt(n))
        for a in range(max_a, -1, -1):
            rem_a = n - a*a
            if rem_a < 0: continue
            max_b = min(a, int(math.isqrt(rem_a)))
            for b in range(max_b, -1, -1):
                rem_b = rem_a - b*b
                if rem_b < 0: continue
                max_c = min(b, int(math.isqrt(rem_b)))
                for c in range(max_c, -1, -1):
                    d_sq = rem_b - c*c
                    if d_sq < 0: continue
                    d = int(math.isqrt(d_sq))
                    if d*d == d_sq and d <= c:
                        results.append((a, b, c, d))
        return results
    
    all_primes = sieve_primes(5000)
    base_primes = all_primes[:N_primes]
    
    print(f"\n  Testing with zero #{zero_n} (t = {t:.6f}), {N_primes} primes")
    
    for p in test_primes:
        decomps = all_four_square(p)
        if len(decomps) <= 1:
            print(f"\n  p={p}: only 1 decomposition {decomps[0]} — no test needed")
            continue
        
        print(f"\n  p={p}: {len(decomps)} decompositions")
        hopf_errors = []
        
        for dec in decomps:
            a, b, c, d = dec
            sp = float(p) ** 0.5
            custom_carrier = Quat(a/sp, b/sp, c/sp, d/sp)
            
            # Build Q with this carrier for p, canonical for all others
            Q = Quat(1.0, 0.0, 0.0, 0.0)
            for pp in base_primes:
                enc = s_encoding(pp, 0.5, t)
                if pp == p:
                    F = qmul(enc, custom_carrier)
                else:
                    carrier = hurwitz_carrier(pp)
                    F = qmul(enc, carrier)
                Q = qmul(Q, F)
                Q = qnormalize(Q)
            
            he = hopf_balance_error(Q)
            hopf_errors.append(he)
            print(f"    {dec} → Hopf error = {he:.10f}")
        
        spread = max(hopf_errors) - min(hopf_errors)
        print(f"    Spread: {spread:.10f} ({'SENSITIVE' if spread > 0.01 else 'robust'})")

# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    print("GEOMETRIC ZERO BRIDGE EXPERIMENT")
    print("Testing Walter's quaternionic Euler product construction")
    print("=" * 70)
    
    # Pre-compute four-square decompositions for first few primes as sanity check
    print("\nSanity check — four-square decompositions:")
    for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]:
        dec = four_square_canonical(p)
        verify = sum(x**2 for x in dec)
        print(f"  {p} = {dec[0]}² + {dec[1]}² + {dec[2]}² + {dec[3]}² = {verify} {'✓' if verify == p else '✗'}")
    
    # Run experiments
    print("\n")
    
    # Experiment 1: Projection (small — 10 zeros, key prime counts)
    results_proj = experiment_projection(num_zeros=10, prime_counts=[100, 500, 1000, 3000, 5000])
    
    # Experiment 2: Hopf balance (medium — 50 zeros vs 50 controls)
    results_hopf = experiment_hopf_balance(num_zeros=50, num_controls=50, N_primes=5000)
    
    # Experiment 3: Convergence trajectory
    results_conv = experiment_convergence(zero_n=1, prime_steps=range(50, 5001, 50))
    
    # Experiment 4: Canonicity
    experiment_canonicity()
    
    # Save results
    output = {
        'projection': results_proj,
        'hopf_balance': results_hopf,
        'convergence': results_conv,
    }
    
    with open('/tmp/geometric-zero-rh/bridge_results.json', 'w') as f:
        json.dump(output, f, indent=2, default=str)
    
    print("\n\nResults saved to /tmp/geometric-zero-rh/bridge_results.json")
    print("\nDone.")
