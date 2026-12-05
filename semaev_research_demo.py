#!/usr/bin/env python3
"""
Simulare educațională a Polinomului Semaev f3(x1, x2, x3) pe y^2 = x^3 + 7 (mod p)
și analiza reducerii prin polinoame simetrice elementare (e1, e2, e3).
"""

def semaev_f3_symmetric(x1, x2, x3, p, b=7):
    """Evaluează f3 folosind polinoamele simetrice elementare."""
    e1 = (x1 + x2 + x3) % p
    e2 = (x1 * x2 + x2 * x3 + x3 * x1) % p
    e3 = (x1 * x2 * x3) % p
    return (e2 * e2 - 4 * e1 * e3 - 4 * b * e1) % p

def recover_e3_from_e1_e2(e1, e2, p, b=7):
    """Calculează unic e3 din (e1, e2) printr-o singură inversare modulară."""
    if e1 % p == 0:
        return None
    num = (e2 * e2 - 4 * b * e1) % p
    den_inv = pow(4 * e1, p - 2, p)
    return (num * den_inv) % p

if __name__ == "__main__":
    p = 1009
    b = 7
    x1, x2, x3 = 3, 16, 955

    print(f"=== Test Polinom Semaev f3 pe y^2 = x^3 + {b} (mod {p}) ===")
    res = semaev_f3_symmetric(x1, x2, x3, p, b)
    print(f"f3({x1}, {x2}, {x3}) mod {p} = {res} (0 confirmă P1 + P2 + P3 = O)")

    e1 = (x1 + x2 + x3) % p
    e2 = (x1 * x2 + x2 * x3 + x3 * x1) % p
    e3_calc = recover_e3_from_e1_e2(e1, e2, p, b)
    e3_real = (x1 * x2 * x3) % p
    print(f"e3 calculat liniar = {e3_calc} | e3 real = {e3_real}")
