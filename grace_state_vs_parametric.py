"""
GRACE: STATE PERTURBATION vs PARAMETRIC PERTURBATION
=====================================================

QUESTION
--------
In the original model, "grace" is an additive kick to the state variable r.
The vector field is identical before and after. That means the two basins are
separated by a *barrier*, and a barrier can be crossed by noise given enough
time. If the design claim is that the closed -> open transition is ABSENT from
the system's reachable dynamics -- not merely difficult -- then a state kick
does not implement it.

This script tests the alternative: grace as a change to a PARAMETER rather than
to the state. Under a parametric intervention the field itself is different
afterward, and the prior basin can cease to exist.

PREDICTIONS (stated before running; these are the falsification conditions)
--------------------------------------------------------------------------
P1. In the barrier regime (bistable), a closed system under noise WILL
    eventually cross to open on its own. Crossing fraction > 0.
    -> If it never crosses at any tested noise level, P1 is falsified.

P2. In the monostable-closed regime, a closed system under noise will NEVER
    cross, because no open attractor exists. Crossing fraction == 0 exactly.
    -> If it ever crosses, P2 is falsified and "absence" is not achieved.

P3. After a STATE kick (field unchanged, still bistable), noise WILL eventually
    return the system to closed. Return fraction > 0.
    -> Grace-as-state-kick is reversible. Not an epiphany.

P4. After a PARAMETRIC change into the monostable-open regime, noise will NEVER
    return the system to closed. Return fraction == 0 exactly.
    -> This is the "cannot un-see it" property.

If P2 and P4 both hold while P1 and P3 both show nonzero rates, the distinction
is real and the parametric form is the one that implements absence and
irreversibility.

A STRUCTURAL NOTE FOUND WHILE DESIGNING THIS
--------------------------------------------
The original model uses sigma(x) = gamma * x^n / (k^n + x^n), for which
sigma(0) = 0 exactly. Therefore (0, 0) is a fixed point for EVERY choice of
gamma, k, n, beta, delta. The closed state can never be annihilated by any
parameter change. Parametric grace is structurally impossible in the model as
originally written.

A small basal production term alpha is required. It is the minimal change that
makes the experiment possible at all. Interpretation: a system with exactly
zero baseline activity can only be pushed, never re-founded.

WHAT THIS DOES AND DOES NOT ESTABLISH
-------------------------------------
Establishes: that in a 2-D dynamical model, a parametric intervention can make
a transition unreachable-by-noise and irreversible, where a state intervention
cannot.

Does NOT establish: that any larger system's operator set has that property.
That is a reachability question about that system, not about this one. This
model is an existence proof for the mechanism, not evidence about any
implementation.

Dependencies: numpy, matplotlib. No scipy required (fixed-step integrator).
Runtime: roughly 1-3 minutes.
"""

import numpy as np
import matplotlib.pyplot as plt

RNG_SEED = 20260808

# ----------------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------------

GAMMA = 10.0
N_HILL = 6
BETA = 0.2
DELTA = 0.2
ALPHA = 0.01          # basal production -- see structural note above

K_ORIGINAL = 0.5      # the value in the original code (bistable / barrier)
K_CLOSED = 2.0        # candidate monostable-closed regime
K_OPEN = 0.2          # candidate monostable-open regime


def sigma(x, k, gamma=GAMMA, n=N_HILL):
    xn = np.power(np.clip(x, 0.0, None), n)
    return gamma * xn / (k**n + xn)


def field(state, k, alpha=ALPHA):
    """dr/dt, di/dt for the mutual-activation toggle."""
    r, i = state[..., 0], state[..., 1]
    dr = alpha + sigma(i, k) * (1.0 - r) - BETA * r
    di = alpha + sigma(r, k) * (1.0 - i) - DELTA * i
    return np.stack([dr, di], axis=-1)


def integrate(y0, k, t_end, dt=0.01, alpha=ALPHA):
    """Deterministic RK4. Returns times and trajectory."""
    n_steps = int(t_end / dt)
    t = np.linspace(0.0, t_end, n_steps + 1)
    y = np.zeros((n_steps + 1, 2))
    y[0] = y0
    for s in range(n_steps):
        cur = y[s]
        k1 = field(cur, k, alpha)
        k2 = field(cur + 0.5 * dt * k1, k, alpha)
        k3 = field(cur + 0.5 * dt * k2, k, alpha)
        k4 = field(cur + dt * k3, k, alpha)
        y[s + 1] = np.clip(cur + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4), 0.0, 1.0)
    return t, y


OPEN_THRESHOLD = 0.6      # above this in both variables => "open"
CLOSED_THRESHOLD = 0.3    # below this in both variables => "closed"


def classify(state):
    r, i = state[0], state[1]
    if r > OPEN_THRESHOLD and i > OPEN_THRESHOLD:
        return "open"
    if r < CLOSED_THRESHOLD and i < CLOSED_THRESHOLD:
        return "closed"
    return "intermediate"


