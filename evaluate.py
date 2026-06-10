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
            
            result = OPERATIONS[op_type](left, right)

            if len(str(abs(result))) > 20:
                raise OverflowError
            return result
            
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
    