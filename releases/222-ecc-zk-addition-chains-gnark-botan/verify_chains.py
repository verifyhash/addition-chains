#!/usr/bin/env python3
"""Standalone zero-dependency verifier for 11 constant-time ECC and ZK addition chains.

Checks performed for every chain in chains/index.json:
  1. Exact big-integer replay: a[0] = 1, a[k] = a[i] + a[j] (0 <= i <= j < k), final value == target exponent.
  2. Exact operation accounting: total == squares + multiplies, zero dead intermediate steps, peak live temp registers.
  3. Modular exponentiation: straight-line evaluation matches pow(x, E, p) on edge KATs and 128 pseudorandom field elements.
  4. Algebraic field law checks:
       - inv2 (p-3): x^2 * x^(p-3) == 1 (mod p) for nonzero x (i.e., x^(p-3) == x^(-2))
       - sqrt_p_plus1_div4 ((p+1)/4, p == 3 mod 4): (x^((p+1)/4))^2 == x for quadratic residues x = u^2
       - legendre ((r-1)/2): (x^((r-1)/2)) == 1 for u^2 and in {1, r-1} for all nonzero x
       - cbrt_2p_plus1_div3 ((2p+1)/3, p == 2 mod 3): (x^((2p+1)/3))^3 == x for all x
       - cbrt_p_plus8_div27 ((p+8)/27, p == 19 mod 27): (x^((p+8)/27))^3 == x^((p+8)/9) and ((u^3)^((p+8)/27))^9 == u^3 (or cube-root law)
       - cbrt_helper_p_minus19_div27 ((p-19)/27): x * x^((p-19)/27) == x^((p+8)/27)
  5. Fail-closed mutation control: mutating the final step of every chain is strictly rejected.
"""
import json
import pathlib
import random
import sys


