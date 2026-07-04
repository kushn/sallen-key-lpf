"""
Sallen-Key Butterworth LPF: design derivation + SPICE cross-check.

1. Derive component values from the spec (fc = 1 kHz, Q = 1/sqrt(2)).
2. Round R to the nearest E24 value; report the resulting fc/Q error.
3. Compute the analytic transfer function of the AS-BUILT (E24) circuit:
      H(s) = 1 / (s^2 R^2 C1 C2 + s * 2 R C2 + 1)      (unity-gain SK, R1=R2=R)
4. Load the ngspice AC sweep (resp.txt) and compare |H| in dB point-by-point.
   The netlist and this formula are independent derivations of the same
   circuit; if they disagree, one of them is wrong.
Run the netlist first:  ngspice -b sallen_key.cir
"""
import numpy as np
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- 1. design from spec ----------------
fc_spec = 1000.0
Q_spec  = 1.0 / np.sqrt(2.0)          # Butterworth: maximally flat passband

C2 = 10e-9
C1 = 2.0 * C2                          # Q = sqrt(C1/C2)/2 = 0.7071 requires C1 = 2*C2
R_ideal = 1.0 / (2*np.pi*fc_spec*np.sqrt(C1*C2))

# ---------------- 2. E24 rounding ----------------
e24 = np.array([1.0,1.1,1.2,1.3,1.5,1.6,1.8,2.0,2.2,2.4,2.7,3.0,
                3.3,3.6,3.9,4.3,4.7,5.1,5.6,6.2,6.8,7.5,8.2,9.1])
decades = np.concatenate([e24*10**k for k in range(2, 6)])
R = decades[np.argmin(np.abs(decades - R_ideal))]

wo = 1.0 / (R*np.sqrt(C1*C2))
fc_built = wo / (2*np.pi)
Q_built  = np.sqrt(C1/C2) / 2.0

print(f"spec            : fc = {fc_spec:.0f} Hz, Q = {Q_spec:.4f} (Butterworth)")
print(f"ideal R         : {R_ideal:.0f} ohm  ->  E24: {R:.0f} ohm")
print(f"as-built (E24)  : fc = {fc_built:.1f} Hz ({(fc_built/fc_spec-1)*100:+.1f}%), Q = {Q_built:.4f}")

# ---------------- 3+4. analytic |H| vs SPICE sweep ----------------
resp_path = os.path.join(HERE, "resp.txt")
data = np.loadtxt(resp_path)
f_spice, db_spice = data[:, 0], data[:, 1]

s = 2j*np.pi*f_spice
H = 1.0 / (s**2 * R*R*C1*C2 + s * 2*R*C2 + 1.0)
db_analytic = 20*np.log10(np.abs(H))

max_dev = np.max(np.abs(db_analytic - db_spice))

# -3 dB crossing from the SPICE data itself (independent of ngspice's meas)
i = np.argmax(db_spice < -3.0103)
f3_spice = np.interp(-3.0103, [db_spice[i], db_spice[i-1]], [f_spice[i], f_spice[i-1]])

# roll-off slope over the last decade
g10k  = np.interp(10e3,  f_spice, db_spice)
g100k = np.interp(100e3, f_spice, db_spice)

print(f"SPICE -3dB      : {f3_spice:.1f} Hz   (analytic: {fc_built:.1f} Hz)")
print(f"roll-off        : {g100k-g10k:.2f} dB/decade (theory: -40 for 2nd order)")
print(f"max |SPICE - analytic| over sweep: {max_dev:.2e} dB")
print("PASS" if max_dev < 0.01 and abs(f3_spice-fc_built)/fc_built < 0.005 else "FAIL")
