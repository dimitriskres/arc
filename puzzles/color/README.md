# Graph Coloring Puzzle

The puzzle assigns one of `K` colors to each of `N` graph nodes such that no two nodes joined by an edge share a color. The benchmark graph is a fixed pseudo-random graph (edge density 0.5, `K = 200` colors) generated once from a seeded RNG, so puzzle difficulty scales purely with the number of nodes across ticks.

## Description

The graph is represented as `N` **nodes** of `K` **units** each, one unit per candidate color. The unit of propagation work is a **fact**: an assertion about node `n`, color `u`, that needs to be checked across a specific graph edge, identified by a **link** that indexes into that node's neighbour list.

Under the **object** model, a fact nests these pieces directly: `Object<Object<Node, Unit>, Link>` in `v0`, or `Object<Node, Link>` in `v1`, which drops the intermediate **atom** and encodes the fact straight from the node and edge index instead of round-tripping through one.

Under the **scalar** model, the same information is instead packed **row-major** into a single integer: `atom = node * unit_count + unit` and `fact = atom * link_count + link` in `v0`, or `fact = node * link_count + link` directly in `v1`, so a fact is one flat scalar rather than a chain of nested structs.

The field, queue, and cache components are each versioned independently, moving from **hash map**-backed stores, either the secure RandomState hasher (suffix `R`) or the faster, non-cryptographic FxHash (suffix `X`), toward hash-free, direct-indexed or **bitset** stores in later versions, once the scalar encoding makes atoms and facts small dense integers.

## Analysis

A `tick` controls the scale of the puzzle. The graph is generated using an Erdős–Rényi `G(N, P)` model with `N = 100 * tick` and `P = 0.5`. The puzzle is always solved using `K = 200`, except for cross-module benchmarking, where `K = 100` were used with `N = 300`. The random number generator used is `Xoshiro256++` with a seed of `0` for reproducability. 

All time means reported in milliseconds. Standard deviation reported in % of the mean. Memory reported in MiB.

### Cross-Solver Benchmark

Reference using `minizinc` with [model.mzn](zinc/model.mzn) from [solver-bench.csv](solver-bench.csv):

![solver_bench_plot](media/solver-bench-plot.svg)

| tick   | name      | v   |   setup mean |   setup stdv |   solve mean |   solve stdv |   memory mean |   memory stdv |
|:-------|:----------|:----|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|
| `10`   | `kernel`  | `1` |            5 |            5 |          111 |            1 |            38 |             1 |
| `10`   | `chuffed` | `-` |          951 |            1 |           50 |            1 |           323 |             0 |
| `10`   | `kernel`  | `0` |          388 |            2 |         2160 |            1 |          1225 |             0 |
| `10`   | `gecode`  | `-` |          624 |            0 |         2573 |            1 |          6226 |             0 |
| `10`   | `cp-sat`  | `-` |            - |            - |        29455 |            0 |          1078 |             0 |
| `9`    | `kernel`  | `1` |            4 |            3 |           86 |            3 |            31 |             0 |
| `9`    | `chuffed` | `-` |          795 |            1 |           40 |            2 |           279 |             0 |
| `9`    | `kernel`  | `0` |          332 |            4 |         1715 |            0 |          1088 |             0 |
| `9`    | `gecode`  | `-` |          520 |            4 |         1898 |            4 |          4706 |             0 |
| `9`    | `cp-sat`  | `-` |            - |            - |        27797 |            1 |           852 |             0 |
| `8`    | `kernel`  | `1` |            3 |            5 |           64 |            2 |            27 |             0 |
| `8`    | `chuffed` | `-` |          650 |            1 |           33 |            5 |           234 |             0 |
| `8`    | `kernel`  | `0` |          265 |            1 |         1327 |            1 |           946 |             0 |
| `8`    | `gecode`  | `-` |          405 |            2 |         1341 |            6 |          3389 |             0 |
| `8`    | `cp-sat`  | `-` |            - |            - |        25283 |            1 |           705 |             0 |
| `7`    | `kernel`  | `1` |            3 |           13 |           46 |            2 |            24 |             0 |
| `7`    | `chuffed` | `-` |          517 |            1 |           23 |            0 |           191 |             0 |
| `7`    | `gecode`  | `-` |          308 |            1 |          866 |            1 |          2321 |             0 |
| `7`    | `kernel`  | `0` |          215 |            2 |         1018 |            1 |           802 |             0 |
| `7`    | `cp-sat`  | `-` |            - |            - |        21182 |            1 |           549 |             0 |
| `6`    | `kernel`  | `1` |            4 |           69 |           34 |            4 |            20 |             0 |
| `6`    | `chuffed` | `-` |          404 |            1 |           17 |            3 |           160 |             0 |
| `6`    | `gecode`  | `-` |          227 |            1 |          537 |            1 |          1511 |             0 |
| `6`    | `kernel`  | `0` |          134 |            1 |          721 |            1 |           396 |             0 |
| `6`    | `cp-sat`  | `-` |            - |            - |        17026 |            1 |           394 |             0 |
| `5`    | `kernel`  | `1` |            2 |            3 |           20 |            3 |            14 |             1 |
| `5`    | `chuffed` | `-` |          299 |            2 |           13 |            4 |           123 |             0 |
| `5`    | `gecode`  | `-` |          161 |            2 |          322 |            2 |           924 |             0 |
| `5`    | `kernel`  | `0` |           99 |            2 |          502 |            1 |           320 |             0 |
| `5`    | `cp-sat`  | `-` |            - |            - |        10422 |            2 |           286 |             0 |
| `4`    | `kernel`  | `1` |            1 |            5 |           12 |            1 |            10 |             0 |
| `4`    | `chuffed` | `-` |          248 |            0 |            8 |            6 |            98 |             0 |
| `4`    | `gecode`  | `-` |          105 |            7 |          165 |            2 |           496 |             0 |
| `4`    | `kernel`  | `0` |           69 |            2 |          322 |            2 |           252 |             0 |
| `4`    | `cp-sat`  | `-` |            - |            - |         5646 |            1 |           182 |             0 |
| `3`    | `kernel`  | `1` |            1 |            6 |            7 |            4 |             7 |             2 |
| `3`    | `gecode`  | `-` |           57 |            1 |           70 |            3 |           229 |             0 |
| `3`    | `chuffed` | `-` |          136 |            1 |            5 |           12 |            69 |             0 |
| `3`    | `kernel`  | `0` |           36 |            5 |          174 |            1 |           108 |             0 |
| `3`    | `cp-sat`  | `-` |            - |            - |         2688 |            0 |           111 |             1 |
| `2`    | `kernel`  | `1` |            1 |            5 |            4 |            3 |             4 |             1 |
| `2`    | `gecode`  | `-` |           25 |            1 |           22 |            5 |            88 |             0 |
| `2`    | `chuffed` | `-` |           76 |            1 |            2 |           20 |            48 |             1 |
| `2`    | `kernel`  | `0` |           18 |            1 |           77 |            2 |            66 |             0 |
| `2`    | `cp-sat`  | `-` |            - |            - |          937 |            1 |            59 |             0 |
| `1`    | `kernel`  | `1` |            0 |            4 |            2 |            2 |             2 |             1 |
| `1`    | `gecode`  | `-` |            7 |            2 |            3 |            6 |            27 |             0 |
| `1`    | `kernel`  | `0` |            5 |            2 |           19 |            3 |            18 |             0 |
| `1`    | `chuffed` | `-` |           32 |            2 |            1 |           56 |            28 |             0 |
| `1`    | `cp-sat`  | `-` |            - |            - |          175 |            1 |            25 |             0 |

