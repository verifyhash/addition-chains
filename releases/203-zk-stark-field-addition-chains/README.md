# Constant-Time Addition Chains for Modern ZK, STARK, and Pairing Fields

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25173360.svg)](https://doi.org/10.5281/zenodo.25173360)

This repository publishes **24 explicit, verified constant-time addition chains** for inversion, square root, hash-to-curve, cube root, and inverse Poseidon2 S-box exponentiations across eight prime fields widely deployed in zero-knowledge proof systems, STARKs, and pairing-based protocols: **BLS12-381 ($\mathbb{F}_p, \mathbb{F}_{p^2}, \mathbb{F}_r$)**, **BLS12-377 ($\mathbb{F}_p, \mathbb{F}_r$)**, **BN254 ($\mathbb{F}_p, \mathbb{F}_r$)**, **Pallas ($\mathbb{F}_p$)**, **Vesta ($\mathbb{F}_q$)**, **Goldilocks ($2^{64} - 2^{32} + 1$)**, **KoalaBear ($127 \cdot 2^{24} + 1$)**, and **BabyBear ($15 \cdot 2^{27} + 1$)**.

Relative to the strongest pinned live upstream baseline per exponent across `Consensys/gnark-crypto` (`addchain v0.4.0`), `zkcrypto/bls12_381`, `supranational/blst`, `zcash/pasta_curves`, and `Plonky3/Plonky3`, the 24 chains achieve an aggregate reduction of **-412 total field operations** and **-397 field multiplications** (strictly shorter total length on 22 exponents, and strictly fewer multiplications at matched total length on the two 31-bit Plonky3 root exponents). No global-optimality claim is made; all counts reflect explicit straight-line addition chains verified independently from $a_0 = 1$.

## Highlight Results

- **BLS12-381 $\mathbb{F}_{p^2}$ hash-to-curve $(p^2 - 9)/16$:** **832 ops** (736S + 96M, 8 temp regs) vs `zkcrypto/bls12_381` 891 (754S + 137M) — **-59 ops (-41 M)**.
- **BLS12-381 $\mathbb{F}_p$ inversion $p - 2$:** **418 ops** (370S + 48M, 7 temp regs) vs `zkcrypto/bls12_381` 455 (-37 ops, -25 M) and `supranational/blst` 460 (-42 ops, -33 M, 7 vs 16 temp regs).
- **BLS12-381 $\mathbb{F}_p / \mathbb{F}_{p^2}$ hash-to-curve $(p - 3)/4$:** **415 ops** (368S + 47M, 7 temp regs) vs `gnark-crypto` 449 (-34 ops, -28 M), `zkcrypto/bls12_381` 453 (-38 ops), and `supranational/blst` 457 (-42 ops).
- **BLS12-381 $\mathbb{F}_r$ inversion $r - 2$:** **277 ops** (250S + 27M, 5 temp regs) vs `zkcrypto/bls12_381` 300 (-23 ops, -19 M).
- **BLS12-377 $\mathbb{F}_p$ Tonelli-Shanks $(t_p - 1)/2$:** **359 ops** (327S + 32M, 6 temp regs) vs `gnark-crypto` 386 (-27 ops, -29 M).
- **Pallas & Vesta Tonelli-Shanks $(t - 1)/2$:** **240 ops** (218S + 22M) vs `zcash/pasta_curves` 246 (-6 ops) on Pallas, and **240 ops** (220S + 20M) vs `zcash/pasta_curves` 247 (-7 ops, -4 M) on Vesta.
- **Goldilocks, KoalaBear, and BabyBear STARK fields:** Goldilocks $(2p + 1)/9$ drops from `gnark-crypto` 74 (56S + 18M) to **69 (61S + 8M, -5 ops, -10 M)**; KoalaBear $x^{1/3}$ achieves **36 (30S + 6M)** (-1 M vs `Plonky3` 29S + 7M; -1 op and -3 M vs `gnark-crypto` 28S + 9M); BabyBear $x^{1/7}$ achieves **37 (30S + 7M)** (-1 M vs `Plonky3` 29S + 8M).

## Algebraic Structure of the Pairing-Field Chains

The large reductions on BLS12-381 and BLS12-377 follow from exact positive polynomial identities in the sparse curve seed ($w = |u| = 2^{63} + 2^{62} + 2^{60} + 2^{57} + 2^{48} + 2^{16} = 2^{16} v$ for BLS12-381, and $u = 2^{46} k + 1$ with $k = 3 k_3 = \text{0x21423}$ for BLS12-377), turning high-Hamming-weight expanded exponents into compositions of low-weight factors:

- **BLS12-381 ($w = 2^{16} v$, $q_0 = (w + 1)/3$, $h = (q_0 - 1)/2$, $q_1 = (q_0 - 1)/3 = 3 q_2$, $k = (v - 1)/2^{32} = \text{0xd201}$):**
  - $(p + 1)/4 = 2^{15} v \bigl(2^{15} v \, q_0 (w + 1)(w - 1)(w + 1) + h\bigr) + (h + 1)/2$
  - $(p - 3)/4 = 2^{15} v \bigl(2^{15} v \, q_0 (w + 1)(w - 1)(w + 1) + h\bigr) + (h - 1)/2$
  - $(p - 1)/2 = 2 \cdot (p - 3)/4 + 1$, $\quad p - 2 = 4 \cdot (p - 3)/4 + 1$
  - $(p^2 - 9)/16 = \bigl((p - 3)/8\bigr) \cdot \bigl((p + 3)/2\bigr)$
  - $(p - 10)/27 = q_2 \bigl(q_0 ((w + 1)(w + 2)(w^2 + 3) + 13) + 12\bigr) + 1$, $\quad (2p + 7)/27 = 2 \cdot (p - 10)/27 + 1$
  - $r - 2 = \bigl((w - 2)(w + 2) + 2\bigr)(w^2 + 1) + 1$
  - $(t - 1)/2 = 2^{31} k (v + 1)\bigl(2^{32} v^2 + 2^{32} - 1\bigr) + (2^{31} - 1)$
  - $(2r + 1)/9 = 2 \, q_1 (w + 2)(w^2 + 3) + 3$
- **BLS12-377 ($u = 2^{46} k + 1$, $k = 3 k_3 = \text{0x21423}$):**
  - $(t_r - 1)/2 = 2^{44} k^2 \bigl((u + 1)^2 + 1\bigr) + (k - 1)/2$
  - $(t_p - 1)/2 = 2^{45} k k_3 \bigl(2^{46} k (u + 1) u^2 + 1\bigr) + (k - 1)/2$
  - $(r + 2)/9 = 2^{92} k_3^2 \bigl((u + 1)^2 + 1\bigr) + (2^{47} k_3 + 1)/3$
  - $(p + 2)/9 = 2^{138} k_3^3 u^2 (u + 1) + (2^{92} k_3^2 + 2^{46} k_3 + 1)/3$, $\quad (p - 7)/9 = (p + 2)/9 - 1$

Because each identity uses only non-negative additions and factorizations, evaluating $x^{A \cdot B + C} = (x^A)^B \cdot x^C$ yields an ordinary, branch-free constant-time addition chain requiring only field squarings and multiplications (no field inversions or subtractions) and low temporary register count (3 to 8 registers on all BLS12-381, Pasta, and STARK chains).

## Complete Verified Results Table

| Chain ID | Field | Role | Bits | This Release (S + M) | Regs | Pinned Live Upstream Baseline(s) | $\Delta$ Total | $\Delta$ Mul |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| `bls12_381_fp_sqrt_p_plus1_div4` | BLS12-381 Fp | Square root (p+1)/4 | 379 | **416** (368S + 48M) | 7 | gnark-crypto (449 = 373S+76M); zkcrypto/bls12_381 452 | **-33** | **-28** |
| `bls12_381_fp_h2c_p_minus3_div4` | BLS12-381 Fp / Fp2 | Hash-to-curve inv-sqrt (p-3)/4 | 379 | **415** (368S + 47M) | 7 | gnark-crypto (449 = 374S+75M); zkcrypto/bls12_381 453, supranational/blst 457 | **-34** | **-28** |
| `bls12_381_fp_inv_p_minus2` | BLS12-381 Fp | Field inversion p-2 | 381 | **418** (370S + 48M) | 7 | zkcrypto/bls12_381 (455 = 382S+73M); supranational/blst 460 | **-37** | **-25** |
| `bls12_381_fp2_legendre_p_minus1_div2` | BLS12-381 Fp / Fp2 | Legendre / Fp2 sqrt (p-1)/2 | 380 | **417** (369S + 48M) | 7 | zkcrypto/bls12_381 (454 = 381S+73M) | **-37** | **-25** |
| `bls12_381_fp2_h2c_p2_minus9_div16` | BLS12-381 Fp2 | Hash-to-curve Fp2 (p^2-9)/16 | 758 | **832** (736S + 96M) | 8 | zkcrypto/bls12_381 (891 = 754S+137M) | **-59** | **-41** |
| `bls12_381_fp_cbrt_p_minus10_div27` | BLS12-381 Fp | Cube root helper (p-10)/27 | 376 | **421** (370S + 51M) | 7 | gnark-crypto (449 = 371S+78M) | **-28** | **-27** |
| `bls12_381_fp_cbrt_2p_plus7_div27` | BLS12-381 Fp | Cube root (2p+7)/27 | 377 | **423** (371S + 52M) | 7 | gnark-crypto (450 = 372S+78M) | **-27** | **-26** |
| `bls12_381_fr_inv_r_minus2` | BLS12-381 Fr | Scalar field inversion r-2 | 255 | **277** (250S + 27M) | 5 | zkcrypto/bls12_381 (300 = 254S+46M) | **-23** | **-19** |
| `bls12_381_fr_sqrt_t_minus1_div2` | BLS12-381 Fr | Tonelli-Shanks (t-1)/2 | 222 | **250** (218S + 32M) | 6 | zkcrypto/bls12_381 (263 = 221S+42M); gnark-crypto 264 | **-13** | **-10** |
| `bls12_381_fr_cbrt_2r_plus1_div9` | BLS12-381 Fr | Cube root (2r+1)/9 | 253 | **279** (249S + 30M) | 6 | gnark-crypto (301 = 248S+53M) | **-22** | **-23** |
| `bls12_377_fr_sqrt_t_minus1_div2` | BLS12-377 Fr | Tonelli-Shanks (t_r-1)/2 | 205 | **225** (202S + 23M) | 6 | gnark-crypto (242 = 199S+43M) | **-17** | **-20** |
| `bls12_377_fp_sqrt_t_minus1_div2` | BLS12-377 Fp | Tonelli-Shanks (t_p-1)/2 | 330 | **359** (327S + 32M) | 6 | gnark-crypto (386 = 325S+61M) | **-27** | **-29** |
| `bls12_377_fr_cbrt_r_plus2_div9` | BLS12-377 Fr | Cube root (r+2)/9 | 250 | **288** (256S + 32M) | 10 | gnark-crypto (291 = 245S+46M) | **-3** | **-14** |
| `bls12_377_fp_cbrt_p_plus2_div9` | BLS12-377 Fp | Cube root (p+2)/9 | 374 | **437** (382S + 55M) | 16 | gnark-crypto (443 = 368S+75M) | **-6** | **-20** |
| `bls12_377_fp_cbrt_p_minus7_div9` | BLS12-377 Fp | Cube root helper (p-7)/9 | 374 | **435** (382S + 53M) | 16 | gnark-crypto (443 = 368S+75M) | **-8** | **-22** |
| `bn254_fp_sqrt_p_plus1_div4` | BN254 Fp | Square root (p+1)/4 | 252 | **296** (245S + 51M) | 11 | gnark-crypto (300 = 246S+54M) | **-4** | **-3** |
| `bn254_fp_h2c_p_minus3_div4` | BN254 Fp | Hash-to-curve inv-sqrt (p-3)/4 | 252 | **296** (245S + 51M) | 11 | gnark-crypto (301 = 245S+56M) | **-5** | **-5** |
| `bn254_fr_sqrt_t_minus1_div2` | BN254 Fr | Tonelli-Shanks (t-1)/2 | 225 | **263** (222S + 41M) | 10 | gnark-crypto (270 = 221S+49M) | **-7** | **-8** |
| `pallas_fp_sqrt_t_minus1_div2` | Pallas Fp (Vesta Fr) | Tonelli-Shanks (t-1)/2 | 222 | **240** (218S + 22M) | 6 | zcash/pasta_curves (246 = 223S+23M) | **-6** | **-1** |
| `vesta_fq_sqrt_t_minus1_div2` | Vesta Fq (Pallas Fr) | Tonelli-Shanks (t-1)/2 | 222 | **240** (220S + 20M) | 7 | zcash/pasta_curves (247 = 223S+24M) | **-7** | **-4** |
| `goldilocks_cbrt_2p_plus1_div9` | Goldilocks (2^64-2^32+1) | Cube root (2p+1)/9 | 62 | **69** (61S + 8M) | 4 | gnark-crypto (74 = 56S+18M) | **-5** | **-10** |
| `goldilocks_cbrt_p_minus4_div9` | Goldilocks (2^64-2^32+1) | Cube root helper (p-4)/9 | 61 | **68** (60S + 8M) | 3 | gnark-crypto (72 = 57S+15M) | **-4** | **-7** |
| `koalabear_cube_root_x_inv3` | KoalaBear (127*2^24+1) | Poseidon2 inverse S-box x^(1/3) | 31 | **36** (30S + 6M) | 3 | Plonky3 (36 = 29S+7M); gnark-crypto 37 | +0 | **-1** |
| `babybear_7th_root_x_inv7` | BabyBear (15*2^27+1) | Poseidon2 inverse S-box x^(1/7) | 31 | **37** (30S + 7M) | 3 | Plonky3 (37 = 29S+8M) | +0 | **-1** |

**Aggregate delta across all 24 chains (vs strongest pinned baseline per exponent):** **-412 total operations**, **-397 multiplications**.

## Pinned Upstream Baselines

All prior-art numbers were extracted directly from live upstream repositories at the following pinned commits:

- **`Consensys/gnark-crypto`** (`master` @ `584b3c3a5322`, 2026-12-12; generated with `github.com/mmcloughlin/addchain v0.4.0`): `ecc/bls12-381/{fp,fr}/element_exp.go`, `ecc/bls12-377/{fp,fr}/element_exp.go`, `ecc/bn254/{fp,fr}/element_exp.go`, `field/{goldilocks,koalabear}/element_exp.go`.
- **`zkcrypto/bls12_381`** (`main` @ `24f6b89ce906`, 2026-11-11; generated with `addchain 0.3.1`): `src/chains/{fp.rs,fp2.rs,p_minus3_over4.rs,scalar.rs}`.
- **`supranational/blst`** (`master` @ `a8b7ba7cd6f6`, 2026-12-11): `src/recip-addchain.h` (460 ops: 379S + 81M, 16 temp regs) and `src/sqrt-addchain.h` (457 ops: 377S + 80M, 16 temp regs).
- **`zcash/pasta_curves`** (`main` @ `a9460f85ea61`, 2026-11-25): `src/fields/fp.rs` (246 ops: 223S + 23M) and `src/fields/fq.rs` (247 ops: 223S + 24M).
- **`Plonky3/Plonky3`** (`main` @ `0d803737b681`, 2026-10-26): `field/src/exponentiation.rs` (`exp_1420470955`: 36 ops = 29S + 7M; `exp_1725656503`: 37 ops = 29S + 8M).

## Chain Format & Independent Verification

Each file in `chains/<id>.json` stores an explicit straight-line addition chain as an array `ops` of length $L$:
- Node `0` represents the input $x^1$ (exponent $a_0 = 1$).
- For $k = 0, \dots, L - 1$, `ops[k] = [i, j]` ($0 \le i \le j \le k$) defines node $k + 1$ as $x^{a_i} \cdot x^{a_j} = x^{a_i + a_j}$ (a squaring when $i = j$, a multiplication when $i < j$).
- Node $L$ equals the exact target exponent $E$.

Verify integrity and all 24 chains with zero external dependencies (Python 3.10+ stdlib only):

```bash
sha256sum -c SHA256SUMS
python3 verify_chains.py
```

`verify_chains.py` replays exact big-integer exponents from $a_0 = 1$, checks squaring/multiplication/register counts and zero dead steps, verifies straight-line modular exponentiation against `pow(x, E, p)` on edge cases plus 128 pseudorandom elements per chain, validates field-specific algebraic laws, and runs a fail-closed mutation control on the final step of every chain.

## License

MIT License (see `LICENSE`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T02:04:41Z`
- **Strongest Prior Published Record Checked:** The strongest comparable published chains per exponent are exactly the ones the README cites, and I confirmed each against the live upstream source. gnark-crypto (addchain v0.4.0): BLS12-381 Fp (p+1)/4 = 449 (373S+76M), (p-3)/4 = 449 (374S+75M), (p-10)/27 = 449, (2p+7)/27 = 450; Fr (2r+1)/9 = 301; BLS12-377 Fp sqrt 386, Fr sqrt 242, cube roots 443/443/291; BN254 300/301/270; Goldilocks 74/72; KoalaBear 37 (28S+9M). zkcrypto/bls12_381: p-2 = 455 (382S+73M), (p-1)/2 = 454, (p^2-9)/16 = 891 (754S+137M), r-2 = 300 (254S+46M), Fr (t-1)/2 = 263 (221S+42M). supranational/blst: p-2 = 460, (p-3)/4 = 457. zcash/pasta_curves: 246 (223S+23M) and 247 (223S+24M). Plonky3: KoalaBear x^(1/3) = 36 (29S+7M), BabyBear x^(1/7) = 37 (29S+8M). Wahby–Boneh (eprint 2019/403, kwantam/bls12-381_hash): (p-3)/4 = 457, (p^2-9)/16 = 894. No source I could read ties or beats any of the 24 release chains.
- **Live External Sources Checked:**
  - https://raw.githubusercontent.com/Consensys/gnark-crypto/master/ecc/bls12-381/fp/element_exp.go (and the bls12-381/fr, bls12-377/{fp,fr}, bn254/{fp,fr}, field/goldilocks, field/koalabear, field/babybear element_exp.go files) — every 'Operations: N squares M multiplies' comment matches the README baseline rows
  - https://raw.githubusercontent.com/zkcrypto/bls12_381/main/src/chains/fp.rs , fp2.rs , p_minus3_over4.rs , scalar.rs — doc-comment counts 381S+71M, 382S+73M, 381S+73M, 754S+137M, 381S+72M, 254S+46M, 221S+42M all match the README
  - https://raw.githubusercontent.com/supranational/blst/master/src/recip-addchain.h and https://raw.githubusercontent.com/supranational/blst/master/src/sqrt-addchain.h — counted 379S+81M = 460 and 377S+80M = 457, matching the README
  - https://raw.githubusercontent.com/zcash/pasta_curves/main/src/fields/fp.rs and https://raw.githubusercontent.com/zcash/pasta_curves/main/src/fields/fq.rs — pow_by_t_minus1_over2 counted 223S+23M = 246 (Pallas) and 223S+24M = 247 (Vesta), matching the README
  - https://raw.githubusercontent.com/Plonky3/Plonky3/main/field/src/exponentiation.rs — exp_1420470955: 29S+7M = 36; exp_1725656503: 29S+8M = 37, matching the README
  - https://github.com/kwantam/bls12-381_hash (src/bint/bint_chains.h, src/bint2/bint2_chains.h; Wahby–Boneh, https://eprint.iacr.org/2019/403) — (p-3)/4: 377S+80M = 457; (p^2-9)/16: 754S+140M = 894; both weaker than the README baselines
  - https://raw.githubusercontent.com/kilic/bls12-381/master/fp.go — sqrtAddchain for (p-3)/4: 377S+80M = 457, same chain as blst
  - https://github.com/mmcloughlin/addchain and https://sources.debian.org/src/addchain/0.4.0-3/doc/results.md — generator behind the gnark/zkcrypto baselines; results page has no BLS12-381/BN254/Pasta entry
<!-- VERIFYHASH_PRIOR_ART_END -->
