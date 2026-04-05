#!/usr/bin/env python3
"""
Complex-Plane Lift Experiments — The Lift That Works

The bridge experiments showed that the Hurwitz-s lift doesn't project
to classical zeta, but the complex-plane lift matches exactly. This
script explores the complex-plane lift in depth:

1. PHASE BEHAVIOR NEAR ZEROS
   How does the phase ζ_N(s)/|ζ_N(s)| behave as s approaches a zero?
   Does it rotate? Does it approach a specific angle?

2. HOPF BALANCE ON S¹
   For the complex-plane lift (living in S¹ ⊂ S³), Hopf balance means
   |re| = |im|, i.e. the phase angle is ±π/4 or ±3π/4. Does the
   partial Euler product's phase approach these angles at zeros?

3. PHASE CONVERGENCE
   Does arg(ζ_N(s)) converge as N → ∞ on the critical line?
   This is the precise question Walter needs answered.

4. OFF-LINE vs ON-LINE
   Compare phase behavior at σ=0.5 vs σ≠0.5. Does the critical
   line have special phase properties?

5. ZERO DETECTION VIA PHASE ROTATION RATE
   Near a zero, the phase rotates rapidly. Can we detect zeros
   by measuring d(arg(ζ_N))/dt?
"""

import mpmath
import numpy as np
import json
import sys

mpmath.mp.dps = 30

# =============================================================================
# Utilities
# =============================================================================

def sieve_primes(limit):
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False
    for i in range(2, int(limit**0.5) + 1):
        if is_prime[i]:
            for j in range(i*i, limit + 1, i):
                is_prime[j] = False
    return [i for i in range(2, limit + 1) if is_prime[i]]

def partial_euler(primes, s):
    """Classical partial Euler product ζ_N(s) = ∏(1-p^{-s})^{-1}."""
    result = mpmath.mpc(1, 0)
    for p in primes:
        result *= 1 / (1 - mpmath.power(p, -s))
    return result

def phase_of(z):
    """Normalized phase z/|z| as (re, im). Returns (0,0) if |z| ≈ 0."""
    mag = abs(z)
    if mag < 1e-30:
        return (0.0, 0.0)
    normalized = z / mag
    return (float(mpmath.re(normalized)), float(mpmath.im(normalized)))

def angle_of(z):
    """arg(z) in radians."""
    return float(mpmath.arg(z))

def hopf_balance_s1(re_part, im_part):
    """
    On S¹ ⊂ S³ (j=k=0), Hopf balance means re² = im².
    Error = |re² - im²|. Perfect balance at ±π/4, ±3π/4.
    """
    return abs(re_part**2 - im_part**2)

# =============================================================================
# EXPERIMENT 1: Phase behavior near zeros
# =============================================================================

def experiment_phase_near_zeros(num_zeros=20, N_primes=5000):
    """
    For each zero, scan t in a small window around the zero ordinate.
    Measure: phase angle, Hopf balance error, |ζ_N|.
    """
    print("=" * 70)
    print("EXPERIMENT 1: PHASE BEHAVIOR NEAR ZEROS")
    print(f"Using {N_primes} primes, scanning ±1.0 around each zero")
    print("=" * 70)

    all_primes = sieve_primes(60000)
    primes = all_primes[:N_primes]

    results = []

    for n in range(1, num_zeros + 1):
        t_zero = float(mpmath.im(mpmath.zetazero(n)))
        
        # Scan window: 21 points in [t_zero - 1, t_zero + 1]
        window = np.linspace(t_zero - 1.0, t_zero + 1.0, 41)
        
        print(f"\nZero #{n}: t = {t_zero:.6f}")
        print(f"  {'t':>12} | {'|ζ_N|':>10} | {'arg(ζ_N)':>10} | {'Hopf err':>10} | {'phase_re':>10} | {'phase_im':>10}")
        print(f"  {'-'*12}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}")
        
        zero_data = {'zero_n': n, 't_zero': t_zero, 'scan': []}

        for t in window:
            s = mpmath.mpf(0.5) + t * 1j
            zeta_N = partial_euler(primes, s)
            mag = float(abs(zeta_N))
            arg_val = angle_of(zeta_N)
            re_p, im_p = phase_of(zeta_N)
            hb = hopf_balance_s1(re_p, im_p)

            zero_data['scan'].append({
                't': float(t), 'magnitude': mag, 'argument': arg_val,
                'phase_re': re_p, 'phase_im': im_p, 'hopf_error': hb
            })

            # Print every 4th point and always the center
            if abs(t - t_zero) < 0.03 or len(zero_data['scan']) % 4 == 0:
                marker = " ← ZERO" if abs(t - t_zero) < 0.03 else ""
                print(f"  {t:>12.6f} | {mag:>10.4f} | {arg_val:>+10.4f} | {hb:>10.6f} | {re_p:>+10.6f} | {im_p:>+10.6f}{marker}")

        results.append(zero_data)

    return results


