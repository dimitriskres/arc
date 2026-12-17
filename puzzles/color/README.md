# Graph Coloring Puzzle

The puzzle assigns one of `K` colors to each of `N` graph nodes such that no two nodes joined by an edge share a color. The benchmark graph is a fixed pseudo-random graph (edge density 0.5, `K = 200` colors) generated once from a seeded RNG, so puzzle difficulty scales purely with the number of nodes across ticks.

## Description

The graph is represented as `N` **nodes** of `K` **units** each, one unit per candidate color. The unit of propagation work is a **fact**: an assertion about node `n`, color `u`, that needs to be checked across a specific graph edge, identified by a **link** that indexes into that node's neighbour list.

Under the **object** model, a fact nests these pieces directly: `Object<Object<Node, Unit>, Link>` in `v0`, or `Object<Node, Link>` in `v1`, which drops the intermediate **atom** and encodes the fact straight from the node and edge index instead of round-tripping through one.

Under the **scalar** model, the same information is instead packed **row-major** into a single integer: `atom = node * unit_count + unit` and `fact = atom * link_count + link` in `v0`, or `fact = node * link_count + link` directly in `v1`, so a fact is one flat scalar rather than a chain of nested structs.

The field, queue, and cache components are each versioned independently, moving from **hash map**-backed stores, either the secure RandomState hasher (suffix `R`) or the faster, non-cryptographic FxHash (suffix `X`), toward hash-free, direct-indexed or **bitset** stores in later versions, once the scalar encoding makes atoms and facts small dense integers.

## Analysis

A `tick` controls the scale of the puzzle. The graph is generated using an Erdős–Rényi `G(N, P)` model with `N = 100 * tick` and `P = 0.5`. The puzzle is always solved using `K = 200`, except for cross-module benchmarking, where `K = 100` were used with `N = 300`. The random number generator used is `Xoshiro256++` with a seed of `0` for reproducability. 

All means reported in milliseconds. Standard deviation reported in % of the mean. 

### Cross-Solver Benchmark

Reference using `minizinc` with [model.mzn](zinc/model.mzn) from [solver-bench.csv](solver-bench.csv):

![solver_bench_plot](media/solver-bench-plot.svg)

| tick   | name      | v   |   setup mean |   setup stdv |   solve mean |   solve stdv |   memory mean |   memory stdv |
|:-------|:----------|:----|-------------:|-------------:|-------------:|-------------:|--------------:|--------------:|
| `10`   | `kernel`  | `1` |            4 |            6 |          113 |            2 |            38 |             0 |
| `10`   | `chuffed` | `-` |          950 |            1 |           48 |            2 |           323 |             0 |
| `10`   | `kernel`  | `0` |          387 |            1 |         2148 |            1 |          1225 |             0 |
| `10`   | `gecode`  | `-` |          632 |            1 |         2650 |            5 |          6226 |             0 |
| `10`   | `cp-sat`  | `-` |            0 |            0 |        29988 |            2 |          1078 |             0 |
| `9`    | `kernel`  | `1` |            4 |            4 |           85 |            1 |            30 |             0 |
| `9`    | `chuffed` | `-` |          790 |            0 |           39 |            5 |           279 |             0 |
| `9`    | `kernel`  | `0` |          323 |            1 |         1702 |            1 |          1088 |             0 |
| `9`    | `gecode`  | `-` |          509 |            1 |         1914 |            2 |          4706 |             0 |
| `9`    | `cp-sat`  | `-` |            0 |            0 |        28998 |            3 |           852 |             0 |
| `8`    | `kernel`  | `1` |            3 |            3 |           64 |            1 |            27 |             1 |
| `8`    | `chuffed` | `-` |          647 |            1 |           30 |            5 |           233 |             0 |
| `8`    | `kernel`  | `0` |          267 |            2 |         1327 |            1 |           946 |             0 |
| `8`    | `gecode`  | `-` |          399 |            1 |         1310 |            1 |          3389 |             0 |
| `8`    | `cp-sat`  | `-` |            0 |            0 |        26749 |            2 |           705 |             0 |
| `7`    | `kernel`  | `1` |            3 |            4 |           47 |            3 |            24 |             0 |
| `7`    | `chuffed` | `-` |          514 |            1 |           22 |            2 |           191 |             0 |
| `7`    | `gecode`  | `-` |          308 |            0 |          850 |            1 |          2321 |             0 |
| `7`    | `kernel`  | `0` |          215 |            3 |         1009 |            1 |           802 |             0 |
| `7`    | `cp-sat`  | `-` |            0 |            0 |        21491 |            4 |           548 |             0 |
| `6`    | `kernel`  | `1` |            2 |           14 |           33 |            3 |            20 |             0 |
| `6`    | `chuffed` | `-` |          398 |            0 |           17 |            8 |           160 |             0 |
| `6`    | `gecode`  | `-` |          232 |            2 |          540 |            1 |          1511 |             0 |
| `6`    | `kernel`  | `0` |          133 |            1 |          718 |            1 |           396 |             0 |
| `6`    | `cp-sat`  | `-` |            0 |            0 |        18392 |            4 |           393 |             0 |
| `5`    | `kernel`  | `1` |            2 |            3 |           20 |            2 |            14 |             1 |
| `5`    | `chuffed` | `-` |          298 |            1 |           11 |            5 |           123 |             0 |
| `5`    | `gecode`  | `-` |          158 |            1 |          319 |            1 |           924 |             0 |
| `5`    | `kernel`  | `0` |           99 |            3 |          498 |            2 |           320 |             0 |
| `5`    | `cp-sat`  | `-` |            0 |            0 |        10798 |            3 |           285 |             0 |
| `4`    | `kernel`  | `1` |            1 |            7 |           12 |            2 |            10 |             2 |
| `4`    | `chuffed` | `-` |          247 |            1 |            8 |            7 |            98 |             0 |
| `4`    | `gecode`  | `-` |          101 |            1 |          163 |            1 |           496 |             0 |
| `4`    | `kernel`  | `0` |           68 |            1 |          318 |            2 |           252 |             0 |
| `4`    | `cp-sat`  | `-` |            0 |            0 |         5709 |            1 |           182 |             0 |
| `3`    | `kernel`  | `1` |            1 |           11 |            7 |            2 |             7 |             0 |
| `3`    | `gecode`  | `-` |           56 |            0 |           71 |            7 |           229 |             0 |
| `3`    | `chuffed` | `-` |          135 |            1 |            4 |           11 |            69 |             0 |
| `3`    | `kernel`  | `0` |           38 |           12 |          173 |            2 |           108 |             0 |
| `3`    | `cp-sat`  | `-` |            0 |            0 |         2697 |            0 |           111 |             0 |
| `2`    | `kernel`  | `1` |            1 |            6 |            4 |            4 |             4 |             2 |
| `2`    | `gecode`  | `-` |           25 |            1 |           22 |            2 |            88 |             0 |
| `2`    | `chuffed` | `-` |           77 |            2 |            3 |           21 |            48 |             0 |
| `2`    | `kernel`  | `0` |           19 |           11 |           76 |            2 |            66 |             0 |
| `2`    | `cp-sat`  | `-` |            0 |            0 |          929 |            1 |            59 |             0 |
| `1`    | `kernel`  | `1` |            0 |            5 |            2 |            1 |             2 |             0 |
| `1`    | `gecode`  | `-` |            7 |            2 |            3 |            7 |            27 |             0 |
| `1`    | `kernel`  | `0` |            5 |            6 |           19 |            3 |            18 |             0 |
| `1`    | `chuffed` | `-` |           32 |            4 |            1 |            0 |            28 |             0 |
| `1`    | `cp-sat`  | `-` |            0 |            0 |          175 |            1 |            25 |             0 |

