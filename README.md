# CSV Validator and Cleaner

A Python CLI utility for validating and cleaning inventory CSV files.

## Features

- Validates CSV headers, record structure, field values.
- Separates accepted and rejected records.
- Normalizes accepted quantity values.
- Generates a cleaned CSV file.
- Produces a validation report with rejection reasons.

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


## Project Structure

```text
CSV Validator/
│
├── main.py                # Main application
├── test_main.py           # Unit tests
├── test_integration.py    # Integration tests
├── input.csv              # Sample input CSV
├── concepts.txt           # Concepts learned during development
├── README.md              # Project documentation
└── .gitignore             # Unnecessary generated files and Python cache files
```

## Requirements

- Python 3
- No third-party packages or external dependencies are required.

The application uses Python's standard library for CSV processing, command-line argument parsing, file handling, and automated testing.

## Testing

The project uses Python's built-in `unittest` framework for automated testing.

To run the complete test suite, execute the following command from the project directory:

```bash
python -m unittest discover -v
```

The test suite includes:

- **Unit tests:** Verify individual functions, including record validation and command-line argument parsing.
- **Integration tests:** Verify the complete application workflow, including CSV processing, output generation, and error handling.

## Contribution Guidelines

Contributions and improvements are welcome.

- Follow the existing project structure and coding conventions.
- Keep changes focused and avoid unnecessary complexity.
- Write or update tests when introducing or modifying functionality.
- Run the complete test suite before submitting changes.
- Provide a clear description of the changes made and their purpose.