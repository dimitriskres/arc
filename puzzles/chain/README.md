# Monotonic Chain Puzzle

The puzzle asks for a strictly increasing sequence of length `N` drawn from the domain `1..N`, i.e. `x[1] < x[2] < ... < x[N]`. There is no branching structure to speak of, so runtime is almost entirely a function of how efficiently a solver can rule out inconsistent values through arc consistency as it searches for support along a linear chain of N positions.

## Description

The puzzle is represented as `N` **nodes** of `N` **units** each: one node per chain position, one unit per candidate value `1..N`. The unit of propagation work is a **fact**, an assertion that unit `u` at node `n` needs to search either its **left** or **right** neighbouring node for support.

Under the **object** model, a fact is an object nest: an **atom** (a node/unit pair) wrapped together with a **link** value recording whether the search direction is left or right, i.e. `Object<Object<Node, Unit>, Link>`. 

Under the **scalar** model, that same triple is instead packed **row-major** into a single integer: `atom = node * unit_count + unit`, and `fact = atom * link_count + link`, so a fact collapses to one flat scalar rather than a chain of struct fields..

The field, queue, and cache components are each versioned independently. Earlier versions back their store with a **hash map**, either Rust's default DoS-resistant RandomState hasher (suffix `R`) or the faster, non-cryptographic FxHash (suffix `X`); later versions drop hashing entirely in favour of direct-indexed arrays or **bitsets**, since atoms and facts are already dense integers under the scalar encoding.

## Analysis

A `tick` controls the scale of the puzzle. The chain size is `N = 100 * tick`. For cross-module benchmarking, `N = 400` is used.

All time means reported in milliseconds. Standard deviation reported in % of the mean. Memory reported in MiB.

### Cross-Solver Benchmark

Reference using `minizinc` with [model.mzn](zinc/model.mzn) from [solver-bench.csv](solver-bench.csv):

![solver_bench_plot](media/solver-bench-plot.svg)

| tick   | name      | v   |   setup mean |   setup stdv |   solve mean |   solve stdv |   memory mean |   memory stdv |
|:-------|:----------|:----|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|
| `10`   | `gecode`  | `-` |            5 |            2 |            7 |           10 |            17 |             0 |
| `10`   | `kernel`  | `0` |           17 |            6 |          434 |            2 |            70 |             0 |
| `10`   | `chuffed` | `-` |         1327 |            1 |           60 |            3 |           737 |             0 |
| `10`   | `cp-sat`  | `-` |            - |            - |          295 |            1 |            17 |             1 |
| `9`    | `gecode`  | `-` |            4 |            1 |            6 |           11 |            17 |             1 |
| `9`    | `kernel`  | `0` |           14 |            3 |          318 |            1 |            63 |             0 |
| `9`    | `chuffed` | `-` |         1076 |            1 |           49 |            5 |           608 |             0 |
| `9`    | `cp-sat`  | `-` |            - |            - |          240 |            1 |            17 |             1 |
| `8`    | `gecode`  | `-` |            4 |            6 |            5 |           11 |            17 |             1 |
| `8`    | `kernel`  | `0` |           11 |            4 |          233 |            2 |            56 |             0 |
| `8`    | `chuffed` | `-` |          849 |            1 |           39 |            8 |           484 |             0 |
| `8`    | `cp-sat`  | `-` |            - |            - |          189 |            1 |            17 |             1 |
| `7`    | `gecode`  | `-` |            3 |            2 |            3 |            3 |            17 |             0 |
| `7`    | `kernel`  | `0` |            9 |            5 |          188 |            1 |            35 |             0 |
| `7`    | `chuffed` | `-` |          644 |            1 |           27 |            6 |           361 |             0 |
| `7`    | `cp-sat`  | `-` |            - |            - |          144 |            0 |            16 |             1 |
| `6`    | `gecode`  | `-` |            3 |            3 |            2 |            2 |            17 |             1 |
| `6`    | `kernel`  | `0` |            6 |            5 |          123 |            3 |            30 |             0 |
| `6`    | `chuffed` | `-` |          479 |            1 |           20 |            6 |           280 |             0 |
| `6`    | `cp-sat`  | `-` |            - |            - |          107 |            1 |            16 |             1 |
| `5`    | `gecode`  | `-` |            3 |            3 |            2 |            7 |            17 |             0 |
| `5`    | `kernel`  | `0` |            5 |           16 |           69 |            1 |            18 |             0 |
| `5`    | `chuffed` | `-` |          327 |            1 |           13 |            9 |           198 |             0 |
| `5`    | `cp-sat`  | `-` |            - |            - |           76 |            3 |            16 |             1 |
| `4`    | `gecode`  | `-` |            2 |            1 |            1 |            1 |            13 |             0 |
| `4`    | `kernel`  | `0` |            3 |            1 |           36 |            1 |            15 |             0 |
| `4`    | `chuffed` | `-` |          211 |            2 |            7 |            0 |           135 |             0 |
| `4`    | `cp-sat`  | `-` |            - |            - |           48 |            2 |            13 |             0 |
| `3`    | `gecode`  | `-` |            2 |            1 |            1 |            8 |            12 |             0 |
| `3`    | `kernel`  | `0` |            2 |           14 |           16 |            2 |             9 |             1 |
| `3`    | `chuffed` | `-` |          118 |            2 |            4 |           15 |            79 |             0 |
| `3`    | `cp-sat`  | `-` |            - |            - |           28 |            0 |            11 |             0 |
| `2`    | `gecode`  | `-` |            1 |            1 |            0 |            3 |            12 |             1 |
| `2`    | `kernel`  | `0` |            1 |            9 |            6 |            3 |             5 |             1 |
| `2`    | `chuffed` | `-` |           52 |            3 |            2 |           34 |            40 |             1 |
| `2`    | `cp-sat`  | `-` |            - |            - |           13 |            3 |            11 |             1 |
| `1`    | `gecode`  | `-` |            1 |            3 |            0 |            5 |            12 |             0 |
| `1`    | `kernel`  | `0` |            0 |            5 |            1 |            1 |             2 |             0 |
| `1`    | `chuffed` | `-` |           14 |            3 |            0 |          224 |            17 |             0 |
| `1`    | `cp-sat`  | `-` |            - |            - |            4 |            1 |            11 |             1 |

