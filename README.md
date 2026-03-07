# Calculator - TP1

Cross-platform calculator app built in Python with Flet, available as a desktop, web and mobile app.

**Live demo:** [replit.com/@sgibrahim123/Calculator-App](https://calculator-app--sgibrahim123.replit.app)

---

## Features

- Basic operations: `+`, `-`, `*`, `/`
- Scientific functions: square root (`√`), factorial (`n!`), modulus (`mod`)
- Parentheses and compound expressions
- Percentage (`%`) and sign toggle (`+/-`)
- Random number generator (`rand`)
- Calculation history with copy and delete (persists across sessions)
- History persistence with SharedPreferences and Apache Parquet (DuckDB)
- Tap on result to copy to clipboard
- Auto font size — result shrinks automatically for long numbers
- Cross-platform card layout (desktop, web, mobile)

---

## Stack

| | |
|---|---|
| Framework | [Flet](https://flet.dev) (Flutter via Python) |
| Language | Python 3.12 |
| Package manager | [uv](https://github.com/astral-sh/uv) |
| Storage | SharedPreferences + DuckDB + Apache Parquet |
| Deploy | Replit |

---

## Run locally

**Desktop:**
```
uv run flet run
```

**Web:**
```
uv run flet run --web
```

**Android:**
```
flet build apk -v
```

**Windows:**
```
flet build windows -v
```

---

## Structure

```
TP1_Calculadora/
├── src/
│   ├── main.py              # Full application
│   └── assets/
│       ├── favicon.png
│       ├── icon.png
│       ├── splash_android.png
│       └── icons/
│           └── loading-animation.png
├── pyproject.toml
└── uv.lock
```
