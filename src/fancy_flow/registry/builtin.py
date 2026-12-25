"""The built-in node library.

The kinds ``@particle-academy/fancy-flow`` ships, ported kind for kind, plus
batteries-included framework-free executors::

    register(registry)          # install the kind definitions
    executors = executors()     # default executors (offline fake clients)

On the TypeScript side the built-in kinds ship *without* executors -- each host
wires where memory / HTTP / AI actually go. Both server twins ship default
executors so a flow runs out of the box, while every one stays overridable
through the same kind + executor path a custom node uses. Inject real clients
via :class:`ExecutorDeps`.

The literals below are written with BARE names because that reads better and
there are two dozen of them; namespacing is applied by :func:`_canonicalize`, so
no kind can drift out of the convention by hand.
"""

from __future__ import annotations

from typing import Any

from ..executors import ExecutorRegistry
from ..nodes import ai, data, human, io_, logic, output, structural, terminal, trigger
from ..nodes.support.deps import ExecutorDeps
from . import kind_id as kid
from .node_kind import NodeKind
from .registry import NodeKindRegistry, default_registry

__all__ = ["agent_kind", "executors", "kind_id_index", "kinds", "register", "structural_kinds"]

#: ``transform``'s relation for each path ``logic.transform_path`` can choose.
_TRANSFORM_EMITS: dict[str, str | None] = {
    "expression": "expression:expression",
    "fields": None,
    "input": "input",
}


def register(
    registry: NodeKindRegistry | None = None, with_structural: bool = False
) -> NodeKindRegistry:
    """Install every built-in kind definition into a registry (default: the shared one)."""
    registry = registry if registry is not None else default_registry()
    for raw in kinds():
        registry.register(NodeKind.from_dict(raw))
    if with_structural:
        for raw in structural_kinds():
            registry.register(NodeKind.from_dict(raw))
    return registry


def executors(deps: ExecutorDeps | None = None, resolver: Any = None) -> ExecutorRegistry:
    """A registry pre-bound with the default executor for every built-in kind.

    Bindings are made under EVERY id each kind answers to, not just the
    canonical one. Convention-derived variants (bare <-> ``@particle-academy/``)
    are not enough: ``llm_router`` was renamed from ``llm_branch``, and no
    amount of prefix arithmetic gets you from one to the other -- only the
    kind's declared alias list does.
    """
    deps = deps or ExecutorDeps()

    bindings: dict[str, Any] = {
        # terminal lanes -- async only, so they need FlowRunner.arun().
        # The lane kinds themselves get NO binding: they are category
        # "layout" and the engine walks past them, exactly as the
        # TypeScript runtime does.
        "terminal_run": terminal.terminal_run,
        "terminal_send": terminal.terminal_send,
        "terminal_await": terminal.terminal_await,
        # triggers
        "manual_trigger": trigger.manual_trigger,
        "webhook_trigger": trigger.webhook_trigger,
        "schedule_trigger": trigger.schedule_trigger,
        # human
        "user_input": human.user_input,
        "human_approval": human.human_approval,
        "notify": human.Notify(deps.notifier),
        # logic
        "branch": logic.branch,
        "switch_case": logic.switch_case,
        "for_each": logic.for_each,
        "merge": logic.merge,
        "wait": logic.wait,
        "transform": logic.transform,
        "subflow": structural.Subflow(deps),
        # data
        "memory_store": data.MemoryStore(deps.memory),
        "data_store": data.DataStore(deps.data),
        "variable": data.variable,
        # ai
        "llm_call": ai.LlmCall(deps.llm),
        "llm_router": ai.LlmRouter(),
        "tool_use": ai.ToolUse(deps.tools),
        "embed_search": ai.EmbedSearch(deps.vectors),
        # io
        "api_request": io_.ApiRequest(deps.http),
        "webhook_out": io_.WebhookOut(deps.http),
        # output
        "output": output.output,
        "log": output.log,
        # structural
        "subgraph": structural.Subgraph(deps),
    }

    index = kind_id_index()
    expanded: dict[str, Any] = {}
    for kind, executor in bindings.items():
        for kind_id in index.get(kind, [kid.canonical(kind)]):
            expanded[kind_id] = executor

    return ExecutorRegistry(resolver).bind_many(expanded)


def kind_id_index() -> dict[str, list[str]]:
    """Bare kind name -> every id that kind answers to, canonical first.

    PUBLIC because an override has to agree with the bindings it is overriding.
    :meth:`ExecutorRegistry.bind` consults this so that replacing
    ``user_input`` replaces it under all three ids, the way the base bindings
    were made -- and the kind registry is not necessarily populated at bind
    time, so it cannot be the only source.
    """
    index: dict[str, list[str]] = {}
    for raw in [*kinds(), *structural_kinds(), agent_kind()]:
        name = str(raw["name"])
        ids = [name, *(raw.get("aliases") or ())]
        seen: dict[str, None] = {}
        for kind_id in ids:
            seen.setdefault(kind_id, None)
        index[kid.bare(name)] = list(seen)
    return index


def _canonicalize(raw: dict[str, Any]) -> dict[str, Any]:
    """Give a built-in kind its CANONICAL namespaced id, keeping every previous
    spelling as an alias."""
    bare = kid.bare(str(raw["name"]))
    out = dict(raw)
    out["name"] = kid.NAMESPACE + bare
    seen: dict[str, None] = {}
    for alias in [*kid.builtin_aliases(bare), *(raw.get("aliases") or ())]:
        seen.setdefault(alias, None)
    out["aliases"] = list(seen)
    return out