### Cross-Module Kernel Benchmark

The fastest module combination using:
- `scalar` is `V1` `F4  Q1  C4F` with **4** mean.
- `object` with non-secure hashing is `V1` `F4  Q1  C1X` with **5** mean.
- `object` with secure hashing is `V1` `F4  Q1  C1R` with **10** mean.

Reference from [kernel-bench.csv](kernel-bench.csv):

| type     | name          | v   |   solve mean |   solve stdv |   settles |   negates |   selects |   coerces |   reverts |
|:---------|:--------------|:----|-------------:|-------------:|----------:|----------:|----------:|----------:|----------:|
| `scalar` | `F4  Q1  C4F` | `1` |            4 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C3 ` | `1` |            4 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C4M` | `1` |            4 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C3 ` | `1` |            4 |            5 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4F` | `1` |            4 |            5 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4M` | `1` |            4 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C3 ` | `1` |            4 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4F` | `1` |            4 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4M` | `1` |            4 |            8 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C3 ` | `1` |            4 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C3 ` | `1` |            4 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4F` | `1` |            4 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4F` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2X` | `1` |            5 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4M` | `1` |            5 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4M` | `1` |            5 |            5 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2X` | `1` |            5 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C3 ` | `1` |            5 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4F` | `1` |            5 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C3 ` | `1` |            5 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2X` | `1` |            5 |            5 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1X` | `1` |            5 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4F` | `1` |            5 |            7 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C3 ` | `1` |            5 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C3 ` | `1` |            5 |            5 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1X` | `1` |            5 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2X` | `1` |            5 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2X` | `1` |            5 |            5 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4F` | `1` |            5 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4M` | `1` |            5 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4F` | `1` |            5 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1X` | `1` |            5 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4M` | `1` |            5 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4M` | `1` |            5 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4M` | `1` |            5 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1X` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C3 ` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C3 ` | `1` |            6 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1X` | `1` |            6 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C3 ` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4F` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4F` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1X` | `1` |            6 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4F` | `1` |            6 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C3 ` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4F` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4M` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4M` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C3 ` | `1` |            6 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4M` | `1` |            6 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2X` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4F` | `1` |            6 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4M` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2X` | `1` |            6 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C3 ` | `1` |            6 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4F` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2X` | `1` |            6 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2X` | `1` |            6 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C3 ` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4F` | `1` |            6 |            2 |    226935 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C3 ` | `1` |            6 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C3 ` | `1` |            6 |            1 |    229692 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4F` | `1` |            6 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C3 ` | `1` |            6 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4F` | `1` |            6 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4F` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4F` | `1` |            6 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C3 ` | `1` |            6 |            7 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4M` | `1` |            7 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4M` | `1` |            7 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C3 ` | `1` |            7 |            3 |    227868 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4M` | `1` |            7 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4M` | `1` |            7 |            2 |    224399 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4M` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4F` | `1` |            7 |            4 |    223900 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4M` | `1` |            7 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2X` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4M` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2X` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1X` | `1` |            7 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2R` | `1` |            7 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C3 ` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4M` | `1` |            7 |            4 |    234177 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2X` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1X` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2R` | `1` |            7 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4F` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2X` | `1` |            7 |            8 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1X` | `1` |            7 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C3 ` | `1` |            7 |            3 |    227062 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C3 ` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1X` | `1` |            7 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4F` | `1` |            7 |            2 |    225936 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4M` | `1` |            7 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2X` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2X` | `1` |            7 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2R` | `1` |            7 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2X` | `1` |            7 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4F` | `1` |            7 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4F` | `1` |            7 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4F` | `1` |            8 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2X` | `1` |            8 |            5 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C3 ` | `1` |            8 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4M` | `1` |            8 |            1 |    225626 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C3 ` | `1` |            8 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4M` | `1` |            8 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1X` | `1` |            8 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4M` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2X` | `1` |            8 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C3 ` | `1` |            8 |            2 |    227659 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2R` | `1` |            8 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2X` | `1` |            8 |            1 |    226731 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1X` | `1` |            8 |            8 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2R` | `1` |            8 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4F` | `1` |            8 |            3 |    231399 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2X` | `1` |            8 |            6 |    228226 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1X` | `1` |            8 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C3 ` | `1` |            8 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4M` | `1` |            8 |           11 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4M` | `1` |            8 |            2 |    224443 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1X` | `1` |            8 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1X` | `1` |            8 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4F` | `1` |            8 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1X` | `1` |            8 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1X` | `1` |            8 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C3 ` | `1` |            8 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4M` | `1` |            8 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4F` | `1` |            8 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C3 ` | `1` |            8 |            5 |    229961 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2X` | `1` |            9 |            5 |    226747 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1X` | `1` |            9 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4M` | `1` |            9 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4F` | `1` |            9 |            4 |    224667 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4F` | `1` |            9 |            2 |    223875 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C3 ` | `1` |            9 |            2 |    225246 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2X` | `1` |            9 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1X` | `1` |            9 |            1 |    230375 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C3 ` | `1` |            9 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4M` | `1` |            9 |            2 |    227584 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2X` | `1` |            9 |            8 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4M` | `1` |            9 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C3 ` | `1` |            9 |            4 |    226492 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1X` | `1` |            9 |            4 |    226164 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1R` | `1` |            9 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4F` | `1` |            9 |            4 |    226992 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4M` | `1` |            9 |            5 |    227357 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2X` | `1` |            9 |            1 |    230406 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1R` | `1` |            9 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1X` | `1` |            9 |            0 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2X` | `1` |            9 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1X` | `1` |            9 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4M` | `1` |            9 |            6 |    221778 |         0 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1X` | `1` |            9 |            6 |    229989 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1R` | `1` |            9 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1X` | `1` |           10 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2X` | `1` |           10 |            2 |    223306 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1X` | `1` |           10 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2X` | `1` |           10 |           12 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C3 ` | `1` |           10 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C3 ` | `1` |           10 |            5 |    228813 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1R` | `1` |           10 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4F` | `1` |           10 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1X` | `1` |           10 |            9 |    229240 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2R` | `1` |           10 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1R` | `1` |           10 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C3 ` | `1` |           10 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4F` | `1` |           10 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2X` | `1` |           10 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1R` | `1` |           10 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4M` | `1` |           10 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4F` | `1` |           10 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4F` | `1` |           10 |            7 |    222891 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1X` | `1` |           10 |            1 |    223399 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4M` | `1` |           10 |            3 |    226643 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4M` | `1` |           10 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2X` | `1` |           10 |            3 |    228505 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1X` | `1` |           10 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4F` | `1` |           10 |            4 |    229377 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2X` | `1` |           10 |            4 |    232483 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1X` | `1` |           10 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C3 ` | `1` |           10 |            4 |    230503 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C3 ` | `1` |           10 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1X` | `1` |           11 |            1 |    227750 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4F` | `1` |           11 |            5 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4M` | `1` |           11 |            5 |    225565 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2R` | `1` |           11 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C3 ` | `1` |           11 |            3 |    224739 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4M` | `1` |           11 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2R` | `1` |           11 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4F` | `1` |           11 |            3 |    228797 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2X` | `1` |           11 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2R` | `1` |           11 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4M` | `1` |           11 |            5 |    226767 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2X` | `1` |           11 |            6 |    222189 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1X` | `1` |           11 |            3 |    224457 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2R` | `1` |           11 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2R` | `1` |           11 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2X` | `1` |           11 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1X` | `1` |           11 |            1 |    225203 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1X` | `1` |           11 |            4 |    227908 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2R` | `1` |           12 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2X` | `1` |           12 |            4 |    225038 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C3 ` | `1` |           12 |            1 |    223527 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4F` | `1` |           12 |            1 |    225760 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1R` | `1` |           12 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1X` | `1` |           12 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4M` | `1` |           12 |            1 |    226072 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2R` | `1` |           12 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2R` | `1` |           12 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2X` | `1` |           12 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C3 ` | `1` |           12 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2X` | `1` |           12 |            3 |    229554 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2R` | `1` |           12 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1X` | `1` |           12 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1X` | `1` |           12 |            4 |    225523 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1X` | `1` |           12 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2R` | `1` |           12 |            0 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4F` | `1` |           12 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4M` | `1` |           12 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2R` | `1` |           13 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2R` | `1` |           13 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2R` | `1` |           13 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1X` | `1` |           13 |            4 |    231792 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1X` | `1` |           13 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2R` | `1` |           13 |            3 |    227598 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2R` | `1` |           13 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2R` | `1` |           13 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2R` | `1` |           13 |            3 |    230904 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1R` | `1` |           13 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1X` | `1` |           13 |            4 |    226016 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2R` | `1` |           13 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1R` | `1` |           14 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2R` | `1` |           14 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1R` | `1` |           14 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2X` | `1` |           14 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2R` | `1` |           14 |            4 |    227270 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2R` | `1` |           14 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1R` | `1` |           14 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1R` | `1` |           14 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2X` | `1` |           14 |            2 |    228907 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2R` | `1` |           14 |            1 |    225173 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1X` | `1` |           14 |            2 |    227903 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1R` | `1` |           14 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2R` | `1` |           14 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4F` | `1` |           14 |            4 |    231658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2R` | `1` |           15 |            1 |    225801 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1R` | `1` |           15 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2R` | `1` |           15 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4M` | `1` |           15 |            4 |    226896 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1X` | `1` |           15 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1R` | `1` |           15 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1R` | `1` |           15 |            9 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1R` | `1` |           15 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1R` | `1` |           15 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1R` | `1` |           15 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C3 ` | `1` |           15 |            3 |    226846 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1R` | `1` |           15 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1R` | `1` |           15 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2R` | `1` |           16 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2R` | `1` |           16 |            2 |    224343 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1R` | `1` |           16 |            2 |    224767 |         0 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1R` | `1` |           16 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1R` | `1` |           16 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1R` | `1` |           16 |            1 |    224673 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2R` | `1` |           16 |            3 |    230136 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1R` | `1` |           16 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2R` | `1` |           16 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2X` | `1` |           16 |            2 |    225654 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2R` | `1` |           16 |            2 |    231509 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1R` | `1` |           17 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1R` | `1` |           17 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1R` | `1` |           17 |            3 |    228607 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2R` | `1` |           17 |            0 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1R` | `1` |           17 |            8 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1X` | `1` |           17 |            2 |    230191 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C3 ` | `1` |           17 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1R` | `1` |           17 |            1 |    228992 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4F` | `1` |           17 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1R` | `1` |           17 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2R` | `1` |           17 |            4 |    231616 |         0 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1R` | `1` |           17 |            2 |    227326 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1R` | `1` |           17 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C3 ` | `1` |           18 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2R` | `1` |           18 |            2 |    225171 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4F` | `1` |           18 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4M` | `1` |           18 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4M` | `1` |           18 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1R` | `1` |           18 |            2 |    226017 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C3 ` | `1` |           18 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1R` | `1` |           18 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4F` | `1` |           18 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2R` | `1` |           18 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4M` | `1` |           18 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C3 ` | `1` |           19 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2R` | `1` |           19 |            2 |    228878 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4F` | `1` |           19 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C3 ` | `1` |           19 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1R` | `1` |           19 |            2 |    225508 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1R` | `1` |           19 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4F` | `1` |           19 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2X` | `1` |           19 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4M` | `1` |           19 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2X` | `1` |           19 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4M` | `1` |           19 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1R` | `1` |           19 |            3 |    230027 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1X` | `1` |           19 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1R` | `1` |           19 |            2 |    225995 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1R` | `1` |           19 |            0 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1X` | `1` |           20 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2X` | `1` |           20 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1X` | `1` |           20 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2X` | `1` |           20 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1R` | `1` |           20 |            2 |    232868 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2X` | `1` |           20 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1X` | `1` |           20 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1R` | `1` |           20 |            3 |    231300 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1R` | `1` |           21 |            2 |    224863 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1X` | `1` |           21 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1X` | `1` |           21 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2R` | `1` |           21 |            4 |    233160 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1R` | `1` |           21 |            2 |    228278 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1R` | `1` |           22 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C3 ` | `1` |           22 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4F` | `1` |           22 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4M` | `1` |           23 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2R` | `1` |           24 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2R` | `1` |           24 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2X` | `1` |           24 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2R` | `1` |           24 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1R` | `1` |           24 |            2 |    228361 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1X` | `1` |           25 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2R` | `1` |           25 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2R` | `1` |           25 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1R` | `1` |           26 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1R` | `1` |           27 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1R` | `1` |           27 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1R` | `1` |           27 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1R` | `1` |           28 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1R` | `1` |           28 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2R` | `1` |           28 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1R` | `1` |           31 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C3 ` | `1` |           66 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C3 ` | `1` |           67 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4F` | `1` |           67 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4F` | `1` |           67 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4M` | `1` |           67 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C3 ` | `1` |           67 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4M` | `1` |           67 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4F` | `1` |           67 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C3 ` | `1` |           68 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4M` | `1` |           68 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4F` | `1` |           68 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C3 ` | `1` |           68 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4F` | `1` |           68 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4M` | `1` |           68 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2X` | `1` |           68 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2X` | `1` |           68 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4M` | `1` |           69 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1X` | `1` |           69 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2X` | `1` |           69 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2X` | `1` |           69 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2X` | `1` |           69 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1X` | `1` |           69 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1X` | `1` |           69 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1X` | `1` |           70 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1X` | `1` |           70 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4M` | `1` |           72 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C3 ` | `1` |           72 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2R` | `1` |           72 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4F` | `1` |           73 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2R` | `1` |           73 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2X` | `1` |           73 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2R` | `1` |           74 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2R` | `1` |           74 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1X` | `1` |           74 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2R` | `1` |           75 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1R` | `1` |           75 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1R` | `1` |           76 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1R` | `1` |           76 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1R` | `1` |           77 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1R` | `1` |           77 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2R` | `1` |           78 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F1R Q1  C1X` | `1` |           79 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1R` | `1` |           81 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F1R Q1  C1R` | `1` |           87 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C4F` | `0` |          109 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C4M` | `0` |          116 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4F` | `0` |          119 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C3 ` | `0` |          121 |            3 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4M` | `0` |          126 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C3 ` | `0` |          129 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4F` | `0` |          133 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C3 ` | `0` |          138 |            3 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4M` | `0` |          142 |            3 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4F` | `0` |          161 |            4 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4F` | `0` |          162 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4M` | `0` |          163 |            0 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C3 ` | `0` |          164 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4M` | `0` |          171 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4F` | `0` |          171 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C3 ` | `0` |          180 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4F` | `0` |          182 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4M` | `0` |          186 |            5 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C3 ` | `0` |          190 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C3 ` | `0` |          192 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4M` | `0` |          194 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4F` | `0` |          195 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4F` | `0` |          197 |            8 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C3 ` | `0` |          197 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4M` | `0` |          204 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4F` | `0` |          204 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4M` | `0` |          209 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4F` | `0` |          214 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C3 ` | `0` |          216 |            4 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C3 ` | `0` |          220 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4F` | `0` |          222 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C3 ` | `0` |          224 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4M` | `0` |          225 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4F` | `0` |          236 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4M` | `0` |          237 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C3 ` | `0` |          238 |            4 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4F` | `0` |          239 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4F` | `0` |          240 |            2 |  10344868 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4M` | `0` |          241 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C3 ` | `0` |          245 |            3 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4M` | `0` |          249 |            3 |   9964828 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4F` | `0` |          249 |            2 |  10152308 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4M` | `0` |          249 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4M` | `0` |          252 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C3 ` | `0` |          254 |            6 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4M` | `0` |          258 |            2 |  10453117 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C3 ` | `0` |          263 |            2 |  10091286 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C3 ` | `0` |          265 |            3 |  10264371 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4F` | `0` |          268 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4F` | `0` |          271 |            1 |  10530813 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C3 ` | `0` |          277 |            4 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C3 ` | `0` |          278 |            2 |  10212371 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4M` | `0` |          279 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4M` | `0` |          283 |            4 |  10381918 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4F` | `0` |          289 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2X` | `0` |          290 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4M` | `0` |          295 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4F` | `0` |          296 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4M` | `0` |          298 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4F` | `0` |          302 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C3 ` | `0` |          304 |            3 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4M` | `0` |          311 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1X` | `0` |          313 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C3 ` | `0` |          313 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C3 ` | `0` |          329 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4M` | `0` |          330 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4F` | `0` |          330 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C3 ` | `0` |          331 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4F` | `0` |          342 |            1 |  10306609 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4M` | `0` |          347 |            1 |   9784440 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1X` | `0` |          349 |            0 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C3 ` | `0` |          350 |            2 |  10179889 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4F` | `0` |          362 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1X` | `0` |          365 |            5 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C3 ` | `0` |          367 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4M` | `0` |          367 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2X` | `0` |          394 |            9 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2X` | `0` |          396 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2X` | `0` |          400 |           15 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1X` | `0` |          421 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4F` | `0` |          421 |            1 |  10319280 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4M` | `0` |          424 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2X` | `0` |          425 |            5 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4F` | `0` |          427 |            4 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4M` | `0` |          434 |            2 |  10297588 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C3 ` | `0` |          437 |            1 |  10115558 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2X` | `0` |          442 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4F` | `0` |          444 |            3 |  10207654 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2X` | `0` |          449 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4M` | `0` |          452 |            1 |  10451872 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C3 ` | `0` |          455 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1X` | `0` |          461 |            8 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C3 ` | `0` |          464 |            2 |  10211433 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4F` | `0` |          464 |            1 |  10444136 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4M` | `0` |          469 |            1 |  10451766 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C3 ` | `0` |          470 |            2 |  10404778 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1X` | `0` |          485 |            4 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2X` | `0` |          491 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2X` | `0` |          494 |            5 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2X` | `0` |          498 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1X` | `0` |          511 |            5 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4F` | `0` |          516 |            2 |  10390713 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4M` | `0` |          522 |            2 |  10157490 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2X` | `0` |          522 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1X` | `0` |          524 |            3 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C3 ` | `0` |          526 |            1 |  10139040 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1X` | `0` |          538 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2X` | `0` |          540 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1X` | `0` |          546 |           20 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4M` | `0` |          550 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2X` | `0` |          554 |           11 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2R` | `0` |          558 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4F` | `0` |          560 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2X` | `0` |          567 |            3 |  10348371 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1X` | `0` |          570 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1X` | `0` |          571 |            3 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1X` | `0` |          577 |            3 |  10549694 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2R` | `0` |          579 |            3 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1X` | `0` |          582 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1X` | `0` |          583 |            8 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2X` | `0` |          589 |            6 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C3 ` | `0` |          590 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1R` | `0` |          592 |            0 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1X` | `0` |          592 |            2 |  10310737 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2X` | `0` |          602 |            3 |  10484544 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2X` | `0` |          603 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1R` | `0` |          606 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2X` | `0` |          615 |            2 |  10375858 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2X` | `0` |          620 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1X` | `0` |          633 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4F` | `0` |          637 |            3 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4M` | `0` |          639 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2X` | `0` |          644 |            4 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1X` | `0` |          650 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1X` | `0` |          654 |            1 |  10614938 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2X` | `0` |          654 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1R` | `0` |          657 |            8 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1X` | `0` |          657 |            4 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C3 ` | `0` |          660 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C3 ` | `0` |          678 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2X` | `0` |          693 |            2 |  10313616 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4F` | `0` |          695 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1X` | `0` |          704 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4M` | `0` |          706 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2X` | `0` |          712 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C3 ` | `0` |          719 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2X` | `0` |          719 |            2 |  10041547 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1X` | `0` |          728 |            1 |  10444290 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4F` | `0` |          733 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2R` | `0` |          734 |            7 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4F` | `0` |          741 |            8 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4M` | `0` |          742 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1X` | `0` |          744 |            3 |  10251168 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C3 ` | `0` |          750 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2X` | `0` |          752 |            1 |  10411899 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1X` | `0` |          754 |            4 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4F` | `0` |          754 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2R` | `0` |          755 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4M` | `0` |          756 |            7 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C3 ` | `0` |          762 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2X` | `0` |          771 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4M` | `0` |          774 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4F` | `0` |          799 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2R` | `0` |          803 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1X` | `0` |          804 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1X` | `0` |          807 |            2 |  10494868 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1R` | `0` |          813 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C3 ` | `0` |          814 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4M` | `0` |          815 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1X` | `0` |          815 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2X` | `0` |          818 |            2 |  10208704 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2R` | `0` |          826 |            6 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2R` | `0` |          841 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2R` | `0` |          858 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1X` | `0` |          859 |            2 |  10038204 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2R` | `0` |          861 |            4 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1R` | `0` |          870 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1R` | `0` |          878 |            4 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1R` | `0` |          887 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2R` | `0` |          889 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2R` | `0` |          890 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1R` | `0` |          894 |            7 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4F` | `0` |          899 |            3 |  10668258 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4F` | `0` |          900 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2X` | `0` |          901 |            1 |  10386963 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2R` | `0` |          904 |           10 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4M` | `0` |          906 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1X` | `0` |          911 |            1 |  10057675 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4M` | `0` |          913 |            2 |  10332177 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2R` | `0` |          917 |            1 |  10053617 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4F` | `0` |          921 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2R` | `0` |          923 |            1 |  10255043 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2X` | `0` |          924 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2R` | `0` |          936 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2R` | `0` |          937 |            4 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4M` | `0` |          942 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4F` | `0` |          946 |            8 |  10150600 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1R` | `0` |          952 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1R` | `0` |          953 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2R` | `0` |          954 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1R` | `0` |          955 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2X` | `0` |          961 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1R` | `0` |          961 |            7 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1R` | `0` |          976 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C3 ` | `0` |          980 |            2 |  10236534 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C3 ` | `0` |          981 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2R` | `0` |          982 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1R` | `0` |          983 |            2 |  10492180 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C3 ` | `0` |          984 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2R` | `0` |          993 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1X` | `0` |         1007 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2R` | `0` |         1019 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2X` | `0` |         1024 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1R` | `0` |         1028 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2R` | `0` |         1030 |            1 |  10427027 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1R` | `0` |         1033 |            4 |   9988497 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C3 ` | `0` |         1038 |            6 |  10222061 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1X` | `0` |         1038 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2R` | `0` |         1048 |            2 |  10264510 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1R` | `0` |         1053 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1X` | `0` |         1064 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1R` | `0` |         1065 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4M` | `0` |         1075 |            7 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1R` | `0` |         1082 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2X` | `0` |         1085 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2R` | `0` |         1094 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1R` | `0` |         1094 |            2 |  10156505 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2R` | `0` |         1104 |            1 |  10436334 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1R` | `0` |         1105 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2R` | `0` |         1107 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1R` | `0` |         1113 |            2 |  10555352 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1X` | `0` |         1138 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1R` | `0` |         1139 |            5 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2X` | `0` |         1144 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2X` | `0` |         1146 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1X` | `0` |         1155 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2R` | `0` |         1156 |            1 |  10032004 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4M` | `0` |         1158 |            3 |  10310669 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1R` | `0` |         1176 |            2 |  10416091 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1X` | `0` |         1182 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2X` | `0` |         1194 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1R` | `0` |         1201 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1R` | `0` |         1220 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1R` | `0` |         1227 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4M` | `0` |         1229 |            9 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C3 ` | `0` |         1232 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1R` | `0` |         1236 |            2 |  10365822 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1R` | `0` |         1256 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4F` | `0` |         1261 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2R` | `0` |         1263 |            2 |  10339812 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1X` | `0` |         1266 |            3 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1X` | `0` |         1267 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4M` | `0` |         1273 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1X` | `0` |         1276 |            3 |  10285232 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2R` | `0` |         1288 |            3 |  10355088 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4F` | `0` |         1303 |           13 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4M` | `0` |         1320 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4F` | `0` |         1327 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1R` | `0` |         1337 |            1 |  10485842 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C3 ` | `0` |         1344 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C3 ` | `0` |         1344 |           11 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1R` | `0` |         1372 |            2 |  10059184 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C3 ` | `0` |         1384 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4F` | `0` |         1395 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2R` | `0` |         1398 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1X` | `0` |         1401 |            7 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4M` | `0` |         1401 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1X` | `0` |         1401 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4F` | `0` |         1401 |           10 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2X` | `0` |         1417 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2R` | `0` |         1437 |           10 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1R` | `0` |         1438 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1R` | `0` |         1454 |            3 |  10420681 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4F` | `0` |         1456 |            3 |   9734843 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4M` | `0` |         1472 |            2 |  10594117 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1X` | `0` |         1472 |            2 |  10072141 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2R` | `0` |         1477 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C3 ` | `0` |         1482 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2X` | `0` |         1499 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1X` | `0` |         1505 |           13 |  10218038 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1R` | `0` |         1534 |            1 |  10305045 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2X` | `0` |         1538 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1R` | `0` |         1544 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C3 ` | `0` |         1545 |            2 |  10432164 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1X` | `0` |         1552 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1X` | `0` |         1554 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1R` | `0` |         1561 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2X` | `0` |         1574 |            5 |  10427058 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2R` | `0` |         1590 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2R` | `0` |         1615 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2X` | `0` |         1621 |           15 |  10005460 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4F` | `0` |         1673 |            2 |  10011793 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C3 ` | `0` |         1674 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1R` | `0` |         1683 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1R` | `0` |         1688 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1R` | `0` |         1689 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4M` | `0` |         1713 |            3 |  10520683 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2R` | `0` |         1739 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1R` | `0` |         1810 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C3 ` | `0` |         1818 |            1 |  10312022 |      9332 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1X` | `0` |         1829 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1X` | `0` |         1835 |            2 |  10306471 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2X` | `0` |         1856 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1X` | `0` |         1883 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1X` | `0` |         1889 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2R` | `0` |         1893 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2X` | `0` |         1916 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2R` | `0` |         1938 |            0 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2R` | `0` |         1940 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4F` | `0` |         1970 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2R` | `0` |         1973 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1R` | `0` |         1975 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1R` | `0` |         1983 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4M` | `0` |         1991 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2X` | `0` |         2017 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2X` | `0` |         2035 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1X` | `0` |         2039 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1R` | `0` |         2059 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1R` | `0` |         2093 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1X` | `0` |         2115 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2X` | `0` |         2134 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1R` | `0` |         2216 |            2 |   9998681 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1X` | `0` |         2218 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2R` | `0` |         2229 |            4 |  10308947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2X` | `0` |         2271 |            3 |  10177131 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1X` | `0` |         2290 |            1 |  10413108 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4F` | `0` |         2309 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4M` | `0` |         2313 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C3 ` | `0` |         2340 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2X` | `0` |         2344 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4F` | `0` |         2350 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4F` | `0` |         2356 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C3 ` | `0` |         2357 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4M` | `0` |         2361 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1X` | `0` |         2367 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4M` | `0` |         2370 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2R` | `0` |         2390 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C3 ` | `0` |         2393 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4F` | `0` |         2424 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C3 ` | `0` |         2439 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1R` | `0` |         2443 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4M` | `0` |         2444 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2R` | `0` |         2449 |            6 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1R` | `0` |         2453 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2X` | `0` |         2498 |            1 |  10170575 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2R` | `0` |         2531 |            9 |  10400872 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1X` | `0` |         2539 |            1 |  10320194 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1R` | `0` |         2560 |            1 |  10391618 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2R` | `0` |         2635 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1R` | `0` |         2685 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2R` | `0` |         2713 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2X` | `0` |         2723 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1R` | `0` |         2725 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2X` | `0` |         2736 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1X` | `0` |         2760 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1X` | `0` |         2779 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2X` | `0` |         2780 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1X` | `0` |         2806 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1R` | `0` |         2823 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2R` | `0` |         2847 |            8 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2R` | `0` |         2866 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2X` | `0` |         2870 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1R` | `0` |         2933 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2R` | `0` |         3019 |            6 |  10285481 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1X` | `0` |         3040 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2R` | `0` |         3093 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1R` | `0` |         3099 |            3 |  10286966 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2R` | `0` |         3143 |            2 |  10386508 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2R` | `0` |         3166 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1R` | `0` |         3172 |            1 |  10099443 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1R` | `0` |         3172 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2R` | `0` |         3226 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1R` | `0` |         3229 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1R` | `0` |         3339 |            3 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4F` | `0` |         3423 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2R` | `0` |         3447 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4M` | `0` |         3503 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C3 ` | `0` |         3508 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1R` | `0` |         3519 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C3 ` | `0` |         3824 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4M` | `0` |         3957 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4F` | `0` |         3959 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2X` | `0` |         4206 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1X` | `0` |         4222 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2X` | `0` |         4479 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1X` | `0` |         4524 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F1R Q1  C1R` | `0` |         4570 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2R` | `0` |         4651 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1R` | `0` |         4772 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F1R Q1  C1X` | `0` |         4825 |            4 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2R` | `0` |         5268 |            4 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1R` | `0` |         5274 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |

