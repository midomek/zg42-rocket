"""Quick design search for ZG-42: fin planform, fin thickness and wall thickness.
Mass model = analytic volumes of the same parts the Blender script builds (calibrated: fin can within ~3% of Blender).
Goal: stability 1.5 cal with the least nose ballast, avg thrust/weight >= 5 with an Estes D12 (11.8 N avg)."""
import math, itertools
from barrowman import barrowman

D = 42.0; R = D / 2; PLA = 1.24e-3  # g/mm3
MOTOR_M, MOTOR_Z = 44.0, 37.0
def design(root, tip, span, sweep, tfin, wall, upper_len=160.0, nose_len=126.0):
    RI = R - wall
    tube = lambda L: math.pi * (R ** 2 - RI ** 2) * L
    fincan_L = max(120.0, root + 30)
    v_fincan = tube(fincan_L) + math.pi * ((12.2 + 1.2) ** 2 - 12.2 ** 2) * 74 + math.pi * (RI ** 2 - 13.4 ** 2) * 7 \
        + 3 * ((root + tip) / 2 * (span + wall + 0.6) * tfin) + 6 * math.pi * 2.2 ** 2 * (root - 6) * 0.55 + 700
    z_fincan = fincan_L * 0.42
    v_upper = tube(upper_len); z_upper = fincan_L + 3 + upper_len / 2
    v_coupler = 11010 * (wall / 1.2) ** 0.5; z_coupler = fincan_L + 1.5
    v_nose = 18010 * (wall / 1.2); z_nose = fincan_L + 3 + upper_len + 30
    L = fincan_L + 3 + upper_len + nose_len
    items = [(v_fincan * PLA, z_fincan), (v_upper * PLA, z_upper), (v_coupler * PLA, z_coupler), (v_nose * PLA, z_nose),
             (MOTOR_M, MOTOR_Z), (8, fincan_L + 3 + upper_len - 50), (4, fincan_L + 3 + upper_len - 10), (2, fincan_L + 43)]
    M = sum(m for m, _ in items); zcg = sum(m * z for m, z in items) / M
    cp = barrowman(D, nose_len, {'root': root, 'tip': tip, 'span': span, 'sweep': sweep, 'n': 3, 'xb': L - root}, L)['Xcp']
    zt = L - (cp - 1.5 * D); zb = fincan_L + 3 + upper_len + 22
    ballast = max(0.0, M * (zt - zcg) / (zb - zt))
    Mt = M + ballast; tw = 11.8 / (Mt / 1000 * 9.81)
    return dict(root=root, tip=tip, span=span, sweep=sweep, tfin=tfin, wall=wall, L=L, mass=M, margin0=(cp - (L - zcg)) / D, ballast=ballast, total=Mt, tw=tw)

if __name__ == '__main__':
    print('check current:', {k: round(v, 2) for k, v in design(85, 40, 55, 45, 2.4, 1.2).items()})
    rows = []
    for root, tipf, span, sweepf, tfin, wall in itertools.product((70, 85, 100), (0.35, 0.5), (55, 65, 75), (0.6, 0.9), (2.0, 2.4), (0.8, 1.2)):
        tip = round(root * tipf); sweep = round((root - tip) + (root * (sweepf - 0.6)))
        d = design(root, tip, span, sweep, tfin, wall); rows.append(d)
    ok = [d for d in rows if d['tw'] >= 5.0]
    ok.sort(key=lambda d: d['total'])
    print('best designs with T/W >= 5 (sorted by total mass):')
    for d in ok[:10]: print({k: round(v, 2) for k, v in d.items()})
