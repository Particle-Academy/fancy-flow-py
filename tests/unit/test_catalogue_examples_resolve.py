"""Every ``example`` on an expression field is one the engine can evaluate.

People and agents copy an example verbatim. One the resolver cannot walk gives
the node ``None`` and reports nothing: in lab runs 1447, 2303 and 2308, three of
three agents copied ``tool_use``'s object literal and sent the tool no arguments.
"""

from __future__ import annotations

from typing import Any

import pytest

from fancy_flow.nodes.support.expr import try_resolve_path
from fancy_flow.registry import builtin


def _examples() -> dict[str, str]:
    found: dict[str, str] = {}

    def walk(fields: list[dict[str, Any]], kind: str) -> None:
        for field in fields:
            if field.get("type") == "expression" and "example" in field:
                found[f"{kind}.{field['key']}"] = field["example"]
            walk(field.get("fields") or [], kind)

    for kind in [*builtin.kinds(), *builtin.structural_kinds()]:
        walk(kind.get("configSchema") or [], kind["name"].rsplit("/", 1)[-1])
    return found


PAYLOAD = dict.fromkeys(
    ["active", "kind", "users", "first", "user", "question", "message", "summary", "task"], "value"
)


@pytest.mark.parametrize(("field", "example"), _examples().items())
def test_every_expression_example_resolves(field: str, example: str) -> None:
    assert example.startswith("{{ ")
    assert example.endswith(" }}")
    assert try_resolve_path(example[2:-2], {"in": PAYLOAD}).resolved, field


def test_it_finds_the_fields_it_claims_to_check() -> None:
    assert {"tool_use.args", "transform.expression", "transform.value"} <= _examples().keys()