Each module is compared against the fastest implementation while keeping all other configuration parameters constant. Differences in solve duration and action counts are averaged across all applicable comparisons.

Reference from [kernel-bench-statistics.csv](kernel-bench-statistics.csv):

| type   | module   | v   |   mean Δ time |   mean Δ settles |   mean Δ negates |   mean Δ reverts |
|:-------|:---------|:----|--------------:|-----------------:|-----------------:|-----------------:|
| object | F4       | 0   |            +0 |               +0 |               +0 |               +0 |
| object | F4       | 1   |            +0 |               +0 |               +0 |               +0 |
| scalar | F4       | 0   |            +0 |               +0 |               +0 |               +0 |
| scalar | F4       | 1   |            +0 |               +0 |               +0 |               +0 |
| scalar | F3X      | 1   |            +3 |           +71080 |               +0 |               +0 |
| scalar | F5F      | 1   |            +3 |           +79352 |               +0 |               +0 |
| scalar | F2X      | 1   |            +4 |           +71080 |               +0 |               +0 |
| object | F3X      | 1   |            +4 |           +71080 |               +0 |               +0 |
| object | F2X      | 1   |            +5 |           +71080 |               +0 |               +0 |
| scalar | F3R      | 1   |            +5 |           +92631 |               +0 |               +0 |
| scalar | F5M      | 1   |            +5 |           +79352 |               +0 |               +0 |
| object | F3R      | 1   |            +6 |           +94080 |               +0 |               +0 |
| scalar | F2R      | 1   |            +7 |           +92863 |               +0 |               +0 |
| object | F2R      | 1   |            +8 |           +94458 |               +0 |               +0 |
| scalar | F1X      | 1   |           +15 |           +79352 |               +0 |               +0 |
| object | F1X      | 1   |           +16 |           +79352 |               +0 |               +0 |
| scalar | F1R      | 1   |           +65 |           +79352 |               +0 |               +0 |
| object | F1R      | 1   |           +75 |           +79352 |               +0 |               +0 |
| scalar | F3X      | 0   |          +181 |         +3482410 |               +0 |               +0 |
| scalar | F2X      | 0   |          +242 |         +3482410 |               +0 |               +0 |
| scalar | F5F      | 0   |          +254 |         +5663149 |               +0 |               +0 |
| object | F3X      | 0   |          +304 |         +3482410 |               +0 |               +0 |
| object | F2X      | 0   |          +335 |         +3482410 |               +0 |               +0 |
| scalar | F3R      | 0   |          +385 |         +4009851 |               +0 |               +0 |
| scalar | F5M      | 0   |          +394 |         +5663149 |               +0 |               +0 |
| object | F3R      | 0   |          +522 |         +4067210 |               +0 |               +0 |
| scalar | F2R      | 0   |          +582 |         +3990003 |               +0 |               +0 |
| object | F2R      | 0   |          +660 |         +3902846 |               +0 |               +0 |
| scalar | F1X      | 0   |          +826 |         +5663149 |               +0 |               +0 |
| object | F1X      | 0   |         +1102 |         +5663149 |               +0 |               +0 |
| scalar | F1R      | 0   |         +2639 |         +5663149 |               +0 |               +0 |
| object | F1R      | 0   |         +3855 |         +5663149 |               +0 |               +0 |
| scalar | Q4F      | 1   |            +0 |             +134 |               +0 |               +0 |
| scalar | Q1       | 1   |            +0 |             +215 |               +0 |               +0 |
| scalar | Q4M      | 1   |            +1 |              +68 |               +0 |               +0 |
| scalar | Q2X      | 1   |            +1 |             +427 |               +0 |               +0 |
| scalar | Q3M      | 1   |            +1 |              +19 |               +0 |               +0 |
| scalar | Q2R      | 1   |            +5 |             +354 |               +0 |               +0 |
| scalar | Q1       | 0   |            +6 |            -2636 |               +0 |               +0 |
| scalar | Q4F      | 0   |           +31 |            +8378 |               +0 |               +0 |
| scalar | Q4M      | 0   |           +79 |           +14903 |               +0 |               +0 |
| scalar | Q3M      | 0   |          +134 |            +1331 |               +0 |               +0 |
| scalar | Q2X      | 0   |          +856 |            +4048 |               +0 |               +0 |
| scalar | Q2R      | 0   |         +1440 |             +359 |               +0 |               +0 |
| object | Q1       | 0   |             - |                - |                - |                - |
| object | Q1       | 1   |             - |                - |                - |                - |
| object | C1X      | 1   |            +0 |               +0 |               +0 |               +0 |
| scalar | C3       | 1   |            +0 |               +8 |               +0 |               +0 |
| scalar | C4F      | 1   |            +0 |             -107 |               +0 |               +0 |
| scalar | C4M      | 1   |            +0 |             -197 |               +0 |               +0 |
| scalar | C2X      | 1   |            +1 |               -4 |               +0 |               +0 |
| scalar | C1X      | 1   |            +2 |              +51 |               +0 |               +0 |
| scalar | C2R      | 1   |            +6 |             +252 |               +0 |               +0 |
| object | C1R      | 1   |            +8 |             +715 |               +0 |               +0 |
| scalar | C1R      | 1   |            +9 |              -11 |               +0 |               +0 |
| scalar | C4F      | 0   |           +17 |               +0 |               +0 |               +0 |
| scalar | C4M      | 0   |           +24 |            +8126 |               +0 |               +0 |
| scalar | C3       | 0   |           +32 |            -8155 |               +0 |               +0 |
| object | C1X      | 0   |           +36 |               +0 |               +0 |               +0 |
| object | C1R      | 0   |          +113 |           +52622 |               +0 |               +0 |
| scalar | C2X      | 0   |          +446 |            +1664 |               +0 |               +0 |
| scalar | C1X      | 0   |          +491 |           +14028 |               +0 |               +0 |
| scalar | C2R      | 0   |          +905 |            +5248 |               +0 |               +0 |
| scalar | C1R      | 0   |          +967 |             +635 |               +0 |               +0 |