# =============================================================================
# EXPERIMENT 2: Phase convergence as N → ∞
# =============================================================================

def experiment_phase_convergence(zero_ns=[1, 5, 10, 20], max_primes=10000, step=100):
    """
    The key question: does arg(ζ_N(s)) converge as N → ∞?
    
    Measure arg(ζ_N(1/2 + it)) for increasing N, at several zero
    ordinates AND control points.
    """
    print("\n" + "=" * 70)
    print("EXPERIMENT 2: PHASE CONVERGENCE — does arg(ζ_N) stabilize?")
    print(f"Primes from {step} to {max_primes}, step {step}")
    print("=" * 70)

    all_primes = sieve_primes(max_primes + 1000)
    
    results = {}

    for n in zero_ns:
        t_zero = float(mpmath.im(mpmath.zetazero(n)))
        t_next = float(mpmath.im(mpmath.zetazero(n + 1)))
        t_ctrl = (t_zero + t_next) / 2.0

        print(f"\nZero #{n}: t_zero = {t_zero:.6f}, t_ctrl = {t_ctrl:.6f}")
        print(f"  {'N primes':>10} | {'arg(ζ) zero':>12} | {'arg(ζ) ctrl':>12} | {'Δarg zero':>10} | {'Δarg ctrl':>10} | {'|ζ| zero':>10} | {'|ζ| ctrl':>10}")
        print(f"  {'-'*10}-+-{'-'*12}-+-{'-'*12}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}")

        trajectory = []
        prev_arg_zero = None
        prev_arg_ctrl = None

        for N in range(step, max_primes + 1, step):
            primes = all_primes[:N]
            
            s_zero = mpmath.mpf(0.5) + t_zero * 1j
            s_ctrl = mpmath.mpf(0.5) + t_ctrl * 1j

            zeta_zero = partial_euler(primes, s_zero)
            zeta_ctrl = partial_euler(primes, s_ctrl)

            arg_zero = angle_of(zeta_zero)
            arg_ctrl = angle_of(zeta_ctrl)
            mag_zero = float(abs(zeta_zero))
            mag_ctrl = float(abs(zeta_ctrl))

            d_arg_zero = arg_zero - prev_arg_zero if prev_arg_zero is not None else 0.0
            d_arg_ctrl = arg_ctrl - prev_arg_ctrl if prev_arg_ctrl is not None else 0.0

            # Unwrap phase jumps
            if d_arg_zero > np.pi: d_arg_zero -= 2*np.pi
            if d_arg_zero < -np.pi: d_arg_zero += 2*np.pi
            if d_arg_ctrl > np.pi: d_arg_ctrl -= 2*np.pi
            if d_arg_ctrl < -np.pi: d_arg_ctrl += 2*np.pi

            trajectory.append({
                'N': N,
                'arg_zero': arg_zero, 'arg_ctrl': arg_ctrl,
                'd_arg_zero': d_arg_zero, 'd_arg_ctrl': d_arg_ctrl,
                'mag_zero': mag_zero, 'mag_ctrl': mag_ctrl,
            })

            if N % (step * 5) == 0 or N == step:
                print(f"  {N:>10} | {arg_zero:>+12.6f} | {arg_ctrl:>+12.6f} | {d_arg_zero:>+10.6f} | {d_arg_ctrl:>+10.6f} | {mag_zero:>10.4f} | {mag_ctrl:>10.4f}")

            prev_arg_zero = arg_zero
            prev_arg_ctrl = arg_ctrl

        # Measure convergence: std of arg in last 20% of trajectory
        last_20pct = trajectory[int(len(trajectory)*0.8):]
        arg_std_zero = np.std([t['arg_zero'] for t in last_20pct])
        arg_std_ctrl = np.std([t['arg_ctrl'] for t in last_20pct])
        mag_mean_zero = np.mean([t['mag_zero'] for t in last_20pct])
        
        print(f"\n  Phase stability (std of arg in last 20%):")
        print(f"    At zero: std = {arg_std_zero:.6f}")
        print(f"    At ctrl: std = {arg_std_ctrl:.6f}")
        print(f"    Zero {'MORE' if arg_std_zero < arg_std_ctrl else 'LESS'} stable")
        print(f"  Mean |ζ_N| at zero (last 20%): {mag_mean_zero:.6f}")

        results[f'zero_{n}'] = {
            't_zero': t_zero, 't_ctrl': t_ctrl,
            'trajectory': trajectory,
            'arg_std_zero': arg_std_zero,
            'arg_std_ctrl': arg_std_ctrl,
        }

    return results


