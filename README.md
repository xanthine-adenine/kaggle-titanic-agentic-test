# kaggle-titanic-agentic-test
Small showcase of using coding agents for basic data science task

Process either Titanic dataset with:

```sh
uv run python scripts/process_data.py train.csv
uv run python scripts/process_data.py test.csv
```

Outputs are saved beside the input as `data/train_processed.pkl` or
`data/test_processed.pkl`. Existing files are preserved by adding the first
available numeric suffix, starting with `_1`.

`Survived` is retained when present. Missing embarkation values use pandas'
nullable integer type. Spouse matching uses the surname and all given names,
excluding titles and parenthesized names, within the input file.