### Cross-Module Kernel Benchmark

The fastest module combination using:
- `scalar` is `V1` `F4  Q1  C4F` with **4** mean.
- `object` with non-secure hashing is `V1` `F4  Q1  C1X` with **5** mean.
- `object` with secure hashing is `V1` `F3R Q1  C1X` with **9** mean.

Reference from [kernel-bench.csv](kernel-bench.csv):

| type     | name          | v   |   solve mean |   solve stdv |   settles |   negates |   selects |   coerces |   reverts |
|:---------|:--------------|:----|-------------:|-------------:|----------:|----------:|----------:|----------:|----------:|
| `scalar` | `F4  Q1  C4F` | `1` |            4 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C3 ` | `1` |            4 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C3 ` | `1` |            4 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C4M` | `1` |            4 |            7 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4F` | `1` |            4 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4M` | `1` |            4 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4F` | `1` |            5 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4M` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4F` | `1` |            5 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C3 ` | `1` |            5 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C3 ` | `1` |            5 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C3 ` | `1` |            5 |            4 |    142660 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2X` | `1` |            5 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2X` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4M` | `1` |            5 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4F` | `1` |            5 |            6 |    142660 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4M` | `1` |            5 |            3 |    142660 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C3 ` | `1` |            5 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C3 ` | `1` |            5 |            4 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4F` | `1` |            5 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C3 ` | `1` |            5 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4F` | `1` |            5 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1X` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4F` | `1` |            5 |            5 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2X` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2X` | `1` |            5 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C3 ` | `1` |            5 |            7 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4M` | `1` |            5 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4F` | `1` |            5 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1X` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4M` | `1` |            5 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1X` | `1` |            5 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4M` | `1` |            5 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4M` | `1` |            6 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2X` | `1` |            6 |            4 |    142660 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1X` | `1` |            6 |            6 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C3 ` | `1` |            6 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1X` | `1` |            6 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4F` | `1` |            6 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1X` | `1` |            6 |            4 |    142660 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C3 ` | `1` |            6 |            7 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C3 ` | `1` |            6 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4F` | `1` |            6 |            8 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4M` | `1` |            6 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4F` | `1` |            6 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2X` | `1` |            6 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4M` | `1` |            6 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4F` | `1` |            6 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C3 ` | `1` |            6 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C3 ` | `1` |            6 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C3 ` | `1` |            6 |            5 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C3 ` | `1` |            6 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2X` | `1` |            6 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2X` | `1` |            6 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C3 ` | `1` |            6 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4F` | `1` |            6 |            3 |    223232 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4M` | `1` |            6 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4F` | `1` |            6 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4F` | `1` |            6 |            7 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2X` | `1` |            6 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C3 ` | `1` |            6 |            3 |    230982 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4F` | `1` |            7 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4F` | `1` |            7 |            3 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C3 ` | `1` |            7 |            3 |    227753 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4M` | `1` |            7 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4M` | `1` |            7 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4F` | `1` |            7 |            3 |    231356 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4M` | `1` |            7 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4F` | `1` |            7 |            2 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4M` | `1` |            7 |            3 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C3 ` | `1` |            7 |            5 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4M` | `1` |            7 |            7 |    225624 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C3 ` | `1` |            7 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2X` | `1` |            7 |            7 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4M` | `1` |            7 |            3 |    226441 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4F` | `1` |            7 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4M` | `1` |            7 |            5 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4F` | `1` |            7 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C3 ` | `1` |            7 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1X` | `1` |            7 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1X` | `1` |            7 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2R` | `1` |            7 |            3 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2R` | `1` |            7 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1X` | `1` |            7 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2X` | `1` |            7 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1X` | `1` |            7 |            7 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2X` | `1` |            7 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4M` | `1` |            7 |            5 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2X` | `1` |            7 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2X` | `1` |            7 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2X` | `1` |            7 |            4 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2X` | `1` |            7 |            6 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4M` | `1` |            7 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C3 ` | `1` |            7 |            3 |    224263 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C3 ` | `1` |            8 |            3 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4M` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2X` | `1` |            8 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4F` | `1` |            8 |            3 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4F` | `1` |            8 |            2 |    230735 |         0 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1X` | `1` |            8 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2R` | `1` |            8 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4F` | `1` |            8 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C3 ` | `1` |            8 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2X` | `1` |            8 |            4 |    227867 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4F` | `1` |            8 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4M` | `1` |            8 |            2 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4M` | `1` |            8 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4M` | `1` |            8 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2X` | `1` |            8 |            5 |    223933 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C3 ` | `1` |            8 |            6 |    231771 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2X` | `1` |            8 |            3 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2R` | `1` |            8 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1X` | `1` |            8 |            5 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4F` | `1` |            8 |            2 |    225540 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1X` | `1` |            8 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4M` | `1` |            8 |            3 |    227998 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1X` | `1` |            8 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1X` | `1` |            8 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C3 ` | `1` |            8 |            7 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4M` | `1` |            8 |            2 |    225967 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2X` | `1` |            8 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1X` | `1` |            8 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1X` | `1` |            8 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1X` | `1` |            8 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2X` | `1` |            8 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C3 ` | `1` |            8 |            2 |    222012 |         0 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1X` | `1` |            8 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1X` | `1` |            8 |            3 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C3 ` | `1` |            8 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C3 ` | `1` |            8 |            5 |    240222 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4F` | `1` |            8 |            6 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4F` | `1` |            9 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4F` | `1` |            9 |            2 |    234052 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2X` | `1` |            9 |            4 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C3 ` | `1` |            9 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4M` | `1` |            9 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2X` | `1` |            9 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1X` | `1` |            9 |            3 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2X` | `1` |            9 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4M` | `1` |            9 |            2 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4F` | `1` |            9 |            2 |    228046 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4M` | `1` |            9 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1X` | `1` |            9 |            5 |    229992 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4F` | `1` |            9 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C3 ` | `1` |            9 |            6 |    229523 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4M` | `1` |            9 |            6 |    235977 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2X` | `1` |            9 |            2 |    224364 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1X` | `1` |            9 |            3 |    229257 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1X` | `1` |            9 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C3 ` | `1` |            9 |            2 |    227438 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4F` | `1` |            9 |            2 |    230482 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4M` | `1` |            9 |            3 |    225966 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1R` | `1` |            9 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1R` | `1` |            9 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1X` | `1` |            9 |            8 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2X` | `1` |            9 |            5 |    228865 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4M` | `1` |            9 |            6 |    227870 |         0 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1X` | `1` |            9 |            2 |    224687 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2R` | `1` |            9 |            3 |    142660 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2X` | `1` |           10 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1X` | `1` |           10 |            2 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1X` | `1` |           10 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1R` | `1` |           10 |            4 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2X` | `1` |           10 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1X` | `1` |           10 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1R` | `1` |           10 |            2 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2X` | `1` |           10 |            2 |    232550 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4F` | `1` |           10 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C3 ` | `1` |           10 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C3 ` | `1` |           10 |            6 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1X` | `1` |           10 |            2 |    228072 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4F` | `1` |           10 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2R` | `1` |           10 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1R` | `1` |           10 |            5 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C3 ` | `1` |           10 |            2 |    228048 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1X` | `1` |           10 |            2 |    228231 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4M` | `1` |           10 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4M` | `1` |           10 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4F` | `1` |           10 |            3 |    222693 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2X` | `1` |           10 |            2 |    228284 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4F` | `1` |           10 |            2 |    222004 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2X` | `1` |           10 |            2 |    229238 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4M` | `1` |           10 |            2 |    225214 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C3 ` | `1` |           10 |            3 |    231162 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C3 ` | `1` |           10 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2X` | `1` |           10 |            3 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1X` | `1` |           10 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1X` | `1` |           11 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4M` | `1` |           11 |            2 |    228635 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4F` | `1` |           11 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2R` | `1` |           11 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2R` | `1` |           11 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1X` | `1` |           11 |            2 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4M` | `1` |           11 |            5 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4F` | `1` |           11 |            2 |    235166 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C3 ` | `1` |           11 |            2 |    241889 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1X` | `1` |           11 |            4 |    233097 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2X` | `1` |           11 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2R` | `1` |           11 |            5 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2R` | `1` |           11 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4M` | `1` |           11 |            3 |    233838 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2X` | `1` |           11 |            2 |    225461 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2X` | `1` |           11 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2X` | `1` |           11 |            1 |    227956 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1X` | `1` |           11 |            2 |    225210 |         0 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1X` | `1` |           12 |            2 |    226156 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2R` | `1` |           12 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2R` | `1` |           12 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C3 ` | `1` |           12 |            3 |    224908 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4F` | `1` |           12 |            1 |    229519 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1R` | `1` |           12 |            1 |    134578 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1R` | `1` |           12 |            4 |    142660 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C3 ` | `1` |           12 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4F` | `1` |           12 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2R` | `1` |           12 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2X` | `1` |           12 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4M` | `1` |           12 |            2 |    229052 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1X` | `1` |           12 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2R` | `1` |           12 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1X` | `1` |           12 |            2 |    225338 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2R` | `1` |           12 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4M` | `1` |           12 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1X` | `1` |           12 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2X` | `1` |           12 |            1 |    237362 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2R` | `1` |           12 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1X` | `1` |           13 |            5 |    227807 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2R` | `1` |           13 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2R` | `1` |           13 |            2 |    227567 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1X` | `1` |           13 |            2 |    226310 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2R` | `1` |           13 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1X` | `1` |           13 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2X` | `1` |           13 |            3 |    224302 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2R` | `1` |           13 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2R` | `1` |           13 |            2 |    228382 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1X` | `1` |           13 |            2 |    238746 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2X` | `1` |           14 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1R` | `1` |           14 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2R` | `1` |           14 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1R` | `1` |           14 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1R` | `1` |           14 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2R` | `1` |           14 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2R` | `1` |           14 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2R` | `1` |           14 |            2 |    224740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1R` | `1` |           14 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C3 ` | `1` |           14 |            2 |    232412 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2R` | `1` |           14 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4F` | `1` |           14 |            3 |    223481 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2R` | `1` |           14 |            2 |    228000 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1X` | `1` |           14 |            3 |    230206 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1R` | `1` |           14 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4M` | `1` |           14 |            2 |    231030 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1R` | `1` |           15 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1X` | `1` |           15 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1R` | `1` |           15 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2R` | `1` |           15 |            2 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1R` | `1` |           15 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1R` | `1` |           15 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1R` | `1` |           15 |            3 |    205658 |         0 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1R` | `1` |           15 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2R` | `1` |           16 |            1 |    227566 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1R` | `1` |           16 |            2 |    223499 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2R` | `1` |           16 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2R` | `1` |           16 |            1 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1R` | `1` |           16 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1R` | `1` |           16 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2X` | `1` |           16 |            2 |    229449 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2R` | `1` |           16 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1R` | `1` |           16 |            4 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1R` | `1` |           16 |            2 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2R` | `1` |           16 |            4 |    229479 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2R` | `1` |           16 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1R` | `1` |           16 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2R` | `1` |           16 |            1 |    234048 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1R` | `1` |           17 |            2 |    226840 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1R` | `1` |           17 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2R` | `1` |           17 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1R` | `1` |           17 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1R` | `1` |           17 |            2 |    223550 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4F` | `1` |           17 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2R` | `1` |           17 |            1 |    225573 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1X` | `1` |           17 |            1 |    229895 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1R` | `1` |           17 |            2 |    230640 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2R` | `1` |           17 |            2 |    239362 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C3 ` | `1` |           17 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1R` | `1` |           17 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4F` | `1` |           17 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4M` | `1` |           17 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1R` | `1` |           17 |            1 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C3 ` | `1` |           18 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1R` | `1` |           18 |            1 |    226596 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4M` | `1` |           18 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2R` | `1` |           18 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C3 ` | `1` |           18 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1R` | `1` |           18 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4F` | `1` |           18 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2R` | `1` |           18 |            2 |    223588 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4F` | `1` |           18 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1R` | `1` |           18 |            1 |    226905 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2X` | `1` |           18 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C3 ` | `1` |           19 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1R` | `1` |           19 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4M` | `1` |           19 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2X` | `1` |           19 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C3 ` | `1` |           19 |            2 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1R` | `1` |           19 |            1 |    213740 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4M` | `1` |           19 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4F` | `1` |           19 |            4 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1R` | `1` |           19 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4M` | `1` |           19 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1R` | `1` |           19 |            2 |    229352 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1X` | `1` |           19 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1X` | `1` |           19 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1R` | `1` |           19 |            1 |    205658 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1R` | `1` |           20 |            2 |    222911 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2X` | `1` |           20 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2X` | `1` |           20 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1X` | `1` |           20 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2X` | `1` |           20 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1R` | `1` |           20 |            1 |    224715 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2R` | `1` |           20 |            1 |    238646 |         0 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1R` | `1` |           20 |            3 |    228362 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1X` | `1` |           20 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1X` | `1` |           20 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1R` | `1` |           21 |            1 |    234529 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1X` | `1` |           21 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2R` | `1` |           21 |            1 |    229235 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1R` | `1` |           21 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1R` | `1` |           21 |            3 |    219963 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4F` | `1` |           22 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C3 ` | `1` |           22 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4M` | `1` |           22 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2R` | `1` |           23 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1R` | `1` |           23 |            2 |    238305 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2X` | `1` |           24 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2R` | `1` |           24 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1R` | `1` |           24 |            3 |    221700 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2R` | `1` |           24 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1X` | `1` |           24 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2R` | `1` |           25 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1R` | `1` |           26 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1R` | `1` |           26 |            3 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2R` | `1` |           26 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1R` | `1` |           27 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1R` | `1` |           27 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1R` | `1` |           28 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2R` | `1` |           28 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1R` | `1` |           29 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1R` | `1` |           31 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4F` | `1` |           65 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C3 ` | `1` |           66 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C3 ` | `1` |           66 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4M` | `1` |           66 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4F` | `1` |           66 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4M` | `1` |           66 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C3 ` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2X` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4F` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C3 ` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4F` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4M` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2X` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C3 ` | `1` |           67 |            0 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4M` | `1` |           67 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4F` | `1` |           68 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1X` | `1` |           68 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4M` | `1` |           68 |            1 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2X` | `1` |           68 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2X` | `1` |           69 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2X` | `1` |           69 |            0 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1X` | `1` |           69 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1X` | `1` |           69 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1X` | `1` |           69 |            0 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1X` | `1` |           70 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4F` | `1` |           71 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4M` | `1` |           71 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C3 ` | `1` |           71 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2X` | `1` |           72 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2R` | `1` |           72 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1X` | `1` |           73 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2R` | `1` |           73 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2R` | `1` |           74 |            2 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2R` | `1` |           74 |            1 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1R` | `1` |           74 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1R` | `1` |           75 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1R` | `1` |           76 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1R` | `1` |           76 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2R` | `1` |           77 |            0 |    222012 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2R` | `1` |           77 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1R` | `1` |           78 |            0 |    222012 |         0 |      1133 |      1132 |         0 |
| `object` | `F1R Q1  C1X` | `1` |           79 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1R` | `1` |           80 |            0 |    213930 |         0 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C4F` | `0` |          109 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C4M` | `0` |          115 |            0 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4F` | `0` |          116 |            0 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C3 ` | `0` |          118 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C4M` | `0` |          123 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4F` | `0` |          128 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C3 ` | `0` |          129 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C3 ` | `0` |          130 |            6 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C4M` | `0` |          135 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4F` | `0` |          161 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C4M` | `0` |          167 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4F` | `0` |          170 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C3 ` | `0` |          175 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4F` | `0` |          176 |            1 |   7093947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4F` | `0` |          178 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C4M` | `0` |          179 |            2 |   7093947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C4M` | `0` |          180 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C3 ` | `0` |          183 |            1 |   7093947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C3 ` | `0` |          186 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4F` | `0` |          189 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4F` | `0` |          189 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C4M` | `0` |          189 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C3 ` | `0` |          191 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C3 ` | `0` |          191 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C4M` | `0` |          197 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4F` | `0` |          199 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C4M` | `0` |          202 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C4M` | `0` |          206 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C3 ` | `0` |          211 |            6 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C3 ` | `0` |          213 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4F` | `0` |          213 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C3 ` | `0` |          216 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4F` | `0` |          216 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C4M` | `0` |          221 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C4M` | `0` |          227 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4F` | `0` |          231 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C3 ` | `0` |          231 |            3 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C3 ` | `0` |          234 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4F` | `0` |          235 |            2 |   9978125 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C4M` | `0` |          239 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C4M` | `0` |          241 |            2 |  10424369 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C3 ` | `0` |          247 |            2 |  10058851 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4F` | `0` |          248 |            1 |  10324825 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C3 ` | `0` |          248 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4F` | `0` |          248 |            2 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C4M` | `0` |          253 |            0 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C4M` | `0` |          253 |            3 |  10024423 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4F` | `0` |          265 |            1 |  10214366 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C3 ` | `0` |          265 |            2 |  10213799 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C4M` | `0` |          272 |            2 |  10500299 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2X` | `0` |          272 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4F` | `0` |          273 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C3 ` | `0` |          274 |            2 |  10340965 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C3 ` | `0` |          282 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1X` | `0` |          291 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4F` | `0` |          292 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C4M` | `0` |          295 |            2 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C4M` | `0` |          300 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4F` | `0` |          300 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4F` | `0` |          301 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2X` | `0` |          301 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C3 ` | `0` |          309 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C4M` | `0` |          310 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C3 ` | `0` |          310 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C4M` | `0` |          312 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C3 ` | `0` |          320 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4F` | `0` |          323 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1X` | `0` |          323 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C3 ` | `0` |          326 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2X` | `0` |          327 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C4M` | `0` |          332 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1X` | `0` |          347 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4F` | `0` |          358 |            1 |  10971463 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C4M` | `0` |          362 |            2 |  10975998 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C3 ` | `0` |          366 |            3 |  11076171 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4F` | `0` |          366 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4F` | `0` |          372 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C4M` | `0` |          374 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C3 ` | `0` |          374 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2X` | `0` |          375 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C4M` | `0` |          381 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2X` | `0` |          400 |            0 |   7093947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2X` | `0` |          400 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C3 ` | `0` |          401 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1X` | `0` |          402 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2X` | `0` |          413 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2X` | `0` |          416 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4F` | `0` |          417 |            1 |  10382208 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1X` | `0` |          419 |            1 |   7093947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C4M` | `0` |          420 |            2 |  10248054 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4F` | `0` |          428 |            1 |  10467186 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C3 ` | `0` |          430 |            1 |  10211651 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1X` | `0` |          435 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C4M` | `0` |          439 |            2 |  10053527 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1X` | `0` |          440 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C3 ` | `0` |          446 |            1 |  10344753 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2X` | `0` |          446 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1X` | `0` |          447 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4F` | `0` |          450 |            1 |  10345025 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2X` | `0` |          450 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C4M` | `0` |          457 |            2 |  10281565 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C3 ` | `0` |          461 |            1 |  10260457 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1X` | `0` |          466 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2X` | `0` |          468 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2X` | `0` |          478 |            1 |  10091729 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1X` | `0` |          480 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2X` | `0` |          483 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4F` | `0` |          486 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1X` | `0` |          496 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C4M` | `0` |          501 |            3 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C2R` | `0` |          504 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1X` | `0` |          508 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1X` | `0` |          509 |            2 |  10480871 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2X` | `0` |          511 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C2R` | `0` |          512 |            3 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2X` | `0` |          528 |            1 |  10246521 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4F` | `0` |          535 |            1 |  10930202 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q1  C1R` | `0` |          536 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C3 ` | `0` |          536 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C4M` | `0` |          538 |            1 |  11121894 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C3 ` | `0` |          538 |            2 |  10914876 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2X` | `0` |          538 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1X` | `0` |          538 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4F` | `0` |          546 |            3 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4F C1R` | `0` |          549 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4F` | `0` |          551 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2X` | `0` |          554 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C4M` | `0` |          554 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1X` | `0` |          556 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1X` | `0` |          562 |            1 |  10271846 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C3 ` | `0` |          565 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2X` | `0` |          569 |            1 |  10237006 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C4M` | `0` |          572 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C2R` | `0` |          572 |            6 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C3 ` | `0` |          583 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2X` | `0` |          587 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1X` | `0` |          596 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1X` | `0` |          597 |            1 |  10349012 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q4M C1R` | `0` |          600 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2X` | `0` |          607 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1X` | `0` |          608 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2X` | `0` |          621 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1X` | `0` |          638 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2X` | `0` |          641 |            1 |  10382708 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C2R` | `0` |          641 |            1 |   7093947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1X` | `0` |          663 |            8 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1X` | `0` |          666 |            1 |  10325186 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C2R` | `0` |          674 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1X` | `0` |          674 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q3M C1R` | `0` |          684 |            1 |   7093947 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2X` | `0` |          687 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2X` | `0` |          689 |            1 |  10337100 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2X` | `0` |          696 |            1 |  11104615 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4F` | `0` |          700 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C2R` | `0` |          702 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C4M` | `0` |          705 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4F` | `0` |          712 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1X` | `0` |          712 |            1 |  10915810 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C3 ` | `0` |          713 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1X` | `0` |          713 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4M` | `0` |          724 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2X` | `0` |          724 |            1 |   9953288 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C4M` | `0` |          725 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C2R` | `0` |          726 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C4F` | `0` |          726 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1X` | `0` |          730 |            3 |  10326301 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q1  C1R` | `0` |          734 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C2R` | `0` |          738 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4F` | `0` |          742 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C3 ` | `0` |          742 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C2R` | `0` |          747 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C3 ` | `0` |          748 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F4  Q1  C1R` | `0` |          750 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C4M` | `0` |          751 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C2R` | `0` |          758 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4F C1R` | `0` |          759 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4F` | `0` |          761 |            2 |  10427621 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q1  C1R` | `0` |          762 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2X` | `0` |          768 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1X` | `0` |          773 |            1 |  10299131 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4F` | `0` |          777 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C4M` | `0` |          777 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C3 ` | `0` |          777 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1X` | `0` |          789 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C2R` | `0` |          792 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C2R` | `0` |          793 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C2R` | `0` |          794 |            1 |  10339688 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C4M` | `0` |          797 |            1 |  10091680 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2X` | `0` |          797 |            3 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4F` | `0` |          800 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4F C1R` | `0` |          805 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C3 ` | `0` |          810 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q4M C1R` | `0` |          822 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C4M` | `0` |          823 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q1  C1R` | `0` |          825 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C2R` | `0` |          829 |            1 |  10271873 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C3 ` | `0` |          830 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C3 ` | `0` |          839 |            3 |  10207843 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q1  C1R` | `0` |          849 |            2 |  10122345 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C2R` | `0` |          849 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1X` | `0` |          853 |            2 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2X` | `0` |          858 |            1 |  10872565 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C2R` | `0` |          860 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4F C1R` | `0` |          865 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q4M C1R` | `0` |          867 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4F` | `0` |          870 |            1 |  10017491 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C2R` | `0` |          871 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1X` | `0` |          874 |            1 |  10977270 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C4M` | `0` |          884 |            1 |  10492437 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C2R` | `0` |          884 |            1 |  10468204 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4F C1R` | `0` |          893 |            2 |  10178985 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2X` | `0` |          916 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C2R` | `0` |          919 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1X` | `0` |          924 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q4M C1R` | `0` |          935 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q1  C1R` | `0` |          935 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q3M C1R` | `0` |          937 |            2 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4F` | `0` |          945 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C4M` | `0` |          948 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C3 ` | `0` |          949 |            2 |  10278978 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C2R` | `0` |          950 |            7 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q4M C1R` | `0` |          952 |            2 |  10187933 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2X` | `0` |          954 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q3M C1R` | `0` |          962 |            1 |  10576357 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4F` | `0` |          964 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C2R` | `0` |          966 |            2 |  10381197 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C4M` | `0` |          975 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4F C1R` | `0` |          976 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C2R` | `0` |          978 |            5 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1X` | `0` |          979 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C2R` | `0` |          989 |            1 |  11111591 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C2R` | `0` |          996 |            1 |  10192267 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C2R` | `0` |          997 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2X` | `0` |         1006 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2X` | `0` |         1014 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C3 ` | `0` |         1015 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1X` | `0` |         1025 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4F` | `0` |         1025 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q1  C1R` | `0` |         1032 |            2 |  10421763 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C4M` | `0` |         1039 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C3 ` | `0` |         1043 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1X` | `0` |         1044 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q4M C1R` | `0` |         1046 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2X Q1  C1R` | `0` |         1048 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C2R` | `0` |         1051 |            1 |  10446404 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4F C1R` | `0` |         1056 |            1 |  10361293 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2X` | `0` |         1058 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q3M C1R` | `0` |         1067 |            2 |  10848023 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1X` | `0` |         1071 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q3M C1R` | `0` |         1080 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C2R` | `0` |         1081 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1X` | `0` |         1088 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3X Q1  C1R` | `0` |         1091 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C3 ` | `0` |         1092 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4F` | `0` |         1105 |            0 |  10156685 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C4M` | `0` |         1108 |            1 |  10235276 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q4M C1R` | `0` |         1132 |            2 |  10240579 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C2R` | `0` |         1139 |            3 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1X` | `0` |         1143 |            3 |  10278873 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4F` | `0` |         1151 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2X` | `0` |         1151 |            1 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4F` | `0` |         1151 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C4M` | `0` |         1153 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2X` | `0` |         1159 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1X` | `0` |         1159 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C4M` | `0` |         1159 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C3 ` | `0` |         1160 |            3 |  10172681 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C2R` | `0` |         1164 |            1 |  10938373 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2X C1R` | `0` |         1184 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1X` | `0` |         1187 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q3M C1R` | `0` |         1188 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1X` | `0` |         1189 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C3 ` | `0` |         1205 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C3 ` | `0` |         1209 |            2 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2X` | `0` |         1237 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F3R Q1  C1R` | `0` |         1237 |            2 |  10201890 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4F` | `0` |         1239 |            1 |  10192172 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q3M C1R` | `0` |         1241 |            2 |  11339762 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C4M` | `0` |         1250 |            2 |  10282443 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C2R` | `0` |         1285 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1X` | `0` |         1299 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1X` | `0` |         1302 |            1 |  10278702 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2X` | `0` |         1312 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `object` | `F2R Q1  C1R` | `0` |         1316 |            3 |  10699882 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C3 ` | `0` |         1327 |            2 |  10398680 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1X` | `0` |         1329 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C2R` | `0` |         1330 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2X` | `0` |         1338 |            2 |  10285752 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q1  C1R` | `0` |         1350 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1X` | `0` |         1352 |            2 |  10242587 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4F C1R` | `0` |         1395 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C2R` | `0` |         1395 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2X` | `0` |         1399 |            1 |  10072189 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1X` | `0` |         1448 |            2 |  10084795 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C2R` | `0` |         1465 |            2 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q4M C1R` | `0` |         1477 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C2R` | `0` |         1505 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2X C1R` | `0` |         1528 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C2R` | `0` |         1544 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4F` | `0` |         1571 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q3M C1R` | `0` |         1575 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C4M` | `0` |         1586 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2X C1R` | `0` |         1598 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C2R` | `0` |         1617 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C3 ` | `0` |         1636 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2X` | `0` |         1639 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1X` | `0` |         1670 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C2R` | `0` |         1676 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2X` | `0` |         1679 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2X C1R` | `0` |         1681 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1X` | `0` |         1690 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F4  Q2R C1R` | `0` |         1694 |            1 |   6285747 |      9332 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1X` | `0` |         1698 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2X` | `0` |         1714 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C2R` | `0` |         1717 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1X` | `0` |         1728 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C2R` | `0` |         1746 |            1 |  10206541 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2X` | `0` |         1774 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2X C1R` | `0` |         1787 |            1 |  10163807 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1X` | `0` |         1787 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2X C1R` | `0` |         1806 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2X` | `0` |         1842 |            1 |  10371682 |      9332 |      1133 |      1132 |         0 |
| `object` | `F1X Q1  C1R` | `0` |         1890 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C2R` | `0` |         1902 |            1 |  10430959 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2X` | `0` |         1903 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1X` | `0` |         1906 |            2 |  10323005 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1X` | `0` |         1939 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2X C1R` | `0` |         1985 |            2 |  10262848 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1X` | `0` |         2052 |            1 |  10595016 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2X` | `0` |         2057 |            2 |  10209609 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C2R` | `0` |         2098 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C2R` | `0` |         2115 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C2R` | `0` |         2134 |            1 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3X Q2R C1R` | `0` |         2150 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2X Q2R C1R` | `0` |         2178 |            0 |   9768157 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2X C1R` | `0` |         2210 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4F` | `0` |         2294 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C4M` | `0` |         2301 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C2R` | `0` |         2310 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C3 ` | `0` |         2311 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2X` | `0` |         2315 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4F` | `0` |         2321 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1X` | `0` |         2331 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C4M` | `0` |         2337 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C3 ` | `0` |         2341 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4F` | `0` |         2347 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C3 ` | `0` |         2359 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C4M` | `0` |         2361 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5F Q2R C1R` | `0` |         2377 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C2R` | `0` |         2387 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C2R` | `0` |         2411 |            1 |  10152982 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4F` | `0` |         2426 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C4M` | `0` |         2429 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C3 ` | `0` |         2444 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F5M Q2R C1R` | `0` |         2471 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F3R Q2R C1R` | `0` |         2482 |            2 |  10284911 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C2R` | `0` |         2534 |            1 |  10183673 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2X` | `0` |         2597 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1X` | `0` |         2635 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2X` | `0` |         2656 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1X` | `0` |         2673 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F2R Q2R C1R` | `0` |         2673 |            1 |   9874152 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2X` | `0` |         2703 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1X` | `0` |         2730 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2X` | `0` |         2820 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C2R` | `0` |         2832 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1X` | `0` |         2850 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4F` | `0` |         2894 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1X Q2R C1R` | `0` |         2895 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C4M` | `0` |         2900 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C3 ` | `0` |         2929 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C2R` | `0` |         2940 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C2R` | `0` |         2965 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q1  C1R` | `0` |         3002 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4F C1R` | `0` |         3043 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C2R` | `0` |         3048 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q4M C1R` | `0` |         3122 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C2R` | `0` |         3182 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q3M C1R` | `0` |         3235 |            0 |  12757096 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4F` | `0` |         3244 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C4M` | `0` |         3253 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C3 ` | `0` |         3328 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2X` | `0` |         3389 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1X` | `0` |         3425 |            1 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C2R` | `0` |         3790 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2X C1R` | `0` |         3880 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2X` | `0` |         3998 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1X` | `0` |         4014 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `object` | `F1R Q1  C1X` | `0` |         4281 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C2R` | `0` |         4552 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |
| `scalar` | `F1R Q2R C1R` | `0` |         4630 |            0 |  11948896 |      9332 |      1133 |      1132 |         0 |

