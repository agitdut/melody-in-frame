# Melody in Frame — SYMPHONY Prelude No. 636

[![make.fun](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/agitdut/melody-in-frame/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/agitdut/melody-in-frame/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

A make.fun entry for [Melody in Frame: Show Your SYMPHONY Prelude Notes](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2).

`main.py` (pure Python standard library — no fonts, no image libraries, no
network) renders the entrant's "Your Melody" section as one 1024×1024 PNG:
the eight notes of the SYMPHONY Prelude melody on a treble staff, the
Melody No. 636, and one tile per note with its beat length.

## The melody

Registered on BNB Chain at PreludeRegistry
(`0xeA2FC84d8B87cB8CbCd27bda65761625BB7dB678`), Prelude Pass **#636**
(tokenId 636, verified on-chain). The melody follows the site's public
recipe (keccak-256 of the 20 wallet bytes, pentatonic scale, rhythm from
the hash parity):

| # | Note | Beat |
|---|------|------|
| 1 | D5 | 1/2 |
| 2 | A5 | 1 |
| 3 | G4 | 1 |
| 4 | D4 | 1 |
| 5 | D5 | 1/2 |
| 6 | C4 | 1 |
| 7 | E5 | 1 |
| 8 | E4 | 1/2 |

Tempo: 1 beat = 0.45 s, 6.5 beats total.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024×1024, ~15 KB). Two runs are byte-identical
(no clock, no randomness, no network).
