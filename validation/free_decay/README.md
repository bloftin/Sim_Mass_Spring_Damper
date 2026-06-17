# Free-Decay Analytic Validation

This validation case compares the Trick mass-spring-damper simulation against the closed-form free-decay solution.

![Free-decay validation comparison](../../images/free_decay_validation.png)

## Default Case

The default validation parameters match `RUN_Simple_Oscillator/input.py`:

| Quantity | Value | Units |
| --- | ---: | --- |
| $m$ | 1.0 | kg |
| $c$ | 1.0 | N*s/m |
| $k$ | 25.0 | N/m |
| $x_0$ | 0.10 | m |
| $v_0$ | 0.0 | m/s |
| $u(t)$ | 0.0 | N |

The governing equation is:

$$
m\ddot{x} + c\dot{x} + kx = 0
$$

or:

$$
\ddot{x} = -\frac{c\dot{x} + kx}{m}
$$

## Derived Quantities

Natural frequency:

$$
\omega_n = \sqrt{\frac{k}{m}}
$$

Damping ratio:

$$
\zeta = \frac{c}{2\sqrt{km}}
$$

Exponential decay rate:

$$
\alpha = \frac{c}{2m}
$$

Damped natural frequency for the underdamped case:

$$
\omega_d = \omega_n\sqrt{1-\zeta^2}
$$

For the default case:

| Quantity | Value | Units |
| --- | ---: | --- |
| $\omega_n$ | 5.0 | rad/s |
| $\zeta$ | 0.1 | -- |
| $\alpha$ | 0.5 | 1/s |
| $\omega_d$ | 4.9749371855331 | rad/s |

Because $\zeta < 1$, the default case is underdamped.

## Analytic Solution

For the underdamped free-decay case:

$$
x(t) = e^{-\alpha t}\left[A\cos(\omega_d t) + B\sin(\omega_d t)\right]
$$

with:

$$
A = x_0
$$

$$
B = \frac{v_0 + \alpha x_0}{\omega_d}
$$

Velocity is the derivative of displacement:

$$
v(t) = \dot{x}(t)
$$

Acceleration is computed from the equation of motion:

$$
a(t) = -\frac{cv(t) + kx(t)}{m}
$$

Mechanical energy is:

$$
E(t) = \frac{1}{2}mv(t)^2 + \frac{1}{2}kx(t)^2
$$

## Validation Outputs

The static expected constants are stored in:

```text
validation/free_decay/validation.csv
```

Running the validation script writes a fresh results file with error metrics:

```text
validation/free_decay/validation_results.csv
```

and a comparison plot:

```text
validation/free_decay/free_decay_compare.png
```

The README image is copied to:

```text
images/free_decay_validation.png
```

## Run Command

From `SIM_Mass_Spring_Damper`:

```bash
python3 scripts/compare_analytic_free_decay.py
```

Equivalent explicit command:

```bash
python3 scripts/compare_analytic_free_decay.py \
    RUN_Simple_Oscillator/log_osc.csv \
    --m 1.0 --c 1.0 --k 25.0 --x0 0.10 --v0 0.0
```
