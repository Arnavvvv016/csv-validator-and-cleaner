# Learning Log — CSV Validator and Cleaner

## 1. Project Overview

This project was undertaken to gain practical experience in Python software development and understand the engineering workflow involved in building a small, organized application.

The project involved developing a command-line utility that reads an inventory CSV file, validates its headers and records, separates accepted and rejected records, and generates a cleaned CSV file along with a validation report.

Beyond implementing the required functionality, the project provided practical experience with:

- Breaking requirements into manageable implementation tasks.
- Designing functions with clearly separated responsibilities.
- Handling CSV data and file-related errors.
- Writing automated tests using Python's built-in `unittest` framework.
- Debugging and verifying application behavior.
- Managing source code and project history using Git and GitHub.
- Documenting a Python project for other developers.

## 2. Requirements and Input Contract

Before implementation, the project requirements were translated into a more precise input contract. This established which CSV files, headers, and record values the application would accept or reject.

### Header validation

The input CSV must contain four required columns:

- `product_id`
- `name`
- `quantity`
- `price`

The header rules established were:

- Columns may appear in any order.
- Missing, duplicate, and unexpected headers must be rejected.
- Header names must match exactly, including capitalization and surrounding whitespace.
- The cleaned output must always use the canonical column order: `product_id, name, quantity, price`.

### Quantity validation

Quantity must represent a non-negative integer.

The accepted representations include an optional leading plus sign and leading zeros. Surrounding whitespace is trimmed, and accepted values are normalized to standard integer notation.

For example, `+005` is accepted and normalized to `5`, whereas `-1`, `2.5`, and `abc` are rejected.

### Price validation

Price must use non-negative decimal notation with at most two decimal places.

Scientific notation is not accepted. Surrounding whitespace is trimmed, but the original textual representation of an accepted price is preserved.

For example, `12`, `12.5`, and `12.50` are accepted, whereas `-1.00`, `15.999`, and `1e2` are rejected.

### Record and error-handling rules

The application must:

- Reject records containing missing or blank required fields.
- Reject malformed rows that do not contain exactly four fields.
- Report all identifiable validation errors for a rejected record.
- Continue processing subsequent records after a record-level validation failure.
- Preserve the original order of records.
- Number records by their position among data records, starting at 1 after the header.

A record containing any validation or structural error is rejected as a whole.

### Output behavior

The application maintains separate collections of accepted and rejected records.

Accepted records are written to `cleaned.csv`, using normalized quantity values and canonical column order. Rejected records and their corresponding reasons are documented in `validation_report.txt`.

Both output files are overwritten after a successful run. Existing output files are preserved when an input-file or header-level failure occurs.

A valid CSV containing only its headers is also accepted, producing a header-only cleaned CSV and a report with zero accepted and zero rejected records.

### Key takeaway

Formalizing the input contract helped turn broad requirements into specific behavior that could be implemented and tested independently. It also reduced ambiguity when handling edge cases and designing validation logic.

## 3. Program Design and Architecture

Before implementing the application, the overall workflow was divided into smaller responsibilities. The objective was to keep the program understandable, maintainable, and appropriately simple for its scope.

### Functional decomposition

The application was organized around the following functions:

- **`validate_headers()`** — Checks the input CSV headers against the required schema and establishes a mapping between column names and their positions in the input.
- **`validate_records()`** — Validates an individual data row, applies the required quantity normalization, and returns the processed record along with any validation errors.
- **`process_records()`** — Iterates through the input records, assigns record numbers, invokes record validation, and separates accepted and rejected records.
- **`main()`** — Coordinates the overall application workflow, including input handling, header validation, record processing, and output generation.

### Header mapping and column order

One important design consideration was that input columns could appear in any order.

Instead of assuming fixed column positions, the program constructs a mapping between header names and their positions in the input CSV.

This allows records to be validated using the correct fields regardless of the original column order. Accepted records are subsequently arranged according to the canonical output schema.

### Separation of responsibilities

The application separates record validation, record processing, and file handling rather than combining everything into one large function.