def kinds() -> list[dict[str, Any]]:
    """The raw kind literals, with canonical namespaced ids and bare aliases."""
    return [_canonicalize(raw) for raw in _KIND_LITERALS()]


def structural_kinds() -> list[dict[str, Any]]:
    """Kinds the engine handles specially.

    ``note`` is never executed; ``subgraph`` runs a nested flow. Neither is part
    of the TypeScript ``builtin.ts`` registration, so they are opt-in.
    """
    return [_canonicalize(raw) for raw in _STRUCTURAL_LITERALS()]


def agent_kind() -> dict[str, Any]:
    """The ``agent`` kind -- an LLM agent with tools and bounded multi-step reasoning.

    Not part of the TypeScript ``builtin.ts`` mirror, so it is opt-in. Declared
    here (rather than omitted) so :func:`kind_id_index` knows its aliases: an
    executor bound for it must expand the same way every other builtin does.
    """
    return _canonicalize(
        {
            "name": "agent",
            "category": "ai",
            "label": "Agent",
            "icon": "*",
            "description": "LLM agent with tools + multi-step reasoning.",
            "configSchema": [
                {
                    "type": "text",
                    "key": "model",
                    "label": "Model",
                    "required": True,
                    "placeholder": "claude-sonnet-5-5",
                },
                {"type": "textarea", "key": "system", "label": "System prompt", "rows": 4},
                {
                    "type": "expression",
                    "key": "prompt",
                    "label": "Task",
                    "required": True,
                    "example": "{{ $json.task }}",
                },
                {
                    "type": "json",
                    "key": "tools",
                    "label": "Tools (JSON)",
                    "description": "Tool definitions the agent may call.",
                },
                {
                    "type": "number",
                    "key": "max_steps",
                    "label": "Max steps",
                    "default": 3,
                    "min": 1,
                    "max": 20,
                },
                {
                    "type": "number",
                    "key": "temperature",
                    "label": "Temperature",
                    "min": 0,
                    "max": 2,
                    "step": 0.1,
                    # No default: a sampling parameter is sent only when the author
                    # sets one. Current Anthropic models reject `temperature`.
                },
            ],
        }
    )


_HTTP_METHOD = {
    "type": "select",
    "key": "method",
    "label": "Method",
    "default": "GET",
    "required": True,
    "options": [
        {"value": "GET", "label": "GET"},
        {"value": "POST", "label": "POST"},
        {"value": "PUT", "label": "PUT"},
        {"value": "PATCH", "label": "PATCH"},
        {"value": "DELETE", "label": "DELETE"},
    ],
}


