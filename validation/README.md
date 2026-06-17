# SIM_Mass_Spring_Damper Validation

This folder contains analytic validation material for `SIM_Mass_Spring_Damper`.

The current validation case is free decay: the oscillator starts displaced from equilibrium with no applied external force.

![Free-decay validation comparison](../images/free_decay_validation.png)

## Free-Decay Equation

The governing equation is:

$$
m\ddot{x} + c\dot{x} + kx = 0
$$

Solving for acceleration:

$$
\ddot{x} = -\frac{c\dot{x} + kx}{m}
$$

The state-space form is:

$$
\dot{\mathbf{x}} =
\begin{bmatrix}
\dot{x} \\
\dot{v}
\end{bmatrix}
=
\begin{bmatrix}
v \\
-\frac{cv + kx}{m}
\end{bmatrix}
$$

## Default Expected Values

The default run uses:

| Quantity | Value | Units |
| --- | ---: | --- |
| $m$ | 1.0 | kg |
| $c$ | 1.0 | N*s/m |
| $k$ | 25.0 | N/m |
| $x_0$ | 0.10 | m |
| $v_0$ | 0.0 | m/s |

The derived quantities are:

$$
\omega_n = \sqrt{\frac{k}{m}} = 5.0\ \text{rad/s}
$$

$$
\zeta = \frac{c}{2\sqrt{km}} = 0.1
$$

$$
\alpha = \frac{c}{2m} = 0.5\ \text{s}^{-1}
$$

$$
\omega_d = \omega_n\sqrt{1-\zeta^2} = 4.9749371855331\ \text{rad/s}
$$

Because $\zeta < 1$, the default case is underdamped.

## Outputs

Static expected constants:

```text
validation/free_decay/validation.csv
```

Generated validation results:

```text
validation/free_decay/validation_results.csv
validation/free_decay/free_decay_compare.png
```

README image copy:

```text
images/free_decay_validation.png
```

See [free_decay/README.md](free_decay/README.md) for the detailed analytic solution and run commands.