This makes individual parts easier to understand, test, and modify without unnecessarily affecting the rest of the application.

### Why functions instead of classes?

Although the project involved multiple related operations, introducing classes was not necessary.

The application did not require complex object state, inheritance, or relationships between objects. Functions provided a sufficiently clear way to organize its responsibilities.

This reinforced an important design principle: object-oriented programming should be used when it provides a meaningful benefit, not simply because a program contains multiple operations.

### Processing before writing outputs

Another important decision was to collect accepted and rejected records before opening the output files.

This allows the application to finish reading and processing the input before generating its outputs. It also helps preserve existing output files when input-level or header-level failures occur.

### Key takeaway

The design process demonstrated how a program can be decomposed into smaller, focused functions without introducing unnecessary architectural complexity. It also showed how separating responsibilities makes an application easier to test and maintain.

## 4. Core Python Implementation

After establishing the input contract and program structure, the next step was to implement the application using Python's standard library.

### CSV processing

The built-in `csv` module was used to read and write CSV data.

Using `csv.reader()` instead of manually splitting lines on commas was important because CSV fields can contain commas, quotation marks, and other characters that require proper parsing.

The application also uses `csv.DictWriter()` to generate the cleaned output with a consistent set of field names and canonical column order.

### Header validation and mapping

The input header is read before processing data records.

The application checks for missing, duplicate, and unexpected headers. It then constructs a mapping between column names and their positions in the input.

This avoids relying on fixed column positions and allows valid input files with different column arrangements to be processed correctly.

### Data validation and normalization

The record-validation function checks the structure and contents of individual rows.

Quantity validation includes trimming whitespace, checking whether the value represents a non-negative integer, and normalizing accepted values using integer conversion.

Price validation follows the agreed decimal-notation rules, rejecting negative values, scientific notation, and values with more than two decimal places.

Accepted price representations are preserved rather than unnecessarily reformatted.

The function collects identifiable validation errors so that a rejected record can report multiple problems instead of stopping at the first invalid field.

### File handling and error management

The application uses Python's file-handling capabilities together with `pathlib.Path` for working with input paths.

Input files are read before output files are opened. This helps ensure that failures involving the input file, CSV parsing, or header validation do not unnecessarily destroy previously generated outputs.

Specific exceptions are handled for situations such as:

- Missing input files.
- Permission errors.
- Directories supplied instead of files.
- Malformed CSV syntax.

The CSV reader is configured for strict parsing, and CSV parsing errors are handled at the application level.

### Command-line interface

The application uses `argparse` to accept the input CSV path as a positional command-line argument.

The parsed argument is converted into a `pathlib.Path` object, allowing the application to perform path-related checks.

Additional checks cover the CSV file extension, input/output path collisions, and invalid input paths.

The `main()` function coordinates execution, while the `if __name__ == "__main__":` guard ensures that importing the module does not automatically run the application.

### Output generation

Once the input has been read and processing has completed successfully, the application generates two outputs:

- `cleaned.csv` contains accepted records in canonical column order.
- `validation_report.txt` contains accepted and rejected counts along with rejection reasons.

Collecting processing results before writing outputs keeps the processing and output-generation stages separate and supports the project's failure-handling requirements.

### Key takeaway

The implementation provided practical experience with Python's standard library, CSV parsing, file paths, exception handling, command-line interfaces, and structured data processing.

It also demonstrated how individual Python features work together to implement a defined application contract.

## 5. Automated Testing

After implementing the core application, automated testing was introduced to verify that individual functions and the complete application workflow behaved according to the defined requirements.

Python's built-in `unittest` framework was used, avoiding the need for third-party testing dependencies.

### Understanding test cases and assertions

The testing process introduced the concepts of test cases, expected results, and assertions.

A test case represents a particular scenario, including its input and the behavior expected from the application.

Assertions are used to compare actual results against expected results. If an assertion fails, the test reports that the observed behavior differs from what was expected.

The Arrange–Act–Assert pattern was used as a practical way to organize tests:

- **Arrange:** Prepare the input and any required conditions.
- **Act:** Execute the function or application behavior being tested.
- **Assert:** Verify that the actual result matches the expected result.

