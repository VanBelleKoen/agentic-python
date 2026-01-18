# Calculator Rendering

The calculator renders results to the console by formatting them as JSON. The `format_json_output` function in the `pkg/render.py` module is responsible for creating this JSON output, which is then printed using Python's built-in `print` function.

### Example Output

For an expression like `3 + 5`, the output might look like this:

```json
{
  "expression": "3 + 5",
  "result": 8
}
```

This JSON format helps in clearly displaying both the original expression and its evaluated result.