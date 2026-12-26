# OR-Tools guide samples in GAMSPy

GAMSPy translations of the Python samples behind the guides of
[Google OR-Tools](https://github.com/google/or-tools): linear and integer
programming, CP-SAT, assignment, network flows, knapsack and vehicle routing,
the models in `examples/python` and the contributed models in
`examples/contrib`. Constraints such as all-different, circuit,
no-overlap and cumulative are written as mixed integer models.

Translated from `google/or-tools` at commit
`017b6e219a35be26bc8ae6ce5b23218e8f606549`. This is an independent adaptation,
not affiliated with Google or the OR-Tools authors. The contributed models were
taken from release v9.15 (`551ad10d94835c99e5e1e684500d3db398c0e345`), because the
scripts at the first commit use an interface that no release has yet. The numbers
and operators in the two versions were compared: the models are the same, apart from
the size of `magic_sequence_sat.py`.

## Usage

```sh
uv sync
uv run gamspy install solver scip --use-uv
uv run python models/routing/vrp.py   # run one model
uv run pytest -n auto                 # compare every model with its reference value
```

CPLEX and CONOPT come with GAMSPy; the second command adds SCIP. Some models exceed the size limits of the
free license and need a full or academic GAMSPy license.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares
them with `oracle/expected.json`, which is written by

```sh
uv run --group oracle python oracle/run_reference.py <checkout of google/or-tools>
```

The references of `models/contrib` are in `oracle/expected_contrib_*.json` and are
written by `oracle/contrib_a.py` to `contrib_d.py`, which need a checkout of
OR-Tools at tag v9.15.

- executed: the upstream script was run and proved the value optimal. The script
  only changes time limits, the number of workers and, where the note in
  `expected.json` says so, the size of the instance.
- derived: the value was computed outside GAMSPy and outside the sample. The
  routing library is a heuristic, so the value that a routing sample finds is
  only an upper bound. The optimum is proven with an exact CP-SAT model of the
  same problem (`oracle/exact_routing.py`) or by dynamic programming
  (`oracle/subset_routing.py`). The exact model is also checked with the routes of
  the sample: it must give them the same cost. The notes in `expected.json` list
  the value found by the heuristic. `weighted_latency` and `knapsack_2d` are derived
  too, because CP-SAT does not prove their optimum.

Where a model has several optimal solutions, only the objective is compared.
Variants of one problem for different solvers (`_mip`, `_mb`, `_sat`) share one
model; the table lists all upstream files that it covers.

Some instances are smaller than upstream, in the reference and in the model,
because the full instance could not be proven optimal in a short time: the three
pickup and delivery models, the two models with breaks, `cvrp_reload`, both prize
collecting models, `no_wait_baking`, `shift_scheduling`,
`single_machine_scheduling`, `golomb`, `spillover` and `qubo`. Their docstrings or
the notes in `expected.json` give the size.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [algorithms/knapsack](models/algorithms/knapsack.py) | Knapsack with 50 items (knapsack.py). | `ortools/algorithms/samples/knapsack.py` | executed |
| [algorithms/simple_knapsack_program](models/algorithms/simple_knapsack_program.py) | Knapsack where the value of an item equals its weight (simple_knapsack_program.py). | `ortools/algorithms/samples/simple_knapsack_program.py` | executed |
| [contrib/3_jugs_mip](models/contrib/3_jugs_mip.py) | Shortest path between the states of the 8, 5 and 3 litre jugs (3_jugs_mip.py). | `examples/contrib/3_jugs_mip.py (v9.15)` | executed |
| [contrib/3_jugs_regular](models/contrib/3_jugs_regular.py) | Shortest sequence of pours for the 8, 5 and 3 litre jugs, written as an automaton (3_jugs_regular.py). | `examples/contrib/3_jugs_regular.py (v9.15)` | executed |
| [contrib/a_round_of_golf](models/contrib/a_round_of_golf.py) | Match first names, last names, jobs and golf scores of four men (a_round_of_golf.py). | `examples/contrib/a_round_of_golf.py (v9.15)` | executed |
| [contrib/all_interval](models/contrib/all_interval.py) | Orderings of 1..12 whose neighbours have 11 different distances (all_interval.py). | `examples/contrib/all_interval.py (v9.15)` | executed |
| [contrib/alldifferent_except_0](models/contrib/alldifferent_except_0.py) | Seven numbers in 0..6 that are all different except for exactly two zeros (alldifferent_except_0.py). | `examples/contrib/alldifferent_except_0.py (v9.15)` | executed |
| [contrib/alphametic](models/contrib/alphametic.py) | All solutions of several word sums with one digit per letter (alphametic.py). | `examples/contrib/alphametic.py (v9.15)` | executed |
| [contrib/assignment](models/contrib/assignment.py) | Assign four tasks to five machines at the least cost; one machine stays idle (assignment.py). | `examples/contrib/assignment.py (v9.15)` | executed |
| [contrib/assignment6_mip](models/contrib/assignment6_mip.py) | Assignment of eight tasks to eight agents, the example `assign` of GLPK (assignment6_mip.py). | `examples/contrib/assignment6_mip.py (v9.15)` | executed |
| [contrib/bacp](models/contrib/bacp.py) | Balanced academic curriculum: spread 66 courses over 12 periods with the least maximum load (bacp.py). | `examples/contrib/bacp.py (v9.15)` | executed |
| [contrib/blending](models/contrib/blending.py) | Blend metals, raw materials, scrap and ingots into an alloy at least cost (blending.py). | `examples/contrib/blending.py (v9.15)` | executed |
| [contrib/broken_weights](models/contrib/broken_weights.py) | Break a 40 kg stone into four pieces that weigh every load from 1 to 40 kg on a scale (broken_weights.py). | `examples/contrib/broken_weights.py (v9.15)` | executed |
| [contrib/bus_schedule](models/contrib/bus_schedule.py) | Fewest buses for six four-hour slots of a day, and all schedules with that number (bus_schedule.py). | `examples/contrib/bus_schedule.py (v9.15)` | executed |
| [contrib/car](models/contrib/car.py) | All sequences of ten cars that respect the capacities of the five option stations (car.py). | `examples/contrib/car.py (v9.15)` | executed |
| [contrib/circuit](models/contrib/circuit.py) | All circuits through five nodes (circuit.py). | `examples/contrib/circuit.py (v9.15)` | executed |
| [contrib/coins3](models/contrib/coins3.py) | Fewest coins that can pay every amount from 1 to 99 cents (coins3.py). | `examples/contrib/coins3.py (v9.15)` | executed |
| [contrib/coins_grid](models/contrib/coins_grid.py) | Place c coins in every row and column of a grid, close to the diagonal (coins_grid.py, coins_grid_mip.py). | `examples/contrib/coins_grid.py, examples/contrib/coins_grid_mip.py (v9.15)` | executed |
| [contrib/coloring_ip](models/contrib/coloring_ip.py) | Color the graph myciel3 with as few colors as possible (coloring_ip.py). | `examples/contrib/coloring_ip.py (v9.15)` | executed |
| [contrib/combinatorial_auction2](models/contrib/combinatorial_auction2.py) | Combinatorial auction: accept bids on bundles of items for the largest revenue (combinatorial_auction2.py). | `examples/contrib/combinatorial_auction2.py (v9.15)` | executed |
| [contrib/contiguity_regular](models/contrib/contiguity_regular.py) | All 0/1 sequences of length 7 whose ones are contiguous (contiguity_regular.py). | `examples/contrib/contiguity_regular.py (v9.15)` | executed |
| [contrib/costas_array](models/contrib/costas_array.py) | All Costas arrays of order 6 (costas_array.py). | `examples/contrib/costas_array.py (v9.15)` | executed |
| [contrib/covering_opl](models/contrib/covering_opl.py) | Hire the cheapest crew that is qualified for every task of building a house (covering_opl.py). | `examples/contrib/covering_opl.py (v9.15)` | executed |
| [contrib/crew](models/contrib/crew.py) | Staff ten flights from twenty flight attendants who differ in gender and languages (crew.py). | `examples/contrib/crew.py (v9.15)` | executed |
| [contrib/crossword2](models/contrib/crossword2.py) | Fill eight slots of a crossword with different words from a list of 15 (crossword2.py). | `examples/contrib/crossword2.py (v9.15)` | executed |
| [contrib/crypta](models/contrib/crypta.py) | Three linked additions of numbers written with the letters A to J (crypta.py). | `examples/contrib/crypta.py (v9.15)` | executed |
| [contrib/crypto](models/contrib/crypto.py) | Give the letters A to Z the values 1 to 26 such that 20 words have given sums (crypto.py). | `examples/contrib/crypto.py (v9.15)` | executed |
| [contrib/curious_set_of_integers](models/contrib/curious_set_of_integers.py) | Extend {1, 3, 8, 120} by a fifth integer such that every product plus one is a square (curious_set_of_integers.py). | `examples/contrib/curious_set_of_integers.py (v9.15)` | executed |
| [contrib/debruijn_binary](models/contrib/debruijn_binary.py) | Sequences of the eight 3-bit numbers in which neighbours overlap in two bits (debruijn_binary.py). | `examples/contrib/debruijn_binary.py (v9.15)` | executed |
| [contrib/diet1](models/contrib/diet1.py) | Choose whole servings of four foods that meet four nutrient requirements (diet1.py, diet1_b.py, diet1_mip.py). | `examples/contrib/diet1.py, examples/contrib/diet1_b.py, examples/contrib/diet1_mip.py (v9.15)` | executed |
| [contrib/discrete_tomography](models/contrib/discrete_tomography.py) | Recover a black and white picture from its row and column sums (discrete_tomography.py). | `examples/contrib/discrete_tomography.py (v9.15)` | executed |
| [contrib/divisible_by_9_through_1](models/contrib/divisible_by_9_through_1.py) | Nine-digit number whose first k digits are divisible by k (divisible_by_9_through_1.py). | `examples/contrib/divisible_by_9_through_1.py (v9.15)` | executed |
| [contrib/dudeney](models/contrib/dudeney.py) | Numbers with up to six digits that are the cube of the sum of their digits (dudeney.py). | `examples/contrib/dudeney.py (v9.15)` | executed |
| [contrib/einav_puzzle](models/contrib/einav_puzzle.py) | Flip the signs of rows and columns of a table: all sums nonnegative, least total (einav_puzzle.py, einav_puzzle2.py). | `examples/contrib/einav_puzzle.py, examples/contrib/einav_puzzle2.py (v9.15)` | executed |
| [contrib/eq10](models/contrib/eq10.py) | Ten linear equations in seven integers between 0 and 10 (eq10.py). | `examples/contrib/eq10.py (v9.15)` | executed |
| [contrib/eq20](models/contrib/eq20.py) | Twenty linear equations in seven integers between 0 and 10 (eq20.py). | `examples/contrib/eq20.py (v9.15)` | executed |
| [contrib/fill_a_pix](models/contrib/fill_a_pix.py) | Fill-a-Pix: each clue is the number of black cells in the 3x3 square around it (fill_a_pix.py). | `examples/contrib/fill_a_pix.py (v9.15)` | executed |
| [contrib/furniture_moving](models/contrib/furniture_moving.py) | Fewest people needed to move four pieces of furniture within 160 minutes (furniture_moving.py). | `examples/contrib/furniture_moving.py (v9.15)` | executed |
| [contrib/futoshiki](models/contrib/futoshiki.py) | Futoshiki: two latin squares with inequalities between neighbouring cells (futoshiki.py). | `examples/contrib/futoshiki.py (v9.15)` | executed |
| [contrib/game_theory_taha](models/contrib/game_theory_taha.py) | Optimal mixed strategies of a two-person zero-sum game (game_theory_taha.py). | `examples/contrib/game_theory_taha.py (v9.15)` | executed |
| [contrib/grocery](models/contrib/grocery.py) | Four prices whose sum and product are both 7.11 (grocery.py). | `examples/contrib/grocery.py (v9.15)` | executed |
| [contrib/just_forgotten](models/contrib/just_forgotten.py) | Account number with the digits 0 to 9, four of them at the right place in each of four tries (just_forgotten.py). | `examples/contrib/just_forgotten.py (v9.15)` | executed |
| [contrib/kakuro](models/contrib/kakuro.py) | Kakuro: runs of different digits with given sums (kakuro.py). | `examples/contrib/kakuro.py (v9.15)` | executed |
| [contrib/kenken2](models/contrib/kenken2.py) | KenKen: latin square of order 6 with arithmetic cages (kenken2.py). | `examples/contrib/kenken2.py (v9.15)` | executed |
| [contrib/killer_sudoku](models/contrib/killer_sudoku.py) | Killer sudoku: latin square of order 9 with cages of different digits and given sums (killer_sudoku.py). | `examples/contrib/killer_sudoku.py (v9.15)` | executed |
| [contrib/knapsack_cp](models/contrib/knapsack_cp.py) | Knapsack with eleven items (knapsack_cp.py). | `examples/contrib/knapsack_cp.py (v9.15)` | executed |
| [contrib/knapsack_mip](models/contrib/knapsack_mip.py) | Integer knapsack with twelve items and seven resources (knapsack_mip.py). | `examples/contrib/knapsack_mip.py (v9.15)` | executed |
| [contrib/labeled_dice](models/contrib/labeled_dice.py) | Put 24 letters on four dice such that 13 words can be shown with one letter per die (labeled_dice.py). | `examples/contrib/labeled_dice.py (v9.15)` | executed |
| [contrib/langford](models/contrib/langford.py) | Langford sequences: between the two copies of the number i are i other numbers, i = 1..8 (langford.py). | `examples/contrib/langford.py (v9.15)` | executed |
| [contrib/least_diff](models/contrib/least_diff.py) | Smallest positive difference ABCDE - FGHIJ with ten different digits (least_diff.py). | `examples/contrib/least_diff.py (v9.15)` | executed |
| [contrib/least_square](models/contrib/least_square.py) | Fit a nondecreasing polynomial of degree four to measurements (least_square.py). | `examples/contrib/least_square.py (v9.15)` | executed |
| [contrib/lectures](models/contrib/lectures.py) | Fewest hours for six lectures when seven pairs must not clash, a graph colouring problem (lectures.py). | `examples/contrib/lectures.py (v9.15)` | executed |
| [contrib/magic_square](models/contrib/magic_square.py) | Magic squares: one of order 4 and all eight of order 3 (magic_square.py, magic_square_mip.py). | `examples/contrib/magic_square.py, examples/contrib/magic_square_mip.py (v9.15)` | executed |
| [contrib/magic_square_and_cards](models/contrib/magic_square_and_cards.py) | Magic square of nine playing cards with the largest sum, at most four cards per rank (magic_square_and_cards.py). | `examples/contrib/magic_square_and_cards.py (v9.15)` | executed |
| [contrib/map](models/contrib/map.py) | Color a map of six countries with four colors and enumerate all solutions (map.py). | `examples/contrib/map.py (v9.15)` | executed |
| [contrib/marathon2](models/contrib/marathon2.py) | Reconstruct the arrival order of six marathon runners from seven statements (marathon2.py). | `examples/contrib/marathon2.py (v9.15)` | executed |
| [contrib/max_flow_winston1](models/contrib/max_flow_winston1.py) | Maximum flow through a pipeline network with a return arc from the sink to the source (max_flow_winston1.py). | `examples/contrib/max_flow_winston1.py (v9.15)` | executed |
| [contrib/minesweeper](models/contrib/minesweeper.py) | Minesweeper: find the mines from the number of mines around each open cell (minesweeper.py). | `examples/contrib/minesweeper.py (v9.15)` | executed |
| [contrib/mr_smith](models/contrib/mr_smith.py) | Which members of the Smith family come to visit under five logical conditions (mr_smith.py). | `examples/contrib/mr_smith.py (v9.15)` | executed |
| [contrib/nonogram_regular](models/contrib/nonogram_regular.py) | Nonogram: colour a grid so that the blocks in every row and column have the given lengths (nonogram_regular.py, | `examples/contrib/nonogram_regular.py (v9.15), examples/contrib/nonogram_table.py (v9.15), examples/contrib/nonogram_table2.py (v9.15), examples/contrib/nonogram_default_search.py (v9.15)` | executed |
| [contrib/nontransitive_dice](models/contrib/nontransitive_dice.py) | Three dice of which each one beats the next more often than it loses (nontransitive_dice.py). | `examples/contrib/nontransitive_dice.py (v9.15)` | executed |
| [contrib/nurse_rostering](models/contrib/nurse_rostering.py) | Two-week roster of seven nurses whose shift sequences are words of an automaton (nurse_rostering.py). | `examples/contrib/nurse_rostering.py (v9.15)` | executed |
| [contrib/nurses_cp](models/contrib/nurses_cp.py) | Count the weekly schedules of four nurses on three shifts (nurses_cp.py). | `examples/contrib/nurses_cp.py (v9.15)` | executed |
| [contrib/olympic](models/contrib/olympic.py) | Arrange 1..10 in a triangle in which numbers are the differences of the two numbers below them (olympic.py). | `examples/contrib/olympic.py (v9.15)` | executed |
| [contrib/organize_day](models/contrib/organize_day.py) | All ways to place four errands between 9 and 17 o'clock without overlap (organize_day.py). | `examples/contrib/organize_day.py (v9.15)` | executed |
| [contrib/p_median](models/contrib/p_median.py) | P-median problem: open two warehouses and serve every customer from one of them (p_median.py). | `examples/contrib/p_median.py (v9.15)` | executed |
| [contrib/pandigital_numbers](models/contrib/pandigital_numbers.py) | Products a * b = c that contain each digit 1 to 9 exactly once (pandigital_numbers.py). | `examples/contrib/pandigital_numbers.py (v9.15)` | executed |
| [contrib/permutation_flow_shop](models/contrib/permutation_flow_shop.py) | Shortest makespan of ten jobs that pass five machines in the same order (permutation_flow_shop.py). | `examples/contrib/permutation_flow_shop.py (v9.15)` | executed |
| [contrib/photo_problem](models/contrib/photo_problem.py) | Line up seven people so that most wishes to stand next to somebody are met (photo_problem.py). | `examples/contrib/photo_problem.py (v9.15)` | executed |
| [contrib/place_number_puzzle](models/contrib/place_number_puzzle.py) | Place 1..8 on a graph such that adjacent nodes have no consecutive numbers (place_number_puzzle.py). | `examples/contrib/place_number_puzzle.py (v9.15)` | executed |
| [contrib/post_office_problem2](models/contrib/post_office_problem2.py) | Weekly post office shifts of five days in a row at least cost (post_office_problem2.py). | `examples/contrib/post_office_problem2.py (v9.15)` | executed |
| [contrib/production](models/contrib/production.py) | Make pasta inside or buy it outside to meet demand at least cost, with reduced costs (production.py). | `examples/contrib/production.py (v9.15)` | executed |
| [contrib/project_scheduling_sat](models/contrib/project_scheduling_sat.py) | Start four projects as early as possible with limited staff in three roles (project_scheduling_sat.py). | `examples/contrib/project_scheduling_sat.py (v9.15)` | executed |
| [contrib/quasigroup_completion](models/contrib/quasigroup_completion.py) | Complete a partly filled latin square of order 5 (quasigroup_completion.py). | `examples/contrib/quasigroup_completion.py (v9.15)` | executed |
| [contrib/regular](models/contrib/regular.py) | All 0/1 sequences of length 10 with blocks of 3, 2 and 1 ones (regular.py, regular_table.py, regular_table2.py). | `examples/contrib/regular.py (v9.15), examples/contrib/regular_table.py (v9.15), examples/contrib/regular_table2.py (v9.15)` | executed |
| [contrib/rogo2](models/contrib/rogo2.py) | Rogo: closed walk of 12 steps on a grid that collects the most points (rogo2.py). | `examples/contrib/rogo2.py (v9.15)` | executed |
| [contrib/rostering_with_travel](models/contrib/rostering_with_travel.py) | Give six jobs with time windows to three workers of different cost (rostering_with_travel.py). | `examples/contrib/rostering_with_travel.py (v9.15)` | executed |
| [contrib/safe_cracking](models/contrib/safe_cracking.py) | Code of nine different digits C1..C9 with sum, product and order conditions (safe_cracking.py). | `examples/contrib/safe_cracking.py (v9.15)` | executed |
| [contrib/scheduling_speakers](models/contrib/scheduling_speakers.py) | All ways to give six speakers one slot each in which they are available (scheduling_speakers.py). | `examples/contrib/scheduling_speakers.py (v9.15)` | executed |
| [contrib/scheduling_with_transitions_sat](models/contrib/scheduling_with_transitions_sat.py) | Order ten jobs on two machines with setup time and cost between job types (scheduling_with_transitions_sat.py). | `examples/contrib/scheduling_with_transitions_sat.py (v9.15)` | executed |
| [contrib/school_scheduling_sat](models/contrib/school_scheduling_sat.py) | Weekly timetable of six classes, three subjects and four teachers (school_scheduling_sat.py). | `examples/contrib/school_scheduling_sat.py (v9.15)` | executed |
| [contrib/secret_santa](models/contrib/secret_santa.py) | Draw a secret santa for twelve persons so that nobody gets a member of the own family (secret_santa.py). | `examples/contrib/secret_santa.py (v9.15)` | executed |
| [contrib/secret_santa2](models/contrib/secret_santa2.py) | Secret santa with a history: maximize the years since the same person was drawn last (secret_santa2.py). | `examples/contrib/secret_santa2.py (v9.15)` | executed |
| [contrib/send_more_money_any_base](models/contrib/send_more_money_any_base.py) | All solutions of SEND + MORE = MONEY in the number bases 8 to 16 (send_more_money_any_base.py). | `examples/contrib/send_more_money_any_base.py (v9.15)` | executed |
| [contrib/send_most_money](models/contrib/send_most_money.py) | Largest MONEY with SEND + MOST = MONEY, and all solutions with that value (send_most_money.py). | `examples/contrib/send_most_money.py (v9.15)` | executed |
| [contrib/seseman](models/contrib/seseman.py) | Seseman convent: positive numbers on the border of a 3x3 grid, each side with sum 9 (seseman.py, seseman_b.py). | `examples/contrib/seseman.py (v9.15), examples/contrib/seseman_b.py (v9.15)` | executed |
| [contrib/set_covering](models/contrib/set_covering.py) | Place as few fire stations as possible so that every city is within 15 minutes of one (set_covering.py). | `examples/contrib/set_covering.py (v9.15)` | executed |
| [contrib/set_covering2](models/contrib/set_covering2.py) | Put as few telephones as possible on street corners so that every street has one (set_covering2.py). | `examples/contrib/set_covering2.py (v9.15)` | executed |
| [contrib/set_covering3](models/contrib/set_covering3.py) | Smallest committee of senators with a member of every group (set_covering3.py). | `examples/contrib/set_covering3.py (v9.15)` | executed |
| [contrib/set_covering4](models/contrib/set_covering4.py) | Cheapest alternatives that contain every object exactly once, or at least once (set_covering4.py). | `examples/contrib/set_covering4.py (v9.15)` | executed |
| [contrib/set_covering_deployment](models/contrib/set_covering_deployment.py) | Station as few armies as possible to secure the regions of the Roman Empire (set_covering_deployment.py). | `examples/contrib/set_covering_deployment.py (v9.15)` | executed |
| [contrib/set_covering_skiena](models/contrib/set_covering_skiena.py) | Fewest of seven given sets whose union is {1, ..., 12} (set_covering_skiena.py). | `examples/contrib/set_covering_skiena.py (v9.15)` | executed |
| [contrib/set_partition](models/contrib/set_partition.py) | Split 1..16 into two sets with equal size, sum and sum of squares, all solutions (set_partition.py). | `examples/contrib/set_partition.py (v9.15)` | executed |
| [contrib/sicherman_dice](models/contrib/sicherman_dice.py) | Pairs of dice whose sums are distributed like those of two ordinary dice (sicherman_dice.py). | `examples/contrib/sicherman_dice.py (v9.15)` | executed |
| [contrib/ski_assignment](models/contrib/ski_assignment.py) | Give five skiers one of six pairs of skis with the least total difference in height (ski_assignment.py). | `examples/contrib/ski_assignment.py (v9.15)` | executed |
| [contrib/slitherlink](models/contrib/slitherlink.py) | Slitherlink: a closed loop along the grid lines, each clue counts the loop edges around its cell (slitherlink.py). | `examples/contrib/slitherlink.py (v9.15)` | executed |
| [contrib/sports_schedule_sat](models/contrib/sports_schedule_sat.py) | Home and away schedule of a league with the fewest breaks (sports_schedule_sat.py). | `examples/contrib/sports_schedule_sat.py (v9.15)` | executed |
| [contrib/stable_marriage](models/contrib/stable_marriage.py) | All stable matchings of four stable marriage problems (stable_marriage.py, stable_marriage_sat.py). | `examples/contrib/stable_marriage.py (v9.15), examples/contrib/stable_marriage_sat.py (v9.15)` | executed |
| [contrib/steel](models/contrib/steel.py) | Cut 111 coloured orders from steel slabs with the least loss (steel.py, steel_lns.py). | `examples/contrib/steel.py (v9.15), examples/contrib/steel_lns.py (v9.15)` | executed |
| [contrib/stigler_contrib](models/contrib/stigler_contrib.py) | The Stigler diet with prices and yearly quantities (stigler_contrib.py). | `examples/contrib/stigler_contrib.py (v9.15)` | executed |
| [contrib/strimko2](models/contrib/strimko2.py) | Strimko: a latin square in which every stream also contains each value once (strimko2.py). | `examples/contrib/strimko2.py (v9.15)` | executed |
| [contrib/subset_sum](models/contrib/subset_sum.py) | Which bags of coins make up a loss of 100 coins, all solutions (subset_sum.py). | `examples/contrib/subset_sum.py (v9.15)` | executed |
| [contrib/survo_puzzle](models/contrib/survo_puzzle.py) | Survo puzzle: fill a 3x4 table with the numbers 1 to 12 for given row and column sums (survo_puzzle.py). | `examples/contrib/survo_puzzle.py (v9.15)` | executed |
| [contrib/to_num](models/contrib/to_num.py) | Link four different digits 0..3 with the number that they form (toNum.py). | `examples/contrib/toNum.py (v9.15)` | executed |
| [contrib/traffic_lights](models/contrib/traffic_lights.py) | Consistent states of the vehicle and pedestrian lights of a four way junction (traffic_lights.py). | `examples/contrib/traffic_lights.py (v9.15)` | executed |
| [contrib/volsay](models/contrib/volsay.py) | Volsay production planning: two gases, two resources (volsay.py, volsay2.py). | `examples/contrib/volsay.py, examples/contrib/volsay2.py (v9.15)` | executed |
| [contrib/volsay3](models/contrib/volsay3.py) | Volsay production planning: two gases, three components (volsay3.py). | `examples/contrib/volsay3.py (v9.15)` | executed |
| [contrib/wedding_optimal_chart](models/contrib/wedding_optimal_chart.py) | Seat 17 wedding guests at five tables so that connected guests share a table (wedding_optimal_chart.py). | `examples/contrib/wedding_optimal_chart.py (v9.15)` | executed |
| [contrib/who_killed_agatha](models/contrib/who_killed_agatha.py) | Who killed Agatha: a logic puzzle about hating and being richer (who_killed_agatha.py). | `examples/contrib/who_killed_agatha.py (v9.15)` | executed |
| [contrib/word_square](models/contrib/word_square.py) | Word square of order 4: the words in the rows can also be read in the columns (word_square.py). | `examples/contrib/word_square.py (v9.15)` | executed |
| [contrib/xkcd](models/contrib/xkcd.py) | Orders of appetizers that cost exactly 15.05, from the xkcd comic about NP-complete problems (xkcd.py). | `examples/contrib/xkcd.py (v9.15)` | executed |
| [contrib/young_tableaux](models/contrib/young_tableaux.py) | All standard Young tableaux of size 5 with their partitions (young_tableaux.py). | `examples/contrib/young_tableaux.py (v9.15)` | executed |
| [examples/appointments](models/examples/appointments.py) | Plan installers' days so that the appointment types are near their ideal ratios (appointments.py). | `examples/python/appointments.py` | executed |
| [examples/arc_flow_cutting_stock](models/examples/arc_flow_cutting_stock.py) | Cutting stock with five stock lengths as a flow over partial cut lengths (arc_flow_cutting_stock_sat.py). | `examples/python/arc_flow_cutting_stock_sat.py` | executed |
| [examples/assignment_with_constraints](models/examples/assignment_with_constraints.py) | Assign tasks of different sizes to workers, with allowed pairs per group (assignment_with_constraints_sat.py). | `examples/python/assignment_with_constraints_sat.py` | executed |
| [examples/balance_group](models/examples/balance_group.py) | Split 100 coloured items into ten groups with nearly equal sums (balance_group_sat.py). | `examples/python/balance_group_sat.py` | executed |
| [examples/bus_driver_scheduling](models/examples/bus_driver_scheduling.py) | Assign bus shifts to drivers: fewest drivers, then least idle time (bus_driver_scheduling_sat.py). | `examples/python/bus_driver_scheduling_sat.py` | executed |
| [examples/car_sequencing_optimization](models/examples/car_sequencing_optimization.py) | Shortest car sequence that respects the capacities of the option stations (car_sequencing_optimization_sat.py). | `examples/python/car_sequencing_optimization_sat.py` | executed |
| [examples/chemical_balance](models/examples/chemical_balance.py) | Blend five fertilizers to get as close as possible to seven nutrient limits (chemical_balance_sat.py). | `examples/python/chemical_balance_sat.py` | executed |
| [examples/clustering](models/examples/clustering.py) | Cluster 40 cities into four groups of ten with minimal total distance inside the groups (clustering_sat.py). | `examples/python/clustering_sat.py` | executed |
| [examples/cover_rectangle](models/examples/cover_rectangle.py) | Tile a 60 x 50 rectangle with as few squares as possible (cover_rectangle_sat.py). | `examples/python/cover_rectangle_sat.py` | executed |
| [examples/cryptarithm](models/examples/cryptarithm.py) | Solve SEND + MORE = MONEY with one digit per letter and no leading zeros (cryptarithm_sat.py). | `examples/python/cryptarithm_sat.py` | executed |
| [examples/flexible_job_shop](models/examples/flexible_job_shop.py) | Job shop where every task can run on each of three machines (flexible_job_shop_sat.py). | `examples/python/flexible_job_shop_sat.py` | executed |
| [examples/gate_scheduling](models/examples/gate_scheduling.py) | Two parallel machines with a limit on the total width of the running jobs (gate_scheduling_sat.py). | `examples/python/gate_scheduling_sat.py` | executed |
| [examples/golomb](models/examples/golomb.py) | Golomb ruler: seven marks with pairwise different distances and minimal length (golomb_sat.py, golomb8.py). | `examples/python/golomb_sat.py, examples/python/golomb8.py` | executed |
| [examples/hidato](models/examples/hidato.py) | Six Hidato puzzles: consecutive numbers are in adjacent cells (hidato_sat.py). | `examples/python/hidato_sat.py` | executed |
| [examples/horse_jumping_show](models/examples/horse_jumping_show.py) | Schedule the competitions of a horse show in three arenas on three days (horse_jumping_show.py). | `examples/python/horse_jumping_show.py` | executed |
| [examples/integer_programming](models/examples/integer_programming.py) | Two-variable integer program (integer_programming.py). | `examples/python/integer_programming.py` | executed |
| [examples/jobshop_ft06](models/examples/jobshop_ft06.py) | The job shop instance ft06 with six jobs and six machines (jobshop_ft06_sat.py). | `examples/python/jobshop_ft06_sat.py` | executed |
| [examples/jobshop_ft06_distance](models/examples/jobshop_ft06_distance.py) | Job shop ft06 with a minimum time between consecutive jobs on a machine (jobshop_ft06_distance_sat.py). | `examples/python/jobshop_ft06_distance_sat.py` | executed |
| [examples/knapsack_2d](models/examples/knapsack_2d.py) | Pack rectangles that can be rotated into a 30 x 20 bin for maximum value (knapsack_2d_sat.py). | `examples/python/knapsack_2d_sat.py` | derived |
| [examples/line_balancing](models/examples/line_balancing.py) | Simple assembly line balancing: fewest stations for a given cycle time (line_balancing_sat.py). | `examples/python/line_balancing_sat.py` | executed |
| [examples/linear_programming](models/examples/linear_programming.py) | Three-variable production LP with dual values and activities (linear_programming.py). | `examples/python/linear_programming.py` | executed |
| [examples/magic_sequence_distribute](models/examples/magic_sequence_distribute.py) | Sequence in which the number i occurs exactly s_i times (magic_sequence_distribute.py). | `examples/python/magic_sequence_distribute.py` | executed |
| [examples/maximize_combinations](models/examples/maximize_combinations.py) | Choose three of four cards so that as many combinations as possible are complete (maximize_combinations_sat.py). | `examples/python/maximize_combinations_sat.py` | executed |
| [examples/maze_escape](models/examples/maze_escape.py) | Walk through all blocks of a 4 x 4 x 4 maze and collect the boxes in order (maze_escape_sat.py). | `examples/python/maze_escape_sat.py` | executed |
| [examples/memory_layout](models/examples/memory_layout.py) | Memory blocks with fixed lifetimes that do not all fit, and how many do (memory_layout_and_infeasibility_sat.py). | `examples/python/memory_layout_and_infeasibility_sat.py` | executed |
| [examples/music_playlist](models/examples/music_playlist.py) | Playlist of about one hour with cheap genre changes (music_playlist_sat.py). | `examples/python/music_playlist_sat.py` | executed |
| [examples/no_wait_baking](models/examples/no_wait_baking.py) | No-wait scheduling of batches in a bakery with minimal tardiness (no_wait_baking_scheduling_sat.py). | `examples/python/no_wait_baking_scheduling_sat.py` | executed |
| [examples/pell_equation](models/examples/pell_equation.py) | Integer solutions of Pell's equation x^2 - c y^2 = 1 (pell_equation_sat.py). | `examples/python/pell_equation_sat.py` | executed |
| [examples/pentominoes](models/examples/pentominoes.py) | Cover a 5 x 12 rectangle with the twelve pentominoes (pentominoes_sat.py). | `examples/python/pentominoes_sat.py` | executed |
| [examples/qubo](models/examples/qubo.py) | Quadratic unconstrained binary optimization (qubo_sat.py). | `examples/python/qubo_sat.py` | executed |
| [examples/rcpsp](models/examples/rcpsp.py) | Resource-constrained project scheduling of the PSPLIB instance j301_1 (rcpsp_sat.py). | `examples/python/rcpsp_sat.py` | executed |
| [examples/shift_scheduling](models/examples/shift_scheduling.py) | Shift roster with hard and soft rules on sequences and weekly totals (shift_scheduling_sat.py). | `examples/python/shift_scheduling_sat.py` | executed |
| [examples/single_machine_scheduling](models/examples/single_machine_scheduling.py) | Setup times, release and due dates on one machine (single_machine_scheduling_with_setup_release_due_dates_sat.py). | `examples/python/single_machine_scheduling_with_setup_release_due_dates_sat.py` | executed |
| [examples/spillover](models/examples/spillover.py) | Buy machines of several types to run virtual machines (spillover_sat.py). | `examples/python/spillover_sat.py` | executed |
| [examples/spread_robots](models/examples/spread_robots.py) | Place eight robots in a square room with the largest minimal distance (spread_robots_sat.py). | `examples/python/spread_robots_sat.py` | executed |
| [examples/steel_mill_slab](models/examples/steel_mill_slab.py) | Cut coloured orders from steel slabs with the least loss (steel_mill_slab_sat.py). | `examples/python/steel_mill_slab_sat.py` | executed |
| [examples/sudoku](models/examples/sudoku.py) | Sudoku (sudoku_sat.py). | `examples/python/sudoku_sat.py` | executed |
| [examples/task_allocation](models/examples/task_allocation.py) | Assign 50 tasks to as few time slots as possible, at most three tasks per slot (task_allocation_sat.py). | `examples/python/task_allocation_sat.py` | executed |
| [examples/tasks_and_workers_assignment](models/examples/tasks_and_workers_assignment.py) | Split workers and tasks into two groups with a low cost per worker (tasks_and_workers_assignment_sat.py). | `examples/python/tasks_and_workers_assignment_sat.py` | executed |
| [examples/test_scheduling](models/examples/test_scheduling.py) | Schedule tests under the power limits of two supplies (test_scheduling_sat.py). | `examples/python/test_scheduling_sat.py` | executed |
| [examples/tree_ensemble_optimization](models/examples/tree_ensemble_optimization.py) | Minimize the prediction of a small gradient-boosted tree ensemble (tree_ensemble_optimization_sat.py). | `examples/python/tree_ensemble_optimization_sat.py` | executed |
| [examples/vendor_scheduling](models/examples/vendor_scheduling.py) | All ways to give nine vendors a day schedule so that the hourly traffic is covered (vendor_scheduling_sat.py). | `examples/python/vendor_scheduling_sat.py` | executed |
| [examples/wedding_optimal_chart](models/examples/wedding_optimal_chart.py) | Seat wedding guests so that connected guests share a table (wedding_optimal_chart_sat.py). | `examples/python/wedding_optimal_chart_sat.py` | executed |
| [examples/weighted_latency](models/examples/weighted_latency.py) | Visit 12 points so that the profit-weighted arrival time is minimal (weighted_latency_problem_sat.py). | `examples/python/weighted_latency_problem_sat.py` | derived |
| [examples/zebra](models/examples/zebra.py) | The zebra puzzle: five houses, who drinks water and who owns the zebra (zebra_sat.py). | `examples/python/zebra_sat.py` | executed |
| [graph/assignment_linear_sum_assignment](models/graph/assignment_linear_sum_assignment.py) | Linear sum assignment solved as an LP (assignment_linear_sum_assignment.py). | `ortools/graph/samples/assignment_linear_sum_assignment.py` | executed |
| [graph/assignment_min_flow](models/graph/assignment_min_flow.py) | Assignment of 4 tasks to 4 workers as a minimum cost flow (assignment_min_flow.py). | `ortools/graph/samples/assignment_min_flow.py` | executed |
| [graph/balance_min_flow](models/graph/balance_min_flow.py) | Assignment with two tasks per team as a minimum cost flow (balance_min_flow.py). | `ortools/graph/samples/balance_min_flow.py` | executed |
| [graph/pyflow_example](models/graph/pyflow_example.py) | A maximum flow and an assignment as minimum cost flow (pyflow_example.py). | `examples/python/pyflow_example.py, examples/python/linear_assignment_api.py` | executed |
| [graph/simple_max_flow_program](models/graph/simple_max_flow_program.py) | Maximum flow, example 6.4-2 of Taha's book, with a minimum cut (simple_max_flow_program.py). | `ortools/graph/samples/simple_max_flow_program.py` | executed |
| [graph/simple_min_cost_flow_program](models/graph/simple_min_cost_flow_program.py) | Minimum cost flow, figure 8.1 of Bradley, Hax and Magnanti (simple_min_cost_flow_program.py). | `ortools/graph/samples/simple_min_cost_flow_program.py` | executed |
| [linear_solver/assignment](models/linear_solver/assignment.py) | Assignment of 4 tasks to 5 workers (assignment_mip.py, assignment_mb.py, assignment_sat.py). | `ortools/linear_solver/samples/assignment_mip.py, ortools/linear_solver/samples/assignment_mb.py, ortools/sat/samples/assignment_sat.py` | executed |
| [linear_solver/assignment_groups](models/linear_solver/assignment_groups.py) | Assignment where only certain pairs of workers may be used (assignment_groups_mip.py, assignment_groups_sat.py). | `ortools/linear_solver/samples/assignment_groups_mip.py, ortools/sat/samples/assignment_groups_sat.py` | executed |
| [linear_solver/assignment_task_sizes](models/linear_solver/assignment_task_sizes.py) | Assignment with a limit on the task size per worker (assignment_task_sizes_mip.py, assignment_task_sizes_sat.py). | `ortools/linear_solver/samples/assignment_task_sizes_mip.py, ortools/sat/samples/assignment_task_sizes_sat.py` | executed |
| [linear_solver/assignment_teams](models/linear_solver/assignment_teams.py) | Assignment with at most two tasks per team of workers (assignment_teams_mip.py, assignment_teams_sat.py). | `ortools/linear_solver/samples/assignment_teams_mip.py, ortools/sat/samples/assignment_teams_sat.py` | executed |
| [linear_solver/basic_example](models/linear_solver/basic_example.py) | Two-variable LP, the first example of the guide (basic_example.py). | `ortools/linear_solver/samples/basic_example.py` | executed |
| [linear_solver/bin_packing](models/linear_solver/bin_packing.py) | Bin packing with identical bins (bin_packing_mb.py, bin_packing_mip.py, bin_packing_sat.py). | `ortools/linear_solver/samples/bin_packing_mb.py, ortools/linear_solver/samples/bin_packing_mip.py, ortools/sat/samples/bin_packing_sat.py` | executed |
| [linear_solver/integer_programming_example](models/linear_solver/integer_programming_example.py) | Small integer program with three constraints (integer_programming_example.py, sat/samples/cp_sat_example.py). | `ortools/linear_solver/samples/integer_programming_example.py, ortools/sat/samples/cp_sat_example.py` | executed |
| [linear_solver/linear_programming_example](models/linear_solver/linear_programming_example.py) | Small LP with two variables and three constraints (linear_programming_example.py). | `ortools/linear_solver/samples/linear_programming_example.py` | executed |
| [linear_solver/mip_var_array](models/linear_solver/mip_var_array.py) | Integer program written over index sets (mip_var_array.py). | `ortools/linear_solver/samples/mip_var_array.py` | executed |
| [linear_solver/multiple_knapsack](models/linear_solver/multiple_knapsack.py) | Pack items of maximum value into five bins (multiple_knapsack_mip.py, multiple_knapsack_sat.py). | `ortools/linear_solver/samples/multiple_knapsack_mip.py, ortools/sat/samples/multiple_knapsack_sat.py` | executed |
| [linear_solver/simple_lp_program](models/linear_solver/simple_lp_program.py) | Small LP with dual values (simple_lp_program.py, simple_lp_program_mb.py). | `ortools/linear_solver/samples/simple_lp_program.py, ortools/linear_solver/samples/simple_lp_program_mb.py` | executed |
| [linear_solver/simple_mip_program](models/linear_solver/simple_mip_program.py) | Small MIP and a modified copy of it (simple_mip_program.py, simple_mip_program_mb.py, clone_model_mb.py). | `ortools/linear_solver/samples/simple_mip_program.py, ortools/linear_solver/samples/simple_mip_program_mb.py, ortools/linear_solver/samples/clone_model_mb.py` | executed |
| [linear_solver/stigler_diet](models/linear_solver/stigler_diet.py) | The Stigler diet problem (stigler_diet.py). | `ortools/linear_solver/samples/stigler_diet.py` | executed |
| [routing/cvrp_reload](models/routing/cvrp_reload.py) | Capacitated vehicle routing with time windows and reloading at the depot (cvrp_reload.py). | `ortools/routing/samples/cvrp_reload.py` | derived |
| [routing/cvrptw](models/routing/cvrptw.py) | Capacitated vehicle routing with time windows, minimizing the distance (cvrptw.py). | `ortools/routing/samples/cvrptw.py` | derived |
| [routing/cvrptw_break](models/routing/cvrptw_break.py) | Capacitated vehicle routing with time windows and a short break per vehicle (cvrptw_break.py). | `ortools/routing/samples/cvrptw_break.py` | derived |
| [routing/prize_collecting_tsp](models/routing/prize_collecting_tsp.py) | Round trip of limited length with a prize for each visited city (prize_collecting_tsp_sat.py). | `examples/python/prize_collecting_tsp_sat.py, examples/python/prize_collecting_tsp.py` | executed |
| [routing/prize_collecting_vrp](models/routing/prize_collecting_vrp.py) | Vehicle routing with limited route length and a prize for each visited city (prize_collecting_vrp_sat.py). | `examples/python/prize_collecting_vrp_sat.py, examples/python/prize_collecting_vrp.py` | executed |
| [routing/simple_routing_program](models/routing/simple_routing_program.py) | The first routing example: one vehicle, five locations on a line (simple_routing_program.py). | `ortools/routing/samples/simple_routing_program.py` | derived |
| [routing/tsp](models/routing/tsp.py) | Travelling salesman on a city grid with 17 locations (tsp.py, tsp_distance_matrix.py). | `ortools/routing/samples/tsp.py, ortools/routing/samples/tsp_distance_matrix.py` | derived |
| [routing/tsp_circuit_board](models/routing/tsp_circuit_board.py) | Shortest path of a drill over 280 holes of a circuit board (tsp_circuit_board.py). | `ortools/routing/samples/tsp_circuit_board.py` | derived |
| [routing/tsp_cities](models/routing/tsp_cities.py) | Travelling salesman through 13 cities in the USA (tsp_cities.py). | `ortools/routing/samples/tsp_cities.py` | derived |
| [routing/tsp_sat](models/routing/tsp_sat.py) | Shortest round trip through 40 cities (tsp_sat.py). | `examples/python/tsp_sat.py` | executed |
| [routing/vrp](models/routing/vrp.py) | Vehicle routing with four vehicles and no other constraint (vrp.py). | `ortools/routing/samples/vrp.py` | derived |
| [routing/vrp_breaks](models/routing/vrp_breaks.py) | Vehicle routing where each vehicle takes a break of 10 minutes between minute 50 and 60 (vrp_breaks.py). | `ortools/routing/samples/vrp_breaks.py` | derived |
| [routing/vrp_breaks_from_start](models/routing/vrp_breaks_from_start.py) | Breaks relative to the start of each route, with a fixed start time per vehicle (vrp_breaks_from_start.py). | `ortools/routing/samples/vrp_breaks_from_start.py` | derived |
| [routing/vrp_capacity](models/routing/vrp_capacity.py) | Capacitated vehicle routing (vrp_capacity.py). | `ortools/routing/samples/vrp_capacity.py` | derived |
| [routing/vrp_drop_nodes](models/routing/vrp_drop_nodes.py) | Capacitated vehicle routing where customers can be dropped for a penalty (vrp_drop_nodes.py). | `ortools/routing/samples/vrp_drop_nodes.py` | derived |
| [routing/vrp_global_span](models/routing/vrp_global_span.py) | Vehicle routing that also minimizes the longest route (vrp_global_span.py, vrp_initial_routes.py, | `ortools/routing/samples/vrp_global_span.py, ortools/routing/samples/vrp_initial_routes.py, ortools/routing/samples/vrp_solution_callback.py` | derived |
| [routing/vrp_items_to_deliver](models/routing/vrp_items_to_deliver.py) | Collect enough items from optional suppliers and deliver them (vrp_items_to_deliver.py). | `ortools/routing/samples/vrp_items_to_deliver.py` | derived |
| [routing/vrp_node_max](models/routing/vrp_node_max.py) | Pay for the largest node value on each route (vrp_node_max.py). | `ortools/routing/samples/vrp_node_max.py` | derived |
| [routing/vrp_pickup_delivery](models/routing/vrp_pickup_delivery.py) | Pickup and delivery: both stops of a request are on one route, in order (vrp_pickup_delivery.py). | `ortools/routing/samples/vrp_pickup_delivery.py` | derived |
| [routing/vrp_pickup_delivery_fifo](models/routing/vrp_pickup_delivery_fifo.py) | Pickup and delivery where goods are delivered in the order of their pickup (vrp_pickup_delivery_fifo.py). | `ortools/routing/samples/vrp_pickup_delivery_fifo.py` | derived |
| [routing/vrp_pickup_delivery_lifo](models/routing/vrp_pickup_delivery_lifo.py) | Pickup and delivery where the goods loaded last are delivered first (vrp_pickup_delivery_lifo.py). | `ortools/routing/samples/vrp_pickup_delivery_lifo.py` | derived |
| [routing/vrp_resources](models/routing/vrp_resources.py) | Vehicle routing with time windows and two loading docks at the depot (vrp_resources.py). | `ortools/routing/samples/vrp_resources.py` | derived |
| [routing/vrp_starts_ends](models/routing/vrp_starts_ends.py) | Vehicle routing with a different start node for each vehicle (vrp_starts_ends.py). | `ortools/routing/samples/vrp_starts_ends.py` | derived |
| [routing/vrp_time_windows](models/routing/vrp_time_windows.py) | Vehicle routing with time windows, minimizing the travel time (vrp_time_windows.py, vrptw_store_solution_data.py). | `ortools/routing/samples/vrp_time_windows.py, ortools/routing/samples/vrptw_store_solution_data.py` | derived |
| [routing/vrp_time_windows_per_vehicles](models/routing/vrp_time_windows_per_vehicles.py) | Each vehicle works in its own time window of two hours (vrp_time_windows_per_vehicles.py). | `ortools/routing/samples/vrp_time_windows_per_vehicles.py` | derived |
| [routing/vrp_tokens](models/routing/vrp_tokens.py) | Customers 1 to 5 may only be visited after the vehicle has spent all its tokens (vrp_tokens.py). | `ortools/routing/samples/vrp_tokens.py` | derived |
| [routing/vrp_with_time_limit](models/routing/vrp_with_time_limit.py) | Nineteen customers at distance 1 from each other, five vehicles (vrp_with_time_limit.py). | `ortools/routing/samples/vrp_with_time_limit.py` | derived |
| [sat/all_different_except_zero_sample_sat](models/sat/all_different_except_zero_sample_sat.py) | All variables that are not zero take different values (all_different_except_zero_sample_sat.py). | `ortools/sat/samples/all_different_except_zero_sample_sat.py` | executed |
| [sat/assumptions_sample_sat](models/sat/assumptions_sample_sat.py) | Find a minimal set of conflicting assumptions (assumptions_sample_sat.py). | `ortools/sat/samples/assumptions_sample_sat.py` | executed |
| [sat/binpacking_problem_sat](models/sat/binpacking_problem_sat.py) | Pack items while leaving slack in as many bins as possible (binpacking_problem_sat.py). | `ortools/sat/samples/binpacking_problem_sat.py` | executed |
| [sat/bool_and_int_var_product_sample_sat](models/sat/bool_and_int_var_product_sample_sat.py) | Product p = b x of a binary and an integer variable (bool_and_int_var_product_sample_sat.py). | `ortools/sat/samples/bool_and_int_var_product_sample_sat.py` | executed |
| [sat/boolean_constraints](models/sat/boolean_constraints.py) | Linear forms of Boolean constraints (boolean_product_sample_sat.py, bool_or_sample_sat.py, reified_sample_sat.py). | `ortools/sat/samples/boolean_product_sample_sat.py, ortools/sat/samples/bool_or_sample_sat.py, ortools/sat/samples/reified_sample_sat.py` | executed |
| [sat/channeling_sample_sat](models/sat/channeling_sample_sat.py) | Link two integer variables through an intermediate binary (channeling_sample_sat.py). | `ortools/sat/samples/channeling_sample_sat.py` | executed |
| [sat/clone_model_sample_sat](models/sat/clone_model_sample_sat.py) | Maximize x + 2 y + 3 z with x != y, then add x + y <= 1 to a copy of the model (clone_model_sample_sat.py). | `ortools/sat/samples/clone_model_sample_sat.py, ortools/sat/samples/solution_hinting_sample_sat.py, ortools/sat/samples/solve_and_print_intermediate_solutions_sample_sat.py` | executed |
| [sat/cp_is_fun_sat](models/sat/cp_is_fun_sat.py) | Cryptarithm CP + IS + FUN = TRUE, all 72 solutions (cp_is_fun_sat.py, constraint_solver/samples/cp_is_fun_cp.py). | `ortools/sat/samples/cp_is_fun_sat.py, ortools/constraint_solver/samples/cp_is_fun_cp.py` | executed |
| [sat/cumulative_variable_profile_sample_sat](models/sat/cumulative_variable_profile_sample_sat.py) | Select and schedule tasks within a minimum and maximum load profile (cumulative_variable_profile_sample_sat.py). | `ortools/sat/samples/cumulative_variable_profile_sample_sat.py` | executed |
| [sat/earliness_tardiness_cost_sample_sat](models/sat/earliness_tardiness_cost_sample_sat.py) | Convex piecewise linear earliness and tardiness cost (earliness_tardiness_cost_sample_sat.py). | `ortools/sat/samples/earliness_tardiness_cost_sample_sat.py` | executed |
| [sat/index_first_boolvar_true_sample_sat](models/sat/index_first_boolvar_true_sample_sat.py) | Index of the first binary variable that is true (index_first_boolvar_true_sample_sat.py). | `ortools/sat/samples/index_first_boolvar_true_sample_sat.py` | executed |
| [sat/minimal_jobshop_sat](models/sat/minimal_jobshop_sat.py) | Job shop with three jobs and three machines, with and without maintenance (minimal_shop_sat.py). | `ortools/sat/samples/minimal_jobshop_sat.py, examples/python/jobshop_with_maintenance_sat.py` | executed |
| [sat/no_overlap_sample_sat](models/sat/no_overlap_sample_sat.py) | Three tasks on one machine that is closed at weekends (no_overlap_sample_sat.py). | `ortools/sat/samples/no_overlap_sample_sat.py` | executed |
| [sat/non_linear_sat](models/sat/non_linear_sat.py) | Rectangle of maximum area for a given perimeter (non_linear_sat.py). | `ortools/sat/samples/non_linear_sat.py` | executed |
| [sat/nqueens_sat](models/sat/nqueens_sat.py) | All solutions of the 8-queens problem (nqueens_sat.py, examples/python/nqueens_sat.py, nqueens_cp.py). | `ortools/sat/samples/nqueens_sat.py, ortools/constraint_solver/samples/nqueens_cp.py, examples/python/nqueens_sat.py` | executed |
| [sat/nurses_sat](models/sat/nurses_sat.py) | Nurse schedule for three days: the first five feasible solutions (nurses_sat.py). | `ortools/sat/samples/nurses_sat.py` | executed |
| [sat/overlapping_intervals_sample_sat](models/sat/overlapping_intervals_sample_sat.py) | Detect whether two intervals overlap (overlapping_intervals_sample_sat.py). | `ortools/sat/samples/overlapping_intervals_sample_sat.py` | executed |
| [sat/rabbits_and_pheasants_sat](models/sat/rabbits_and_pheasants_sat.py) | 20 heads and 56 legs: how many rabbits and pheasants? (rabbits_and_pheasants_sat.py) | `ortools/sat/samples/rabbits_and_pheasants_sat.py` | executed |
| [sat/ranking_circuit_sample_sat](models/sat/ranking_circuit_sample_sat.py) | Rank optional tasks on one machine with successor arcs (ranking_circuit_sample_sat.py). | `ortools/sat/samples/ranking_circuit_sample_sat.py` | executed |
| [sat/ranking_sample_sat](models/sat/ranking_sample_sat.py) | Rank optional tasks on one machine with precedence binaries (ranking_sample_sat.py). | `ortools/sat/samples/ranking_sample_sat.py` | executed |
| [sat/schedule_requests_sat](models/sat/schedule_requests_sat.py) | Weekly nurse schedule that fulfils as many shift requests as possible (schedule_requests_sat.py). | `ortools/sat/samples/schedule_requests_sat.py` | executed |
| [sat/scheduling_with_calendar_sample_sat](models/sat/scheduling_with_calendar_sample_sat.py) | Task that takes one hour longer if it spans the lunch break (scheduling_with_calendar_sample_sat.py). | `ortools/sat/samples/scheduling_with_calendar_sample_sat.py` | executed |
| [sat/search_for_all_solutions_sample_sat](models/sat/search_for_all_solutions_sample_sat.py) | All solutions of x != y with x, y, z in 0..2 (search_for_all_solutions_sample_sat.py). | `ortools/sat/samples/search_for_all_solutions_sample_sat.py, ortools/constraint_solver/samples/simple_cp_program.py` | executed |
| [sat/sequences_in_no_overlap_sample_sat](models/sat/sequences_in_no_overlap_sample_sat.py) | Length and duration limits on runs of tasks of the same type (sequences_in_no_overlap_sample_sat.py). | `ortools/sat/samples/sequences_in_no_overlap_sample_sat.py` | executed |
| [sat/soft_constraints_sat](models/sat/soft_constraints_sat.py) | An infeasible cycle x > y > z > x and three ways to soften it (soft_constraints_sat.py). | `ortools/sat/samples/soft_constraints_sat.py` | executed |
| [sat/step_function_sample_sat](models/sat/step_function_sample_sat.py) | Step function defined piecewise on integer intervals (step_function_sample_sat.py). | `ortools/sat/samples/step_function_sample_sat.py` | executed |
| [sat/transitions_in_no_overlap_sample_sat](models/sat/transitions_in_no_overlap_sample_sat.py) | Sequence-dependent delays and transition penalties on one machine (transitions_in_no_overlap_sample_sat.py). | `ortools/sat/samples/transitions_in_no_overlap_sample_sat.py` | executed |

## Contributed models

The 132 Python scripts of `examples/contrib`, most of them by Håkan Kjellerstrand, are covered by the models in
`models/contrib`. Scripts with the same model and data share one file. Most scripts look for feasible solutions of a
puzzle. The tests then compare all solutions, or, where there are too many, their number or the quantities that every
solution shares; in that case the model checks its own solution against the rules. The notes in the reference files say
which.

Covered by a model in another folder:

- `hidato.py`: `examples/hidato`
- `magic_sequence_sat.py`: `examples/magic_sequence_distribute`
- `max_flow_taha.py`: `graph/simple_max_flow_program`
- `nqueens.py`, `nqueens2.py`, `nqueens3.py`: `sat/nqueens_sat`
- `vendor_scheduling.py`: `examples/vendor_scheduling`

Instances that differ from the default run of the script:

- `nontransitive_dice`: the variant that minimizes the largest number (arguments `3 6 1`), because the default run
  lists too many solutions to compare.
- `magic_square`: one square of order 4 (upstream stops after 101) and all eight of order 3.
- `sports_schedule_sat`: the default arguments are infeasible, which the model proves too. The number of breaks is
  compared for 6 teams, 10 days and 3 matches per day.
- `alphametic` and `send_more_money_any_base` also solve the other test problems and the bases 8 to 16.

Options to read another instance from a file are left out.

Errors in the original scripts that the translation showed:

- `diet1.py`, `diet1_b.py`: the cost is not linked to the servings, so the scripts print cost 0. The cheapest diet
  costs 90. Both forms are solved.
- `post_office_problem2.py`: the staffing constraint of a day leaves out the wrong two shifts. The script finds 15800,
  with the correction it is 15300. Both forms are solved.
- `car.py`: the capacity windows are one slot too short, so 7671 sequences are accepted instead of 6. Both are counted.
- `debruijn_binary.py`: two loops end one step early, so 288 solutions are found instead of 16. Both are counted.
- `killer_sudoku.py`: only four of the nine blocks are constrained. The solution is unique anyway.
- `crossword2.py`: the word printed next to a slot is not the one that was chosen for it.
- `least_square.py`: the objective is the sum of the residuals, not of their squares. The model keeps this.
- `p_median.py`: the variable `open` has the domain {0, 1, 2}. The optimum is not affected.
- `rostering_with_travel.py`: nothing makes the travel intervals present, so travel has no influence.
- `sports_schedule_sat.py`: the default is 9 matches per day, but 10 teams can play only 5.
- `bacp.py`: the limits on the credits per period are read but not used.

`contrib/divisible_by_9_through_1` can make CPLEX 22.2.0.1 return fractional values for integer variables with the
status "optimal". The model therefore sets solver options and checks its result.

## Not translated

- `examples/contrib/pyls_api.py`: shows local search operators written in Python. The model behind it is trivial (optimum 0).
- `examples/contrib`: the C# and Java files, most of which are versions of the Python scripts.
- `examples/notebook`: notebook versions of the same samples.
- Samples of the packages MathOpt, PDLP and set cover, which are not part of the
  guides covered here.
- `sat/samples`: `interval_sample_sat.py`, `optional_interval_sample_sat.py`,
  `interval_relations_sample_sat.py` and `literal_sample_sat.py` only create
  variables. `simple_sat_program.py`, `solve_with_time_limit_sample_sat.py` and
  `stop_after_n_solutions_sample_sat.py` show the interface on the model of
  `sat/search_for_all_solutions_sample_sat` or a part of it.
- `routing/samples/vrp_nodes_indices.py` prints an index table and solves nothing.
- `examples/python/bus_driver_scheduling_flow_sat.py`: a second formulation of
  `examples/bus_driver_scheduling`.

## License

Apache 2.0, as the original; see [LICENSE](LICENSE) and [NOTICE](NOTICE). The
models were rewritten for GAMSPy; data and problem statements come from OR-Tools.

The word list of `contrib/word_square` and the PSPLIB instance of `examples/rcpsp` (R. Kolisch and A. Sprecher, 1996) are
not part of this repository, because OR-Tools does not state their origin or terms. The models download them from the
OR-Tools repository to `data/cache` on first use.
