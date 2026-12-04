"""Barrowman stability for the Zero-G rocket (subsonic, small angle of attack).
Units: mm, g. Positions measured from the nose tip, increasing aft.
References: J. Barrowman, "The Practical Calculation of the Aerodynamic Characteristics of Slender Finned Vehicles" (1967);
Centuri TIR-33 "Calculating the Center of Pressure of a Model Rocket".
"""
import math, json, sys

def barrowman(D, Ln, fin, body_len_total):
    # nose cone (tangent ogive): CN = 2, Xn = 0.466 * Ln
    CNn, Xn = 2.0, 0.466 * Ln
    a, b, S, m, N, Xb = fin['root'], fin['tip'], fin['span'], fin['sweep'], fin['n'], fin['xb']
    R = D / 2
    lf = math.sqrt(S ** 2 + (m + b / 2 - a / 2) ** 2)              # mid-chord line length
    CNf = (1 + R / (S + R)) * (4 * N * (S / D) ** 2) / (1 + math.sqrt(1 + (2 * lf / (a + b)) ** 2))
    Xf = Xb + m * (a + 2 * b) / (3 * (a + b)) + (1 / 6) * ((a + b) - a * b / (a + b))
    CN = CNn + CNf
    Xcp = (CNn * Xn + CNf * Xf) / CN
    return {'CNn': CNn, 'Xn': Xn, 'CNf': CNf, 'Xf': Xf, 'CN': CN, 'Xcp': Xcp}

if __name__ == '__main__':
    D, Ln, L = 42.0, 126.0, 426.0
    # quick design sweep for the fins (root chord 70, tip 35, sweep 35, 3 fins at the aft end)
    for S in (35, 40, 45, 50):
        fin = {'root': 70, 'tip': 35, 'span': S, 'sweep': 35, 'n': 3, 'xb': L - 70}
        r = barrowman(D, Ln, fin, L)
        print(f"span {S} mm: CP at {r['Xcp']:.1f} mm from tip (fins CN {r['CNf']:.2f})")
