"""Test the tests: break the code in small ways, and see if a test fails each time.

    python mutate.py coupons/coupons.py coupons/weak_tests.py
"""

import ast
import copy
import subprocess
import sys
import tempfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

COMPARISONS = {ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
OPERATIONS = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult}


def change(node):
    """Change one node in place, and return a description, or None when we do not know how to break it."""
    before = ast.unparse(node) if not isinstance(node, ast.Module) else ""
    if isinstance(node, ast.Compare) and type(node.ops[0]) in COMPARISONS:
        node.ops[0] = COMPARISONS[type(node.ops[0])]()
    elif isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        node.op = OPERATIONS[type(node.op)]()
    elif isinstance(node, ast.Constant) and type(node.value) is int:
        node.value += 1
    elif isinstance(node, ast.Call) and ast.unparse(node.func) == "Decimal" and isinstance(node.args[0], ast.Constant):
        try:
            value = Decimal(node.args[0].value)
        except InvalidOperation:
            return None
        node.args[0].value = str(value * 10 if value else Decimal(1))
    elif isinstance(node, ast.Name) and node.id == "ROUND_HALF_UP" and isinstance(node.ctx, ast.Load):
        node.id = "'ROUND_DOWN'"
    elif isinstance(node, ast.If):
        node.test = ast.Constant(False)
        return f"line {node.lineno}: remove '{before.splitlines()[0]}'"
    else:
        return None
    return f"line {node.lineno}: {before}  ->  {ast.unparse(node)}"


def mutants(source):
    """Every version of the code with exactly one change."""
    tree = ast.parse(source)
    for position in range(len(list(ast.walk(tree)))):
        changed = copy.deepcopy(tree)
        description = change(list(ast.walk(changed))[position])
        if description:
            yield description, ast.unparse(changed)


def passes(name, source, tests):
    """Run the tests against this version of the module, in an empty folder."""
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, name).write_text(source)
        Path(folder, "test_it.py").write_text(tests)
        command = [sys.executable, "-B", "-m", "unittest", "test_it"]
        try:
            return subprocess.run(command, cwd=folder, capture_output=True, timeout=20).returncode == 0
        except subprocess.TimeoutExpired:
            return False


def survivors(module, tests):
    """Return the number of mutants, and the ones that no test noticed."""
    source, tests = Path(module).read_text(), Path(tests).read_text()
    if not passes(Path(module).name, source, tests):
        raise SystemExit("The tests fail before any change. Repair that first.")
    everything = list(mutants(source))
    return len(everything), [text for text, changed in everything if passes(Path(module).name, changed, tests)]


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python mutate.py module.py tests.py")
    total, alive = survivors(sys.argv[1], sys.argv[2])
    print(f"{total - len(alive)} of {total} changes were noticed")
    for description in alive:
        print(f"  not noticed, {description}")


if __name__ == "__main__":
    main()