### Microarchitecture Exploration

### kernel-0

```
Elapsed Time                           60.00s
Clockticks                    294,991,432,000
Instructions Retired        1,002,826,916,000
CPI Rate                                0.294
MUX Reliability                         99.3%

Retiring                                55.0%

Front-End Bound                          8.4%
  Front-End Latency                      1.5%
  Front-End Bandwidth                    6.9%

Bad Speculation                          4.0%
  Branch Mispredict                      1.7%

Back-End Bound                          32.6%
  Memory Bound                          15.2%
    L1 Bound                             4.0%
    L2 Bound                             1.7%
    L3 Bound                             3.7%
    DRAM Bound                           8.5%
    Store Bound                          1.5%
  Core Bound                            17.4%
    Divider                              0.0%
    Serializing Operations               3.3%
    Port Utilization                    19.7%

```

### kernel-1

```
Elapsed Time                         60.01s
Clockticks                  297,098,314,000
Instructions Retired        920,473,336,000
CPI Rate                              0.323
MUX Reliability                       99.4%

Retiring                              40.1%

Front-End Bound                       13.0%
  Front-End Latency                    6.5%
  Front-End Bandwidth                  6.5%

Bad Speculation                       18.1%
  Branch Mispredict                   18.0%

Back-End Bound                        28.8%
  Memory Bound                        12.1%
    L1 Bound                           5.5%
    L2 Bound                           1.3%
    L3 Bound                           1.1%
    DRAM Bound                         6.9%
    Store Bound                        2.3%
  Core Bound                          16.7%
    Divider                            0.0%
    Serializing Operations             2.7%
    Port Utilization                  19.1%

```