def _KIND_LITERALS() -> list[dict[str, Any]]:  # noqa: N802 - reads as a constant table
    return [
        # ---------------- Layout ----------------
        # Never executed. The runner skips category "layout" the way the
        # TypeScript engine does, so these carry no executor and never appear
        # in topological order.
        #
        # `lane` was missing entirely until terminal lanes were ported, so a
        # graph containing the swimlane the TypeScript runtime ships failed
        # here with "No executor registered for kind=lane" -- the same
        # WorkflowSchema answering differently per runtime, which is the one
        # guarantee this package makes.
        {
            "name": "lane",
            "category": "layout",
            "label": "Lane",
            "description": "A swimlane that groups nodes. Never runs.",
            "icon": "\u25a4",
            "inputs": [],
            "outputs": [],
            "configSchema": [
                {"type": "text", "key": "title", "label": "Title", "default": "Lane"},
                {
                    "type": "select",
                    "key": "orientation",
                    "label": "Orientation",
                    "default": "horizontal",
                    "options": [
                        {"value": "horizontal", "label": "Row"},
                        {"value": "vertical", "label": "Column"},
                    ],
                },
            ],
        },
        {
            # A lane that OWNS a terminal for the length of the run.
            #
            # Visually a swimlane, and "layout" for the same reason the plain
            # lane is: a lane is not a step. What is new is that it DECLARES a
            # resource. The runtime opens its terminal lazily, when the first
            # terminal node inside it runs, and closes it when the run ends --
            # so a graph that never reaches a terminal node never spawns a
            # process, and one that does gets exactly one session however many
            # nodes use it.
            #
            # Membership is `parentId`, which persists into the WorkflowSchema.
            # That is what lets this runtime resolve the same grouping the
            # canvas shows, with no second association to keep in sync.
            "name": "terminal_lane",
            "category": "layout",
            "label": "Terminal lane",
            "description": (
                "A lane that owns one terminal. Opens at the first terminal node, "
                "closes when the run ends."
            ),
            "icon": "\u25a3",
            "inputs": [],
            "outputs": [],
            "configSchema": [
                {"type": "text", "key": "title", "label": "Title", "default": "Terminal"},
                {
                    "type": "text",
                    "key": "command",
                    "label": "Command",
                    "placeholder": "Leave empty for the default shell",
                },
                {
                    "type": "text",
                    "key": "cwd",
                    "label": "Working directory",
                    "placeholder": "Host default",
                },
                {"type": "keyvalue", "key": "env", "label": "Environment"},
            ],
        },
        # ---------------- Terminal ----------------
        # All three live inside a terminal lane and talk to the session that
        # lane owns; outside one they abort by name rather than opening a shell
        # of their own. Async, so they need FlowRunner.arun().
        {
            "name": "terminal_run",
            "category": "io",
            "label": "Run in terminal",
            "description": "Run a shell command in the lane's terminal and wait for its exit code.",
            "icon": "$",
            "inputs": [{"id": "in"}],
            "outputs": [{"id": "out", "label": "output"}],
            "configSchema": [
                {
                    "type": "textarea",
                    "key": "command",
                    "label": "Command",
                    "rows": 3,
                    "required": True,
                    "placeholder": "pytest -q",
                    "description": (
                        "Runs in the lane's shell, so cd and exported variables persist "
                        "between nodes. SHELL ONLY -- a TUI never returns to a prompt, so "
                        "use Send + Await for one."
                    ),
                },
                {
                    "type": "number",
                    "key": "timeoutMs",
                    "label": "Timeout (ms)",
                    "default": 120000,
                },
                {
                    "type": "switch",
                    "key": "failOnNonZero",
                    "label": "Fail the run on a non-zero exit",
                    "default": True,
                    "description": (
                        "On by default. Turning it off means a failed command lets the run "
                        "report success -- read the exit code on the output port and branch "
                        "on it instead."
                    ),
                },
            ],
        },
        {
            "name": "terminal_send",
            "category": "io",
            "label": "Send to terminal",
            "description": (
                "Type text at whatever is running in the lane's terminal, without waiting."
            ),
            "icon": "\u2328",
            "inputs": [{"id": "in"}],
            "outputs": [{"id": "out", "label": "sent"}],
            "configSchema": [
                {
                    "type": "textarea",
                    "key": "text",
                    "label": "Text",
                    "rows": 4,
                    "placeholder": "Summarise the failing test and propose a fix.",
                    "description": (
                        "What to type. This is how a graph prompts an agent TUI such as "
                        "Claude Code or Codex."
                    ),
                },
                {
                    "type": "switch",
                    "key": "submit",
                    "label": "Press Enter",
                    "default": True,
                    "description": (
                        "Off leaves the text on the input line -- useful for building one "
                        "up across several nodes."
                    ),
                },
                {
                    "type": "switch",
                    "key": "clearFirst",
                    "label": "Forget earlier output first",
                    "default": False,
                    "description": (
                        "Discards anything the terminal said before this send, so a "
                        "following Await cannot match a leftover prompt."
                    ),
                },
            ],
        },
        {
            "name": "terminal_await",
            "category": "io",
            "label": "Await terminal output",
            "description": "Wait until the lane's terminal prints something that matches.",
            "icon": "\u23f1",
            "inputs": [{"id": "in"}],
            "outputs": [{"id": "out", "label": "output"}],
            "configSchema": [
                {
                    "type": "text",
                    "key": "pattern",
                    "label": "Wait for",
                    "required": True,
                    "placeholder": "esc to interrupt",
                    "description": (
                        "Matched against the output with colour codes already stripped, "
                        "so match what you SEE."
                    ),
                },
                {
                    "type": "select",
                    "key": "mode",
                    "label": "Match as",
                    "default": "text",
                    "options": [
                        {"value": "text", "label": "Plain text"},
                        {"value": "regex", "label": "Regular expression"},
                    ],
                    "description": (
                        "Regex mode also returns capture groups, which is how a value gets "
                        "out of a prompt."
                    ),
                },
                {
                    "type": "number",
                    "key": "timeoutMs",
                    "label": "Timeout (ms)",
                    "default": 120000,
                },
                {
                    "type": "select",
                    "key": "onTimeout",
                    "label": "If it never appears",
                    "default": "fail",
                    "options": [
                        {"value": "fail", "label": "Fail the run"},
                        {"value": "continue", "label": "Continue with matched: false"},
                    ],
                    "description": (
                        "Failing is the default. Continuing lets the next node type at a "
                        "process that never became ready while the run still reports "
                        "success, so it has to be asked for."
                    ),
                },
            ],
        },
        # ---------------- Triggers ----------------
        {
            "name": "manual_trigger",
            # trigger.py:19 returns ctx.inputs -- the raw MAP, not the "in"
            # port. Flat at an entry point, port-keyed the moment the node has
            # an inbound edge, which is why this is not "input".
            "emits": "input-map-merged",
            "category": "trigger",
            "label": "Manual",
            "description": "Entry point fired when the user clicks Run.",
            "icon": "⚡",
            "inputs": [],
            "outputs": [{"id": "out"}],
        },
        {
            "name": "webhook_trigger",
            "category": "trigger",
            "label": "Webhook",
            "description": "Triggered by an inbound HTTP request to a host-provided URL.",
            "icon": "\U0001f4e1",
            "inputs": [],
            "outputs": [{"id": "out", "label": "payload"}],
            "configSchema": [
                {
                    "type": "text",
                    "key": "path",
                    "label": "Path",
                    "placeholder": "/hooks/my-flow",
                    "required": True,
                },
                {
                    "type": "select",
                    "key": "method",
                    "label": "Method",
                    "default": "POST",
                    "options": [
                        {"value": "POST", "label": "POST"},
                        {"value": "GET", "label": "GET"},
                    ],
                },
                {
                    "type": "credential",
                    "key": "secret",
                    "label": "Verifying secret",
                    "credentialType": "webhook_secret",
                },
            ],
        },
        {
            "name": "schedule_trigger",
            "outputShape": [
                {
                    "path": "cron",
                    "type": "string",
                    "description": "The cron expression that fired.",
                },
                {
                    "path": "timezone",
                    "type": "string",
                    "description": "The timezone it was evaluated in.",
                },
            ],
            # Read from trigger.py:38-44 -- out.update(ctx.inputs) at the TOP level.
            "emits": "input-map-merged",
            "category": "trigger",
            "label": "Schedule",
            "description": "Fires on a cron schedule (host-implemented).",
            "icon": "⏱",
            "inputs": [],
            "outputs": [{"id": "out"}],
            "configSchema": [
                {
                    "type": "text",
                    "key": "cron",
                    "label": "Cron",
                    "placeholder": "*/5 * * * *",
                    "required": True,
                    "description": "Standard 5-field cron expression.",
                },
                {
                    "type": "text",
                    "key": "timezone",
                    "label": "Timezone",
                    "placeholder": "UTC",
                    "default": "UTC",
                },
            ],
        },
        {
            "name": "user_input",
            # Emits exactly the field keys its author defined -- no static list
            # can know them. human.py:29-32 returns the submitted `values`,
            # which the host fills from these declared fields.
            "outputShape": lambda config: [
                {
                    "path": str(f.get("key", "")),
                    "type": "unknown",
                    "description": str(f.get("label", "")),
                }
                for f in (config.get("fields") or [])
            ],
            "category": "human",
            "label": "User Input",
            "description": "Pause the flow until the user submits the configured form.",
            "icon": "✎",
            "pausesForHuman": "input",
            "inputs": [{"id": "in"}],
            "outputs": [{"id": "out", "label": "values"}],
            "configSchema": [
                {
                    "type": "text",
                    "key": "title",
                    "label": "Form title",
                    "default": "Need your input",
                },
                {
                    "type": "json",
                    "key": "fields",
                    "label": "Fields (JSON)",
                    "language": "json",
                    "rows": 6,
                    "default": [{"key": "answer", "label": "Your answer", "type": "textarea"}],
                },
                {
                    "type": "switch",
                    "key": "autoAnswerFromInput",
                    "label": "Let an incoming value answer this",
                    "default": False,
                    "description": (
                        "Off by default: this node pauses for a person even when something "
                        "already put a value on its input. Turn it on for a step that is a "
                        "form when a human is present and a pass-through when an upstream "
                        "node already produced the answer."
                    ),
                },
            ],
        },
        # ---------------- Logic ----------------
        {
            "name": "branch",
            # Read from logic.py:37 -- Port.branch(port, ctx.input('in', ctx.inputs)).
            "emits": "input",
            "category": "logic",
            "label": "Branch",
            "description": "Multi-way branch on a condition or value.",
            "icon": "◇",
            "inputs": [{"id": "in"}],
            "outputs": [{"id": "true", "label": "true"}, {"id": "false", "label": "false"}],
            "configSchema": [
                {
                    "type": "expression",
                    "key": "condition",
                    "label": "Condition",
                    "description": (
                        "String values must be {{ }}-wrapped expressions; "
                        "bare strings and unclosed templates abort the run."
                    ),
                    "example": "{{ $json.active }}",
                    "required": True,
                }
            ],
        },
        {
            "name": "switch_case",
            # Read from logic.py:58 -- Port.only(port, ctx.input('in', ctx.inputs)).
            "emits": "input",
            "category": "logic",
            "label": "Switch",
            "description": "Route to one of N labelled outputs based on a key.",
            "icon": "⤳",
            "inputs": [{"id": "in"}],
            "outputs": [
                {"id": "case_a", "label": "a"},
                {"id": "case_b", "label": "b"},
                {"id": "default", "label": "default"},
            ],
            "configSchema": [
                {
                    "type": "expression",
                    "key": "value",
                    "label": "Switch on",
                    "description": (
                        "String values must be {{ }}-wrapped expressions; "
                        "bare strings and unclosed templates abort the run."
                    ),
                    "example": "{{ $json.kind }}",
                    "required": True,
                },
                {
                    "type": "json",
                    "key": "cases",
                    "label": "Cases (JSON)",
                    "default": {"a": "case_a", "b": "case_b"},
                },
            ],
        },
        {
            "name": "for_each",
            # Read from logic.for_each. `results` and `failures` are the WIRED
            # shape -- what a lane produces when `item` is connected. Declared
            # unconditionally because a declaration describes the kind, not one
            # graph's use of it, and because the shared table requires them:
            # fancy-conformance 0.30.0 added `results` and 0.31.0 `failures`,
            # both BREAKING, so a runtime that has not implemented iteration
            # fails there rather than reporting surface parity it lacks.
            "outputShape": [
                {"path": "items", "type": "array", "description": "The list that was iterated."},
                {
                    "path": "results",
                    "type": "array",
                    "description": (
                        "One entry per item, in item order: that iteration's node outputs keyed "
                        "by node id, so a lane node's field is `results.0.<node-id>.<field>` "
                        "(e.g. `{{ in.results.0.score-1.total }}`). A failed item's entry is "
                        "None; its error is in `failures`."
                    ),
                },
                {
                    "path": "failures",
                    "type": "array",
                    "description": "{index, item, error} for each item whose lane failed.",
                },
                {"path": "count", "type": "number", "description": "How many items it held."},
            ],
            "category": "logic",
            "label": "For Each",
            "description": (
                "Wire `item` to a lane and it runs once per item, aggregating `results` "
                "and `failures` on `done`. Each `results` entry is that iteration's node "
                "outputs keyed by node id (`results.0.<node-id>.<field>`), and None for a "
                "failed item. Leave `item` unwired (or set `mode: collect`) and it just "
                "publishes the list and its size -- one node, one checkpoint."
            ),
            "icon": "↻",
            "inputs": [{"id": "in"}],
            "outputs": [{"id": "item", "label": "item"}, {"id": "done", "label": "done"}],
            "configSchema": [
                {
                    "type": "expression",
                    "key": "source",
                    "label": "List",
                    "example": "{{ $json.users }}",
                    "required": True,
                },
                {
                    "type": "number",
                    "key": "concurrency",
                    "label": "Concurrency",
                    "default": 1,
                    "min": 1,
                    "max": 50,
                },
            ],
        },
        {
            "name": "subflow",
            "category": "logic",
            "label": "SubFlow",
            "description": (
                "Run another workflow and bring its result - or its live progress - "
                "back into this one."
            ),
            "icon": "⧉",
            "inputs": [{"id": "in"}],
            # The `stream` port only exists when something streams; see
            # Subflow.ports() for the config-derived set.
            "outputs": [{"id": "out", "label": "result"}],
            "configSchema": [
                {
                    "type": "text",
                    "key": "workflow",
                    "label": "Workflow",
                    "required": True,
                    "placeholder": "onboarding-v2",
                    "description": "Reference resolved by the host's WorkflowResolver.",
                },
                {
                    "type": "number",
                    "key": "version",
                    "label": "Pin to version",
                    "description": (
                        "Optional. Leave blank to always run the child current version. "
                        "Pinning fails the run loudly if the child has moved on. Without "
                        "it, someone edits the child and this flow silently runs different "
                        "logic."
                    ),
                },
                {
                    "type": "select",
                    "key": "mode",
                    "label": "Return",
                    "default": "output",
                    "options": [
                        {"value": "output", "label": "Output when it finishes"},
                        {"value": "stream", "label": "Stream progress as it runs"},
                        {"value": "both", "label": "Both - stream, then output"},
                    ],
                    "description": (
                        "Streaming adds a second port so a parent can show progress "
                        "instead of a spinner."
                    ),
                },
                {
                    "type": "json",
                    "key": "inputs",
                    "label": "Input mapping",
                    "description": (
                        "Entry-point inputs for the child run. Omit to pass this node's "
                        "inputs straight through."
                    ),
                },
                {
                    "type": "number",
                    "key": "maxDepth",
                    "label": "Max nesting depth",
                    "default": structural.DEFAULT_MAX_DEPTH,
                    "min": 1,
                    "max": 32,
                    "description": "Guards against a workflow referencing itself.",
                },
            ],
        },
        {
            "name": "merge",
            # logic.py:92-94 -- "merge" unions every dict input at the TOP level;
            # "concat" builds a list instead, whose elements are not addressable
            # as fields. So concat declares NOTHING: [] would claim "emits no
            # fields" of a kind that emits a list, which is false and would
            # refuse every reference.
            "emits": lambda config: (
                None if str(config.get("mode", "merge")) == "concat" else "inputs-merged"
            ),
            "category": "logic",
            "label": "Merge",
            "description": "Combine multiple inputs into one object or array.",
            "icon": "⊕",
            "inputs": [{"id": "a"}, {"id": "b"}],
            "outputs": [{"id": "out"}],
            "configSchema": [
                {
                    "type": "select",
                    "key": "mode",
                    "label": "Mode",
                    "default": "merge",
                    "options": [
                        {"value": "merge", "label": "Object merge"},
                        {"value": "concat", "label": "Array concat"},
                    ],
                }
            ],
        },
        {
            "name": "wait",
            # Read from logic.py:133.
            "outputShape": [
                {"path": "waited", "type": "string", "description": "Which wait mode ran."},
                {"path": "duration", "type": "number", "description": "How long it waited."},
                {
                    "path": "input",
                    "type": "unknown",
                    "description": "The value that arrived, carried forward.",
                },
            ],
            "category": "logic",
            "label": "Wait",
            "description": "Sleep or wait for an external event.",
            "icon": "⏸",
            "configSchema": [
                {
                    "type": "select",
                    "key": "mode",
                    "label": "Mode",
                    "default": "duration",
                    "options": [
                        {"value": "duration", "label": "Duration"},
                        {"value": "until", "label": "Until timestamp"},
                        {"value": "event", "label": "External event"},
                    ],
                },
                {
                    "type": "text",
                    "key": "duration",
                    "label": "Duration",
                    "placeholder": "5s, 10m, 1h",
                    "description": "Used when mode = duration.",
                },
            ],
        },
        {
            "name": "transform",
            # logic.transform has THREE outputs, chosen by logic.transform_path:
            # the expression's shape, a freshly built object (no relation --
            # under-claiming is free), or the input untouched. So the RELATION
            # itself depends on config, and reads the same function the
            # executor does so the two cannot disagree.
            "emits": lambda config: _TRANSFORM_EMITS[logic.transform_path(config or {})],
            "category": "logic",
            "label": "Transform",
            "description": "Reshape data with an expression.",
            "icon": "ƒ",
            # The same three keys, defaults and types as the TypeScript kind,
            # because the TypeScript editor writes the config this validates.
            "configSchema": [
                {
                    "type": "select",
                    "key": "mode",
                    "label": "Build the output",
                    "default": "fields",
                    "options": [
                        {"value": "fields", "label": "Field by field"},
                        {"value": "expression", "label": "One expression"},
                    ],
                },
                {
                    "type": "repeater",
                    "key": "fields",
                    "label": "Output fields",
                    "description": "Each row becomes a key on the result.",
                    "titleKey": "key",
                    "addLabel": "Add field",
                    # The default row is blank and the executor skips a row
                    # with no key, so an untouched row is a placeholder.
                    "skipBlankRows": True,
                    "fields": [
                        {
                            "type": "text",
                            "key": "key",
                            "label": "Key",
                            "required": True,
                            "placeholder": "name",
                        },
                        {
                            "type": "expression",
                            "key": "value",
                            "label": "Value",
                            "example": "{{ $json.first }}",
                            "required": True,
                        },
                    ],
                    "default": [{"key": "", "value": ""}],
                },
                {
                    "type": "expression",
                    "key": "expression",
                    "label": "Expression (advanced)",
                    "example": "{{ $json.user }}",
                    "description": (
                        "Used when the mode above is set to one expression. It is one {{ path }}: "
                        "object literals and operators are not evaluated. To build an object, use "
                        "the fields mode."
                    ),
                },
            ],
        },
        # ---------------- Data ----------------
        {
            "name": "memory_store",
            "category": "data",
            "label": "Memory Store",
            "description": "Read or write per-conversation memory.",
            "icon": "\U0001f9e0",
            "configSchema": [
                {
                    "type": "select",
                    "key": "operation",
                    "label": "Operation",
                    "required": True,
                    "default": "read",
                    "options": [
                        {"value": "read", "label": "Read"},
                        {"value": "write", "label": "Write"},
                        {"value": "append", "label": "Append"},
                    ],
                },
                {
                    "type": "text",
                    "key": "key",
                    "label": "Key",
                    "placeholder": "user.preferences",
                    "required": True,
                },
                {
                    "type": "expression",
                    "key": "value",
                    "label": "Value (write/append only)",
                    "example": "{{ $json }}",
                },
                {
                    "type": "credential",
                    "key": "store",
                    "label": "Memory store",
                    "credentialType": "memory_store",
                },
            ],
        },
        {
            "name": "data_store",
            "category": "data",
            "label": "Data Store",
            "description": "Key-value or table read/write against a host store.",
            "icon": "\U0001f5c3",
            "configSchema": [
                {
                    "type": "select",
                    "key": "operation",
                    "label": "Operation",
                    "required": True,
                    "default": "get",
                    "options": [
                        {"value": "get", "label": "Get"},
                        {"value": "set", "label": "Set"},
                        {"value": "delete", "label": "Delete"},
                        {"value": "query", "label": "Query"},
                        {"value": "list", "label": "List"},
                    ],
                },
                {"type": "text", "key": "table", "label": "Table / collection", "required": True},
                {"type": "text", "key": "key", "label": "Key"},
                {
                    "type": "json",
                    "key": "where",
                    "label": "Where (JSON)",
                    "description": "For query/list operations.",
                },
                {
                    "type": "expression",
                    "key": "value",
                    "label": "Value (set only)",
                    "example": "{{ $json }}",
                },
                {
                    "type": "credential",
                    "key": "store",
                    "label": "Data store",
                    "credentialType": "data_store",
                },
            ],
        },
        {
            "name": "variable",
            # Read from data.py:97 -- expr.evaluate(ctx.option('value'), ctx.inputs).
            "emits": "expression:value",
            "category": "data",
            "label": "Variable",
            "description": "Workflow-scoped value used by other nodes.",
            "icon": "\U0001d4cd",
            "configSchema": [
                {"type": "text", "key": "name", "label": "Name", "required": True},
                {"type": "expression", "key": "value", "label": "Value", "required": True},
            ],
        },
        # ---------------- AI ----------------
        {
            "name": "llm_call",
            # Config-dependent: `data` exists only when the author asked for a
            # schema (ai.py:37 reads response_schema; ai.py:80 sets `data`). The
            # rest is the client contract -- text always, usage/raw when the
            # provider reports them.
            "outputShape": lambda config: [
                f
                for f in (
                    {"path": "text", "type": "string", "description": "The model's completion."},
                    (
                        {
                            "path": "data",
                            "type": "unknown",
                            "description": "The parsed, schema-checked result.",
                        }
                        if config.get("response_schema")
                        else None
                    ),
                    {
                        "path": "usage",
                        "type": "object",
                        "description": "Token counts, when the provider reports them.",
                    },
                    {
                        "path": "raw",
                        "type": "unknown",
                        "description": "The provider's untouched response.",
                    },
                )
                if f is not None
            ],
            "category": "ai",
            "label": "LLM Call",
            "description": "Send a prompt + context to a model and receive a response.",
            "icon": "✦",
            "configSchema": [
                {
                    "type": "select",
                    "key": "provider",
                    "label": "Provider",
                    "default": "anthropic",
                    "options": [
                        {"value": "anthropic", "label": "Anthropic"},
                        {"value": "openai", "label": "OpenAI"},
                        {"value": "custom", "label": "Custom"},
                    ],
                },
                {
                    "type": "text",
                    "key": "model",
                    "label": "Model",
                    "placeholder": "claude-sonnet-5-5",
                    "required": True,
                },
                {"type": "textarea", "key": "system", "label": "System prompt", "rows": 4},
                {
                    "type": "expression",
                    "key": "prompt",
                    "label": "User prompt",
                    "example": "{{ $json.question }}",
                    "required": True,
                },
                {
                    "type": "number",
                    "key": "temperature",
                    "label": "Temperature",
                    "min": 0,
                    "max": 2,
                    "step": 0.1,
                    # No default: a sampling parameter is sent only when the author
                    # sets one. Current Anthropic models reject `temperature`.
                },
                {
                    "type": "number",
                    "key": "max_tokens",
                    "label": "Max tokens",
                    "min": 1,
                    "max": 8192,
                    "default": 1024,
                },
                {
                    "type": "json",
                    "key": "tools",
                    "label": "Tools (JSON)",
                    "description": "Optional Anthropic-style tool definitions.",
                },
                {
                    "type": "credential",
                    "key": "credential",
                    "label": "API credential",
                    "credentialType": "llm_credential",
                },
            ],
        },
        {
            # Renamed from `llm_branch`: the node picks one of N NAMED ROUTES,
            # it is not a two-way branch, and the id now matches the label and
            # the `routes[]` config. Every previously-shipped id stays an alias,
            # so graphs already carrying `llm_branch` keep resolving. Config
            # keys are unchanged.
            "name": "llm_router",
            # Read from ai.py:229.
            "outputShape": [
                {"path": "route", "type": "string", "description": "The port the model chose."},
                {"path": "reason", "type": "string", "description": "Why the model chose it."},
                {
                    "path": "input",
                    "type": "unknown",
                    "description": "The value that arrived, carried forward.",
                },
            ],
            "category": "ai",
            "label": "LLM Router",
            "aliases": ["llm_branch", "@fancy/llm_branch"],
            "description": "Let a model choose which route the flow takes.",
            "icon": "✧",
            "inputs": [{"id": "in"}],
            # The static ports here are the DEFAULT-config shape; real ports
            # come from the node's own `routes` via LlmRouter.ports().
            "outputs": [
                {"id": "a", "label": "a"},
                {"id": "b", "label": "b"},
                {"id": "fallback", "label": "fallback"},
            ],
            "configSchema": [
                {
                    "type": "textarea",
                    "key": "system",
                    "label": "System prompt",
                    "rows": 3,
                    "description": "Optional framing for the routing decision.",
                },
                {
                    "type": "expression",
                    "key": "prompt",
                    "label": "What to route on",
                    "required": True,
                    "example": "{{ $json.message }}",
                },
                {
                    "type": "json",
                    "key": "routes",
                    "label": "Routes",
                    "description": (
                        "The model picks exactly one. Descriptions are what it chooses "
                        "between - make them distinct."
                    ),
                    "default": [
                        {
                            "port": "a",
                            "description": "Describe when the model should pick this route.",
                        },
                        {
                            "port": "b",
                            "description": "Describe when the model should pick this route.",
                        },
                    ],
                },
                {
                    "type": "select",
                    "key": "provider",
                    "label": "Provider",
                    "default": "anthropic",
                    "options": [
                        {"value": "anthropic", "label": "Anthropic"},
                        {"value": "openai", "label": "OpenAI"},
                        {"value": "custom", "label": "Custom"},
                    ],
                },
                {
                    "type": "text",
                    "key": "model",
                    "label": "Model",
                    "placeholder": "claude-sonnet-5-5",
                },
                {
                    "type": "switch",
                    "key": "fallback",
                    "label": "Add a `fallback` port",
                    "default": True,
                    "description": ("Where the flow goes if the model returns no usable route."),
                },
                {
                    "type": "credential",
                    "key": "credential",
                    "label": "API credential",
                    "credentialType": "llm_credential",
                },
            ],
        },
        {
            "name": "tool_use",
            "category": "ai",
            "label": "Tool Use",
            "description": "Hand control to a host-registered tool by name.",
            "icon": "\U0001f6e0",
            "configSchema": [
                {
                    "type": "text",
                    "key": "tool",
                    "label": "Tool name",
                    "placeholder": "search_index",
                    "required": True,
                },
                {
                    "type": "expression",
                    "key": "args",
                    "label": "Arguments",
                    "example": "{{ $json }}",
                    "description": (
                        "One {{ path }} to an object holding the arguments. Object literals are "
                        "not evaluated: build the object in a transform step (fields mode) first, "
                        "then point here."
                    ),
                },
            ],
        },
        {
            "name": "embed_search",
            # Read from ai.py:266.
            "outputShape": [
                {"path": "query", "type": "string", "description": "The query that was embedded."},
                {
                    "path": "matches",
                    "type": "array",
                    "description": "Vector-store hits for the query.",
                },
            ],
            "category": "ai",
            "label": "Embed & Search",
            "description": "Embed a query and search a vector store.",
            "icon": "✺",
            "configSchema": [
                {
                    "type": "expression",
                    "key": "query",
                    "label": "Query",
                    "required": True,
                    "example": "{{ $json.question }}",
                },
                {
                    "type": "number",
                    "key": "topK",
                    "label": "Top K",
                    "default": 5,
                    "min": 1,
                    "max": 50,
                },
                {
                    "type": "credential",
                    "key": "vectorStore",
                    "label": "Vector store",
                    "credentialType": "vector_store",
                },
            ],
        },
        # ---------------- IO ----------------
        {
            "name": "api_request",
            # Read from io_.py:39 -- the HttpClient result, which webhook_out reads as status/body.
            "outputShape": [
                {"path": "status", "type": "number", "description": "HTTP status code."},
                {"path": "headers", "type": "object", "description": "Response headers."},
                {"path": "body", "type": "unknown", "description": "Parsed response body."},
            ],
            "category": "io",
            "label": "API Request",
            "description": "HTTP request to any URL.",
            "icon": "↔",
            "configSchema": [
                _HTTP_METHOD,
                {
                    "type": "text",
                    "key": "url",
                    "label": "URL",
                    "placeholder": "https://api.example.com/...",
                    "required": True,
                },
                {
                    "type": "json",
                    "key": "headers",
                    "label": "Headers",
                    "default": {"content-type": "application/json"},
                },
                {"type": "json", "key": "body", "label": "Body"},
                {
                    "type": "credential",
                    "key": "auth",
                    "label": "Auth",
                    "credentialType": "api_credential",
                },
            ],
        },
        {
            "name": "webhook_out",
            # Read from io_.py:57-61.
            "outputShape": [
                {
                    "path": "sent",
                    "type": "boolean",
                    "description": "True once the request was made.",
                },
                {
                    "path": "status",
                    "type": "number",
                    "description": "HTTP status, when the transport reported one.",
                },
                {
                    "path": "response",
                    "type": "unknown",
                    "description": "The response body, when there was one.",
                },
            ],
            "category": "io",
            "label": "Send Webhook",
            "description": "POST a payload to a configured URL.",
            "icon": "↗",
            "configSchema": [
                {"type": "text", "key": "url", "label": "URL", "required": True},
                {"type": "json", "key": "headers", "label": "Headers"},
                {
                    "type": "expression",
                    "key": "payload",
                    "label": "Payload",
                    "required": True,
                    "example": "{{ $json }}",
                },
            ],
        },
        # ---------------- Human ----------------
        {
            "name": "human_approval",
            # Read from human.py:39 -- Port.branch(..., ctx.input('in', ctx.inputs)).
            "emits": "input",
            "category": "human",
            "label": "Human Approval",
            "description": "Pause until a human approves or denies.",
            "icon": "✓",
            "pausesForHuman": "approval",
            "inputs": [{"id": "in"}],
            "outputs": [
                {"id": "approved", "label": "approved"},
                {"id": "denied", "label": "denied"},
            ],
            "configSchema": [
                {
                    "type": "text",
                    "key": "title",
                    "label": "Approval title",
                    "default": "Approve action",
                },
                {
                    "type": "textarea",
                    "key": "description",
                    "label": "Description for approver",
                    "rows": 3,
                },
                {
                    "type": "credential",
                    "key": "channel",
                    "label": "Notify channel",
                    "credentialType": "notify_channel",
                },
                {
                    "type": "switch",
                    "key": "autoAnswerFromInput",
                    "label": "Let an incoming value approve this",
                    "default": False,
                    "description": (
                        "Off by default. Turning it on means the graph, not a person, can "
                        "approve - an upstream value on the approved port decides and the "
                        "gate never pauses. Weigh this harder than on a form."
                    ),
                },
            ],
        },
        {
            "name": "notify",
            # Read from human.py:56.
            "outputShape": [
                {
                    "path": "sent",
                    "type": "boolean",
                    "description": "True once the message was handed to the channel.",
                },
                {"path": "channel", "type": "string", "description": "The channel it went to."},
                {"path": "to", "type": "string", "description": "The recipient."},
                {"path": "message", "type": "string", "description": "The rendered message."},
            ],
            "category": "human",
            "label": "Notify",
            "description": "Send a message via Slack / email / SMS / etc.",
            "icon": "\U0001f514",
            "configSchema": [
                {
                    "type": "select",
                    "key": "channel",
                    "label": "Channel",
                    "default": "slack",
                    "options": [
                        {"value": "slack", "label": "Slack"},
                        {"value": "email", "label": "Email"},
                        {"value": "sms", "label": "SMS"},
                        {"value": "discord", "label": "Discord"},
                    ],
                },
                {"type": "text", "key": "to", "label": "To", "required": True},
                {
                    "type": "expression",
                    "key": "message",
                    "label": "Message",
                    "required": True,
                    "example": "{{ $json.summary }}",
                },
            ],
        },
        # ---------------- Output ----------------
        {
            "name": "output",
            # Read from output.py:16 -- returns ctx.input('in', ctx.inputs).
            "emits": "input",
            "category": "output",
            "label": "Output",
            "description": "Terminal node - captures the workflow's result.",
            "icon": "●",
            "inputs": [{"id": "in"}],
            "outputs": [],
        },
        {
            "name": "log",
            # Read from output.py:24.
            "outputShape": [
                {
                    "path": "logged",
                    "type": "string",
                    "description": "The message that was written.",
                },
                {"path": "level", "type": "string", "description": "The level it was written at."},
            ],
            "category": "output",
            "label": "Log",
            "description": "Send to the run feed.",
            "icon": "≡",
            "inputs": [{"id": "in"}],
            "outputs": [],
            "configSchema": [
                {
                    "type": "select",
                    "key": "level",
                    "label": "Level",
                    "default": "info",
                    "options": [
                        {"value": "info", "label": "info"},
                        {"value": "warn", "label": "warn"},
                        {"value": "error", "label": "error"},
                    ],
                },
                {
                    "type": "expression",
                    "key": "message",
                    "label": "Message",
                    "required": True,
                    "example": "{{ $json }}",
                },
            ],
        },
    ]


def _STRUCTURAL_LITERALS() -> list[dict[str, Any]]:  # noqa: N802
    return [
        {
            "name": "note",
            "category": "custom",
            "label": "Note",
            "description": "A canvas annotation. Never executed.",
            "icon": "\U0001f5d2",
            "inputs": [],
            "outputs": [],
        },
        {
            "name": "subgraph",
            "category": "custom",
            "label": "Subgraph",
            "description": "Runs a nested workflow.",
            "icon": "▣",
            "inputs": [{"id": "in"}],
            "outputs": [{"id": "out"}],
            "configSchema": [
                {
                    "type": "json",
                    "key": "graph",
                    "label": "Nested workflow (WorkflowSchema)",
                }
            ],
        },
    ]