### Cross-Module Kernel Benchmark

The fastest module combination using:
- `scalar` is `V0` `F3X Q1  C3 ` with **34** mean.
- `object` with non-secure hashing is `V0` `F3X Q1  C1X` with **49** mean.
- `object` with secure hashing is `V0` `F3R Q1  C1R` with **102** mean.

Reference from [kernel-bench.csv](kernel-bench.csv):

| type     | name          | v   |   solve mean |   solve stdv |   settles |   negates |   selects |   coerces |   reverts |
|:---------|:--------------|:----|-------------:|-------------:|----------:|----------:|----------:|----------:|----------:|
| `scalar` | `F3X Q1  C3 ` | `0` |           34 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C4F` | `0` |           34 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C3 ` | `0` |           34 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C3 ` | `0` |           35 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C4M` | `0` |           35 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C4F` | `0` |           35 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C3 ` | `0` |           35 |            3 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C4M` | `0` |           35 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C4M` | `0` |           35 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C3 ` | `0` |           36 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C4M` | `0` |           36 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C4F` | `0` |           36 |            6 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C4F` | `0` |           36 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C4M` | `0` |           37 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C2X` | `0` |           37 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C4F` | `0` |           38 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C4F` | `0` |           38 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C2X` | `0` |           38 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C3 ` | `0` |           38 |            3 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C4M` | `0` |           38 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C3 ` | `0` |           38 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C4F` | `0` |           39 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C2X` | `0` |           39 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C4M` | `0` |           39 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C3 ` | `0` |           39 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C2X` | `0` |           40 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C4F` | `0` |           40 |            3 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C4M` | `0` |           40 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C5F` | `0` |           41 |            2 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C2X` | `0` |           41 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C2X` | `0` |           41 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C5F` | `0` |           42 |            3 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C2X` | `0` |           42 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C3 ` | `0` |           42 |            2 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C5F` | `0` |           42 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C1X` | `0` |           42 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C4M` | `0` |           42 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C5F` | `0` |           42 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C4F` | `0` |           43 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C1X` | `0` |           43 |            4 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C2R` | `0` |           43 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C2X` | `0` |           44 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C1X` | `0` |           44 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C5F` | `0` |           44 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C5F` | `0` |           44 |            3 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C5F` | `0` |           45 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C1X` | `0` |           45 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C2R` | `0` |           45 |            3 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C3 ` | `0` |           45 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C4F` | `0` |           45 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C5F` | `0` |           46 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C1X` | `0` |           46 |            4 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C5M` | `0` |           46 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C1X` | `0` |           46 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C4M` | `0` |           46 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C2X` | `0` |           46 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C5M` | `0` |           47 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C1X` | `0` |           47 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C5M` | `0` |           48 |            6 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C1X` | `0` |           48 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C5M` | `0` |           49 |            4 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C5M` | `0` |           49 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C5M` | `0` |           49 |            5 |    160001 |    159600 |         1 |         0 |         0 |
| `object` | `F3X Q1  C1X` | `0` |           49 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C5M` | `0` |           50 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C5F` | `0` |           50 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C2X` | `0` |           50 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C5M` | `0` |           51 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C3 ` | `0` |           51 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C4F` | `0` |           52 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C4M` | `0` |           52 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q3M C1R` | `0` |           52 |            3 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C1X` | `0` |           52 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q3M C1R` | `0` |           53 |            2 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C2R` | `0` |           53 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C3 ` | `0` |           54 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C5F` | `0` |           54 |            2 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C4F` | `0` |           54 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C2R` | `0` |           54 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C4M` | `0` |           54 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `object` | `F2X Q1  C1X` | `0` |           55 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C1X` | `0` |           55 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C5M` | `0` |           55 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C2R` | `0` |           55 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C2X` | `0` |           56 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C2R` | `0` |           57 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C2R` | `0` |           58 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C2R` | `0` |           58 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C5M` | `0` |           58 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C5F` | `0` |           59 |            2 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C2X` | `0` |           60 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q1  C1R` | `0` |           61 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C5F` | `0` |           61 |            2 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C1X` | `0` |           61 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4F C1R` | `0` |           62 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C2R` | `0` |           62 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C4F` | `0` |           63 |            0 |    498187 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C4M` | `0` |           64 |            0 |    505367 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C5M` | `0` |           64 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C3 ` | `0` |           64 |            0 |    504753 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C3 ` | `0` |           64 |            0 |    500432 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q4M C1R` | `0` |           64 |            2 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C4F` | `0` |           64 |            0 |    499564 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C1X` | `0` |           64 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C4M` | `0` |           65 |            0 |    498660 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q1  C1R` | `0` |           65 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C2R` | `0` |           65 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4F C1R` | `0` |           66 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C3 ` | `0` |           66 |            0 |    501475 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C5M` | `0` |           66 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C4F` | `0` |           67 |            1 |    504764 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C5F` | `0` |           67 |            0 |    509434 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q4M C1R` | `0` |           67 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C4M` | `0` |           67 |            0 |    499682 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C5F` | `0` |           68 |            0 |    508942 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C2X` | `0` |           68 |            0 |    500504 |    159600 |         1 |         0 |         0 |
| `object` | `F3X Q1  C1R` | `0` |           68 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C2X` | `0` |           69 |            1 |    508155 |    159600 |         1 |         0 |         0 |
| `object` | `F2X Q1  C1R` | `0` |           70 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C5F` | `0` |           70 |            0 |    513133 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C2X` | `0` |           71 |            0 |    508841 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2X C1R` | `0` |           71 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C2R` | `0` |           71 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C1X` | `0` |           72 |            0 |    496236 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C3 ` | `0` |           72 |            1 |    498602 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C1X` | `0` |           73 |            0 |    504924 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C4M` | `0` |           73 |            0 |    459603 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C4F` | `0` |           73 |            2 |    504026 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C4M` | `0` |           73 |            0 |    507105 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C2R` | `0` |           74 |            1 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C5M` | `0` |           74 |            0 |    506259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C3 ` | `0` |           74 |            0 |    457927 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C4F` | `0` |           74 |            0 |    453485 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2X C1R` | `0` |           74 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C5M` | `0` |           75 |            1 |    509108 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C1X` | `0` |           75 |            0 |    503392 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C5M` | `0` |           76 |            0 |    506283 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C5F` | `0` |           77 |            0 |    505564 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C2X` | `0` |           78 |            0 |    457512 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C2X` | `0` |           78 |            0 |    502573 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C3 ` | `0` |           79 |            0 |    500570 |    159600 |         1 |         0 |         0 |
| `object` | `F3R Q1  C1X` | `0` |           79 |            2 |    504530 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C4F` | `0` |           79 |            0 |    506898 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C3 ` | `0` |           79 |            0 |    502097 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C5F` | `0` |           79 |            0 |    457492 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q2R C1R` | `0` |           80 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C4M` | `0` |           80 |            0 |    504249 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C4F` | `0` |           80 |            0 |    506824 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C4M` | `0` |           80 |            0 |    498016 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C1X` | `0` |           81 |            0 |    457273 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C1X` | `0` |           81 |            0 |    509441 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C3 ` | `0` |           82 |            0 |    504814 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C3 ` | `0` |           82 |            0 |    507843 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C4F` | `0` |           82 |            0 |    505464 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C4F` | `0` |           82 |            0 |    502012 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C4M` | `0` |           83 |            1 |    499544 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C4M` | `0` |           83 |            0 |    501372 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q2R C1R` | `0` |           83 |            0 |    442679 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C5F` | `0` |           83 |            0 |    502835 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C5F` | `0` |           83 |            0 |    505861 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C5M` | `0` |           83 |            0 |    504222 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C2X` | `0` |           84 |            0 |    500639 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C2X` | `0` |           85 |            0 |    508586 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C3 ` | `0` |           85 |            2 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C5F` | `0` |           85 |            0 |    502979 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C4M` | `0` |           86 |            2 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C4F` | `0` |           86 |            3 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C2R` | `0` |           86 |            0 |    507116 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C5M` | `0` |           86 |            1 |    457588 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C2X` | `0` |           87 |            0 |    509094 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C3 ` | `0` |           87 |            0 |    457961 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C4F` | `0` |           87 |            0 |    462889 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C3 ` | `0` |           87 |            0 |    498641 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C4F` | `0` |           87 |            0 |    498902 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C2R` | `0` |           88 |            0 |    509345 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C1X` | `0` |           88 |            0 |    503864 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C5F` | `0` |           88 |            1 |    504399 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C2X` | `0` |           88 |            1 |    505130 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C4M` | `0` |           88 |            0 |    505871 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C2R` | `0` |           89 |            0 |    507842 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C1X` | `0` |           89 |            0 |    504433 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C4M` | `0` |           89 |            0 |    459174 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C5M` | `0` |           90 |            0 |    509171 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C5M` | `0` |           91 |            0 |    505019 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C2X` | `0` |           91 |            4 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C1X` | `0` |           91 |            0 |    504950 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C1X` | `0` |           92 |            0 |    507050 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C5F` | `0` |           92 |            0 |    500523 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C5M` | `0` |           93 |            0 |    500684 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C2R` | `0` |           93 |            0 |    458873 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C2X` | `0` |           93 |            0 |    507029 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C5F` | `0` |           93 |            0 |    457255 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C5M` | `0` |           94 |            1 |    502886 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C2X` | `0` |           94 |            0 |    462669 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q1  C1R` | `0` |           94 |            0 |    503552 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C1X` | `0` |           94 |            1 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4F C1R` | `0` |           95 |            0 |    502295 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C2R` | `0` |           96 |            1 |    504604 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C2R` | `0` |           96 |            4 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C5F` | `0` |           96 |            4 |    160001 |    159600 |         1 |         0 |         0 |
| `object` | `F2R Q1  C1X` | `0` |           96 |            0 |    503224 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C3 ` | `0` |           97 |            0 |    504171 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C4F` | `0` |           97 |            0 |    506349 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q4M C1R` | `0` |           97 |            0 |    507155 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C4M` | `0` |           97 |            0 |    508873 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C1X` | `0` |           98 |            1 |    504670 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C1X` | `0` |           98 |            0 |    457430 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C5M` | `0` |           99 |            1 |    504320 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C5M` | `0` |           99 |            3 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C3 ` | `0` |          100 |            0 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C4F` | `0` |          100 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C5F` | `0` |          101 |            0 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C5M` | `0` |          102 |            1 |    460826 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C2R` | `0` |          102 |            0 |    507685 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q3M C1R` | `0` |          102 |            0 |    459030 |    159600 |         1 |         0 |         0 |
| `object` | `F3R Q1  C1R` | `0` |          102 |            0 |    499695 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q3M C1R` | `0` |          102 |            1 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C2R` | `0` |          103 |            0 |    496977 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C5F` | `0` |          103 |            1 |    503037 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C2X` | `0` |          104 |            1 |    504885 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2X C1R` | `0` |          104 |            0 |    498161 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C2R` | `0` |          105 |            0 |    507705 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C2R` | `0` |          105 |            0 |    505497 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C4M` | `0` |          108 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C1X` | `0` |          108 |            0 |    500147 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C4F` | `0` |          109 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C5M` | `0` |          109 |            0 |    497586 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q1  C1R` | `0` |          109 |            0 |    506709 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C2R` | `0` |          110 |            0 |    461380 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4F C1R` | `0` |          110 |            0 |    499181 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C5M` | `0` |          111 |            2 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C3 ` | `0` |          111 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C2R` | `0` |          111 |            0 |    501049 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C5F` | `0` |          111 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q4M C1R` | `0` |          112 |            0 |    502643 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C2X` | `0` |          113 |            0 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C4M` | `0` |          113 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3R Q2R C1R` | `0` |          114 |            0 |    503193 |    159600 |         1 |         0 |         0 |
| `object` | `F2R Q1  C1R` | `0` |          114 |            0 |    506321 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q3M C1R` | `0` |          118 |            0 |    463096 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C1X` | `0` |          119 |            0 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C5M` | `0` |          120 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2X C1R` | `0` |          120 |            1 |    505109 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C2R` | `0` |          120 |            0 |    510670 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C2X` | `0` |          121 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C1X` | `0` |          124 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2R Q2R C1R` | `0` |          129 |            0 |    505680 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C2R` | `0` |          150 |            0 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C2R` | `0` |          160 |            1 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F3X Q3M C1R` | `0` |          161 |            0 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F2X Q3M C1R` | `0` |          168 |            0 |   1124259 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C3 ` | `0` |          201 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C4F` | `0` |          202 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C4M` | `0` |          202 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C3 ` | `0` |          203 |            4 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C5F` | `0` |          204 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C4F` | `0` |          205 |            2 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C2X` | `0` |          206 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C3 ` | `0` |          208 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C5F` | `0` |          209 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C2R` | `0` |          212 |            1 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C1X` | `0` |          212 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C4M` | `0` |          213 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C5M` | `0` |          214 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C5F` | `0` |          216 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C4F` | `0` |          217 |            4 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q3M C1R` | `0` |          221 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C3 ` | `0` |          226 |            2 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C5F` | `0` |          231 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C4M` | `0` |          232 |            5 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C5F` | `0` |          233 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C3 ` | `0` |          234 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C4F` | `0` |          234 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C4F` | `0` |          238 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C5M` | `0` |          239 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C3 ` | `0` |          240 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C5F` | `0` |          241 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C4F` | `0` |          243 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C4M` | `0` |          243 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C3 ` | `0` |          250 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C2X` | `0` |          252 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C4M` | `0` |          252 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C4M` | `0` |          255 |            2 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C4F` | `0` |          255 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C5F` | `0` |          256 |            3 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C5M` | `0` |          257 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C5M` | `0` |          258 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C4M` | `0` |          263 |            2 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C2X` | `0` |          267 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C5M` | `0` |          268 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C5M` | `0` |          268 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C2X` | `0` |          272 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C2X` | `0` |          277 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C1X` | `0` |          279 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C5M` | `0` |          279 |            3 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C5F` | `0` |          281 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C1X` | `0` |          284 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C3 ` | `0` |          287 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C1X` | `0` |          290 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C2X` | `0` |          290 |            3 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C4F` | `0` |          290 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C1X` | `0` |          293 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C5F` | `0` |          294 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C3 ` | `0` |          298 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C2X` | `0` |          300 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C4M` | `0` |          300 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C1X` | `0` |          303 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C4F` | `0` |          304 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C5M` | `0` |          306 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C1X` | `0` |          312 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `object` | `F4  Q1  C1X` | `0` |          315 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C4M` | `0` |          316 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C5F` | `0` |          325 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C5M` | `0` |          329 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C2X` | `0` |          333 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C5F` | `0` |          336 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C3 ` | `0` |          339 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C1X` | `0` |          339 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C4F` | `0` |          342 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C3 ` | `0` |          344 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C4M` | `0` |          345 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C5F` | `0` |          349 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C4F` | `0` |          349 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C4M` | `0` |          356 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C3 ` | `0` |          357 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C5M` | `0` |          362 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C4F` | `0` |          363 |            2 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C5F` | `0` |          372 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C5M` | `0` |          373 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C3 ` | `0` |          375 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C4M` | `0` |          375 |            2 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C5M` | `0` |          382 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C2X` | `0` |          383 |            7 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C4F` | `0` |          383 |            2 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C4M` | `0` |          384 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C2X` | `0` |          388 |            2 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C5M` | `0` |          392 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C2X` | `0` |          393 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C1X` | `0` |          401 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C2X` | `0` |          410 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C1X` | `0` |          415 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C5F` | `0` |          416 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C2R` | `0` |          423 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C2X` | `0` |          426 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C1X` | `0` |          428 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C2R` | `0` |          429 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C1X` | `0` |          434 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C3 ` | `0` |          438 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C2R` | `0` |          440 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C4M` | `0` |          440 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C4F` | `0` |          440 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C2R` | `0` |          443 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C1X` | `0` |          443 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C5M` | `0` |          443 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C5F` | `0` |          444 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q1  C1R` | `0` |          451 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C2R` | `0` |          453 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C3 ` | `0` |          457 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4F C1R` | `0` |          462 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C4F` | `0` |          464 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C2R` | `0` |          467 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C4M` | `0` |          471 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `object` | `F4  Q1  C1R` | `0` |          476 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q4M C1R` | `0` |          477 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C2R` | `0` |          481 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C5M` | `0` |          482 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q1  C1R` | `0` |          504 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C2X` | `0` |          514 |            2 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4F C1R` | `0` |          516 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2X C1R` | `0` |          518 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q4M C1R` | `0` |          531 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C1X` | `0` |          542 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C2X` | `0` |          550 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C2R` | `0` |          562 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C5F` | `0` |          566 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C2R` | `0` |          566 |            0 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C1X` | `0` |          566 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C2R` | `0` |          574 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C4F` | `0` |          583 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C3 ` | `0` |          584 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C2R` | `0` |          585 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C2R` | `0` |          589 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C5M` | `0` |          594 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C4M` | `0` |          594 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F4  Q2R C1R` | `0` |          605 |            1 |   5473301 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q1  C1R` | `0` |          622 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4F C1R` | `0` |          640 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2X C1R` | `0` |          648 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q4M C1R` | `0` |          654 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C2X` | `0` |          670 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C2R` | `0` |          690 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C1X` | `0` |          714 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C2R` | `0` |          742 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2X C1R` | `0` |          770 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C4M` | `0` |          792 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C4F` | `0` |          794 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C3 ` | `0` |          795 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C2X` | `0` |          801 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C2R` | `0` |          804 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C5F` | `0` |          804 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5F Q2R C1R` | `0` |          805 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C1X` | `0` |          806 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C5M` | `0` |          809 |            1 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q3M C1R` | `0` |          819 |            0 |    160001 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C2R` | `0` |          847 |            1 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F5M Q2R C1R` | `0` |          927 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C5F` | `0` |         1293 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C4F` | `0` |         1296 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C3 ` | `0` |         1298 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C5F` | `0` |         1307 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C3 ` | `0` |         1309 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C4M` | `0` |         1313 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C4F` | `0` |         1314 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C5F` | `0` |         1332 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C3 ` | `0` |         1334 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C4M` | `0` |         1335 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C5M` | `0` |         1336 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C4F` | `0` |         1341 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C4M` | `0` |         1349 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C5M` | `0` |         1352 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C2X` | `0` |         1369 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C5M` | `0` |         1379 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C1X` | `0` |         1394 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C2X` | `0` |         1400 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C2X` | `0` |         1407 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C1X` | `0` |         1416 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C1X` | `0` |         1429 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C5F` | `0` |         1434 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C4F` | `0` |         1453 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C3 ` | `0` |         1453 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C4M` | `0` |         1458 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C5M` | `0` |         1470 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C1X` | `0` |         1559 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C2R` | `0` |         1559 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C2R` | `0` |         1577 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C2R` | `0` |         1585 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C5F` | `0` |         1587 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C2X` | `0` |         1600 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C3 ` | `0` |         1600 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C4F` | `0` |         1613 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q1  C1R` | `0` |         1620 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C4M` | `0` |         1621 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C5M` | `0` |         1628 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4F C1R` | `0` |         1640 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q4M C1R` | `0` |         1655 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `object` | `F1X Q1  C1X` | `0` |         1706 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C2X` | `0` |         1712 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C1X` | `0` |         1722 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C2R` | `0` |         1723 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2X C1R` | `0` |         1795 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C2R` | `0` |         1898 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1X Q2R C1R` | `0` |         1964 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `object` | `F1X Q1  C1R` | `0` |         1987 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C5F` | `0` |         5118 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C5F` | `0` |         5141 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C5F` | `0` |         5162 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C3 ` | `0` |         5163 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C5M` | `0` |         5166 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C4F` | `0` |         5174 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C4F` | `0` |         5176 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C5M` | `0` |         5181 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C3 ` | `0` |         5182 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C4M` | `0` |         5187 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C4M` | `0` |         5189 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C3 ` | `0` |         5209 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C4F` | `0` |         5218 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C5M` | `0` |         5218 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C4M` | `0` |         5229 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C5F` | `0` |         5301 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C2X` | `0` |         5304 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C2X` | `0` |         5309 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C1X` | `0` |         5332 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C1X` | `0` |         5339 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C2X` | `0` |         5342 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C5M` | `0` |         5347 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C3 ` | `0` |         5360 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C4F` | `0` |         5365 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C4M` | `0` |         5365 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C1X` | `0` |         5373 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C2X` | `0` |         5481 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C5F` | `0` |         5484 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C1X` | `0` |         5512 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C5M` | `0` |         5530 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C4F` | `0` |         5544 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C3 ` | `0` |         5546 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C4M` | `0` |         5549 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C2R` | `0` |         5561 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C2R` | `0` |         5563 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C2R` | `0` |         5601 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q1  C1R` | `0` |         5623 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4F C1R` | `0` |         5628 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q4M C1R` | `0` |         5673 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C2X` | `0` |         5690 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C1X` | `0` |         5716 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C2R` | `0` |         5744 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2X C1R` | `0` |         5820 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C2R` | `0` |         5944 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `scalar` | `F1R Q2R C1R` | `0` |         6006 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `object` | `F1R Q1  C1X` | `0` |         7817 |            0 |  10746801 |    159600 |         1 |         0 |         0 |
| `object` | `F1R Q1  C1R` | `0` |         8088 |            0 |  10746801 |    159600 |         1 |         0 |         0 |

