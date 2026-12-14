# Shorter Constant-Time Addition Chains for BN254, Grumpkin, secp256k1, NIST P-256, MamaBear, NUMS P512d1, and SM2 Fields

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25178274.svg)](https://doi.org/10.5281/zenodo.25178274)

Explicit, machine-verified constant-time straight-line addition chains for **11** finite-field exponentiations actively deployed in `Consensys/gnark-crypto` (`master` @ `584b3c3a5322`) and `randombit/botan` (`master` @ `df3aad86ceca`), achieving an aggregate reduction of **-56 total field operations** (**-55 field multiplications**, **-1 squarings**) relative to pinned live upstream source code.

Live repository checks (December 2026) confirm that none of these 11 exponents appear on Neill Clift's `additionchains.com` benchmark tables (`LargeChains.html` / CSV, updated 2026-12-13) or in prior VerifyHash addition-chain releases (`163`, `203`, `214`). No claim of proven global shortest-chain optimality is made for any exponent in this release.

## Intrinsic Algebraic Structure

- **NUMS P512d1 ($p = 2^{512} - 569$, $r_m = 2^m - 1$):**
  Both the squared-inverse exponent $p - 3 = ((r_{502} \cdot 2^4 + r_3) \cdot 2^4 + 1) \cdot 2^2$ and the square-root exponent $(p + 1)/4 = ((r_{502} \cdot 2^4 + r_3) \cdot 2^3 + 1) \cdot 2$ share the length-12 monotone star addition chain `[1, 2, 3, 6, 12, 24, 48, 96, 102, 198, 200, 400, 502]` for the repunit block length $502$ that contains $3$ internally, realizing $r_{502}$ and $r_3$ together in $501\,\text{S} + 12\,\text{M}$ with zero auxiliary squarings and cutting both `fe_invert2` (`526 -> 525`) and `fe_sqrt` (`524 -> 523`) by `-1 M`.
- **SM2 / `sm2p256v1` ($p = 2^{256} - 2^{224} - 2^{96} + 2^{64} - 1$):**
  Both `fe_invert2` ($p - 3 = (((r_{31} \cdot 2^{129} + r_{128}) \cdot 2^{94}) + r_{62}) \cdot 2^2$) and `fe_sqrt` ($(p + 1)/4 = (((r_{31} \cdot 2^{129} + r_{128}) \cdot 2^{32}) + 1) \cdot 2^{62}$) share the 7-multiplication star prefix `[1, 2, 3, 4, 7, 14, 28, 31]` yielding both $r_4$ and $r_{31}$ in $30\,\text{S} + 7\,\text{M}$, followed by a single shifted value $r_{31} \cdot 2^{31}$ reused for both $r_{62} = r_{31} \cdot 2^{31} + r_{31}$ and $r_{31} \cdot 2^{63} + r_{62}$, realizing the shared top prefix $r_{31} \cdot 2^{129} + r_{128}$ in $159\,\text{S} + 11\,\text{M}$ and cutting both `fe_invert2` (`268 -> 267`) and `fe_sqrt` (`266 -> 265`) by `-1 M`.
- **BN254 & Grumpkin Mod-27 Cube-Root Pair ($p \equiv 19 \pmod{27}$, $r \equiv 19 \pmod{27}$):**
  The cube-root exponent and its helper satisfy the consecutive identity $(p + 8)/27 = (p - 19)/27 + 1$ (and identically $(r + 8)/27 = (r - 19)/27 + 1$), giving exact 291/292-step ($\mathbb{F}_p$) and 289/290-step ($\mathbb{F}_r$) chains saving `-9` to `-11` total operations (`-9` to `-12 M`) per chain over `Consensys/gnark-crypto`.
- **secp256k1 & NIST P-256 Scalar-Field Legendre Exponents:**
  Exploiting the long upper repunit prefixes of $(r - 1)/2$ (`R_127` for `secp256k1` $\mathbb{F}_r$; `R_31` and `R_63` for `secp256r1` $\mathbb{F}_r$) reduces `ExpByLegendreExp` from `291 -> 285` (`-6` ops, `-5 M`) on `secp256k1` $\mathbb{F}_r$ and from `293 -> 289` (`-4` ops, `-5 M`) on `secp256r1` $\mathbb{F}_r$.
- **MamaBear 49-Bit Cube Root ($p = 2^{49} - 2^{34} + 1 \equiv 2 \pmod 3$):**
  Since $3 \cdot ((2p + 1)/3) = 2p + 1 \equiv 1 \pmod{p - 1}$, $x^{(2p+1)/3}$ is the exact unique cube root in $\mathbb{F}_p$, realized in `46S + 9M = 55` operations (`-1` op vs `Consensys/gnark-crypto`).

## Complete Verified Results Table (`chains/index.json`)

| Chain ID | Field | Role | Bits | This Release (S + M) | Regs | Pinned Live Upstream Baseline | $\Delta$ Total | $\Delta$ Mul |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | ---: |
| `bn254_fp_cbrt_p_plus8_div27` | BN254 Fp / Grumpkin Fr | Cube root (p+8)/27 | 249 | **292** (242S+50M) | 11 | 301 (242S+59M) [Consensys/gnark-crypto] | **-9** | **-9** |
| `bn254_fp_cbrt_helper_p_minus19_div27` | BN254 Fp / Grumpkin Fr | Cube-root helper (p-19)/27 | 249 | **291** (242S+49M) | 11 | 301 (243S+58M) [Consensys/gnark-crypto] | **-10** | **-9** |
| `bn254_fr_cbrt_r_plus8_div27` | BN254 Fr / Grumpkin Fp | Cube root (r+8)/27 | 249 | **290** (244S+46M) | 13 | 301 (243S+58M) [Consensys/gnark-crypto] | **-11** | **-12** |
| `grumpkin_fp_cbrt_helper_r_minus19_div27` | Grumpkin Fp / BN254 Fr | Cube-root helper (r-19)/27 | 249 | **289** (244S+45M) | 13 | 300 (244S+56M) [Consensys/gnark-crypto] | **-11** | **-11** |
| `secp256k1_fr_legendre_r_minus1_div2` | secp256k1 Fr | Legendre (r-1)/2 | 255 | **285** (251S+34M) | 10 | 291 (252S+39M) [Consensys/gnark-crypto] | **-6** | **-5** |
| `secp256r1_fr_legendre_r_minus1_div2` | NIST P-256 (secp256r1) Fr | Legendre (r-1)/2 | 255 | **289** (254S+35M) | 12 | 293 (253S+40M) [Consensys/gnark-crypto] | **-4** | **-5** |
| `mamabear_cbrt_2p_plus1_div3` | MamaBear (49-bit) | Cube root (2p+1)/3 | 49 | **55** (46S+9M) | 4 | 56 (47S+9M) [Consensys/gnark-crypto] | **-1** | **+0** |
| `numsp512d1_fp_inv2_p_minus3` | NUMS P512d1 Fp | Squared inverse p-3 | 512 | **525** (511S+14M) | 6 | 526 (511S+15M) [randombit/botan] | **-1** | **-1** |
| `numsp512d1_fp_sqrt_p_plus1_div4` | NUMS P512d1 Fp | Square root (p+1)/4 | 510 | **523** (509S+14M) | 6 | 524 (509S+15M) [randombit/botan] | **-1** | **-1** |
| `sm2p256v1_fp_inv2_p_minus3` | SM2 (sm2p256v1) Fp | Squared inverse p-3 | 256 | **267** (255S+12M) | 5 | 268 (255S+13M) [randombit/botan] | **-1** | **-1** |
| `sm2p256v1_fp_sqrt_p_plus1_div4` | SM2 (sm2p256v1) Fp | Square root (p+1)/4 | 254 | **265** (253S+12M) | 5 | 266 (253S+13M) [randombit/botan] | **-1** | **-1** |

**Aggregate delta across all 11 active production chains:** **-56 total operations** (**-55 multiplications**, **-1 squarings**).

## Pinned Upstream Baselines

All baseline operation counts were extracted and replayed directly from live upstream source code at the following pinned commits:

- **`Consensys/gnark-crypto`** (`master` @ `584b3c3a5322`, 2026-12-12; chains generated with `github.com/mmcloughlin/addchain v0.4.0`):
  - `ecc/bn254/fp/element_exp.go` (`ExpByCbrtQPlus8Div27`: `242S+59M=301`; `ExpByCbrtHelperQMinus19Div27`: `243S+58M=301`; shared with `ecc/grumpkin/fr/element_exp.go`)
  - `ecc/bn254/fr/element_exp.go` (`ExpByCbrtQPlus8Div27`: `243S+58M=301`; shared with `ecc/grumpkin/fp/element_exp.go`)
  - `ecc/grumpkin/fp/element_exp.go` (`ExpByCbrtHelperQMinus19Div27`: `244S+56M=300`)
  - `ecc/secp256k1/fr/element_exp.go` (`ExpByLegendreExp`: `252S+39M=291`)
  - `ecc/secp256r1/fr/element_exp.go` (`ExpByLegendreExp`: `253S+40M=293`)
  - `field/mamabear/element_exp.go` (`ExpByCbrt2q1o3`: `47S+9M=56`)
- **`randombit/botan`** (`master` @ `df3aad86ceca`, 2026-12-13):
  - `src/lib/math/pcurves/pcurves_numsp512d1/pcurves_numsp512d1.cpp` (`fe_invert2`: `511S+15M=526`; `fe_sqrt`: `509S+15M=524`)
  - `src/lib/math/pcurves/pcurves_sm2p256v1/pcurves_sm2p256v1.cpp` (`fe_invert2`: `255S+13M=268`, comment notes generation by `github.com/mmcloughlin/addchain`; `fe_sqrt`: `253S+13M=266`)

## Chain Format & Independent Verification

Each file in `chains/<id>.json` stores an explicit straight-line addition chain as an array `ops` of length $L$:
- Node `0` represents the input $x^1$ (exponent $a_0 = 1$).
- For $k = 0, \dots, L - 1$, `ops[k] = [i, j]` ($0 \le i \le j \le k$) defines node $k + 1$ as $x^{a_i} \cdot x^{a_j} = x^{a_i + a_j}$ (a squaring when $i = j$, a multiplication when $i < j$).
- Node $L$ equals the exact target exponent $E$.

Verify integrity and all 11 chains with zero external dependencies (Python 3.10+ stdlib only):

```bash
sha256sum -c SHA256SUMS
python3 verify_chains.py
```

`verify_chains.py` replays exact big-integer exponents from $a_0 = 1$, checks squaring/multiplication/register counts and zero dead steps, verifies straight-line modular exponentiation against `pow(x, E, p)` on edge cases plus 128 pseudorandom field elements per chain, validates field-specific algebraic laws, and runs a fail-closed mutation control on the final step of every chain.

## License

MIT License (see `LICENSE`).

<!-- VERIFYHASH_PRIOR_ART_START -->
## Live Prior-Art Verification

- **Verified (UTC):** `2026-12-14T05:54:38Z`
- **Strongest Prior Published Record Checked:** For these 11 exact exponents I found no published chain or exact count other than the upstream code the README cites: gnark-crypto chains generated with mmcloughlin/addchain v0.4.0, and Botan pcurves for numsp512d1 and sm2p256v1. The closest public tables are the addchain results.md and Brian Smith's ecc-inversion-addition-chains page. They list inversion exponents (r-2 / p-2) for secp256k1 (scalar 290 best-known), P-256 (scalar 292), P-384 and Curve25519. These are different exponents from the (r-1)/2 Legendre, p-3 squared-inverse, (p+1)/4 square-root and mod-27 cube-root exponents here, so they cannot be compared directly. I found no source with a chain for any of these 11 exponents that ties or beats this release.
- **Live External Sources Checked:**
  - https://github.com/mmcloughlin/addchain (README results table: secp256k1 scalar inversion 293 vs best-known 290; P-256 scalar inversion 294 vs 292; these are r-2 inversion exponents, not (r-1)/2 Legendre exponents)
  - https://sources.debian.org/src/addchain/0.4.0-3/doc/results.md
  - https://briansmith.org/ecc-inversion-addition-chains-01 (hand-optimized inversion chains for secp256k1, P-256, P-384, Curve25519; no Legendre, cube-root, SM2, or NUMS P512d1 entries)
  - https://eprint.iacr.org/2016/1045 (fast addition chains for SIDH inversion/sqrt; different primes)
  - https://eprint.iacr.org/2023/553
  - https://mta.openssl.org/pipermail/openssl-dev/2016-June/007767.html (P-256 mod-n inversion chain; exponent n-2, not (n-1)/2)
  - https://go.googlesource.com/go/+/master/src/crypto/internal/nistec/fiat/p256_invert.go
  - https://pkg.go.dev/github.com/initLijing/gmsm@v0.15.6/internal/sm2ec/fiat (SM2 Invert generated by addchain; exponent p-2, not p-3 or (p+1)/4)
<!-- VERIFYHASH_PRIOR_ART_END -->
