# Constant-Time Addition Chains for NIST PQC SQIsign, BLS24/BW6 Pairing Curves, and Standard ECC Fields

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25175881.svg)](https://doi.org/10.5281/zenodo.25175881)

This repository publishes **31 explicit, verified constant-time addition chains** for square root, progenitor, Legendre symbol, field inversion, Tonelli-Shanks, and cube root exponentiations across six deployed cryptographic curve and post-quantum prime families:

- **NIST PQC Round-3 SQIsign** (spec `2026-09-01`, Levels 1, 3, and 5): $p_{324,3} = 3 \cdot 2^{324} - 1$, $p_{500,27} = 27 \cdot 2^{500} - 1$, and $p_{664,17} = 17 \cdot 2^{664} - 1$.
- **BLS24-315** ($\mathbb{F}_p = \text{BW6-633 }\mathbb{F}_r$ and $\mathbb{F}_r$), **BLS24-317** ($\mathbb{F}_p, \mathbb{F}_r$), and **BW6-633** ($\mathbb{F}_p$).
- **secp256k1** ($\mathbb{F}_p, \mathbb{F}_r$) and **NIST P-256 / secp256r1** ($\mathbb{F}_p, \mathbb{F}_r$).

Relative to the strongest pinned live upstream baseline per exponent across `SQISign/the-sqisign` (both `sat64` and `ref` backends) and `Consensys/gnark-crypto` (`addchain v0.4.0`), the 31 chains achieve an aggregate reduction of **-268 total field operations** and **-255 field multiplications** (strictly shorter total length on 30 of 31 exponents, and -10 multiplications at matched total length on `secp256r1` $\mathbb{F}_r$ Tonelli-Shanks). No global-optimality claim is made; all counts reflect explicit straight-line addition chains verified independently from $a_0 = 1$.

## Highlight Results

- **NIST PQC Round-3 SQIsign (spec `2026-09-01`) square roots $(p + 1)/4 = c \cdot 2^{f-2}$:**
  - **`p324_3` (L1):** **324 ops** (323S + 1M, 2 temp regs) vs `the-sqisign sat64` 335 (-11 ops, -12 M) and `ref` 338 (-14 ops, -15 M).
  - **`p500_27` (L3):** **504 ops** (501S + 3M, 3 temp regs) vs `the-sqisign sat64` 519 (-15 ops, -15 M) and `ref` 526 (-22 ops, -25 M).
  - **`p664_17` (L5):** **667 ops** (666S + 1M, 2 temp regs) vs `the-sqisign sat64` 681 (-14 ops, -15 M) and `ref` 686 (-19 ops, -23 M).
- **SQIsign progenitors $(p - 3)/4$ and field inversions $p - 2$:** `p500_27` inversion $p - 2$ drops to **517 ops** (503S + 14M, 4 regs) vs `sat64` 521 (-4 ops, -4 M) and `ref` 528 (-11 ops, -14 M); `p324_3` inversion drops to **335 ops** (-2 vs `sat64`, -5 vs `ref`); `p664_17` inversion drops to **681 ops** (-2 vs `sat64`, -7 vs `ref`); `p500_27` progenitor drops to **516 ops** (-2 vs `sat64`, -9 vs `ref`).
- **BW6-633 $\mathbb{F}_p$ (633-bit 2-chain pairing field):** cube-root helper $(p - 4)/9$ drops from `gnark-crypto` 743 to **725 ops** (624S + 101M — **-18 ops, -17 M**), and square-root helper $(p - 5)/8$ drops from 745 to **728 ops** (**-17 ops, -15 M**).
- **BLS24-315 ($\mathbb{F}_p$ = BW6-633 $\mathbb{F}_r$, and $\mathbb{F}_r$):** $(p - 10)/27$ drops from 371 to **354 ops** (300S + 54M, 7 regs — **-17 ops, -14 M**), and Tonelli-Shanks $(t - 1)/2$ drops from 352 to **337 ops** (**-15 ops, -8 M**).
- **BLS24-317 ($\mathbb{F}_p, \mathbb{F}_r$):** hash-to-curve $(p - 3)/4$ drops from 378 to **362 ops** (304S + 58M, 7 regs — **-16 ops, -10 M**); $\mathbb{F}_r$ cube root $(r + 2)/9$ drops from 302 to **287 ops** (**-15 ops, -15 M**).
- **secp256k1 & NIST P-256 (`secp256r1`):** `secp256k1` $\mathbb{F}_p$ $(p + 2)/9$ drops from 276 to **270 ops** (**-6 ops, -8 M**, 6 regs); NIST P-256 $\mathbb{F}_p$ $(p - 4)/9$ drops from 278 to **274 ops** (**-4 ops, -10 M**, 6 regs); NIST P-256 $\mathbb{F}_r$ $(r + 2)/9$ drops from 296 to **290 ops** (**-6 ops, -13 M**).

## Exact Algebraic Structure

Every structured family exploits exact positive integer identities in the prime parameter so that $x^{A \cdot B + C} = (x^A)^B \cdot x^C$ evaluates strictly with branch-free field squarings and multiplications (zero field inversions or subtractions) and minimal temporary registers:

- **SQIsign primes $p = c \cdot 2^f - 1$ (with $r_m = 2^m - 1$):**
  - Square root: $(p + 1)/4 = c \cdot 2^{f - 2}$, avoiding the full progenitor $(p - 3)/4$ whenever only $x^{(p+1)/4}$ is required (1 to 3 multiplications total).
  - Inversion: $p_{324,3} - 2 = 3 \, r_{324}$; $\quad p_{500,27} - 2 = 3 \bigl(8(r_{500} + 1) + r_{500}\bigr)$; $\quad p_{664,17} - 2 = 17 \, r_{664} + 14$ (reusing intermediate values $12$ and $2$ inside $r_4$).
  - Progenitor & Legendre: $(p - 3)/4 = (c - 1)(r_{f-2} + 1) + r_{f-2}$ using optimal addition chains of length $\ell(498) = 11$ and $\ell(662) = 12$ for the repunit block length, and $(p - 1)/2 = 2 \cdot (p - 3)/4 + 1$.
- **BLS24-315 ($w = -u = \text{0xbfcfffff}$, $w + 1 = 9 \cdot 341 \cdot 2^{20}$, $a_3 = 1023$, $a = 3069$, $A = (w - 1)/2$, $Q_4 = (w^4 - 1)/2^{22} = a A (w^2 + 1)/2$, $M_9 = (w^4 - 1)/9 = 3K + 1$, $d = (341 \cdot 2^{20} - 2)/3$):**
  - $\mathbb{F}_r$: $(t - 1)/2 = 2^{21} Q_4^2 + (Q_4 - 1)/2$; $\quad (2r + 7)/27 = 6 M_9^2 + (2 M_9 + 1)/3 = 2^{21} a_3 (w - 1)(w^2 + 1)(3K + 1) + (2K + 1)$.
  - $\mathbb{F}_p$: $(t - 1)/2 = 3 a_3 \bigl(a_3 \cdot 2^{41} Q_4 (2^{22} Q_4 + 1) + (a_3 \cdot 2^{19} - 1)\bigr) + 1534$ (sharing $A = 3(a_3 \cdot 2^{19} - 1) + 2$); $\quad (p - 10)/27 = 341 \cdot 2^{20} \bigl(341 \cdot 2^{42} Q_4 (2^{22} Q_4 + 1) + (3d + 1)\bigr) + (2d + 1)$ (sharing $w - 1 = 27 d + 16$), and $(2p + 7)/27 = 2 \cdot (p - 10)/27 + 1$.
- **BLS24-317 ($u = \text{0xd9018000} = 2^{15} k$, $k = \text{0x1b203}$, $u_3 = (u - 1)/3$, $h = (u_3 - 1)/4$, $m = (u_3 - 2)/9$, $q_3 = (u^4 - 7)/9$):**
  - $\mathbb{F}_r$: $(r + 2)/9 = q_3 (u^4 + 6) + 5$.
  - $\mathbb{F}_p$: $(p - 3)/4 = u_3 \bigl(3 u_3 \cdot 2^{58} k^4 (u - 1)(u + 1)(u^2 + 1) + 3h + 1\bigr) + 2h$ and $(p + 1)/4 = (p - 3)/4 + 1$; $\quad (p - 10)/27 = u_3 \bigl(u_3 q_3 (u^4 + 6) + 43m + 9\bigr) + (6m + 1)$ and $(2p + 7)/27 = 2 \cdot (p - 10)/27 + 1$.
- **secp256k1 & NIST P-256 Solinas base-$2^6$ repunits ($R_6(m) = (2^{6m} - 1)/63$, $R_2(m) = (2^{2m} - 1)/3$):**
  - `secp256k1` $\mathbb{F}_p$: $(p - 7)/9 = 7 R_6(37) \cdot 2^{34} + \text{0x555554e8}$, $\quad (p + 2)/9 = (p - 7)/9 + 1$.
  - `secp256r1` $\mathbb{F}_p$: $(p - 4)/9 = 7 R_6(5) \cdot 2^{226} + R_2(16) \cdot 2^{192} + 7 R_6(16)(4 \cdot 2^{96} + 5)$, $\quad (2p + 1)/9 = 2 \cdot (p - 4)/9 + 1$.

## Complete Verified Results Table

| Chain ID | Field | Role | Bits | This Release (S + M) | Regs | Pinned Live Upstream Baseline(s) | $\Delta$ Total | $\Delta$ Mul |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| `sqisign_p324_3_sqrt_p_plus1_div4` | SQIsign p324_3 (L1) | Square root (p+1)/4 | 324 | **324** (323S + 1M) | 2 | the-sqisign sat64 (335 = 322S+13M); the-sqisign ref 338 (322S+16M) | **-11** | **-12** |
| `sqisign_p324_3_inv_p_minus2` | SQIsign p324_3 (L1) | Field inversion p-2 | 326 | **335** (324S + 11M) | 5 | the-sqisign sat64 (337 = 324S+13M); the-sqisign ref 340 (324S+16M) | **-2** | **-2** |
| `sqisign_p500_27_sqrt_p_plus1_div4` | SQIsign p500_27 (L3) | Square root (p+1)/4 | 503 | **504** (501S + 3M) | 3 | the-sqisign sat64 (519 = 501S+18M); the-sqisign ref 526 (498S+28M) | **-15** | **-15** |
| `sqisign_p500_27_exp3div4` | SQIsign p500_27 (L3) | Progenitor (p-3)/4 | 503 | **516** (501S + 15M) | 4 | the-sqisign sat64 (518 = 501S+17M); the-sqisign ref 525 (498S+27M) | **-2** | **-2** |
| `sqisign_p500_27_legendre_p_minus1_div2` | SQIsign p500_27 (L3) | Legendre / is_square (p-1)/2 | 504 | **518** (502S + 16M) | 4 | the-sqisign sat64 (520 = 502S+18M); the-sqisign ref 527 (499S+28M) | **-2** | **-2** |
| `sqisign_p500_27_inv_p_minus2` | SQIsign p500_27 (L3) | Field inversion p-2 | 505 | **517** (503S + 14M) | 4 | the-sqisign sat64 (521 = 503S+18M); the-sqisign ref 528 (500S+28M) | **-4** | **-4** |
| `sqisign_p664_17_sqrt_p_plus1_div4` | SQIsign p664_17 (L5) | Square root (p+1)/4 | 667 | **667** (666S + 1M) | 2 | the-sqisign sat64 (681 = 665S+16M); the-sqisign ref 686 (662S+24M) | **-14** | **-15** |
| `sqisign_p664_17_exp3div4` | SQIsign p664_17 (L5) | Progenitor (p-3)/4 | 667 | **679** (665S + 14M) | 5 | the-sqisign sat64 (680 = 665S+15M); the-sqisign ref 685 (662S+23M) | **-1** | **-1** |
| `sqisign_p664_17_legendre_p_minus1_div2` | SQIsign p664_17 (L5) | Legendre / is_square (p-1)/2 | 668 | **681** (666S + 15M) | 5 | the-sqisign sat64 (682 = 666S+16M); the-sqisign ref 687 (663S+24M) | **-1** | **-1** |
| `sqisign_p664_17_inv_p_minus2` | SQIsign p664_17 (L5) | Field inversion p-2 | 669 | **681** (667S + 14M) | 6 | the-sqisign sat64 (683 = 667S+16M); the-sqisign ref 688 (664S+24M) | **-2** | **-2** |
| `bls24_315_fr_sqrt_t_minus1_div2` | BLS24-315 Fr | Tonelli-Shanks (t-1)/2 | 230 | **266** (219S + 47M) | 6 | gnark-crypto (277 = 225S+52M) | **-11** | **-5** |
| `bls24_315_fr_cbrt_2r_plus7_div27` | BLS24-315 Fr | Cube root (2r+7)/27 | 249 | **288** (238S + 50M) | 6 | gnark-crypto (301 = 244S+57M) | **-13** | **-7** |
| `bls24_315_fp_sqrt_t_minus1_div2` | BLS24-315 Fp (BW6-633 Fr) | Tonelli-Shanks (t-1)/2 | 294 | **337** (281S + 56M) | 7 | gnark-crypto (352 = 288S+64M) | **-15** | **-8** |
| `bls24_315_fp_cbrt_p_minus10_div27` | BLS24-315 Fp (BW6-633 Fr) | Cube root helper (p-10)/27 | 310 | **354** (300S + 54M) | 7 | gnark-crypto (371 = 303S+68M) | **-17** | **-14** |
| `bls24_315_fp_cbrt_2p_plus7_div27` | BLS24-315 Fp (BW6-633 Fr) | Cube root (2p+7)/27 | 311 | **356** (301S + 55M) | 7 | gnark-crypto (373 = 304S+69M) | **-17** | **-14** |
| `bls24_317_fr_sqrt_t_minus1_div2` | BLS24-317 Fr | Tonelli-Shanks (t-1)/2 | 194 | **230** (188S + 42M) | 12 | gnark-crypto (234 = 190S+44M) | **-4** | **-2** |
| `bls24_317_fr_cbrt_r_plus2_div9` | BLS24-317 Fr | Cube root (r+2)/9 | 251 | **287** (244S + 43M) | 6 | gnark-crypto (302 = 244S+58M) | **-15** | **-15** |
| `bls24_317_fp_h2c_p_minus3_div4` | BLS24-317 Fp | Hash-to-curve inv-sqrt (p-3)/4 | 315 | **362** (304S + 58M) | 7 | gnark-crypto (378 = 310S+68M) | **-16** | **-10** |
| `bls24_317_fp_sqrt_p_plus1_div4` | BLS24-317 Fp | Square root (p+1)/4 | 315 | **363** (304S + 59M) | 7 | gnark-crypto (378 = 310S+68M) | **-15** | **-9** |
| `bls24_317_fp_cbrt_p_minus10_div27` | BLS24-317 Fp | Cube root helper (p-10)/27 | 312 | **364** (301S + 63M) | 7 | gnark-crypto (373 = 307S+66M) | **-9** | **-3** |
| `bls24_317_fp_cbrt_2p_plus7_div27` | BLS24-317 Fp | Cube root (2p+7)/27 | 313 | **366** (302S + 64M) | 7 | gnark-crypto (374 = 308S+66M) | **-8** | **-2** |
| `secp256k1_fp_cbrt_p_minus7_div9` | secp256k1 Fp | Cube root helper (p-7)/9 | 253 | **269** (252S + 17M) | 6 | gnark-crypto (270 = 248S+22M) | **-1** | **-5** |
| `secp256k1_fp_cbrt_p_plus2_div9` | secp256k1 Fp | Cube root (p+2)/9 | 253 | **270** (252S + 18M) | 6 | gnark-crypto (276 = 250S+26M) | **-6** | **-8** |
| `secp256k1_fr_cbrt_r_plus2_div9` | secp256k1 Fr | Cube root (r+2)/9 | 253 | **287** (250S + 37M) | 10 | gnark-crypto (290 = 243S+47M) | **-3** | **-10** |
| `secp256r1_fp_cbrt_p_minus4_div9` | NIST P-256 (secp256r1) Fp | Cube root helper (p-4)/9 | 253 | **274** (252S + 22M) | 6 | gnark-crypto (278 = 246S+32M) | **-4** | **-10** |
| `secp256r1_fp_cbrt_2p_plus1_div9` | NIST P-256 (secp256r1) Fp | Cube root (2p+1)/9 | 254 | **276** (253S + 23M) | 6 | gnark-crypto (278 = 249S+29M) | **-2** | **-6** |
| `secp256r1_fr_cbrt_r_plus2_div9` | NIST P-256 (secp256r1) Fr | Cube root (r+2)/9 | 253 | **290** (250S + 40M) | 10 | gnark-crypto (296 = 243S+53M) | **-6** | **-13** |
| `secp256r1_fr_sqrt_t_minus1_div2` | NIST P-256 (secp256r1) Fr | Tonelli-Shanks (t-1)/2 | 251 | **289** (248S + 41M) | 13 | gnark-crypto (289 = 238S+51M) | +0 | **-10** |
| `bw6_633_fp_sqrt_p_minus5_div8` | BW6-633 Fp | Square root helper (p-5)/8 | 630 | **728** (623S + 105M) | 21 | gnark-crypto (745 = 625S+120M) | **-17** | **-15** |
| `bw6_633_fp_cbrt_p_minus4_div9` | BW6-633 Fp | Cube root helper (p-4)/9 | 630 | **725** (624S + 101M) | 21 | gnark-crypto (743 = 625S+118M) | **-18** | **-17** |
| `bw6_633_fp_cbrt_2p_plus1_div9` | BW6-633 Fp | Cube root (2p+1)/9 | 631 | **727** (625S + 102M) | 21 | gnark-crypto (744 = 626S+118M) | **-17** | **-16** |

**Aggregate delta across all 31 chains (vs strongest pinned baseline per exponent):** **-268 total operations**, **-255 multiplications**.

## Pinned Upstream Baselines

All prior-art operation counts were extracted and simulated directly from live upstream source code at the following pinned commits (and checked against Neill Clift's `additionchains.com/LargeChains.html` updated 2026-12-13, which contains no competing entries for any of these 31 exponents):

- **`SQISign/the-sqisign`** (`main` @ `f417ebd4c2c3`):
  - `src/gf/sat64/lvlx/fp_generic.c`: binary `pow_ones` + `(C-1)*2^(T-2) + (2^(T-2)-1)` for `fp_exp3div4`, `fp_sqrt`, `fp_is_square`, and `fp_inv` across `p324_3`, `p500_27`, and `p664_17`.
  - `src/gf/ref/{p324_3,p500_27,p664_17}/fp_*_64.inc`: `modpro`, `modsqrt`, `modqr`, and `modinv` chains generated by Mike Scott's `modarith/monty.py`.
- **`Consensys/gnark-crypto`** (`master` @ `584b3c3a5322`; generated with `github.com/mmcloughlin/addchain v0.4.0`): `ecc/bls24-315/{fp,fr}/element_exp.go`, `ecc/bls24-317/{fp,fr}/element_exp.go`, `ecc/bw6-633/fp/element_exp.go`, `ecc/secp256k1/{fp,fr}/element_exp.go`, and `ecc/secp256r1/{fp,fr}/element_exp.go`.

## Chain Format & Independent Verification

Each file in `chains/<id>.json` stores an explicit straight-line addition chain as an array `ops` of length $L$:
- Node `0` represents the input $x^1$ (exponent $a_0 = 1$).
- For $k = 0, \dots, L - 1$, `ops[k] = [i, j]` ($0 \le i \le j \le k$) defines node $k + 1$ as $x^{a_i} \cdot x^{a_j} = x^{a_i + a_j}$ (a squaring when $i = j$, a multiplication when $i < j$).
- Node $L$ equals the exact target exponent $E$.

Verify integrity and all 31 chains with zero external dependencies (Python 3.10+ stdlib only):

```bash
sha256sum -c SHA256SUMS
python3 verify_chains.py
```

`verify_chains.py` replays exact big-integer exponents from $a_0 = 1$, checks squaring/multiplication/register counts and zero dead steps, verifies straight-line modular exponentiation against `pow(x, E, p)` on edge cases plus 128 pseudorandom elements per chain, validates field-specific algebraic laws, and runs a fail-closed mutation control on the final step of every chain.

## License

MIT License (see `LICENSE`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T04:08:02Z`
- **Strongest Prior Published Record Checked:** For each exponent, the strongest published chains I found are the ones the README already pins. For SQIsign these are the-sqisign sat64 fp_generic.c and ref/modarith (monty.py) chains. Example: p500_27 sqrt sat64 = 519, ref = 526; the Rust sqisign-verify crate (docs.rs/sqisign-verify 0.3.0, level5.rs) independently confirms 498S+28M = 526. For BLS24-315/317, BW6-633, secp256k1 and P-256 these are the gnark-crypto chains produced with mmcloughlin/addchain v0.4.0 (e.g., BW6-633 (p-4)/9 = 743, secp256r1 Fr (t-1)/2 = 289 with 51M). mmcloughlin/addchain results.md and briansmith.org cover only inversion exponents (secp256k1 Fp inversion 269, P-256 Fp 266), which are not among these 31 targets. I found no published chain that ties or beats any of the 31 release chains.
- **Live External Sources Checked:**
  - https://github.com/mmcloughlin/addchain (results table: secp256k1 / P-256 inversion chains; no sqrt or cube-root chains for these exponents)
  - https://sources.debian.org/src/addchain/0.4.0-3/doc/results.md
  - https://briansmith.org/ecc-inversion-addition-chains-01 (secp256k1 / P-256 inversion chains only)
  - https://docs.rs/sqisign-verify/0.3.0/src/sqisign_verify/fp/level5.rs.html (p = 27*2^500-1: modpro uses 498S+27M, so sqrt costs 498S+28M = 526, inversion 500S+28M = 528. That matches the README's 'ref' baseline and is worse than the release)
  - https://eprint.iacr.org/2026/392 (cube roots in F_p^2 via a single F_p addition chain; no explicit chains for these exponents)
  - https://eprint.iacr.org/2025/1387 (addition chains for pairing final exponentiation; different primitive)
  - https://eprint.iacr.org/2026/2221 (SQIsign primes; no exponentiation chains)
  - https://wwwhomes.uni-bielefeld.de/achim/addition_chain_bibliography.html
<!-- VERIFYHASH_PRIOR_ART_END -->
