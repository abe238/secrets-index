# Edition v0.4, M5: summary

coord.py sha256 `8120609db0d7a98a2505bd7de267518d14065bd588750934cf80574ae134c5b0`; cases sha256 `71373b85598a70258b2d3939f61d3540c462831602d177914e40418dd5d77c0e`; 18 sessions (main 5/7 kept, par20 5/6, cold 5/5).

## Bad news first

- 3 session(s) discarded by the load rule: 20261203T133206-seed23-m5-v04-main, 20261203T143405-seed24-m5-v04-par20, 20261203T144748-seed25-m5-v04-main
- 18 sessions given, 15 expected

## Does bypass beat fastsecrets on any row?

Every edition needs the owner's go before publishing, whatever the result. This section only says whether the fastsecrets site headline would need changing.

Verdict counts: B faster 29, no paired comparison 1.
In words (A is bypass, B is fastsecrets): fastsecrets faster in 29, no verdict (no paired comparison) in 1.

**YES or POSSIBLY: ask the owner before publishing.**
- POSSIBLY: bypass.session.get1 (25.37 ms) vs fastsecrets.pwkey.get1 (333.56 ms): no paired comparison (bypass.session.get1 and fastsecrets.pwkey.get1 ran in different passes (fast vs slow); no paired comparison)

## Every comparison (A = rival row, B = author row)

A positive A-B means bypass took longer, so fastsecrets was faster. The last column says it in words.

