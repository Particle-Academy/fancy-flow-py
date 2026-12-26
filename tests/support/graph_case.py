"""Run local engine source with per-case deterministic host capabilities."""

from __future__ import annotations

from typing import Any

from fancy_flow import FlowRunner, NodeKindRegistry, RunOptions, builtin, import_workflow
from fancy_flow.capabilities import (
    LlmRouteChoice,
    LlmRouteRequest,
    set_llm_client,
    set_workflow_resolver,
)


def graph_case(doc: dict[str, Any]) -> dict[str, Any]:
    registry = builtin.register(NodeKindRegistry(), with_structural=True)
    workflows: dict[str, Any] = doc.get("workflows", {})
    choice: dict[str, Any] | None = doc.get("routeChoice")

    class Client:
        def choose_route(self, request: LlmRouteRequest) -> LlmRouteChoice:
            value = choice or {"port": request.routes[0].port, "reason": ""}
            return LlmRouteChoice(**value)

    class Resolver:
        def resolve(self, ref: str, version: int | None = None) -> Any:
            schema = workflows.get(ref)
            return (
                import_workflow(schema, lenient=True, registry=registry).graph if schema else None
            )

    remove_client = set_llm_client(Client())
    remove_resolver = set_workflow_resolver(Resolver())
    try:
        graph = import_workflow(doc["schema"], lenient=True, registry=registry).graph
        result = FlowRunner().run(
            graph,
            builtin.executors(),
            options=RunOptions(initial_inputs=doc.get("initialInputs", {})),
        )
        return (
            {"ok": True, "outputs": result.outputs}
            if result.ok
            else {"ok": False, "error": result.error}
        )
    finally:
        remove_resolver()
        remove_client()