### Unit testing

Unit tests were written to verify individual functions independently.

For example, record-validation tests covered:

- Valid records and quantity normalization.
- Negative quantity values.
- Multiple validation errors within a single record.
- Rows containing an incorrect number of columns.
- Empty rows.

Further tests covered record processing and header validation, including alternate column orders and invalid header configurations.

This helped establish the connection between the input contract and test design: each important requirement or failure condition can become a test scenario with an expected outcome.

### Integration testing

Integration-level tests were introduced to verify how multiple parts of the application work together.

Rather than checking only an individual validation function, these tests exercised the application workflow, including command-line input, CSV processing, output generation, and error handling.

This helped verify that individually working functions also behaved correctly when connected through the complete application.

### Testing error-handling behavior with mocking

One useful testing technique introduced during the project was mocking.

Using `unittest.mock.patch()`, the built-in `open()` function could temporarily be replaced to simulate a specific file-handling failure, such as a `PermissionError`.

This made it possible to test exception-handling behavior without depending on an actual operating-system permission restriction.

The original function is restored when the patch context ends.

This demonstrated how tests can simulate conditions that may be difficult or unreliable to reproduce manually.

### Running the test suite

The complete test suite was executed using:

```bash
python -m unittest discover -v
```

The learner confirmed that all tests passed.

This provided verification that the tested behaviors were working together at that point in development.

### Regression testing

Another important concept introduced was regression testing.

Whenever an existing implementation is modified, previously working behavior may unintentionally break. Running the test suite again helps identify such regressions.

Tests therefore serve not only to verify new functionality but also to protect behavior that has already been implemented.

### Key takeaway

Automated testing changed the way application correctness was evaluated. Instead of relying only on manual execution, the project used repeatable tests to verify expected behavior, investigate failures, and reduce the risk of regressions.

It also demonstrated that good tests should be derived from requirements, edge cases, and realistic failure scenarios rather than written merely to increase the number of tests.

## 6. Debugging and Reliability

This project involved more than implementing the expected functionality. It also required checking how the application behaves when it encounters invalid input, incorrect usage, and file-system errors.

### Error Handling at Different Levels

A key design decision was distinguishing between record-level errors and file-level failures.

- **Record-level errors:** When an individual CSV record contains invalid data, the record is rejected, its validation errors are reported, and processing continues with subsequent records.
- **File-level failures:** When the input file cannot be accessed, the CSV structure is malformed, or the headers are invalid, the application stops processing because it cannot reliably continue.

This distinction prevents one invalid record from unnecessarily terminating an otherwise processable file, while ensuring that fundamental input problems are not ignored.

### Handling File and CSV Errors

The application was tested against several failure scenarios:

- Input file does not exist.
- Input path refers to a directory instead of a file.
- Input file cannot be accessed due to a permission error.
- Input file has an invalid extension.
- Input file uses an uppercase `.CSV` extension.
- Input and output paths collide.
- CSV content contains malformed syntax.

These checks helped verify that the application handles invalid usage and file-level failures deliberately rather than relying on unexpected exceptions.

### Understanding Lazy CSV Parsing

One important implementation detail was that `csv.reader()` does not necessarily parse the entire file when the reader object is created. Parsing happens as records are requested during iteration.

Consequently, a malformed CSV file can raise `csv.Error` while the application is processing the reader, rather than at the point where the reader is initialized.

This reinforced the importance of placing exception handling around the actual iteration and processing operation, not merely around reader creation.

### Testing Failure Scenarios with Mocking

Some failures, particularly permission errors, are inconvenient to reproduce reliably through ordinary files and operating-system permissions.

The project used `unittest.mock.patch()` to temporarily replace Python's built-in `open()` function and simulate a `PermissionError`.

This made it possible to test the application's error-handling behavior deterministically without depending on the machine's actual file permissions.

The original function was automatically restored when the patching context ended.

### Protecting Existing Outputs

Another reliability consideration was the order of operations.