Contribution of duration per module:

| type   | module   | v   |   mean Δ time |   mean Δ settles |   mean Δ negates |   mean Δ reverts |
|:-------|:---------|:----|--------------:|-----------------:|-----------------:|-----------------:|
| object | F4       | 0   |            +0 |               +0 |               +0 |               +0 |
| object | F4       | 1   |            +0 |               +0 |               +0 |               +0 |
| scalar | F4       | 0   |            +0 |               +0 |               +0 |               +0 |
| scalar | F4       | 1   |            +0 |               +0 |               +0 |               +0 |
| scalar | F5F      | 1   |            +3 |           +79352 |               +0 |               +0 |
| scalar | F3X      | 1   |            +3 |           +71080 |               +0 |               +0 |
| scalar | F2X      | 1   |            +4 |           +71080 |               +0 |               +0 |
| object | F3X      | 1   |            +4 |           +71080 |               +0 |               +0 |
| object | F2X      | 1   |            +5 |           +71080 |               +0 |               +0 |
| scalar | F3R      | 1   |            +5 |           +92570 |               +0 |               +0 |
| scalar | F5M      | 1   |            +5 |           +79352 |               +0 |               +0 |
| object | F3R      | 1   |            +6 |           +91064 |               +0 |               +0 |
| scalar | F2R      | 1   |            +7 |           +93227 |               +0 |               +0 |
| object | F2R      | 1   |            +8 |           +92681 |               +0 |               +0 |
| scalar | F1X      | 1   |           +15 |           +79352 |               +0 |               +0 |
| object | F1X      | 1   |           +16 |           +79352 |               +0 |               +0 |
| scalar | F1R      | 1   |           +64 |           +79352 |               +0 |               +0 |
| object | F1R      | 1   |           +73 |           +79352 |               +0 |               +0 |
| scalar | F3X      | 0   |          +166 |         +3482410 |               +0 |               +0 |
| scalar | F2X      | 0   |          +213 |         +3482410 |               +0 |               +0 |
| scalar | F5F      | 0   |          +244 |         +5663149 |               +0 |               +0 |
| object | F3X      | 0   |          +276 |         +3482410 |               +0 |               +0 |
| object | F2X      | 0   |          +305 |         +3482410 |               +0 |               +0 |
| scalar | F3R      | 0   |          +325 |         +3952238 |               +0 |               +0 |
| scalar | F5M      | 0   |          +373 |         +5663149 |               +0 |               +0 |
| object | F3R      | 0   |          +458 |         +3954634 |               +0 |               +0 |
| scalar | F2R      | 0   |          +487 |         +3977935 |               +0 |               +0 |
| object | F2R      | 0   |          +577 |         +4203545 |               +0 |               +0 |
| scalar | F1X      | 0   |          +784 |         +5663149 |               +0 |               +0 |
| object | F1X      | 0   |         +1062 |         +5663149 |               +0 |               +0 |
| scalar | F1R      | 0   |         +2439 |         +5663149 |               +0 |               +0 |
| object | F1R      | 0   |         +3568 |         +5663149 |               +0 |               +0 |
| scalar | Q1       | 0   |            +0 |               +0 |               +0 |               +0 |
| scalar | Q4F      | 1   |            +0 |             +119 |               +0 |               +0 |
| scalar | Q1       | 1   |            +0 |              +34 |               +0 |               +0 |
| scalar | Q4M      | 1   |            +1 |             -144 |               +0 |               +0 |
| scalar | Q2X      | 1   |            +1 |             +113 |               +0 |               +0 |
| scalar | Q3M      | 1   |            +2 |            +8405 |               +0 |               +0 |
| scalar | Q2R      | 1   |            +5 |              -24 |               +0 |               +0 |
| scalar | Q4F      | 0   |           +31 |            -3715 |               +0 |               +0 |
| scalar | Q4M      | 0   |           +67 |            +4373 |               +0 |               +0 |
| scalar | Q3M      | 0   |          +157 |          +791296 |               +0 |               +0 |
| scalar | Q2X      | 0   |          +632 |            -9257 |               +0 |               +0 |
| scalar | Q2R      | 0   |         +1162 |            -6600 |               +0 |               +0 |
| object | Q1       | 0   |             - |                - |                - |                - |
| object | Q1       | 1   |             - |                - |                - |                - |
| object | C1X      | 0   |            +0 |               +0 |               +0 |               +0 |
| object | C1X      | 1   |            +0 |               +0 |               +0 |               +0 |
| scalar | C3       | 1   |            +0 |             +405 |               +0 |               +0 |
| scalar | C4F      | 0   |            +0 |               +0 |               +0 |               +0 |
| scalar | C4F      | 1   |            +0 |             -226 |               +0 |               +0 |
| scalar | C4M      | 1   |            +0 |              -90 |               +0 |               +0 |
| scalar | C2X      | 1   |            +1 |             -164 |               +0 |               +0 |
| scalar | C1X      | 1   |            +2 |              +68 |               +0 |               +0 |
| scalar | C2R      | 1   |            +6 |             +142 |               +0 |               +0 |
| object | C1R      | 1   |            +7 |             +686 |               +0 |               +0 |
| scalar | C1R      | 1   |            +9 |             -474 |               +0 |               +0 |
| scalar | C4M      | 0   |            +9 |            +6011 |               +0 |               +0 |
| scalar | C3       | 0   |           +27 |            +1340 |               +0 |               +0 |
| object | C1R      | 0   |           +88 |           +57366 |               +0 |               +0 |
| scalar | C2X      | 0   |          +393 |            -4493 |               +0 |               +0 |
| scalar | C1X      | 0   |          +425 |           +14509 |               +0 |               +0 |
| scalar | C2R      | 0   |          +758 |           +13266 |               +0 |               +0 |
| scalar | C1R      | 0   |          +823 |            -2240 |               +0 |               +0 |

