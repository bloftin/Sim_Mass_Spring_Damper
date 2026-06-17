# SIM_Mass_Spring_Damper

![Mass spring damper system](images/mass_spring_damper_system.png)

## Dependencies

This simulation requires to be run with NASA's Trick simulation environment, https://github.com/nasa/trick

Default installation of the SIM_Mass_Spring_Damper is to check it out to the trick/trick_sims folder

git clone git@github.com:bloftin/Sim_Mass_Spring_Damper.git

## Description

This simulation models a one-dimensional mass-spring-damper oscillator. It is intended as a compact Trick example for second-order dynamics, state-space form, numerical integration, data recording, plotting, and analytic free-decay validation.

The default run is a free-decay case: the mass starts displaced from equilibrium, has zero initial velocity, and no external forcing is applied.

## Equations Of Motion

The physical equation is:

$$
m\ddot{x} + c\dot{x} + kx = u(t)
$$

where:

- $x$ is displacement from equilibrium in meters.
- $\dot{x}$ is velocity in meters per second.
- $\ddot{x}$ is acceleration in meters per second squared.
- $m$ is mass in kilograms.
- $c$ is viscous damping in newton-seconds per meter.
- $k$ is spring stiffness in newtons per meter.
- $u(t)$ is applied external force in newtons.

Solving for acceleration:

$$
\ddot{x} = \frac{u(t) - c\dot{x} - kx}{m}
$$

The first-order state-space model uses:

$$
\mathbf{x} =
\begin{bmatrix}
x \\
v
\end{bmatrix}
,\qquad
u = F
$$

where $F$ is the applied external force. The continuous-time state equation is:

$$
\dot{\mathbf{x}} = A\mathbf{x} + Bu
$$

with:

$$
A =
\begin{bmatrix}
0 & 1 \\
-\frac{k}{m} & -\frac{c}{m}
\end{bmatrix}
,\qquad
B =
\begin{bmatrix}
0 \\
\frac{1}{m}
\end{bmatrix}
$$

The output equation is:

$$
\mathbf{y} = C\mathbf{x} + Du
$$

If the output vector is displacement, velocity, and acceleration:

$$
\mathbf{y} =
\begin{bmatrix}
x \\
v \\
a
\end{bmatrix}
$$

then:

$$
C =
\begin{bmatrix}
1 & 0 \\
0 & 1 \\
-\frac{k}{m} & -\frac{c}{m}
\end{bmatrix}
,\qquad
D =
\begin{bmatrix}
0 \\
0 \\
\frac{1}{m}
\end{bmatrix}
$$

## Derived Quantities

The model records several derived quantities that are useful for checking the dynamic response.

The spring force is proportional to displacement and acts opposite the displacement:

$$
F_s = -kx
$$

The damping force is proportional to velocity and acts opposite the velocity:

$$
F_d = -cv
$$

The total acceleration is computed from the sum of applied, spring, and damping forces:

$$
a = \frac{u + F_s + F_d}{m}
$$

which is equivalent to:

$$
a = \frac{u - cv - kx}{m}
$$

The undamped natural frequency is the frequency the system would oscillate at with no damping:

$$
\omega_n = \sqrt{\frac{k}{m}}
$$

The damping ratio indicates whether the system is underdamped, critically damped, or overdamped:

$$
\zeta = \frac{c}{2\sqrt{km}}
$$

The damped natural frequency is the oscillation frequency for an underdamped system:

$$
\omega_d = \omega_n\sqrt{1-\zeta^2}
\qquad \text{for } \zeta < 1
$$

Mechanical energy is the sum of kinetic and spring potential energy:

$$
E = \frac{1}{2}mv^2 + \frac{1}{2}kx^2
$$

For the free-decay case, $u=0$ and damping removes mechanical energy over time.

## Free-Decay Example

The included run file is:

```bash
RUN_Simple_Oscillator/input.py
```

It uses:

```text
m  = 1.0 kg
c  = 1.0 N*s/m
k  = 25.0 N/m
x0 = 0.10 m
v0 = 0.0 m/s
u  = 0.0 N
```

Build the sim from the top SIM_Mass_Spring_Damper directory:

```bash
trick-CP
```

Run the sim from the same top SIM_Mass_Spring_Damper directory:

```bash
./S_main_Linux_11.4_x86_64.exe RUN_Simple_Oscillator/input.py
```

`trick-CP` should be in your `PATH`

The run writes:

```text
RUN_Simple_Oscillator/log_osc.csv
```

## Plotting

To plot the simulated state history:

```bash
python3 scripts/plot_oscillator.py
```

By default this reads `RUN_Simple_Oscillator/log_osc.csv` and writes:

```text
RUN_Simple_Oscillator/oscillator.png
```

You can also pass an explicit log and output path:

```bash
python3 scripts/plot_oscillator.py \
    RUN_Simple_Oscillator/log_osc.csv \
    --output RUN_Simple_Oscillator/oscillator.png
```

## Analytic Validation

To compare the Trick solution against the analytic free-decay solution:

```bash
python3 scripts/compare_analytic_free_decay.py
```

The script defaults match `RUN_Simple_Oscillator/input.py`, so no parameter flags are required for the included free-decay case.

Equivalent explicit command:

```bash
python3 scripts/compare_analytic_free_decay.py \
    RUN_Simple_Oscillator/log_osc.csv \
    --m 1.0 --c 1.0 --k 25.0 --x0 0.10 --v0 0.0
```

The validation script writes:

```text
validation/free_decay/free_decay_compare.png
validation/free_decay/validation_results.csv
```

See [validation/README.md](validation/README.md) for the validation overview, analytic equations, expected constants, and comparison plot.