| A | B | A med | B med | A-B ms | 95% CI | verdict | in words |
|---|---|---|---|---|---|---|---|
| bypass.session.get1 | fastsecrets.soft.get1 | 25.37 | 3.2 | 22.3609 | [21.6221, 24.1845] | B faster | fastsecrets faster by 22.36 ms (7.9x as fast) |
| bypass.session.get1 | fastsecrets.se-tag.get1 | 25.37 | 8.98 | 16.525 | [15.8591, 18.2676] | B faster | fastsecrets faster by 16.52 ms (2.8x as fast) |
| bypass.session.get1 | fastsecrets.soft.get1.s500 | 25.37 | 3.33 | 22.2118 | [21.4902, 24.066] | B faster | fastsecrets faster by 22.21 ms (7.6x as fast) |
| bypass.session.get1 | fastsecrets.soft.get1.s5000 | 25.37 | 4.58 | 20.9432 | [20.2847, 22.68] | B faster | fastsecrets faster by 20.94 ms (5.5x as fast) |
| bypass.session.get1 | fastsecrets.soft.get1.scope5 | 25.37 | 3.28 | 22.24 | [21.5484, 24.1946] | B faster | fastsecrets faster by 22.24 ms (7.7x as fast) |
| bypass.session.get1 | fastsecrets.pwkey.get1 | 25.37 | 333.56 | - | - | no paired comparison | no verdict; on medians alone bypass is lower (25.37 vs 333.56 ms) |
| bypass.session.get1 | fastsecrets.se-p256tag.get1 | 25.37 | 8.98 | 16.5774 | [15.7927, 18.3732] | B faster | fastsecrets faster by 16.58 ms (2.8x as fast) |
| bypass.session.get1 | fastsecrets.se-tagv2.get1 | 25.37 | 9.06 | 16.5303 | [15.8567, 18.1405] | B faster | fastsecrets faster by 16.53 ms (2.8x as fast) |
| bypass.session.get5 | fastsecrets.soft.get5 | 25.26 | 3.25 | 22.32 | [21.7227, 24.2872] | B faster | fastsecrets faster by 22.32 ms (7.8x as fast) |
| bypass.session.get5 | fastsecrets.se-tag.get5 | 25.26 | 9.0 | 16.6029 | [15.9248, 18.3632] | B faster | fastsecrets faster by 16.60 ms (2.8x as fast) |
| bypass.session.get5 | fastsecrets.se-p256tag.get5 | 25.26 | 9.01 | 16.5457 | [15.9789, 18.3033] | B faster | fastsecrets faster by 16.55 ms (2.8x as fast) |
| bypass.session.get5 | fastsecrets.se-tagv2.get5 | 25.26 | 9.07 | 16.5639 | [15.9429, 18.3654] | B faster | fastsecrets faster by 16.56 ms (2.8x as fast) |
| bypass.session.get1big | fastsecrets.soft.get1big | 25.26 | 3.24 | 22.3687 | [21.6042, 24.2678] | B faster | fastsecrets faster by 22.37 ms (7.8x as fast) |
| bypass.session.get1big | fastsecrets.se-tag.get1big | 25.26 | 9.04 | 16.6243 | [15.8453, 18.3906] | B faster | fastsecrets faster by 16.62 ms (2.8x as fast) |
| bypass.session.get1big | fastsecrets.se-p256tag.get1big | 25.26 | 9.01 | 16.5707 | [15.8491, 18.4236] | B faster | fastsecrets faster by 16.57 ms (2.8x as fast) |
| bypass.session.get1big | fastsecrets.se-tagv2.get1big | 25.26 | 9.05 | 16.5466 | [15.7777, 18.3994] | B faster | fastsecrets faster by 16.55 ms (2.8x as fast) |
| bypass.session.run1 | fastsecrets.soft.run1 | 25.86 | 4.65 | 21.4591 | [20.7788, 23.3433] | B faster | fastsecrets faster by 21.46 ms (5.6x as fast) |
| bypass.session.run1 | fastsecrets.se-tag.run1 | 25.86 | 10.56 | 15.5713 | [14.9242, 17.3229] | B faster | fastsecrets faster by 15.57 ms (2.4x as fast) |
| bypass.session.run1 | fastsecrets.soft-shcomp.run1 | 25.86 | 9.55 | 16.6076 | [15.8923, 17.7888] | B faster | fastsecrets faster by 16.61 ms (2.7x as fast) |
| bypass.session.run1 | fastsecrets.se-tag-shcomp.run1 | 25.86 | 15.47 | 10.6359 | [10.048, 11.8143] | B faster | fastsecrets faster by 10.64 ms (1.7x as fast) |
| bypass.session.run1 | fastsecrets.se-p256tag.run1 | 25.86 | 10.51 | 15.5437 | [14.8443, 17.3542] | B faster | fastsecrets faster by 15.54 ms (2.5x as fast) |
| bypass.session.run1 | fastsecrets.se-tagv2.run1 | 25.86 | 10.62 | 15.588 | [14.9099, 17.2822] | B faster | fastsecrets faster by 15.59 ms (2.4x as fast) |
| bypass.session.run5 | fastsecrets.soft.run5 | 25.75 | 4.67 | 21.5041 | [20.8614, 23.4331] | B faster | fastsecrets faster by 21.50 ms (5.5x as fast) |
| bypass.session.run5 | fastsecrets.se-tag.run5 | 25.75 | 10.52 | 15.6198 | [14.9371, 17.2891] | B faster | fastsecrets faster by 15.62 ms (2.4x as fast) |
| bypass.session.run5 | fastsecrets.se-p256tag.run5 | 25.75 | 10.65 | 15.608 | [14.9405, 17.1898] | B faster | fastsecrets faster by 15.61 ms (2.4x as fast) |
| bypass.session.run5 | fastsecrets.se-tagv2.run5 | 25.75 | 10.63 | 15.5434 | [14.9195, 17.1478] | B faster | fastsecrets faster by 15.54 ms (2.4x as fast) |
| bypass.session.par20 | fastsecrets.soft.par20 | 183.44 | 8.58 | 169.308 | [150.0004, 217.5181] | B faster | fastsecrets faster by 169.31 ms (21.4x as fast) |
| bypass.session.par20 | fastsecrets.se-tag.par20 | 183.44 | 93.65 | 84.7238 | [65.311, 134.0243] | B faster | fastsecrets faster by 84.72 ms (2.0x as fast) |
| bypass.session.par20 | fastsecrets.se-p256tag.par20 | 183.44 | 93.78 | 83.9715 | [65.1729, 134.5351] | B faster | fastsecrets faster by 83.97 ms (2.0x as fast) |
| bypass.session.par20 | fastsecrets.se-tagv2.par20 | 183.44 | 94.01 | 83.9294 | [64.7022, 133.6421] | B faster | fastsecrets faster by 83.93 ms (2.0x as fast) |

## bypass rows

- bypass.session.get1: median 25.37 ms, 0/1500 failed, not ranked: composition
- bypass.session.get5: median 25.26 ms, 0/1500 failed, not ranked: composition
- bypass.session.get1big: median 25.26 ms, 0/1500 failed, not ranked: composition
- bypass.session.run1: median 25.86 ms, 0/1500 failed, ranked
- bypass.session.run5: median 25.75 ms, 0/1500 failed, ranked
- bypass.session.par20: median 183.44 ms, 0/1500 failed, not ranked: composition