# ----------------------------------------------------------------------------
# Step 1 -- locate the bifurcations by scanning basins (no symmetry assumed)
# ----------------------------------------------------------------------------

def attractors_for_k(k, grid=9, t_end=400.0, dt=0.02):
    """Integrate from a grid of initial conditions; report which attractors exist."""
    found = set()
    for r0 in np.linspace(0.02, 0.98, grid):
        for i0 in np.linspace(0.02, 0.98, grid):
            _, y = integrate(np.array([r0, i0]), k, t_end, dt)
            found.add(classify(y[-1]))
    return found


def scan_bifurcations(k_values):
    print("\n[1] BIFURCATION SCAN IN k")
    print("    k        attractors reachable from a 9x9 grid of initial states")
    print("    " + "-" * 62)
    regimes = {}
    for k in k_values:
        att = attractors_for_k(k)
        if att == {"closed"}:
            regime = "MONOSTABLE CLOSED  (open state does not exist)"
        elif att == {"open"}:
            regime = "MONOSTABLE OPEN    (closed state does not exist)"
        elif {"closed", "open"} <= att:
            regime = "BISTABLE           (barrier between two states)"
        else:
            regime = f"OTHER: {sorted(att)}"
        regimes[k] = regime
        print(f"    {k:5.2f}    {regime}")
    return regimes


# ----------------------------------------------------------------------------
# Step 2 -- deterministic arms
# ----------------------------------------------------------------------------

def deterministic_arms():
    print("\n[2] DETERMINISTIC ARMS  (start closed at (0.2, 0.1), intervene at t=25)")
    y0 = np.array([0.2, 0.1])
    t_end, t_int, dt = 100.0, 25.0, 0.01
    results = {}

    # Arm 0 -- original model, alpha = 0, no intervention
    _, y = integrate(y0, K_ORIGINAL, t_end, dt, alpha=0.0)
    results["A0 original, alpha=0, no intervention"] = y[-1]

    # Arm A -- control, basal model, no intervention
    t_a, y_a = integrate(y0, K_ORIGINAL, t_end, dt)
    results["A  control, no intervention"] = y_a[-1]

    # Arm B -- STATE grace: r += 0.5 at t=25, field unchanged
    _, y_pre = integrate(y0, K_ORIGINAL, t_int, dt)
    kicked = y_pre[-1].copy()
    kicked[0] = min(kicked[0] + 0.5, 1.0)
    _, y_post = integrate(kicked, K_ORIGINAL, t_end - t_int, dt)
    results["B  STATE grace (r += 0.5)"] = y_post[-1]

    # Arm C -- PARAMETRIC grace: k drops at t=25, state untouched
    _, y_pre_c = integrate(y0, K_ORIGINAL, t_int, dt)
    _, y_post_c = integrate(y_pre_c[-1].copy(), K_OPEN, t_end - t_int, dt)
    results["C  PARAMETRIC grace (k 0.5 -> 0.2)"] = y_post_c[-1]

    # Arm D -- the honest architecture: start monostable-closed, grace to monostable-open
    _, y_pre_d = integrate(y0, K_CLOSED, t_int, dt)
    _, y_post_d = integrate(y_pre_d[-1].copy(), K_OPEN, t_end - t_int, dt)
    results["D  PARAMETRIC grace (k 2.0 -> 0.2)"] = y_post_d[-1]

    for label, final in results.items():
        print(f"    {label:42s} -> r={final[0]:.3f} i={final[1]:.3f}  [{classify(final)}]")
    return results


# ----------------------------------------------------------------------------
# Step 3 -- stochastic tests (the ones that decide it)
# ----------------------------------------------------------------------------

def simulate_noisy(y0, k, t_end, noise, rng, dt=0.01, target=None):
    """Euler-Maruyama. Returns True if `target` classification is ever reached."""
    y = np.array(y0, dtype=float)
    sqdt = np.sqrt(dt)
    n_steps = int(t_end / dt)
    for _ in range(n_steps):
        y = y + dt * field(y, k) + noise * sqdt * rng.standard_normal(2)
        y = np.clip(y, 0.0, 1.0)
        if target is not None and classify(y) == target:
            return True
    return False


def stochastic_test(label, y0, k, target, noise_levels, n_runs, t_end, rng):
    print(f"\n    {label}")
    print(f"      k = {k}, horizon = {t_end}, {n_runs} runs per noise level")
    rates = {}
    for noise in noise_levels:
        hits = sum(
            simulate_noisy(y0, k, t_end, noise, rng, target=target)
            for _ in range(n_runs)
        )
        rate = hits / n_runs
        rates[noise] = rate
        print(f"      noise={noise:.3f}   reached '{target}' in {hits}/{n_runs}  ({rate:.0%})")
    return rates