# =============================================================================
# EXPERIMENT 3: Off-line vs on-line phase behavior
# =============================================================================

def experiment_critical_line_special(zero_n=1, N_primes=5000, sigmas=[0.3, 0.4, 0.5, 0.6, 0.7]):
    """
    Walter claims σ=1/2 is special. Test: measure phase properties
    at different σ values for the same t (zero ordinate).
    """
    print("\n" + "=" * 70)
    print("EXPERIMENT 3: IS THE CRITICAL LINE SPECIAL FOR PHASE?")
    print(f"Zero #{zero_n}, {N_primes} primes, σ ∈ {sigmas}")
    print("=" * 70)

    all_primes = sieve_primes(60000)
    primes = all_primes[:N_primes]
    
    t = float(mpmath.im(mpmath.zetazero(zero_n)))
    
    print(f"\n  t = {t:.6f}")
    print(f"\n  {'σ':>6} | {'|ζ_N|':>12} | {'arg(ζ_N)':>12} | {'Hopf err':>10} | {'phase_re':>10} | {'phase_im':>10}")
    print(f"  {'-'*6}-+-{'-'*12}-+-{'-'*12}-+-{'-'*10}-+-{'-'*10}-+-{'-'*10}")
    
    results = []
    for sigma in sigmas:
        s = mpmath.mpf(sigma) + t * 1j
        zeta_N = partial_euler(primes, s)
        mag = float(abs(zeta_N))
        arg_val = angle_of(zeta_N)
        re_p, im_p = phase_of(zeta_N)
        hb = hopf_balance_s1(re_p, im_p)
        
        marker = " ← critical line" if abs(sigma - 0.5) < 0.01 else ""
        print(f"  {sigma:>6.2f} | {mag:>12.6f} | {arg_val:>+12.6f} | {hb:>10.6f} | {re_p:>+10.6f} | {im_p:>+10.6f}{marker}")
        
        results.append({
            'sigma': sigma, 'magnitude': mag, 'argument': arg_val,
            'hopf_error': hb, 'phase_re': re_p, 'phase_im': im_p
        })

    # Check: is σ=0.5 the minimum Hopf error?
    min_he = min(results, key=lambda r: r['hopf_error'])
    print(f"\n  Minimum Hopf error at σ = {min_he['sigma']} (error = {min_he['hopf_error']:.6f})")
    if abs(min_he['sigma'] - 0.5) < 0.01:
        print(f"  ✓ Critical line IS the most balanced")
    else:
        print(f"  ✗ Critical line is NOT the most balanced")

    # Do this for multiple zeros
    print(f"\n  Scanning 20 zeros: which σ has minimum Hopf error?")
    sigma_wins = {s: 0 for s in sigmas}
    
    for n in range(1, 21):
        t_n = float(mpmath.im(mpmath.zetazero(n)))
        best_sigma = None
        best_he = float('inf')
        for sigma in sigmas:
            s = mpmath.mpf(sigma) + t_n * 1j
            zeta_N = partial_euler(primes, s)
            re_p, im_p = phase_of(zeta_N)
            hb = hopf_balance_s1(re_p, im_p)
            if hb < best_he:
                best_he = hb
                best_sigma = sigma
        sigma_wins[best_sigma] += 1
    
    print(f"\n  σ value | Times it had lowest Hopf error (out of 20 zeros)")
    print(f"  {'-'*8}-+-{'-'*50}")
    for sigma in sigmas:
        bar = "█" * sigma_wins[sigma]
        marker = " ← critical line" if abs(sigma - 0.5) < 0.01 else ""
        print(f"  {sigma:>8.2f} | {sigma_wins[sigma]:>3} {bar}{marker}")

    return results


