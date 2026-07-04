# Sallen-Key 2nd-Order Butterworth Low-Pass Filter

A unity-gain Sallen-Key low-pass filter designed to a spec (fc = 1 kHz,
Q = 1/sqrt(2), maximally flat), built from E24 standard component values,
simulated in ngspice, and cross-checked point-by-point against the analytic
transfer function derived by nodal analysis.

## Design

For the unity-gain topology with R1 = R2 = R:

    H(s) = 1 / (s^2 R^2 C1 C2 + 2 s R C2 + 1)

    wo = 1 / (R sqrt(C1 C2)),    Q = sqrt(C1 / C2) / 2

Butterworth (Q = 0.7071) therefore requires C1 = 2 C2:

| Component | Ideal | Chosen (E24) |
|---|---|---|
| C2 | 10 nF | 10 nF |
| C1 | 20 nF | 20 nF (2 x 10 nF) |
| R1 = R2 | 11254 ohm | 11 k |

As-built: fc = 1023.1 Hz (+2.3% from resistor rounding), Q unchanged at 0.7071.

## Results (ngspice-42)

| Quantity | Simulated | Analytic (E24 circuit) |
|---|---|---|
| Passband gain | 0.00 dB | 0 dB |
| -3 dB frequency | 1023.08 Hz | 1023.1 Hz |
| Roll-off (10 k -> 100 k) | -40.00 dB/decade | -40 dB/decade |
| Max deviation over full sweep | 1.7e-5 dB | — |

The netlist and the closed-form |H(jw)| are two independent derivations of the
same circuit; the sweep comparison in `design_verify.py` confirms they agree.

## Run

```
ngspice -b sallen_key.cir     # AC sweep, writes resp.txt
python3 design_verify.py      # design derivation + point-by-point cross-check
```

## Notes and limitations

- The op-amp is modeled as an ideal VCVS (gain 1e6). A real op-amp adds
  gain-bandwidth limiting and a high-frequency feedthrough path through C1;
  re-running with a TL072 macromodel shows both effects.
- Component values are nominal; with 5% resistors the worst-case fc shift is
  approximately +/-5%, while Q depends only on the capacitor ratio.