### Microarchitecture Exploration

### kernel-0

```
Elapsed Time                         59.99s
Clockticks                  294,732,876,000
Instructions Retired        991,527,320,000
CPI Rate                               0.3%
MUX Reliability                       97.7%

Retiring                              53.8%

Front-End Bound                        8.1%
  Front-End Latency                    1.4%
  Front-End Bandwidth                  6.7%

Bad Speculation                        2.5%
  Branch Mispredict                    1.3%

Back-End Bound                        35.7%
  Memory Bound                        16.9%
    L1 Bound                           5.2%
    L2 Bound                           1.1%
    L3 Bound                           3.9%
    DRAM Bound                         9.2%
    Store Bound                        1.5%
  Core Bound                          18.8%
    Divider                            0.0%
    Serializing Operations             3.5%
    Port Utilization                  19.6%

```

### kernel-1

```
Elapsed Time                         60.00s
Clockticks                  296,867,710,000
Instructions Retired        893,946,888,000
CPI Rate                               0.3%
MUX Reliability                       98.7%

Retiring                              39.4%

Front-End Bound                       11.8%
  Front-End Latency                    6.4%
  Front-End Bandwidth                  5.4%

Bad Speculation                       18.8%
  Branch Mispredict                   17.3%

Back-End Bound                        29.9%
  Memory Bound                        14.5%
    L1 Bound                           6.0%
    L2 Bound                           1.4%
    L3 Bound                           1.2%
    DRAM Bound                         9.4%
    Store Bound                        2.3%
  Core Bound                          15.4%
    Divider                            0.0%
    Serializing Operations             3.0%
    Port Utilization                  18.1%

```