Each module is compared against the fastest implementation while keeping all other configuration parameters constant. Differences in solve duration and action counts are averaged across all applicable comparisons.

Reference from [kernel-bench-statistics.csv](kernel-bench-statistics.csv):

| type   | module   | v   |   mean Δ time |   mean Δ settles |   mean Δ negates |   mean Δ reverts |
|:-------|:---------|:----|--------------:|-----------------:|-----------------:|-----------------:|
| object | F3X      | 0   |            +0 |               +0 |               +0 |               +0 |
| object | F2X      | 0   |            +3 |               +0 |               +0 |               +0 |
| scalar | F3X      | 0   |           +13 |          +160710 |               +0 |               +0 |
| scalar | F2X      | 0   |           +17 |          +160710 |               +0 |               +0 |
| object | F3R      | 0   |           +32 |           +59434 |               +0 |               +0 |
| scalar | F3R      | 0   |           +32 |          +101027 |               +0 |               +0 |
| object | F2R      | 0   |           +46 |           +62094 |               +0 |               +0 |
| scalar | F2R      | 0   |           +48 |          +101092 |               +0 |               +0 |
| scalar | F4       | 0   |          +242 |         +4192185 |               +0 |               +0 |
| scalar | F5F      | 0   |          +266 |         +8586768 |               +0 |               +0 |
| object | F4       | 0   |          +337 |         +5030622 |               +0 |               +0 |
| scalar | F5M      | 0   |          +379 |         +8586768 |               +0 |               +0 |
| scalar | F1X      | 0   |         +1232 |         +8586768 |               +0 |               +0 |
| object | F1X      | 0   |         +1788 |        +10304122 |               +0 |               +0 |
| scalar | F1R      | 0   |         +4599 |         +8586768 |               +0 |               +0 |
| object | F1R      | 0   |         +7894 |        +10304122 |               +0 |               +0 |
| scalar | Q3M      | 0   |           +19 |          +141431 |               +0 |               +0 |
| scalar | Q1       | 0   |          +720 |         +5295611 |               +0 |               +0 |
| scalar | Q4F      | 0   |          +726 |         +5295542 |               +0 |               +0 |
| scalar | Q4M      | 0   |          +738 |         +5295836 |               +0 |               +0 |
| scalar | Q2X      | 0   |          +793 |         +5295443 |               +0 |               +0 |
| scalar | Q2R      | 0   |          +881 |         +5295672 |               +0 |               +0 |
| object | Q1       | 0   |             - |                - |                - |                - |
| object | C1X      | 0   |            +0 |               +0 |               +0 |               +0 |
| scalar | C5F      | 0   |            +4 |             +686 |               +0 |               +0 |
| scalar | C3       | 0   |            +7 |              +91 |               +0 |               +0 |
| scalar | C4F      | 0   |           +10 |             +277 |               +0 |               +0 |
| scalar | C4M      | 0   |           +14 |             +243 |               +0 |               +0 |
| scalar | C5M      | 0   |           +24 |             +547 |               +0 |               +0 |
| scalar | C2X      | 0   |           +48 |             +763 |               +0 |               +0 |
| scalar | C1X      | 0   |           +60 |             +360 |               +0 |               +0 |
| object | C1R      | 0   |          +113 |             -248 |               +0 |               +0 |
| scalar | C2R      | 0   |          +144 |             +821 |               +0 |               +0 |
| scalar | C1R      | 0   |          +177 |             +396 |               +0 |               +0 |

