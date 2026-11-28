# Vcardmate

Local vCard contact inspector that normalizes phone/email keys, finds duplicates and exports CSV.

## Features

- Reads standard vCard exports without uploading contact data
- Unfolds wrapped properties and decodes common escapes
- Finds duplicates by normalized email or phone
- Exports a clean contact inventory as CSV or JSON

## Run

```bash
python3 main.py address-book.vcf --csv contacts.csv
```

Python 3.10+ and the standard library are enough.

## Verify

```bash
python3 main.py --self-test
```

The self-test exercises the core parser and normalization logic with local sample data.

## Privacy and safety

All input is processed locally. The tool does not contact a remote service or modify source files.

## Layout

- `main.py` — command-line application and built-in self-test.
- `assets/flow.svg` — animated project mark.
- `LICENSE` — MIT License.

## License

MIT. See [LICENSE](LICENSE).
