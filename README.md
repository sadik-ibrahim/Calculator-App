# Calculadora — TP1

Aplicação de calculadora multiplataforma desenvolvida em Python com Flet, disponível como app desktop, web e mobile.

**Demo ao vivo:** [replit.com/@sgibrahim123/Calculator-App](https://replit.com/@sgibrahim123/Calculator-App)

---

## Funcionalidades

- Operações básicas: `+`, `-`, `*`, `/`
- Funções científicas: raiz quadrada (`√`), fatorial (`n!`), módulo (`mod`)
- Suporte a parênteses e expressões compostas
- Número aleatório (`rand`)
- Histórico de cálculos com cópia e eliminação
- Persistência do histórico com SharedPreferences e Apache Parquet (DuckDB)
- Interface adaptada a mobile (ecrã inteiro em Android/iOS)

---

## Stack

| | |
|---|---|
| Framework | [Flet](https://flet.dev) (Flutter via Python) |
| Linguagem | Python 3.12 |
| Package manager | [uv](https://github.com/astral-sh/uv) |
| Storage | SharedPreferences + DuckDB + Apache Parquet |
| Deploy | Replit |

---

## Correr localmente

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

## Estrutura

```
TP1_Calculadora/
├── src/
│   └── main.py        # Aplicação completa
├── assets/
│   ├── favicon.png
│   └── icons/
│       └── loading-animation.png
└── pyproject.toml
```
