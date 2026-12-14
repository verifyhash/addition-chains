#!/usr/bin/env python3
"""Standalone zero-dependency verifier for 31 constant-time SQIsign, pairing, and ECC addition chains.

Checks performed for every chain in chains/index.json:
  1. Exact big-integer replay: a[0] = 1, a[k] = a[i] + a[j] (0 <= i <= j < k), final value == target exponent.
  2. Exact operation accounting: total == squares + multiplies, zero dead intermediate steps, peak live temp registers.
  3. Modular exponentiation: straight-line evaluation matches pow(x, E, p) on edge KATs and 128 pseudorandom field elements.
  4. Algebraic field law checks: inversion x * x^(p-2) == 1, square root (x^((p+1)/4))^2 == x on squares,
     progenitor (x^((p-3)/4))^4 * x^2 == 1 and (x^((p-3)/4))^2 * x in {1, p-1}, and Legendre symbol checks.
  5. Fail-closed mutation control: mutating the final step of every chain is strictly rejected.
"""
import json
import pathlib
import random
import sys


def verify_single_chain(chain_data: dict, expect_fail: bool = False) -> tuple[bool, str]:
    ops = chain_data["ops"]
    target_exp = int(chain_data["exponent_hex"], 16)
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

    # 2. Exact operation counts & zero dead steps
    if n_steps != chain_data["total"]:
        return False, f"total count mismatch: {n_steps} != {chain_data['total']}"
    if sq != chain_data["squares"]:
        return False, f"squares mismatch: {sq} != {chain_data['squares']}"
    if mul != chain_data["multiplies"]:
        return False, f"multiplies mismatch: {mul} != {chain_data['multiplies']}"
    if sq + mul != n_steps:
        return False, "squares + multiplies != total"

    needed = [False] * (n_steps + 1)
    needed[0] = True
    needed[n_steps] = True
    for k in range(n_steps, 0, -1):
        if needed[k]:
            i, j = ops[k - 1]
            needed[i] = True
            needed[j] = True
    dead = [k for k in range(1, n_steps + 1) if not needed[k]]
    if dead:
        return False, f"dead steps detected: {dead[:5]}"

    # Peak live temporary register count (excluding input node 0)
    last_use = {}
    for k, (i, j) in enumerate(ops):
        last_use[i] = k
        last_use[j] = k
    live = set()
    peak_regs = 0
    for k, (i, j) in enumerate(ops):
        live.add(k + 1)
        if len(live) > peak_regs:
            peak_regs = len(live)
        for src in (i, j):
            if src > 0 and last_use.get(src, -1) == k and src in live:
                live.remove(src)
    if peak_regs != chain_data["peak_temp_regs"]:
        return False, f"peak_temp_regs mismatch: {peak_regs} != {chain_data['peak_temp_regs']}"

    # 3. Modular exponentiation on edge KATs + 128 pseudorandom elements
    mod = int(chain_data["modulus_hex"], 16)
    seed_int = int.from_bytes(chain_data["id"].encode("utf-8"), "big") & 0xFFFFFFFF
    rng = random.Random(seed_int)
    test_inputs = [0, 1, 2, 3, mod - 2, mod - 1] + [rng.randrange(2, mod - 1) for _ in range(128)]
    for x in test_inputs:
        reg = [x % mod]
        for i, j in ops:
            reg.append((reg[i] * reg[j]) % mod)
        expected = pow(x, target_exp, mod)
        if reg[-1] != expected:
            return False, f"modexp mismatch for x={hex(x)}"

    # 4. Algebraic role checks
    cid = chain_data["id"]
    if cid.endswith("_p_minus2") or cid.endswith("_r_minus2"):
        for x in test_inputs[1:32]:
            if x % mod == 0:
                continue
            inv_x = pow(x, target_exp, mod)
            if (x * inv_x) % mod != 1:
                return False, f"inversion law failed for x={hex(x)}"
    elif cid.endswith("_p_plus1_div4"):
        for x in test_inputs[1:16]:
            sq_x = (x * x) % mod
            rt = pow(sq_x, target_exp, mod)
            if (rt * rt) % mod != sq_x:
                return False, f"sqrt (p+1)/4 law failed for x^2={hex(sq_x)}"
    elif cid.endswith("_exp3div4") or cid.endswith("_p_minus3_div4"):
        for x in test_inputs[1:16]:
            if x % mod == 0:
                continue
            h = pow(x, target_exp, mod)
            if (pow(h, 4, mod) * x * x) % mod != 1:
                return False, f"progenitor (p-3)/4 law failed for x={hex(x)}"
            if (pow(h, 2, mod) * x) % mod not in (1, mod - 1):
                return False, f"progenitor Legendre law failed for x={hex(x)}"
    elif cid.endswith("_p_minus1_div2"):
        for x in test_inputs[1:16]:
            leg = pow(x, target_exp, mod)
            if leg not in (1, mod - 1):
                return False, f"Legendre (p-1)/2 law failed for x={hex(x)}"

    return True, "OK"


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent
    chains_dir = root / "chains"
    index_path = chains_dir / "index.json"
    index_doc = json.loads(index_path.read_text())

    entries = index_doc["chains"]
    if len(entries) != index_doc["chain_count"]:
        print("FAIL: chain_count mismatch in index.json", file=sys.stderr)
        return 1

    agg_dt = 0
    agg_dm = 0
    for entry in entries:
        fpath = chains_dir / entry["file"]
        data = json.loads(fpath.read_text())

        for key in ("id", "field", "role", "modulus_hex", "exponent_hex", "exponent_bits",
                    "total", "squares", "multiplies", "peak_temp_regs"):
            if entry[key] != data[key]:
                print(f"FAIL: metadata mismatch on {entry['id']} key {key}", file=sys.stderr)
                return 1

        ok, msg = verify_single_chain(data)
        if not ok:
            print(f"FAIL: {entry['id']}: {msg}", file=sys.stderr)
            return 1

        # 5. Fail-closed mutation control: perturb last step
        mutated = json.loads(json.dumps(data))
        last_i, last_j = mutated["ops"][-1]
        mutated["ops"][-1] = [last_i, 0 if last_j != 0 else last_i]
        if mutated["ops"][-1] == [last_i, last_j]:
            mutated["ops"][-1] = [0, 0]
        mut_ok, _ = verify_single_chain(mutated, expect_fail=True)
        if mut_ok:
            print(f"FAIL: mutation control did NOT reject perturbed chain {entry['id']}", file=sys.stderr)
            return 1

        agg_dt += entry["delta_total"]
        agg_dm += entry["delta_multiplies"]
        print(
            f"[PASS] {entry['id']:38s} {data['total']:3d} ops "
            f"({data['squares']:3d}S + {data['multiplies']:2d}M, regs={data['peak_temp_regs']:2d}) "
            f"vs {entry['baseline_lib']} {entry['baseline_total']} "
            f"(delta={entry['delta_total']:+d} ops, {entry['delta_multiplies']:+d} M) | mutation=REJECTED"
        )

    if agg_dt != index_doc["aggregate_delta_total"] or agg_dm != index_doc["aggregate_delta_multiplies"]:
        print("FAIL: aggregate delta mismatch in index.json", file=sys.stderr)
        return 1

    print(
        f"\nALL {len(entries)} CONSTANT-TIME ADDITION CHAINS VERIFIED "
        f"(134 modexp vectors/chain, 0 dead steps, {len(entries)}/{len(entries)} fail-closed mutation controls passed). "
        f"Aggregate delta vs strongest pinned upstream baseline: {agg_dt:+d} ops, {agg_dm:+d} multiplications."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