# =============================================================================
# EXPERIMENT 4: Zero detection via phase rotation rate
# =============================================================================

def experiment_phase_rotation(num_zeros=10, N_primes=5000):
    """
    Near a zero, ζ(s) passes through zero, so its phase rotates
    rapidly (it wraps around the origin). Measure |d arg(ζ_N)/dt|
    and see if it peaks at zero ordinates.
    """
    print("\n" + "=" * 70)
    print("EXPERIMENT 4: ZERO DETECTION VIA PHASE ROTATION RATE")
    print(f"{num_zeros} zeros, {N_primes} primes")
    print("=" * 70)

    all_primes = sieve_primes(60000)
    primes = all_primes[:N_primes]
    
    dt = 0.01  # small step for numerical derivative

    results = []
    
    print(f"\n  {'Zero #':>8} | {'t_zero':>12} | {'|darg/dt| at zero':>18} | {'|darg/dt| at ctrl':>18} | {'ratio':>8}")
    print(f"  {'-'*8}-+-{'-'*12}-+-{'-'*18}-+-{'-'*18}-+-{'-'*8}")
    
    for n in range(1, num_zeros + 1):
        t_zero = float(mpmath.im(mpmath.zetazero(n)))
        t_next = float(mpmath.im(mpmath.zetazero(n + 1)))
        t_ctrl = (t_zero + t_next) / 2.0
        
        # Phase rotation rate at zero
        s_minus = mpmath.mpf(0.5) + (t_zero - dt) * 1j
        s_plus = mpmath.mpf(0.5) + (t_zero + dt) * 1j
        arg_minus = angle_of(partial_euler(primes, s_minus))
        arg_plus = angle_of(partial_euler(primes, s_plus))
        d_arg = arg_plus - arg_minus
        if d_arg > np.pi: d_arg -= 2*np.pi
        if d_arg < -np.pi: d_arg += 2*np.pi
        rate_zero = abs(d_arg / (2*dt))
        
        # Phase rotation rate at control
        s_minus = mpmath.mpf(0.5) + (t_ctrl - dt) * 1j
        s_plus = mpmath.mpf(0.5) + (t_ctrl + dt) * 1j
        arg_minus = angle_of(partial_euler(primes, s_minus))
        arg_plus = angle_of(partial_euler(primes, s_plus))
        d_arg = arg_plus - arg_minus
        if d_arg > np.pi: d_arg -= 2*np.pi
        if d_arg < -np.pi: d_arg += 2*np.pi
        rate_ctrl = abs(d_arg / (2*dt))
        
        ratio = rate_zero / rate_ctrl if rate_ctrl > 1e-10 else float('inf')
        
        print(f"  {n:>8} | {t_zero:>12.6f} | {rate_zero:>18.6f} | {rate_ctrl:>18.6f} | {ratio:>8.2f}")
        
        results.append({
            'zero_n': n, 't_zero': t_zero, 't_ctrl': t_ctrl,
            'rate_zero': rate_zero, 'rate_ctrl': rate_ctrl, 'ratio': ratio
        })
    
    mean_ratio = np.mean([r['ratio'] for r in results if r['ratio'] < 100])
    faster_count = sum(1 for r in results if r['ratio'] > 1.0)
    
    print(f"\n  Phase rotates faster at zeros: {faster_count}/{len(results)}")
    print(f"  Mean ratio (zero/ctrl): {mean_ratio:.2f}x")
    
    return results


# =============================================================================
# EXPERIMENT 5: Magnitude behavior — does |ζ_N| dip at zeros?
# =============================================================================

