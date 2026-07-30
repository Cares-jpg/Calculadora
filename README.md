# AST Calculator

> A desktop calculator that never calls `eval()`, expressions are parsed into a Python AST and walked node by node instead.

![Python](https://img.shields.io/badge/python-3.12%2B-blue)
![Status](https://img.shields.io/badge/status-stable-brightgreen)
![Built with PySide6](https://img.shields.io/badge/UI-PySide6-informational)
![License](https://img.shields.io/badge/license-MIT-green)

Most "quick calculator" projects reach for `eval(user_input)` and call it a day, which is also how you accidentally build a code injection vector. AST Calculator does it the safe way: every expression is parsed with Python's own `ast` module into a syntax tree, then evaluated by a small recursive function that only knows how to handle a fixed whitelist of node types (`+`, `-`, `*`, `/`, `**`, unary `+`/`-`). Nothing else in the tree can ever execute.

## Table of Contents

- [How evaluation actually works](#how-evaluation-actually-works)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Project architecture](#project-architecture)
- [Dependencies](#dependencies)
- [Development](#development)
- [Roadmap / known limitations](#roadmap--known-limitations)
- [License](#license)

## How evaluation actually works

This is the core idea of the project, so here is exactly what happens when you press `=`:

1. The UI builds a plain string like `"12 * 4"` from whatever you typed and clicked (see [Usage](#usage)).
2. `calculate()` calls `ast.parse(operation, mode='eval')`, which turns that string into a **syntax tree** instead of executing anything.
3. `eval_tree()` walks that tree recursively using `match/case` on the node type:
   - `ast.Expression`, unwraps to its body and recurses.
   - `ast.BinOp`, evaluates the left and right sides, then looks up the operator in a small dictionary (`OPERATIONS = {ast.Add: operator.add, ast.Sub: operator.sub, ...}`) and applies it.
   - `ast.Constant`, returns the literal number.
   - `ast.UnaryOp`, handles unary `+` and unary `-`.
4. **The `^` trick:** Python's own parser treats `^` as bitwise XOR (`ast.BitXor`), not exponentiation. Since the calculator's `^` button is meant to mean "power", `eval_tree` explicitly checks for `ast.BitXor` and remaps it to `ast.Pow` before the lookup, turning a keyboard or UI symbol into the correct math operation.
5. **Guardrails:** if a result's digit count exceeds 20 characters, an `OverflowError` is raised on purpose, caught upstream and shown as `"Value too high"`, dividing by zero raises the normal `ZeroDivisionError`, also caught and shown as `"Cant divide by 0"`.

Because only whitelisted `ast` node types are ever matched, there is no way to smuggle in a function call, an attribute access, an import, or any other executable Python, the classic risk of using raw `eval()`.

> Note: `eval_tree` is written generally enough to handle arbitrarily nested expressions, for example `(2 + 3) * 4`, but the current UI only ever builds simple `left operator right` strings, see [Roadmap](#roadmap--known-limitations).

## Features

- **Safe expression evaluation**, no `eval()` or `exec()` anywhere in the codebase, see above.
- **Full keyboard support**, typing digits works through Qt's native `QLineEdit` input, `+ - * / ^`, `Enter`, and `C` are intercepted in `keyPressEvent` and routed through the same signals the on screen buttons use, so mouse and keyboard stay perfectly in sync.
- **Input validation**, a `QRegularExpressionValidator` (`^\d*\.?\d*$`) blocks anything that isn't digits or a single decimal point from ever entering the display.
- **Friendly error handling**, division by zero and results that are too large surface as a `QMessageBox` dialog instead of crashing or showing a raw traceback.
- **Running calculation history**, the label above the input shows the in progress equation, for example `12 * ?` while waiting for the second operand, then `12 * 4 = 48` once solved.
- **Custom Qt styling**, a QSS stylesheet (`styles.py`) themes the operator buttons with hover and pressed states, the window locks to its natural size after first layout (`lock_size`).

## Installation

This is a desktop GUI application, not a CLI tool, so you run it from source with [`uv`](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/Cares-jpg/AST-Calculator.git
cd AST-Calculator
uv sync
uv run main.py
```

Requires **Python 3.12+**.

Prefer plain `pip`?

```bash
pip install pyside6
python main.py
```

## Usage

Click the on screen buttons or use your keyboard:

| Key(s) | Action |
|---|---|
| `0`–`9`, `.` | Enter a number |
| `+` `-` `*` `/` | Set the pending operator |
| `^` | Set the pending operator to exponentiation |
| `Enter` / `Return` | Solve, equivalent to `=` |
| `C` | Clear everything |
| `⌫` (button only) | Backspace one character |

Example: click `1`, `2`, `*`, `4`, `=`, the history label shows `12 * 4 = 48`, and the result becomes the starting point for your next operation.

## Project architecture

```text
AST-Calculator/
├── main.py                  # entry point: creates the QApplication, applies the QSS theme, shows the window
├── evaluate.py              # the safe AST based expression evaluator described above
├── dimensions.py            # UI constants (font size, minimum height, text margins)
├── paths.py                 # resolves the app icon path relative to the project root
├── styles.py                # QSS stylesheet string for the operator buttons
├── pyproject.toml
├── images/icon.png          # window icon
└── ui/
    ├── main_window.py       # assembles the layout, locks the window size, sets the icon
    ├── calculator.py        # Calculator (state) + CalculatorController (wiring/logic)
    └── widgets.py           # NumberLine, HistoryLabel, Button, ButtonsGrid
```

**Component responsibilities:**

- **`Calculator`** (dataclass in `ui/calculator.py`), holds the current `left` operand, `op`, and `right` operand as plain strings, `solve()` joins them into `"left op right"` and hands that string to `calculate()` in `evaluate.py`.
- **`CalculatorController`**, the glue layer, connects every button's `clicked` signal, matched by its label via `match/case`, and every `NumberLine` keyboard signal to the corresponding action, insert digit, set operator, clear, solve, then shows a `QMessageBox` on calculation errors.
- **`NumberLine`** (`QLineEdit` subclass), enforces the numeric only input validator and translates specific key presses (`^ * / - + Enter C`) into custom Qt signals so the keyboard behaves exactly like clicking a button.
- **`ButtonsGrid`**, declares the physical 5×4 button layout, including the wide `0` button, and exposes each button by its label for the controller to wire up.

## Dependencies

- **[PySide6](https://doc.qt.io/qtforpython/)**, the only runtime dependency, provides the entire Qt based GUI, including widgets, layouts, signals, slots, validators, and styling.
- **`ast`** and **`operator`** (Python standard library), power the safe expression evaluator, no third party parsing library is used.

Requires **Python ≥ 3.12**.

## Development

```bash
git clone https://github.com/Cares-jpg/AST-Calculator.git
cd AST-Calculator
uv sync
uv run main.py
```

If you want to extend the calculator, for example adding parentheses support or more operators, start in `evaluate.py`, the `eval_tree` function already supports arbitrarily nested expressions, the current bottleneck is that `Calculator.eq` only ever builds a flat `"left op right"` string.

## Roadmap / known limitations

- Only single binary operations are supported end to end (`a op b`), chained or parenthesized expressions aren't reachable from the current UI, even though the evaluator could handle them.
- No modulo, square root, or percentage operations yet.
- No automated tests yet.
- The window has a fixed, non resizable size.

## License

Licensed under the [MIT License](LICENSE).
