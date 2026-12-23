# ioyard docs

User guides, SQL recipes, and worked examples for ioyard CLI tools.

Tool repositories stay lean for agents and carry `--help`, machine-readable schemas, `example-input`, and concise technical specs. Human walkthroughs and cookbook examples live here.

## abwise

- [Inputs and formats](abwise/inputs.md): CSV, XLSX, JSON, `--columns`, metric models, and `[tool.abwise]` config.
- [Warehouse SQL recipes](abwise/sql.md): ANSI SQL templates for aggregated CSV and CUPED JSON exports.
- [Duration and power guide](abwise/duration.md): sample-size planning, whole-week schedules, MDE, and bounds.

For CLI flags, run `abwise <command> --help`. For JSON contracts, run `abwise schema --all`. For method formulas, stability rules, and validation benchmarks, see the [ioyard/abwise](https://github.com/ioyard/abwise) repository.
