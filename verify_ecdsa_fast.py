#!/usr/bin/env python3
"""
Auditor ECDSA (secp256k1) folosind coordonate Jacobiene și procesare multi-core.
"""
import re
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
HALF_N = N // 2
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8

def jac_double(p):
    X1, Y1, Z1 = p
    if Y1 == 0 or Z1 == 0:
        return (0, 1, 0)
    S = (4 * X1 * Y1 * Y1) % P
    M = (3 * X1 * X1) % P
    X3 = (M * M - 2 * S) % P
    Y3 = (M * (S - X3) - 8 * pow(Y1, 4, P)) % P
    Z3 = (2 * Y1 * Z1) % P
    return (X3, Y3, Z3)

def jac_add(p1, p2):
    X1, Y1, Z1 = p1
    X2, Y2, Z2 = p2
    if Z1 == 0: return p2
    if Z2 == 0: return p1
    Z1Z1, Z2Z2 = (Z1 * Z1) % P, (Z2 * Z2) % P
    U1, U2 = (X1 * Z2Z2) % P, (X2 * Z1Z1) % P
    S1, S2 = (Y1 * Z2 * Z2Z2) % P, (Y2 * Z1 * Z1Z1) % P
    if U1 == U2:
        return jac_double(p1) if S1 == S2 else (0, 1, 0)
    H = (U2 - U1) % P
    I = (4 * H * H) % P
    J = (H * I) % P
    r = (2 * (S2 - S1)) % P
    V = (U1 * I) % P
    X3 = (r * r - J - 2 * V) % P
    Y3 = (r * (V - X3) - 2 * S1 * J) % P
    Z3 = (((Z1 + Z2) ** 2 - Z1Z1 - Z2Z2) * H) % P
    return (X3, Y3, Z3)

def jac_mult(k, p_aff):
    res = (0, 1, 0)
    cur = (p_aff[0], p_aff[1], 1)
    while k > 0:
        if k & 1:
            res = jac_add(res, cur)
        cur = jac_double(cur)
        k >>= 1
    return res

def to_affine(p):
    X, Y, Z = p
    if Z == 0: return None
    z_inv = pow(Z, P - 2, P)
    z_inv2 = (z_inv * z_inv) % P
    return ((X * z_inv2) % P, (Y * z_inv2 * z_inv) % P)

def verify_signature(r, s, z):
    if not (1 <= r < N and 1 <= s < N):
        return False, None
    y_sq = (pow(r, 3, P) + 7) % P
    y_r = pow(y_sq, (P + 1) // 4, P)
    if pow(y_r, 2, P) != y_sq:
        return False, None
    R = (r, y_r if y_r % 2 == 0 else P - y_r)
    r_inv = pow(r, N - 2, N)
    u1, u2 = (-z * r_inv) % N, (s * r_inv) % N
    Q = to_affine(jac_add(jac_mult(u1, (Gx, Gy)), jac_mult(u2, R)))
    if Q is None:
        return False, None
    prefix = "02" if Q[1] % 2 == 0 else "03"
    return True, f"{prefix}{Q[0]:064x}"

if __name__ == "__main__":
    r_test = 0xd357031985fdb6caf05966d66dd16648b04d3b15cea72ad658036ea9864d1135
    s_test = 0x0c6d7f34e50da1786b387c7999ade97189d5f163c4400304e1355535343e0d11
    z_test = 0x5b4593ebfd217dec2340bc4adf01596c5c581fad8b5573c8a0290a7e4d71369e
    valid, pubkey = verify_signature(r_test, s_test, z_test)
    print(f"Semnătură validă: {valid} | Cheie publică candidată: {pubkey}")