def stochastic_tests():
    print("\n[3] STOCHASTIC TESTS")
    rng = np.random.default_rng(RNG_SEED)
    noise_levels = [0.01, 0.03, 0.05, 0.10]
    n_runs, t_end = 40, 300.0

    closed_start = np.array([0.05, 0.05])
    open_start = np.array([0.98, 0.98])

    print("\n  TEST 1 -- does the CLOSED system cross on its own?")
    p1 = stochastic_test("1a. BARRIER regime (bistable, k=0.5)  -- expect SOME crossings",
                         closed_start, K_ORIGINAL, "open", noise_levels, n_runs, t_end, rng)
    p2 = stochastic_test("1b. ABSENCE regime (monostable closed, k=2.0) -- expect ZERO",
                         closed_start, K_CLOSED, "open", noise_levels, n_runs, t_end, rng)

    print("\n  TEST 2 -- once open, does the system fall back?")
    p3 = stochastic_test("2a. after STATE grace (field unchanged, k=0.5) -- expect SOME returns",
                         open_start, K_ORIGINAL, "closed", noise_levels, n_runs, t_end, rng)
    p4 = stochastic_test("2b. after PARAMETRIC grace (k=0.2) -- expect ZERO",
                         open_start, K_OPEN, "closed", noise_levels, n_runs, t_end, rng)

    return p1, p2, p3, p4


# ----------------------------------------------------------------------------
# Verdict
# ----------------------------------------------------------------------------

def verdict(p1, p2, p3, p4):
    print("\n[4] VERDICT")
    checks = [
        ("P1  barrier regime leaks (closed -> open under noise)", max(p1.values()) > 0),
        ("P2  monostable-closed never leaks", max(p2.values()) == 0),
        ("P3  state grace is reversible (open -> closed under noise)", max(p3.values()) > 0),
        ("P4  parametric grace is irreversible", max(p4.values()) == 0),
    ]
    for label, passed in checks:
        print(f"    [{'PASS' if passed else 'FAIL'}]  {label}")

    if all(passed for _, passed in checks):
        print("""
    All four hold. The distinction is real:

      - A state perturbation crosses a BARRIER. The transition remains
        reachable by noise, and the result remains reversible by noise.
      - A parametric perturbation changes which attractors EXIST. Before it,
        the open state is absent -- unreachable at any noise amplitude, for
        any duration. After it, the closed state is absent -- no return.

    Grace as a jump from monostable-closed to monostable-open is therefore the
    form that implements 'absent, not forbidden' and 'cannot un-see it'.
    Grace as an additive state kick implements neither.""")
    else:
        print("""
    Not all predictions held. Before concluding anything about the mechanism,
    check: integration step size, the horizon (a rare crossing needs a long
    run), the classification thresholds, and whether the chosen k values are
    actually in the regimes the bifurcation scan reported.""")


# ----------------------------------------------------------------------------

def make_figure():
    y0 = np.array([0.2, 0.1])
    t_int, t_end, dt = 25.0, 100.0, 0.01
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5), sharey=True)

    t_a, y_a = integrate(y0, K_ORIGINAL, t_end, dt)
    axes[0].plot(t_a, y_a[:, 0], label="receptivity")
    axes[0].plot(t_a, y_a[:, 1], label="integration")
    axes[0].set_title("A. No intervention")

    t_pre, y_pre = integrate(y0, K_ORIGINAL, t_int, dt)
    kicked = y_pre[-1].copy()
    kicked[0] = min(kicked[0] + 0.5, 1.0)
    t_post, y_post = integrate(kicked, K_ORIGINAL, t_end - t_int, dt)
    tb = np.concatenate([t_pre, t_post + t_int])
    yb = np.vstack([y_pre, y_post])
    axes[1].plot(tb, yb[:, 0]); axes[1].plot(tb, yb[:, 1])
    axes[1].axvline(t_int, color="gray", ls=":")
    axes[1].set_title("B. State grace (r += 0.5)\nfield unchanged -- barrier crossed")

    t_pre_d, y_pre_d = integrate(y0, K_CLOSED, t_int, dt)
    t_post_d, y_post_d = integrate(y_pre_d[-1].copy(), K_OPEN, t_end - t_int, dt)
    td = np.concatenate([t_pre_d, t_post_d + t_int])
    yd = np.vstack([y_pre_d, y_post_d])
    axes[2].plot(td, yd[:, 0]); axes[2].plot(td, yd[:, 1])
    axes[2].axvline(t_int, color="gray", ls=":")
    axes[2].set_title("D. Parametric grace (k 2.0 -> 0.2)\nfield rewritten -- attractors change")

    for ax in axes:
        ax.set_xlabel("time"); ax.set_ylim(-0.05, 1.05); ax.grid(alpha=0.3)
    axes[0].set_ylabel("level"); axes[0].legend()
    plt.tight_layout()
    plt.savefig("grace_state_vs_parametric.png", dpi=140)
    print("\n    figure written to grace_state_vs_parametric.png")


if __name__ == "__main__":
    print(__doc__)
    scan_bifurcations([0.15, 0.20, 0.30, 0.40, 0.50, 0.80, 1.20, 2.00, 3.00])
    deterministic_arms()
    p1, p2, p3, p4 = stochastic_tests()
    verdict(p1, p2, p3, p4)
    make_figure()
