"""Project lint: money stays in integer cents inside ledger/.

The repo's own convention, made checkable. A float literal or a float() call
anywhere under ledger/ is a lint failure — that is how cents turn into
rounding bugs. Decimal("0.91") is fine: the value is a string.

No dependencies; runs on the standard library.
"""
import ast
import pathlib
import sys


def offences(path: pathlib.Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            found.append(f"{path}:{node.lineno}: float literal {node.value!r}")
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "float"):
            found.append(f"{path}:{node.lineno}: float() call")
    return found


def main() -> int:
    problems = []
    for path in sorted(pathlib.Path("ledger").glob("*.py")):
        problems.extend(offences(path))
    for problem in problems:
        print(f"{problem} — money is integer cents", file=sys.stderr)
    if problems:
        print(f"lint: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print("lint: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