### gecode

```
Elapsed Time                         60.00s
Clockticks                  299,624,476,000
Instructions Retired        246,973,390,000
CPI Rate                               1.2%
MUX Reliability                       99.0%

Retiring                              13.2%

Front-End Bound                        5.0%
  Front-End Latency                    2.3%
  Front-End Bandwidth                  2.7%

Bad Speculation                        1.6%
  Branch Mispredict                    0.3%

Back-End Bound                        80.3%
  Memory Bound                        65.8%
    L1 Bound                          30.4%
    L2 Bound                          14.3%
    L3 Bound                          15.5%
    DRAM Bound                         4.7%
    Store Bound                        2.0%
  Core Bound                          14.5%
    Divider                            0.1%
    Serializing Operations             2.8%
    Port Utilization                  12.0%

```

### chuffed

```
Elapsed Time                         60.00s
Clockticks                  296,050,114,000
Instructions Retired        881,983,432,000
CPI Rate                               0.3%
MUX Reliability                       99.9%

Retiring                              49.2%

Front-End Bound                       26.1%
  Front-End Latency                    9.8%
  Front-End Bandwidth                 16.2%

Bad Speculation                        1.6%
  Branch Mispredict                    1.8%

Back-End Bound                        23.2%
  Memory Bound                        10.7%
    L1 Bound                          11.5%
    L2 Bound                           0.3%
    L3 Bound                           0.7%
    DRAM Bound                         2.7%
    Store Bound                        1.9%
  Core Bound                          12.5%
    Divider                            0.3%
    Serializing Operations             6.1%
    Port Utilization                  25.6%

```

### cp-sat

```
Elapsed Time                         59.99s
Clockticks                  295,291,916,000
Instructions Retired        980,405,918,000
CPI Rate                               0.3%
MUX Reliability                       98.1%

Retiring                              54.5%

Front-End Bound                       15.3%
  Front-End Latency                    5.7%
  Front-End Bandwidth                  9.7%

Bad Speculation                        2.9%
  Branch Mispredict                    1.7%

Back-End Bound                        27.3%
  Memory Bound                        17.4%
    L1 Bound                           5.6%
    L2 Bound                           1.7%
    L3 Bound                           1.7%
    DRAM Bound                        11.6%
    Store Bound                        1.0%
  Core Bound                          10.0%
    Divider                            0.4%
    Serializing Operations             2.8%
    Port Utilization                  19.4%

```

