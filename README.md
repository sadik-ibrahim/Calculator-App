# Calculator — TP1

Cross-platform calculator built in Python with [Flet](https://flet.dev), running natively on desktop, web and mobile.

[![Live Demo](https://img.shields.io/badge/live%20demo-replit-orange?style=flat-square)](https://calculator-app--sgibrahim123.replit.app)
[![Python](https://img.shields.io/badge/python-3.12-blue?style=flat-square)](https://python.org)
[![Flet](https://img.shields.io/badge/flet-latest-purple?style=flat-square)](https://flet.dev)

---

## Features

- Basic operations: `+`, `-`, `*`, `/`
- Scientific functions: square root (`√`), factorial (`n!`), absolute value (`mod`)
- Parentheses and compound expressions
- Percentage (`%`) and sign toggle (`+/-`)
- Random number generator (`rand`)
- Calculation history (last 10) with copy & delete — persists across sessions
- Dual storage: SharedPreferences + Apache Parquet via DuckDB
- Tap result to copy to clipboard
- Auto font size for long numbers
- Cross-platform card layout (desktop, web, mobile)

---

## Stack

| | |
|---|---|
| Framework | [Flet](https://flet.dev) — Flutter UI from Python |
| Language | Python 3.12 |
| Package manager | [uv](https://github.com/astral-sh/uv) |
| Math engine | [SymPy](https://www.sympy.org) |
| Storage | SharedPreferences + [DuckDB](https://duckdb.org) + Apache Parquet |
| Deploy | [Replit](https://replit.com) |

---

## Run locally

| Platform | Command |
|---|---|
| Desktop | `uv run flet run` |
| Web | `uv run flet run --web` |
| Android | `flet build apk -v` |
| Windows | `flet build windows -v` |

---

## Structure

```
TP1_Calculadora/
├── src/
│   ├── main.py             
│   └── assets/
│       ├── favicon.png
│       ├── icon.png
│       ├── splash_android.png
│       └── icons/
│           └── loading-animation.png
├── pyproject.toml
└── uv.lock
```