The application reads the input, validates the headers, and processes the records before opening the output files. This helps prevent input-related failures from unnecessarily destroying previously generated outputs.

This is an example of how execution order can influence reliability, even when the individual functions are correct.

### Regression Testing

After implementing or modifying functionality, the existing test suite was run again to check whether previously working behavior remained intact.

The complete suite was executed..

All tests passed.

This introduced an important development practice: a change should not be considered reliable merely because its newly added behavior works. Existing functionality must also continue to behave as expected.

## 7. Git and Version Control

Git was used throughout the project to track changes, maintain a meaningful development history, and practise workflows commonly used in collaborative software development.

### Repository Initialization and Basic Workflow

The project was initialized as a Git repository, introducing the basic development cycle:

- `git init` — initialize a repository.
- `git status` — inspect the working tree and staging area.
- `git add` — stage selected changes.
- `git commit` — record a snapshot of the project.
- `git log` — inspect commit history.
- `git diff` — review changes before committing.

The workflow emphasized reviewing changes before creating commits rather than treating commits as a way to save everything indiscriminately.

### `.gitignore` and Repository Hygiene

A `.gitignore` file was added to prevent unnecessary generated files from entering version control.

The project excludes:

- Python cache directories such as `__pycache__/`.
- Compiled Python files such as `*.pyc`.
- Virtual environments such as `.venv/`.
- Generated application outputs such as `cleaned.csv` and `validation_report.txt`.

This introduced the distinction between source files that belong in a repository and temporary or generated files that should remain outside version control.

### Branching and Merging

Branching was practised to understand how development can take place independently from the main branch.

The exercises included:

- Creating and switching between branches.
- Making commits on separate branches.
- Performing fast-forward merges.
- Performing three-way merges.
- Intentionally creating a merge conflict.
- Resolving the conflict manually and completing the merge.

The merge-conflict exercise demonstrated that Git cannot automatically resolve every change. When competing modifications affect the same content, the developer must inspect both versions, decide what the final content should be, and verify the resulting file.

### GitHub and Remote Repositories

The local repository was connected to a GitHub repository using a remote named `origin`.

The project was pushed to GitHub, and subsequent changes were committed and pushed as development progressed.

This introduced the relationship between local Git history and a remote repository:

- `git push` sends local commits to a remote.
- `git fetch` retrieves remote changes without automatically merging them.
- `git pull` retrieves and integrates remote changes.

### Simulating an Upstream Contribution Workflow

A local sibling clone was used to simulate a maintainer-controlled repository.

In this exercise:

- `origin` represented the user's GitHub repository.
- `upstream` represented the simulated maintainer repository.
- A contribution-guidelines change was made and committed in the simulated upstream repository.
- The change was fetched, merged into the working repository, and pushed to the user's origin.

This provided practice with the mechanics of keeping a working repository synchronized with an upstream source.

It was a local simulation of the fork-and-upstream workflow, not an actual contribution or pull request to an external open-source project.

### Commit Discipline and Review

The project was developed through incremental commits rather than one large final commit.

Before committing, changes were inspected using Git's status and diff commands. The commit history was also reviewed to verify that the intended changes had been recorded.

The README was completed, committed, and pushed to GitHub.

### Key Learning

Git is not simply a tool for uploading code to GitHub. It provides a structured history of development, allows independent work through branches, supports collaboration through remote repositories, and provides mechanisms for integrating competing changes.

The exercises established a foundation for understanding the version-control workflow used in open-source projects.

## 8. Documentation and Project Organization

Documentation was an important part of completing the project. The objective was not only to make the application work, but also to make its purpose, usage, requirements, and organization understandable to someone encountering the repository for the first time.

### README Documentation

A README.md file was created to provide an overview of the project and explain how to use it.

The README includes:

- **Project description:** Explains the purpose of the CSV Validator and Cleaner.
- **Features:** Summarizes the application's main capabilities.
- **Usage instructions:** Shows how to execute the application using the command `python main.py inventory.csv`.
- **Input requirements:** Documents the expected CSV headers and validation rules.
- **Output files:** Explains the purpose of `cleaned.csv` and `validation_report.txt`.
- **Project structure:** Identifies the important files in the repository.
- **Requirements:** Specifies Python 3 and the absence of third-party dependencies.
- **Testing instructions:** Explains how to execute the test suite.
- **Contribution guidelines:** Provides basic guidance for contributing to the project.

