"""Export field references from the two direct calls in returns.py without running it."""
import ast
import json
import sys
from pathlib import Path

FIELDS = {
    "order_id": "Orders.ID",
    "case_id": "Returns.CaseID",
    "email": "Customer.Email",
}

# These are the example service's declared destination settings, independent
# of the permissions in privacy/pia.toml. No customer values are collected.
SINKS = {
    "write_log": ("Troubleshoot returns", "Support logs / EU", 14),
    "contact_customer": ("Contact customer", "Returns CRM", 60),
}


def observe(source):
    tree = ast.parse(source, filename="returns.py")
    handlers = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "open_return"]
    if len(handlers) != 1:
        raise ValueError("Expected one open_return function")

    seen = set()
    flows = []
    for statement in handlers[0].body:
        match statement:
            case ast.Expr(value=ast.Call(func=ast.Name(id=sink), args=[], keywords=fields)) if sink in SINKS:
                purpose, recipient, retention = SINKS[sink]
            case _:
                raise ValueError(f"returns.py:{statement.lineno} expected a direct call to a known sink")
        if not fields:
            raise ValueError(f"returns.py:{statement.lineno} expected at least one field")
        seen.add(sink)
        for field in fields:
            match field.value:
                case ast.Attribute(value=ast.Name(id="request"), attr=name) if name in FIELDS and field.arg:
                    flows.append({
                        "data": FIELDS[name],
                        "purpose": purpose,
                        "recipient": recipient,
                        "retention_days": retention,
                        "ai_use": "none",
                        "evidence": [f"returns.py:{field.value.lineno}"],
                    })
                case _:
                    raise ValueError(f"returns.py:{field.lineno} expected a named request field")
    if seen != SINKS.keys():
        raise ValueError("The example must exercise both write_log and contact_customer")
    return flows


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 observe.py path/to/returns.py")
    try:
        rows = observe(Path(sys.argv[1]).read_text(encoding="utf-8"))
    except (SyntaxError, ValueError, OSError) as exc:
        sys.exit(f"Could not export observations: {exc}")
    print(json.dumps(rows, indent=2))