### Microarchitecture Exploration

### kernel-0

```
Elapsed Time                           60.00s
Clockticks                    296,612,648,000
Instructions Retired        1,148,397,438,000
CPI Rate                                0.258
MUX Reliability                         99.2%

Retiring                                52.1%

Front-End Bound                         14.6%
  Front-End Latency                      3.6%
  Front-End Bandwidth                   11.0%

Bad Speculation                         17.4%
  Branch Mispredict                     13.9%

Back-End Bound                          15.8%
  Memory Bound                           9.0%
    L1 Bound                             2.5%
    L2 Bound                             0.0%
    L3 Bound                             0.9%
    DRAM Bound                           8.1%
    Store Bound                          0.4%
  Core Bound                             6.8%
    Divider                              0.0%
    Serializing Operations               1.5%
    Port Utilization                    16.0%

```

### gecode

```
Elapsed Time                         60.01s
Clockticks                  289,823,806,000
Instructions Retired        666,187,004,000
CPI Rate                              0.435
MUX Reliability                       98.2%

Retiring                              35.8%

Front-End Bound                       28.1%
  Front-End Latency                   15.5%
  Front-End Bandwidth                 12.6%

Bad Speculation                        9.6%
  Branch Mispredict                    6.6%

Back-End Bound                        26.5%
  Memory Bound                        14.7%
    L1 Bound                          12.1%
    L2 Bound                           2.7%
    L3 Bound                           2.5%
    DRAM Bound                         5.9%
    Store Bound                        0.9%
  Core Bound                          11.8%
    Divider                            0.7%
    Serializing Operations            11.2%
    Port Utilization                  18.9%

```