The README was reviewed, committed, and pushed to GitHub.

### Project Organization

The repository was organized to keep implementation, tests, input data, and documentation distinguishable.

The main project files serve different purposes:

- `main.py` contains the application implementation.
- `test_main.py` contains unit tests.
- `test_integration.py` contains integration tests.
- `input.csv` provides sample input data.
- `concepts.txt` records technical concepts encountered during development.
- `README.md` documents the project.
- `.gitignore` specifies files and directories Git should ignore.

This separation makes the repository easier to navigate and helps distinguish application code from testing and supporting documentation.

### Maintaining a Learning Record

Alongside the README, `LEARNING_LOG.md` was introduced to document the development process and the concepts applied during the project.

The two documents have different purposes:

- **README.md:** Explains the project to users and potential contributors.
- **LEARNING_LOG.md:** Records the engineering concepts, implementation decisions, testing practices, and lessons learned while building the project.

This distinction prevents the README from becoming an account of every learning exercise while still preserving the project's development history from a learning perspective.

### Key Learning

Documentation is part of software development, not merely an activity performed after implementation.

A well-organized repository and clear documentation help other developers understand what a project does, how to run it, how to test it, and where its important components are located.

## 9. Key Takeaways

Building the CSV Validator and Cleaner provided practical experience with the process of turning a defined problem into a working, tested, and documented Python application.

The project brought together several areas of Python and software development that had previously been studied more independently.

### Translating Requirements into Implementation

One of the most important lessons was learning to convert requirements into explicit input rules, validation conditions, expected outputs, and failure-handling behavior.

Defining the input contract before implementation helped reduce ambiguity and provided a foundation for designing meaningful test cases.

### Writing Structured Python Code

The project reinforced the importance of:

- Breaking a problem into functions with clear responsibilities.
- Separating validation, processing, and output generation.
- Using appropriate standard-library modules instead of unnecessarily reinventing existing functionality.
- Choosing simple designs when classes or additional abstractions are not justified.
- Handling exceptions at the appropriate level.

It also provided practical experience with modules such as `csv`, `pathlib`, `argparse`, `unittest`, and `unittest.mock`.

### Testing and Reliability

Writing tests introduced a more systematic way to verify application behavior.

The project covered unit testing, integration testing, assertions, test organization, mocking, and regression testing.

An important change in perspective was understanding that testing should verify both expected behavior and failure scenarios. A program should be evaluated not only by what it does with valid input, but also by how predictably it responds to invalid input and operational failures.

### Git and Collaborative Development

Working with Git introduced the importance of maintaining a meaningful development history and understanding how changes are integrated.

Branching, merging, conflict resolution, remote repositories, and the simulated upstream workflow provided an initial foundation for the version-control practices used in collaborative software development.

### Documentation and Code Organization

Completing the README and maintaining a separate learning log reinforced the importance of making a project understandable beyond its implementation.

A repository should communicate its purpose, structure, requirements, execution instructions, and testing process clearly.

### Understanding the Limits of This Project

This project is a foundational exercise, not a production-grade application or proof of readiness for complex open-source repositories.

It does, however, provide a practical starting point for the next stage of development: becoming more comfortable reading unfamiliar code, understanding existing project structures, debugging issues, writing tests, and contributing changes to larger codebases.

### Final Reflection

The central outcome of this project is not simply having a working CSV utility. It is having gone through a complete small-scale software development cycle:

1. Understanding and defining requirements.
2. Designing the application structure.
3. Implementing functionality.
4. Handling invalid input and operational failures.
5. Writing and executing automated tests.
6. Managing changes with Git.
7. Publishing the repository to GitHub.
8. Documenting the application and development process.

These experiences establish a foundation for progressively more complex Python projects and eventual open-source contributions.