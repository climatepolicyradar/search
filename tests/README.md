# Tests

This directory contains tests for the search codebase. Tests are split into two
major categories:

## Functional tests

Functional tests are located in the root of the `tests/` directory. They use a
combination of pytest and hypothesis to ensure that the code is working as
expected.

If you want to run the functional tests, you can use the following command:

```bash
just test-functional
```

If you start seeing odd results, you can clear the local test data cache by
running the following commands:

```bash
just clean
just install
just test-functional
```
