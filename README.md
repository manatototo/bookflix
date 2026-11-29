# Data entry framework

A small command-line starter for entering custom records and storing them in
SQLite. It uses only Python's standard library.

## Customize the fields

Open `hello.py` and edit `FIELDS` near the top. Each item is a field name and
whether it is required:

```python
FIELDS = [
    ("name", True),
    ("email", True),
    ("notes", False),
]
```

## Run it

```bash
python hello.py
```

Follow the prompts to enter records. Enter `:q` at any field prompt to quit.
Records are saved to `records.sqlite3` in the current directory. To use a
different database file:

```bash
python hello.py --database path/to/my-records.sqlite3
```

To display saved records:

```bash
python hello.py --list
```