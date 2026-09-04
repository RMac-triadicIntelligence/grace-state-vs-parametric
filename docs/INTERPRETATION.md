# Interpretation boundaries

These notes accompany the preserved source. They do not rewrite its predictions
or turn the quick workflow check into the full experiment.

## Deterministic attractors and noisy visits differ

The noisy update in `simulate_noisy()` is

$$
Y_{m+1}=\Pi_{[0,1]^2}\left(Y_m+\Delta t\,f(Y_m;k)
  +\eta\sqrt{\Delta t}\,Z_m\right),
\qquad Z_m\sim N(0,I).
$$

Here `eta` is the supplied `noise` amplitude, and the projection represents
`np.clip`. NumPy documents `standard_normal` as drawing samples with mean zero
and standard deviation one.
See [Generator.standard_normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.standard_normal.html).

For the ideal Gaussian model, a neighborhood of any finite increment has
positive probability. At nonzero noise amplitude, a sufficiently large
increment can therefore enter either threshold region even if deterministic
flow later leaves that region. This follows from the update equation; it does
not depend on there being a stable attractor inside the target region.

The source's claim that an absent attractor makes a threshold region
unreachable at every noise amplitude and duration does not follow from this
model. Nor does observing zero crossings prove an exactly zero crossing
probability. A finite sample can estimate behavior at its tested noise levels,
initial conditions, integration step, and horizon.

The added tests illustrate the transition-operator distinction with controlled
increments near `(+4,+4)` and `(-4,-4)` at noise amplitude `2.0`. That amplitude
is outside the original `[0.01, 0.03, 0.05, 0.10]` test levels. These are explicit
operator checks, not sampled frequencies and not results of the original
P1–P4 protocol.

## What is measured

`simulate_noisy()` returns immediately on the first target classification. It
does not require residence time, convergence, or continued persistence in the
region. A one-step visit is enough to count as a crossing.

`attractors_for_k()` classifies terminal points reached from a finite grid.
It is a sampled basin survey. Its labels do not constitute a formal proof of
global monostability or an exhaustive bifurcation analysis.

The stochastic arms use fixed open/closed initial points, rather than the
actual post-intervention state of each deterministic trajectory. Their return
rates should be interpreted under those supplied starting conditions.

## Basal production

With the supplied Hill exponent `n=6` and `alpha=0`, the origin remains a fixed
point. With positive `alpha`, the field at the origin becomes `(alpha, alpha)`.
Both properties are checked directly. The meaning of this term for another
architecture or for a human process requires its own evidence.

## Quick and full results

Quick mode reduces the basin grid, scan horizon, and stochastic sample/horizon.
It preserves the original deterministic arms and figure. Its JSON labels the
mode and all settings, and it does not run the source's original P1–P4 verdict.

Full mode uses the original functions, call order, scan values, deterministic
settings, stochastic settings, seed, verdict, and figure. It adds output
capture and a structured report. It has not been executed as part of this
repository assembly.

A future full run should retain both its counts and these interpretation
limits. A failed sample criterion is not by itself proof that a rare event is
impossible; a passing zero-hit criterion is not proof of irreversibility.
