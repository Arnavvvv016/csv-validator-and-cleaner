# CSV Validator and Cleaner

A Python CLI utility for validating and cleaning inventory CSV files.

## Features

- Validates CSV headers and records.
- Separates accepted and rejected records.
- Normalizes accepted quantity values.
- Generates a cleaned CSV file.
- Produces a validation report with rejection reasons.

## Testing

Run the automated test suite:

```bash
python -m unittest discover -v
```
## Contribution Guidelines

- Follow the existing project structure.
- Write tests for new functionality.
- Ensure all tests pass before submitting changes.


## Usage

### Running the program

```bash
python main.py inventory.csv
```

### Input requirements

- Supply a CSV file as a command-line argument.
- The file extension must be `.csv` (case-insensitive).
- The file must contain all required inventory columns.
- Columns can appear in any order, provided the headers are valid.

### Generated outputs

The program generates the following files:

- **`cleaned.csv`** — Contains accepted records.
- **`validation_report.txt`** — Contains validation counts and rejection reasons.

**Note:** Both output files are generated in the current working directory, not necessarily alongside the input CSV. They are overwritten when the program completes successfully.