### gecode

```
Elapsed Time                         60.00s
Clockticks                  299,565,078,000
Instructions Retired        247,717,612,000
CPI Rate                              1.209
MUX Reliability                       99.3%

Retiring                              13.0%

Front-End Bound                        5.0%
  Front-End Latency                    2.3%
  Front-End Bandwidth                  2.7%

Bad Speculation                        0.0%
  Branch Mispredict                    0.4%

Back-End Bound                        82.4%
  Memory Bound                        66.7%
    L1 Bound                          33.0%
    L2 Bound                          13.1%
    L3 Bound                          15.8%
    DRAM Bound                         4.5%
    Store Bound                        2.0%
  Core Bound                          15.8%
    Divider                            0.0%
    Serializing Operations             2.9%
    Port Utilization                  12.5%

```

### chuffed

```
Elapsed Time                         59.99s
Clockticks                  296,577,708,000
Instructions Retired        871,927,700,000
CPI Rate                              0.340
MUX Reliability                       99.5%

Retiring                              47.3%

Front-End Bound                       26.5%
  Front-End Latency                   10.2%
  Front-End Bandwidth                 16.3%

Bad Speculation                        2.6%
  Branch Mispredict                    1.8%

Back-End Bound                        23.6%
  Memory Bound                        11.0%
    L1 Bound                          11.5%
    L2 Bound                           0.1%
    L3 Bound                           0.7%
    DRAM Bound                         3.3%
    Store Bound                        1.9%
  Core Bound                          12.6%
    Divider                            0.3%
    Serializing Operations             6.9%
    Port Utilization                  24.1%

```

### cp-sat

```
Elapsed Time                         59.99s
Clockticks                  295,707,702,000
Instructions Retired        962,341,938,000
CPI Rate                              0.307
MUX Reliability                       98.5%

Retiring                              53.4%

Front-End Bound                       15.3%
  Front-End Latency                    5.6%
  Front-End Bandwidth                  9.7%

Bad Speculation                        1.4%
  Branch Mispredict                    1.8%

Back-End Bound                        29.9%
  Memory Bound                        19.5%
    L1 Bound                           4.9%
    L2 Bound                           1.4%
    L3 Bound                           1.6%
    DRAM Bound                        12.5%
    Store Bound                        0.6%
  Core Bound                          10.4%
    Divider                            0.3%
    Serializing Operations             2.7%
    Port Utilization                  17.7%

```

