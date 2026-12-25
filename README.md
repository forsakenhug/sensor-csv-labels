# Sensor CSV Labels

Give distinct column names to sensor exports that use the same display name for different readings. Uses a JSON manifest in the order the columns were exported; it never guesses units from readings or rewrites timestamps.

```sh
python sensor_labels.py examples/input.csv examples/columns.json labeled.csv
python -m unittest -v
```

For each column, put its exact existing `header` in the manifest and optionally specify a display `name`, `unit`, and stable `id`. For example, two `GPU Core` columns become `GPU Core [°C]` and `GPU Core [%]`. Pass stable IDs for otherwise identical names and units. You must know the order of duplicate columns from your configured export: a header match cannot detect a swap between identical headers. Incorrect widths, stale headers and remaining collisions fail without creating an output. Process only comma-separated UTF-8 input; the tool preserves field values, not CSV quoting style or newline bytes. No hardware access, no upstream changes, and no extra dependencies.

The bundled fixture is synthetic. Python 3.10 or newer. MIT.