def experiment_magnitude_dip(num_zeros=50, N_primes=5000):
    """
    The simplest test: does |ζ_N(1/2+it)| get smaller at zero ordinates
    than at control points? If so, the partial Euler product IS
    approaching zero — it's just not there yet with finite primes.
    """
    print("\n" + "=" * 70)
    print("EXPERIMENT 5: DOES |ζ_N| DIP AT ZERO ORDINATES?")
    print(f"{num_zeros} zeros, {N_primes} primes")
    print("=" * 70)

    all_primes = sieve_primes(60000)
    primes = all_primes[:N_primes]

    zero_mags = []
    ctrl_mags = []

    for n in range(1, num_zeros + 1):
        t_zero = float(mpmath.im(mpmath.zetazero(n)))
        t_next = float(mpmath.im(mpmath.zetazero(n + 1))) if n < num_zeros else t_zero + 2
        t_ctrl = (t_zero + t_next) / 2.0

        s_zero = mpmath.mpf(0.5) + t_zero * 1j
        s_ctrl = mpmath.mpf(0.5) + t_ctrl * 1j

        mag_zero = float(abs(partial_euler(primes, s_zero)))
        mag_ctrl = float(abs(partial_euler(primes, s_ctrl)))

        zero_mags.append(mag_zero)
        ctrl_mags.append(mag_ctrl)

    mean_z = np.mean(zero_mags)
    mean_c = np.mean(ctrl_mags)
    median_z = np.median(zero_mags)
    median_c = np.median(ctrl_mags)

    print(f"\n  |ζ_N| at zero ordinates: mean = {mean_z:.4f}, median = {median_z:.4f}")
    print(f"  |ζ_N| at control points: mean = {mean_c:.4f}, median = {median_c:.4f}")
    print(f"  Ratio (zero/ctrl): mean = {mean_z/mean_c:.4f}, median = {median_z/median_c:.4f}")
    
    if mean_z < mean_c:
        print(f"\n  ✓ |ζ_N| IS smaller at zeros (by {100*(1-mean_z/mean_c):.1f}%)")
        print(f"    This confirms partial products approach zero at zero ordinates.")
    else:
        print(f"\n  ✗ |ζ_N| is NOT smaller at zeros")

    # How many zeros have smaller magnitude than their control?
    dips = sum(1 for z, c in zip(zero_mags, ctrl_mags) if z < c)
    print(f"  Individual dips: {dips}/{num_zeros} zeros have |ζ_N| < control ({100*dips/num_zeros:.0f}%)")

    return {'zero_mags': zero_mags, 'ctrl_mags': ctrl_mags}


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    print("COMPLEX-PLANE LIFT EXPERIMENTS")
    print("The lift that actually works — deep exploration")
    print("=" * 70)

    # Experiment 1: Phase behavior near zeros (small — 5 zeros for detail)
    results_phase = experiment_phase_near_zeros(num_zeros=5, N_primes=5000)

    # Experiment 2: Phase convergence (4 zeros, up to 10k primes)
    results_conv = experiment_phase_convergence(zero_ns=[1, 5, 10, 20], max_primes=10000, step=200)

    # Experiment 3: Critical line special?
    results_critical = experiment_critical_line_special(zero_n=1, N_primes=5000)

    # Experiment 4: Phase rotation rate
    results_rotation = experiment_phase_rotation(num_zeros=10, N_primes=5000)

    # Experiment 5: Magnitude dip
    results_magnitude = experiment_magnitude_dip(num_zeros=50, N_primes=5000)

    # Save all results
    output = {
        'phase_near_zeros': results_phase,
        'phase_convergence': {k: {kk: vv for kk, vv in v.items() if kk != 'trajectory'} for k, v in results_conv.items()},
        'critical_line': results_critical,
        'phase_rotation': results_rotation,
        'magnitude_dip': {
            'zero_mags': results_magnitude['zero_mags'],
            'ctrl_mags': results_magnitude['ctrl_mags'],
        }
    }

    with open('/tmp/geometric-zero-rh/complex_plane_results.json', 'w') as f:
        json.dump(output, f, indent=2, default=str)

    print("\n\nResults saved to /tmp/geometric-zero-rh/complex_plane_results.json")
    print("Done.")
