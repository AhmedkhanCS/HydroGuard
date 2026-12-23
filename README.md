# HydroGuard

Leak-free splits and data quality gate.

`hydroguard.splits.split_by_scenario(rows)` assigns complete scenarios to
train, validation, and test groups, keeping readings from the same scenario
together. The seeded assignment is reproducible. Rows must include a non-empty
`scenario_id`, and the quality gate requires at least three distinct scenarios
and enough scenarios to populate every requested split. The default split
ratios are 70%, 15%, and 15%; callers can override the scenario field, ratios,
seed, and minimum scenario count.