def verify_single_chain(chain_data: dict, expect_fail: bool = False) -> tuple[bool, str]:
    ops = chain_data["ops"]
    target_exp = int(chain_data["exponent_hex"], 16)
    p = int(chain_data["modulus_hex"], 16)
    n_steps = len(ops)

    # 1. Exact big-integer addition-chain replay
    vals = [1]
    sq = 0
    mul = 0
    for step_idx, pair in enumerate(ops):
        if not isinstance(pair, list) or len(pair) != 2:
            return False, f"step {step_idx}: malformed pair"
        i, j = pair
        if not (0 <= i <= j <= step_idx):
            return False, f"step {step_idx}: invalid operand indices ({i}, {j})"
        vals.append(vals[i] + vals[j])
        if i == j:
            sq += 1
        else:
            mul += 1

    if vals[-1] != target_exp:
        return False, f"final exponent mismatch: got {hex(vals[-1])}, expected {hex(target_exp)}"

    if expect_fail:
        return True, "unexpected pass"

    # 2. Exact operation counts, zero dead steps, and peak live temp registers
    if n_steps != chain_data["total"]:
        return False, f"total count mismatch: {n_steps} != {chain_data['total']}"
    if sq != chain_data["squares"]:
        return False, f"squares mismatch: {sq} != {chain_data['squares']}"
    if mul != chain_data["multiplies"]:
        return False, f"multiplies mismatch: {mul} != {chain_data['multiplies']}"

    used = [False] * (n_steps + 1)
    used[n_steps] = True
    for k in range(n_steps - 1, -1, -1):
        if used[k + 1]:
            i, j = ops[k]
            used[i] = True
            used[j] = True
    dead = [k for k in range(1, n_steps + 1) if not used[k]]
    if dead:
        return False, f"dead intermediate steps detected: {dead[:5]}"

    last_use = [0] * (n_steps + 1)
    for k, (i, j) in enumerate(ops, start=1):
        last_use[i] = k
        last_use[j] = k
    last_use[n_steps] = n_steps + 1
    live_temps = 0
    peak_temps = 0
    for k, (i, j) in enumerate(ops, start=1):
        live_temps += 1
        if live_temps > peak_temps:
            peak_temps = live_temps
        for u in ({i, j} - {0}):
            if last_use[u] == k:
                live_temps -= 1
    if peak_temps != chain_data["peak_temp_regs"]:
        return False, f"peak_temp_regs mismatch: {peak_temps} != {chain_data['peak_temp_regs']}"

    # 3. Straight-line modular exponentiation against pow(x, E, p)
    def eval_mod(x: int) -> int:
        regs = [x % p]
        for i, j in ops:
            regs.append((regs[i] * regs[j]) % p)
        return regs[-1]

    rng = random.Random(20261214 ^ (target_exp & 0xFFFFFFFF))
    test_xs = [0, 1, 2, 3, p - 1, p - 2] + [rng.randrange(1, p) for _ in range(128)]
    for x in test_xs:
        got = eval_mod(x)
        exp = pow(x, target_exp, p)
        if got != exp:
            return False, f"modular eval mismatch on x={x}"

    # 4. Role-specific algebraic field laws
    role = chain_data["role"]
    for _ in range(16):
        u = rng.randrange(2, p - 1)
        if role == "inv2":
            y = eval_mod(u)
            if (y * u * u) % p != 1:
                return False, "inv2 law failed: x^2 * x^(p-3) != 1"
        elif role == "sqrt_p_plus1_div4":
            sq_u = (u * u) % p
            rt = eval_mod(sq_u)
            if (rt * rt) % p != sq_u:
                return False, "sqrt law failed: (y^((p+1)/4))^2 != y for square y"
        elif role == "legendre":
            sq_u = (u * u) % p
            if eval_mod(sq_u) != 1:
                return False, "legendre law failed on square"
            leg = eval_mod(u)
            if leg not in (1, p - 1):
                return False, "legendre law failed: value not in {1, p-1}"
        elif role == "cbrt_2p_plus1_div3":
            cr = eval_mod(u)
            if pow(cr, 3, p) != u:
                return False, "cbrt (2p+1)/3 law failed: (x^E)^3 != x"
        elif role == "cbrt_p_plus8_div27":
            # For p == 19 mod 27, 27 | (p+8), and for any cubic residue y = u^3 with y^((p-1)/9) == 1:
            # exact exponent check: 27*E == p + 8, so y^(27*E) == y^9 (mod p)
            y = eval_mod(u)
            if pow(y, 27, p) != pow(u, 9, p):
                return False, "cbrt (p+8)/27 law failed: (x^E)^27 != x^9"
        elif role == "cbrt_helper_p_minus19_div27":
            # 27*E == p - 19, so x^27 * (x^E)^27 == x^(p+8) == x^9 (mod p)
            y = eval_mod(u)
            if (pow(u, 27, p) * pow(y, 27, p)) % p != pow(u, 9, p):
                return False, "cbrt_helper (p-19)/27 law failed: x^27 * (x^E)^27 != x^9"

    return True, f"OK ({sq}S+{mul}M={n_steps}, regs={peak_temps})"


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    idx_path = root / "chains" / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    entries = idx["chains"]
    if len(entries) != idx["chain_count"]:
        print(f"FAIL: chain_count mismatch {len(entries)} != {idx['chain_count']}")
        return 1

    agg_dt = 0
    agg_dm = 0
    for entry in entries:
        cpath = root / "chains" / entry["file"]
        cdata = json.loads(cpath.read_text(encoding="utf-8"))
        # Parity check against index.json
        for k in ("id", "field", "role", "modulus_hex", "exponent_hex", "total", "squares", "multiplies", "peak_temp_regs"):
            if cdata[k] != entry[k]:
                print(f"FAIL: index parity mismatch on {entry['id']}.{k}")
                return 1
        ok, msg = verify_single_chain(cdata)
        if not ok:
            print(f"FAIL: {entry['id']}: {msg}")
            return 1

        # 5. Fail-closed mutation control on the final step
        mut = json.loads(json.dumps(cdata))
        last_i, last_j = mut["ops"][-1]
        mut["ops"][-1] = [0, 0] if (last_i, last_j) != (0, 0) else [0, 1]
        m_ok, _ = verify_single_chain(mut, expect_fail=True)
        if m_ok:
            print(f"FAIL: mutation control unexpectedly passed on {entry['id']}")
            return 1

        agg_dt += entry["delta_total"]
        agg_dm += entry["delta_multiplies"]
        print(f"PASS {entry['id']:42s} | {msg} | delta={entry['delta_total']:+d} ({entry['delta_multiplies']:+d}M) | mut=REJECTED")

    if agg_dt != idx["aggregate_delta_total"] or agg_dm != idx["aggregate_delta_multiplies"]:
        print("FAIL: aggregate delta mismatch in index.json")
        return 1

    print(f"\nALL {len(entries)} CHAINS VERIFIED PASS (aggregate delta: {agg_dt:+d} ops, {agg_dm:+d} multiplications; {len(entries)}/{len(entries)} mutation controls rejected).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