### chuffed

```
Elapsed Time                         60.01s
Clockticks                  296,514,816,000
Instructions Retired        726,842,844,000
CPI Rate                              0.408
MUX Reliability                       98.6%

Retiring                              41.3%

Front-End Bound                       21.5%
  Front-End Latency                    9.1%
  Front-End Bandwidth                 12.4%

Bad Speculation                        7.1%
  Branch Mispredict                    4.0%

Back-End Bound                        30.2%
  Memory Bound                        20.6%
    L1 Bound                          13.5%
    L2 Bound                           1.3%
    L3 Bound                           1.5%
    DRAM Bound                        10.8%
    Store Bound                        1.6%
  Core Bound                           9.5%
    Divider                            0.2%
    Serializing Operations             5.3%
    Port Utilization                  19.1%

```

### cp-sat

```
Elapsed Time                         60.01s
Clockticks                  294,352,030,000
Instructions Retired        901,008,262,000
CPI Rate                              0.327
MUX Reliability                       99.9%

Retiring                              49.9%

Front-End Bound                       39.7%
  Front-End Latency                   18.3%
  Front-End Bandwidth                 21.3%

Bad Speculation                        1.2%
  Branch Mispredict                    2.6%

Back-End Bound                         9.3%
  Memory Bound                         4.9%
    L1 Bound                           8.6%
    L2 Bound                           0.5%
    L3 Bound                           0.7%
    DRAM Bound                         1.9%
    Store Bound                        0.3%
  Core Bound                           4.3%
    Divider                            0.6%
    Serializing Operations             3.7%
    Port Utilization                  27.0%

```

