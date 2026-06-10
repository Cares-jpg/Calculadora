# Calculator with AST (Abstract Syntax Tree)

A calculator built in **Python 3.12** with **PySide6**, using **Abstract Syntax Trees (AST)** to process and evaluate mathematical expressions safely and elegantly.

### What is AST?

An **Abstract Syntax Tree** (Abstract Syntax Tree) is a tree data structure that represents the syntactic structure of source code. Instead of arbitrarily executing any code, the calculator:

1. **Parses** the expression into an AST
2. **Validates** the tree structure
3. **Evaluates** the tree safely

### Evaluation Flow

```
Input: "2 + 3 * 4"
    ↓
[AST Parse] → Expression(body=BinOp(left=Constant(2), op=Add, right=BinOp(...)))
    ↓
[Validation] → Checks for supported operation types
    ↓
[Recursive Evaluation] → Traverses the tree respecting precedence
    ↓
Result: 14.0
```

### Main Code: `evaluate.py`

The calculator uses Python 3.12 pattern matching (match/case) to process different AST nodes:

```python
import ast
import operator

OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow
}

def eval_tree(node: ast.AST) -> float:
    match node:
        case ast.Expression():
            return eval_tree(node.body)
      
        case ast.BinOp():
            left = eval_tree(node.left)
            right = eval_tree(node.right)
            op_type = type(node.op)
            if op_type == ast.BitXor:  
                op_type = ast.Pow
            return OPERATIONS[op_type](left, right)
      
        case ast.Constant():
            return node.value
      
        case ast.UnaryOp():  
            value = eval_tree(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +value
            elif isinstance(node.op, ast.USub):
                return -value

def calculate(operation: str) -> float | str:
    try:
        tree = ast.parse(operation, mode='eval')
        return eval_tree(tree)
    except ZeroDivisionError:
        return 'Cant divide by 0'
    except OverflowError:
        return 'Value too high'
```

## Supported Operations

| Operation      | Symbol | Example        |
| -------------- | ------ | -------------- |
| Addition       | `+`  | `5 + 3` = 8  |
| Subtraction    | `-`  | `10 - 4` = 6 |
| Multiplication | `*`  | `7 * 2` = 14 |
| Division       | `/`  | `20 / 4` = 5 |
| Power          | `^`  | `2 ^ 3` = 8  |
| Unary Plus     | `+`  | `+5` = 5     |
| Unary Minus    | `-`  | `-3` = -3    |

## Architecture

```
Calculator/
├── main.py               
├── evaluate.py         
├── ui/
│   ├── main_window.py    
│   ├── calculator.py     
│   └── widgets.py        
├── styles.py             
├── dimensions.py         
├── paths.py             
└── images/               
```

## Dependencies

```toml
pyside6==6.11.0         
pyside6-essentials==6.11.0
shiboken6==6.11.0
python>=3.12            
```

### How to Use

### Installation

```bash
# With uv
uv sync

# with pip
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

### Keyboard Shortcuts

| Key              | Action                |
| ---------------- | --------------------- |
| `C`            | Clear                 |
| `^`            | Power                 |
| `*`            | Multiplication        |
| `/`            | Division              |
| `-`            | Subtraction           |
| `+`            | Addition              |
| `Enter/Return` | Calculate             |
| `Backspace`    | Delete last character |

## Learning with This Project

This project was an excellent case study for:

1. **Compiler Fundamentals**: Parsing → AST → Evaluation
2. **Security**: How to process user input without using `eval()`
3. **Modern Python**: Match/case, type hints, dataclasses
4. **GUI with Qt**: Backend and frontend integration
5. **Design Patterns**: MVC (Model-View-Controller) in the calculator

## License

This project is provided as an educational example.

---

**Made with ❤️ using AST and Python 3.12+**
