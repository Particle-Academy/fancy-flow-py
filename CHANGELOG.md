# Changelog

All notable changes to `fancy-flow` (Python) are documented here, in
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.

This package is pre-1.0, so **breaking changes land in MINOR releases**. The
version number is not a promise it can yet keep; the entries are.

## [Unreleased]

### Added

- Test-only routing and subflow coverage from the released fancy-conformance 0.72.0 fixtures: host-supplied workflow definitions and route choices, with controls that detect ignored inputs. Runtime code is unchanged.

### Changed

- Tests: pin fancy-conformance 0.72.0 in CI and the suite version guard, and remove the temporary fixture checkout. Local tests can use the released PyPI distribution. No runtime change; nothing to do.
- Tests: the fancy-conformance pin moved from 0.70.0 to 0.71.0 (dev-only). No runtime change; nothing to do.
- Tests: the fancy-conformance pin moved from 0.69.0 to 0.70.0 (dev-only). No runtime change; nothing to do.

## [0.30.4] - 2026-12-26

### Changed

- Tests: the fancy-conformance pin moved from 0.64.0 to 0.69.0 (dev-only). No runtime change; nothing to do.
- CI: the fancy-conformance pin moved v0.62.0 to v0.64.0 (CI checkout ref and `PINNED_SUITE_VERSION`). CI-only; no runtime change, nothing to do.

### Fixed

- **Docs:** `initial_inputs` is described as the fields each entry node receives, keyed by node id. The old text said "node id then port", which read as if the data had to be wrapped in a port name; a path built that way is empty for a real start. Text only; nothing to do.
- **Catalogue examples are ones the engine can evaluate.** Two were not: `tool_use` arguments and
  `transform` expression mode. They used object
  literals or operators, but `{{ }}` resolves one path and nothing else, so a
  copied example gave the node nothing and reported nothing. The examples are now
  plain paths, the descriptions say how to build an object (a `transform` in
  fields mode), and a test evaluates every example. Text only: evaluation is
  unchanged. **What to do:** if a workflow copied one of them, that field has been
  empty; build the object in a `transform` step and point the field at it.
- **`for_each` now says what a `results` entry looks like.** Each entry is
  that iteration's node outputs keyed by node id, so a lane node's field is
  `results.0.<node-id>.<field>`, and a failed item's entry is None (its error
  is in `failures`). The descriptions said only "each item's lane outputs".
  An authoring agent reads them, and a lab builder wrote
  `{{ in.results.0.total }}` where the value was at
  `results.0.score-1.total`. Text only: the shape is unchanged.
  **What to do:** nothing.

## [0.30.3] - 2026-11-26

### Fixed

- **`llm_call` and `agent` no longer default `temperature` to 0.7.** The field
  had `default: 0.7`, so `default_config_for()`, an authoring tool and
  `import_workflow()` (for a node saved without a config) wrote it into nodes
  nobody had configured, and `llm_call` forwarded it to the client. Current
  Anthropic models reject a request that sets `temperature`, so such a node
  failed on its first call. No sampling parameter (`temperature`, `top_p`,
  `top_k`) now has a default: none is sent unless the author sets one. An
  explicit value still passes through unchanged; whether a provider accepts it
  is the adapter's call. The field is still declared, so authors can set it.
  **What to do:** nothing, unless you relied on the implicit 0.7; then set
  `temperature: 0.7` on the node. Saved graphs are not rewritten: a stored 0.7
  from the old default cannot be told apart from a deliberate one, so it stays
  and is still sent. Remove it from nodes that run on a model that rejects it.
- **The `model` placeholder on `llm_call`, `llm_router` and `agent` now
  suggests `claude-sonnet-5-5`.** It suggested `claude-sonnet-4-5`, which
  retires on 2026-11-30. A placeholder is only a hint and is never written into
  a node. **What to do:** nothing, unless a saved node names
  `claude-sonnet-4-5`; move it to a current model before that date.

## [0.30.2] - 2026-11-25

### Changed

- **CI: the lab-certificate gate verifies against the lab's rotated key list.**
  The lab's first signing key is retired: certificates it already issued still
  verify, and nothing new it signs ever can. Consumers do nothing.

- **Releases need a lab-run certificate.** `publish.yml` gains a read-only
  `lab-certificate` job that every publishing job needs: a tag is published only
  when the fancy-labs lab has certified that exact version and commit. Consumers
  do nothing; this changes how releases are cut, not what the package does.
- Rebranded the display name to Fancy Dev Kit (README and package description). Package names, the npm scope, URLs and the `fancy-ui` MCP id are unchanged.
- **Docs:** `AGENTS.md` is now the guide to using this package (install, its entries on the Fancy MCP catalog server, API essentials, traps). The contributor notes it held moved to `CONTRIBUTING.md`, and `CLAUDE.md` is now a symlink to it. The README points to the MCP server and to `AGENTS.md`. No code changed; nothing to do.
- CI: re-pin org third-party allowlist to 2614224
- Conformance fixtures 0.62.0: the `flow/*`, `shared/expr`, `shared/satisfies-range` and `shared/flow-run-identity` rows are now pinned at fancy-conformance 0.62.0 (was 0.32.0), in the CI checkout ref and `PINNED_SUITE_VERSION`. Test-only; no runtime change, nothing to do.

### Fixed

- **`for_each` now forwards every event its item lane emits** (parity with
  fancy-flow-php #25). Each iteration ran its lane with no event sink, so a
  status, message or log from a node inside the loop never reached the host:
  the PHP twin reported five per-item events for five items and this port
  reported none. Node-scoped events now arrive re-addressed as
  `<for_each id>/<index>/<node id>` (the id escaped as in run identities) by the
  new `RunEvent.for_parent`, the twin of PHP's `RunEvent::forParent`. A lane's
  own `run-start` / `run-end` / `run-error` are not forwarded. Nothing to do,
  unless your sink assumed every `node_id` is a top-level node: ids with a `/`
  now come from inside a loop.

## [0.30.1] - 2026-11-01

### Fixed

- **A whitespace-only key with a value was admitted and its value silently
  dropped at run time; it is now refused like an empty key.** Reported by Maipa
  against 0.30.0's twins: `transform` with `{"mode": "fields", "fields":
  [{"key": "   ", "value": "Configured synthetic value"}]}` passed
  `validate_config` with no issue, then ran as a passthrough, because the
  validator compared the key with `""` while the executor strips it and skips a
  blank one. Both now call ONE helper, `fancy_flow.registry.blank.trimmed_key`
  (`str.strip()`: every character for which `str.isspace()` is true).
  - a whitespace-only key WITH a value is refused with the empty-key message,
    `Output fields item N: Key is required`;
  - a whitespace-only key with a blank value is a skipped blank row, as the
    editor's untouched default still is;
  - a padded non-blank key is admitted and runs under the stripped key,
    unchanged;
  - the value is never stripped; expression mode and typed `{{ }}` values are
    unchanged.

  In a `skipBlankRows` repeater a `text` cell that strips to `""` is blank, for
  skipping the row and for a `required` check. Only `transform` declares
  `skipBlankRows`. Matches `@particle-academy/fancy-flow` 0.82.1.

  **What a consumer must DO:** a config that relied on this was already losing
  data, and it now errors at validation, so fix the key. Nothing else changes.

## [0.30.0] - 2026-11-01

### Added

- **`transform` fields mode** -- the editor's DEFAULT authoring path, which did
  not exist here. `transform` now declares the same three keys, defaults and
  types as `@particle-academy/fancy-flow`: `mode` (`fields` | `expression`,
  default `fields`), `fields` (rows of `{key, value}`, default one blank row)
  and an optional `expression`. In fields mode each row with a non-blank `key`
  becomes a key on the output (trimmed), its `value` resolved through `{{ }}`:
  a whole expression keeps its type, mixed text interpolates, a non-string is
  already a value, and a repeated key keeps the later value. A blank row is
  skipped, and a node with no row to write passes its input through. Expression
  mode ignores `fields`, fields mode ignores `expression`, an absent `mode`
  takes the expression when one is configured, and an unknown `mode` takes the
  fields path -- all as the reference does (`logic.transform_path`).
- **`repeater` config fields.** `ConfigField` carries `fields` (the row schema),
  `title_key`, `add_label`, `min_items`, `max_items` and `skip_blank_rows`, reads
  and writes them under the TypeScript names, and `validate_config` checks a
  repeater as TypeScript does: a list, each row an object, each row field
  required/typed, the first offending row reported.

### Fixed

- **The editor's defaults for a `transform` node are now admitted** (reported by
  Maipa against 0.29.0). `validate_config` refused
  `{"mode": "fields", "fields": [{"key": "", "value": ""}]}` with `Expression
  is required`, because this port declared ONLY a required `expression`. Invalid
  configs are still refused the way the reference refuses them: an unknown
  `mode`, `fields` that is not a list, a non-object row, a row with a value and
  no key (the executor would drop it), a non-string `expression`.
- **`transform`'s `emits` follows the path the executor takes**: `input` only
  when the input passes through, `expression:expression` only when the
  expression runs, and `None` for a built object.
- **A cyclic graph's error is now `Cycle detected in flow graph — aborting.`
  with an EM DASH**, as TypeScript, PHP and Rust write it and as
  fancy-conformance `flow/graph-runs` 0021 asserts. This port wrote an ASCII
  hyphen, which a substring check passed for every release.
- `default_config_for` hands out a COPY of a declared default, so editing one
  new node's `fields` rows can no longer change the default for the next.

**What a consumer must DO.** A graph built in the editor in fields mode now
produces the object it was built to produce here, where it used to pass its
input through unchanged; that is the fix, but if a host had come to rely on the
passthrough, set `mode: "expression"` with no expression to keep it. A host
that matched the cycle error by exact string must expect the em dash; a
substring match on `Cycle detected` is unaffected. Otherwise nothing.

## [0.29.0] - 2026-09-28

### Fixed

- **A fenced block whose string value carries a RAW control character is now
  repaired and read, and the failure message no longer guesses truncation**
  (fancy-flow-php#26, reported from a consumer's production run). A step asked
  for a Markdown document inside one JSON string field; the model put a real
  newline in it. The block was COMPLETE — only the control character was
  illegal — but every decode failure inside a fence raised one message
  asserting truncation and naming `max_tokens`.

  Two things were wrong with that, and the second is the expensive one. The
  reporter's host resolves model settings from an admin tier and refuses them on
  a node, so the remedy was impossible to follow. And they feed the exception
  message back to the model in a corrective retry — so the model was told to
  shorten a reply that was never too long, missed again, and the run died taking
  every earlier step's work with it. **A diagnosis consumed by software has to be
  right about the mechanism, not merely sympathetic.**

  Now: raw control characters inside string literals are escaped and the block is
  re-read, and the result is accepted ONLY if it then parses. Characters between
  tokens are untouched — a newline there is legal JSON. The repair cannot
  rescue a truncated block, because escaping a control character closes neither
  an unterminated string nor a missing bracket; a test pins that.

  The remaining messages follow the decoder's actual error. `max_tokens` is no
  longer the headline remedy anywhere: narrowing the schema, or splitting a long
  field into its own step, is advice every host can act on.

  **What you must DO: nothing.** A case that used to throw now parses.

## [0.28.0] - 2026-09-22

### Changed

- **BREAKING:** Bare or unclosed routing strings in `branch.condition` and
  `switch_case.value` now abort with an actionable error. Wrap bare values in
  `{{ }}` (for example, `{{ in.data.fits }}`) and close every opening `{{`.
  Bare branch strings previously
  selected a constant route (normally `true`), regardless of the input data;
  bare switch strings selected a literal case key. Blank strings, non-string
  values, and properly closed mixed interpolation retain their existing behavior.
- The two routing fields now describe the required expression wrapping.

### Fixed

- Pin fancy-conformance 0.32.0 and assert shared `flow/graph-runs` refusal
  rows 0024–0031, including exact errors, trimmed suggestions and unclosed
  templates (#24).

## [0.27.1] - 2026-09-22

### Fixed

- **A durable run of an item-wired `for_each` reported `ok` with every lane
  result a fence marker.** 0.27.0's lane ran through `ctx.executors`, and under
  the durable `Coordinator` that registry is the replay's fork -- every node
  except the one being executed bound, by id, to a fence that succeeds with the
  `fancy-flow:fenced` port. A lane node is a node of the same graph, so each one
  matched its fence: `results` came back as
  `[{"pick": {"__port": "fancy-flow:fenced", "value": null}}, ...]`, `failures`
  was empty, and the run completed. The single-process run of the same graph
  was correct, which is why nothing but a durable/single comparison could see
  it.

  The lane now runs on the registry minus its node-id bindings, as a `subflow`
  child already did and as fancy-flow-php's `ForEachExecutor` always has. A
  lane with no executor registry at all now aborts by name instead of failing
  somewhere inside the runner.

  **What you must do:** upgrade if you run `for_each` lanes durably. 0.27.0 was
  live for under an hour. Single-process runs were never affected.

## [0.27.0] - 2026-09-22

### Added

- **`for_each`'s `item` port now runs a lane once per item.** Wire `item` to a
  node and the lane reachable from it -- stopping at anything reachable from
  `done` -- executes once per resolved item, aggregating `{items, results,
  failures, count}` on `done`. `results` is index-aligned with `items` (`None`
  where an item's lane failed); `failures` holds `{index, item, error}` for each
  one that did.

  Until now this runtime accepted the edge and IGNORED it: every downstream node
  ran ONCE against the whole collection, silently, with no error. fancy-labs'
  `batch-scoring` reference graph produced five per-item scores on the PHP twin
  and one aggregate here, and its assertion node failed with "the path names
  nothing" because `results` was never produced. Against a local build of this
  release that graph now runs identically on PHP and Python.

  **This is not a new decision.** `fancy-conformance` 0.30.0 added `results` and
  0.31.0 added `failures` to `flow/kind-declaration-surface`, both BREAKING, so
  that a runtime which had not implemented iteration would fail instead of
  reporting surface parity. This port was pinned to 0.29.0 and never saw them;
  the pin moves to 0.31.0 here.

  **What a consumer must DO: nothing, unless you wired `item`.** A `for_each`
  with `item` unwired, or with `mode: "collect"`, publishes the list and its
  size exactly as before -- one node, one claim, one checkpoint, which is still
  the point for a 10,000-row fan-out. If you DID wire `item` and relied on
  downstream nodes receiving the whole collection, they now receive one item at
  a time; `mode: "collect"` restores the old behaviour explicitly.

  A lane is capped at `maxItems` (default 1000, hard ceiling 10000); a list over
  the cap FAILS the run rather than iterating past it or truncating silently. A
  pause inside a lane aborts the run instead of being recorded as one item's
  failure.

### Changed

- **`ExecutionContext.graph` is available to executors.** Optional and
  additive (`None` by default). A structural executor cannot derive a nested
  lane from `node` and `inputs` alone, which is why the `item` port had no
  implementation. Hosts constructing a context by hand are unaffected.

- **`for_each` declares `results` and `failures`.** Its `outputShape` and
  description described the data-only half only, and 0.26.1 had tightened the
  description to say "nothing runs per item" -- true then, and now not.

## [0.26.1] - 2026-09-16

### Fixed

- **The `for_each` kind stopped describing something it does not do.** Its
  description read *"Iterate over a list, emitting each item on `item`."* It does
  not iterate, and never has: it publishes the resolved list and its size on
  BOTH `item` and `done` — fan-out as DATA, not as jobs.

  **Not cosmetic — the false text has a victim.** A consumer author wired
  `{{ item.tier }}` off a `for_each` precisely because the palette said it emits
  each item. Their graph validator caught it; without one the run goes GREEN and
  writes an empty result, because an unresolvable path yields nothing without
  failing. A description is what an author — increasingly an LLM — reads to learn
  what a node does.

  `fancy-flow` (Rust) already described it correctly; `fancy-flow-php` and
  `@particle-academy/fancy-flow` are corrected in the same release.

  **What you must do:** nothing. Behaviour is unchanged. Real iteration is
  fancy-flow-php#19.

## [0.26.0] - 2026-09-16

### Fixed

- **A human gate inside a `subflow` can be answered again** (fancy-flow-php#21).
  `subflow` wrapped every unsuccessful child run as
  `subflow "x" failed: <reason>` — and a **pause travels that same channel**.
  `Pause.decode` is prefix-anchored, so a `human_approval` or `user_input` one
  level down produced:

  ```
  subflow "child" failed: fancy-flow:pause:{"nodeId":"gate",...}
  ```

  which does not decode. Three things followed, none of them loud:

  1. The durable coordinator read a **FAILED run** rather than one parked on a
     person, so **the gate could never be answered** — the run was unresumable.
  2. It was reported as an error, so retry policy counted someone's pending
     decision as a fault and burned attempts against a human being's lunch break.
  3. The run looked finished and failed, which is the quiet kind of wrong.

  A decodable pause now travels untouched; a genuine failure still carries the
  `subflow "x" failed:` prefix, because naming which child failed is real
  context worth keeping.

  **`fancy-flow` (Rust) never had this** and carries a comment at the same line
  saying why. `fancy-flow-php` and `@particle-academy/fancy-flow` both did, and
  are fixed in the same release.

  **What you must do:** nothing. A parked run previously recorded as a failed
  subflow was never resumable and will need re-running.

  Pinned by `tests/unit/test_subflow_propagates_a_pause.py`, which asserts the
  pause **DECODES** — never its text, since the reason is verbatim by contract
  and a test pinned to the wording would pass against the very decoration it
  exists to stop. Verified to fail against 0.25.0.

## [0.25.0] - 2026-09-16

**BREAKING (behaviour): a node that declares NO output ports now publishes
nothing, and a chain it cuts says so. A terminal node can finally terminate.**

### Fixed

- **`import_workflow()` now READS a node's declared `inputs` / `outputs`, and
  `export_workflow()` writes them back** (fancy-flow-php#20). They were dropped,
  with a comment claiming it matched the TypeScript importer — measurably false:
  the TypeScript importer carries a document's ports onto `data.outputs`, and
  its exporter writes them **precisely so a runtime in another language does not
  have to guess at a config-derived port set it cannot compute** (`switch_case`
  cases, `llm_router` routes).

  So the one field written *for* this runtime was the one field it threw away,
  and the fallback quietly substituted the kind's **placeholder** ports for the
  node's real ones. Nothing failed; the diagnostics simply named ports the node
  did not have.

  `fancy-flow-php` and `fancy-flow` (Rust) had the identical gap and are fixed
  in the same release. Three states survive the round trip: absent means "not
  declared", `[]` means "explicitly no ports", a list means those ports. Both
  spellings are read — a `{"id": …}` object and a bare string — and a malformed
  entry is skipped rather than failing the import.

### Changed

- **An empty output declaration means NO PORTS — from the node OR from the
  kind.** `_activated_ports` refused an empty list coming from a kind and
  published `out` instead, so a terminal kind (`log`, `output`) could never
  actually terminate and a chain ran straight through it.

  That refusal was defensible while the alternative was a SILENT cut. The ruling
  is **strict, but a terminal node must be loud**, so the cut now happens and
  announces itself.

  **What you must DO:** if a graph deliberately chains *through* a `log` or
  `output` node, or through any node declaring `outputs: []`, that chain now
  stops — and the run tells you which edge died. Give the node real output
  ports, or route around it.

- **`possible_ports()` honours the empty declaration too, and that is what makes
  the above safe.** It had the SAME empty-to-`out` collapse, in the other of the
  two gates that shape a port set. Fixing only the runner would have been half a
  fix and the dangerous half: the node would publish nothing while this lookup
  still reported `out` as deliverable, leaving the undelivered-edge warning
  **silent for exactly the edge that had just stopped delivering**.

  A terminal node with nothing downstream stays silent — the warning is keyed on
  the EDGE, because a diagnostic that fires on correct graphs is how a real one
  stops being read.

- **The pinned fixture set moves to `fancy-conformance` 0.29.0**, in the test
  constant and CI's checkout `ref` together.

### Fixed (test harness)

- **The parity harness no longer depends on test-execution ORDER.**
  `test_graph_fixtures.py` passed the kind registry to the importer only and ran
  `FlowRunner()` against the shared registry, justified by a comment saying PHP
  "leaves the shared registry empty". That is false about PHP:
  `NodeKindRegistry::default()` populates itself with the builtins on first
  touch, so PHP's runner has always resolved every kind.

  Python's shared registry starts empty and was only populated as a **side
  effect** of earlier test files calling `builtin.register()` — so the same
  fixture gave different answers under `pytest` and under
  `pytest tests/parity`. The registry is now passed explicitly, here and in
  `test_durable_driver_parity.py`, which had the same implicit dependency. All
  23 fixtures were checked under both configurations; only
  `03-branch-false-log` differs, so nothing else changed behaviour.

## [0.24.0] - 2026-09-16

### Added

- **A node can activate a CHOSEN SUBSET of its output ports** (fancy-flow-php#18,
  reported by MOIC). The engine knew two answers — `__port` / `branch` lit
  exactly one port, anything else lit EVERY declared port — so a router matching
  two of five lanes had to drop the rest of the work or wake lanes nobody asked
  for.

  `Port.many(["a", "c"], value)` lights those two, each carrying `value`.
  `Port.many({"a": x, "c": y})` gives each lit port its OWN payload, in the
  mapping's declaration order. The wire shape is `{"__ports": [...], "value": …}`
  or `{"__ports": {port: value}}`, read directly by the engine, so a host in
  another language can emit it without the sugar.

  **An explicitly empty collection lights nothing, deliberately** — the honest
  answer for a router that matched no rule, and the same answer an explicitly
  empty `outputs` already gives. A malformed `__ports` (a string, a number)
  falls through to the every-declared-port rule instead, so a typo cannot
  silently truncate a run.

  Per-port payloads are read by KEY PRESENCE, not truthiness: a payload that is
  present and `None` is a payload, the distinction `branch` already had to
  learn. Nothing about the one-port and every-port rules changed, and a node
  that never emits `__ports` behaves exactly as before.

  **What you must do:** nothing. This is additive.

- **`flow/port-activation` (12 rows) is asserted here**
  (`tests/conformance/test_port_activation_conformance.py`). It pins the subset
  rule, the two single-port rules and the declared-port fallbacks across all
  four runtimes. Row 0303 is skipped for **node**, not for Python: an explicitly
  empty `outputs` publishes nothing here, and `@particle-academy/fancy-flow`
  collapses it to `["out"]`. The summary prints that skip on every run.

### Changed

- **The pinned fixture set moves to `fancy-conformance` 0.27.0**, in
  `tests/conformance/test_pinned_suite_version.py` and CI's checkout `ref`
  together. No existing row changed.

## [0.23.1] - 2026-09-14

### Fixed

- **`Coordinator.run_to_completion()` no longer stops a serial run of a large
  graph short.** Its default `max_passes` was a flat `10_000`. Under 0.23.0's
  serial default each pass runs ONE node, so a graph with more than 10,000
  runnable nodes ran out of passes and reported "the run cannot progress". The
  default now allows at least one pass per node (`max(10_000, nodes + 1)`),
  matching `@particle-academy/fancy-flow` 0.73.0. An explicit `max_passes` is
  honoured exactly as before. Pinned by
  `test_run_to_completion_allows_a_pass_per_node_by_default`, which fails
  against the flat default.

  **What you must do:** nothing.

## [0.23.0] - 2026-09-14

### Changed

- **BREAKING: a queued run now dispatches one node at a time.** The durable
  `Coordinator` takes a `max_concurrent` option, and it defaults to `1`.
  `advance()` used to return every ready node, and a queue adapter dispatched
  one job per id, so a trigger fanning out to three nodes put all three on the
  queue together. Now a node goes on the queue only after the node before it has
  settled, in the graph's declaration order among what is ready at that moment.
  `advance()` returns nothing at all while a node of the run is held, and the
  job that settles it calls `advance()` again. This is the owner's ruling from
  fancy-flow-php#17, and fancy-flow-php 0.54.0 made the same change.

  **What you must do:** a queued run now dispatches one node at a time; to
  restore the old behaviour pass `max_concurrent=UNLIMITED_CONCURRENCY`
  (`from fancy_flow.durable import UNLIMITED_CONCURRENCY`). A positive integer
  caps how many of one run's nodes are held at once instead. If your adapter
  already calls `advance()` whenever a job settles, as the docs describe, a
  serial run needs nothing else.
  - **"Held" is claimed OR paused.** A node paused for a person keeps its slot.
    This coordinator does not park the run on a pause, so before this a queue
    adapter calling `advance()` after a gate paused was handed the gate's ready
    siblings while the person was still deciding. Under the default it is handed
    nothing until the gate is resumed. Resuming is unchanged: record the answer
    and `release()` the paused row, or re-dispatch the paused job with its own
    owner token. Either one frees the slot.
  - **The budget counts work already held, not the size of one batch.** A node
    claimed by a racing worker counts against the cap, so two settles that each
    call `advance()` cannot each hand out a full quota.
  - **In-process `run_to_completion` results are unchanged, except for order.**
    Nodes now run in declaration order among what is ready at each step, instead
    of batch by batch, so a node that becomes ready runs before an
    already-waiting sibling declared after it. A run that completes returns the
    same outputs (every golden fixture still agrees with the single-process
    run). A run that stops at a pause or a failure may have run a different set
    of nodes before it stopped.
  - `max_concurrent` is checked at construction. A negative value raises
    `ValueError`, and a `bool` or anything that is not an `int` raises
    `TypeError`. Both messages name `max_concurrent`. A negative limit is not read
    as unlimited: under a serial default, a typo that quietly made a run
    parallel is the failure to avoid.

### Added

- `fancy_flow.durable.select_dispatch(ready, state, max_concurrent)`: the pure
  selection `advance()` uses. It returns every ready id for
  `UNLIMITED_CONCURRENCY`, and otherwise the first `max_concurrent - held`, in
  the order given and never fewer than none. Also exported:
  `fancy_flow.durable.UNLIMITED_CONCURRENCY` (`0`), and
  `NodeRunStatus.HELD` (`CLAIMED`, `PAUSED`), which `Frontier.has_work_in_flight`
  now reads too.
- The `flow/durable-dispatch` conformance suite (14 rows) runs in
  `tests/conformance/test_durable_dispatch_conformance.py`. It uses the
  manifest's simulation over this package's own `Frontier.compute` and
  `select_dispatch`, and passes all 14 rows. The fancy-conformance pin moves from
  0.24.0 to **v0.25.0**, in `test_pinned_suite_version.py` and in CI's checkout
  `ref`. 0.25.0 changed no other case, and every other table was re-run against
  it.

## [0.22.2] - 2026-09-14

### Fixed

- **A subflow's child no longer receives the parent's node-id bindings.** The
  child ran with the parent's executor registry, node-id bindings included, so
  a child node that shared an id with a parent node ran the parent node's
  executor. The durable replay fences every parent node its job does not own,
  by id. **Since 0.22.1 made fences non-aborting, such a subflow succeeded with
  that child node's work silently missing.** The child now runs with
  `ExecutorRegistry.without_node_bindings()`: kind bindings and the fallback
  still carry down. Mirrors fancy-flow-php 0.53.2.

  **What you must do:** take 0.22.2 if you are on 0.22.1 and run subflows
  through the durable `Coordinator`. A host `bind_node()` on a parent node id
  no longer reaches a child node with the same id, which it never should have.

## [0.22.1] - 2026-09-14

### Fixed

- **The durable `Coordinator` no longer silently skips a node whose earlier
  sibling has not finished.** Nodes that become ready together are dispatched
  together, and on real workers nothing orders their jobs. If `b`'s job started
  while `a` was still running, `b`'s replay walked the engine's topological
  order and reached `a` first. `a` was unfinished, so it was fenced, and the
  fence ABORTED the replay. `Coordinator.run_node` read "the replay ended without
  running me" as "the engine decided I am unreachable". So `b` was recorded
  `skipped` and never ran, everything downstream of `b` skipped with it, and the
  run completed as a success.

  **It needed no second worker.** `Coordinator.advance()` reports ready nodes in
  the order the graph DECLARES them, and the engine walks siblings in the order
  their EDGES are listed. So `run_to_completion`, in one process, started `b`
  first on any graph whose node list and edge list put the siblings in different
  orders, and returned `ok` without `b`. That is an ordinary graph, not a
  contrived one.

  A fence now runs nothing and publishes a port no edge reads
  (`fancy_flow.durable.FENCE_PORT`, `"fancy-flow:fenced"`), and the replay walks
  on to the target. The target's inputs are unaffected, because the frontier
  dispatches a node only once every source is settled. This mirrors
  fancy-flow-php 0.53.1.
  - **The engine's skip verdict now reads the same wherever the target sits.**
    A replay that finishes without the target's output means the engine found
    every inbound edge dead, and `run_node` records it `skipped`. While a fence
    aborted, the verdict depended on which node came next. A dead target
    followed by another node was skipped, and a dead target that came last in
    topological order was recorded `failed`. The frontier dispatches neither,
    so only a direct `run_node` call could reach this. The outcome's `error`
    text for the skip now reads "the engine skipped this node: no inbound edge
    was active" instead of "replay stopped before reaching this node".
  - **Each job's forwarded `run-end` event now reports `ok: true`.** A job whose
    target was not last in topological order used to forward `run-end` with
    `ok: false` to `on_event`, because its replay aborted at the next fence.
  - `BOUNDARY` and `is_boundary()` are kept and still recognised, so code that
    checks for them keeps working. Nothing aborts with that reason any more.
  - Pinned by three tests in `tests/unit/test_durable.py`, all of which failed
    before this change:
    `test_a_node_whose_earlier_sibling_has_not_finished_runs_instead_of_skipping`
    runs `b`'s job first on purpose,
    `test_run_to_completion_runs_siblings_declared_out_of_topological_order`
    drives the in-process case, and
    `test_a_target_the_engine_skips_is_recorded_skipped_not_failed` pins the
    skip verdict.

  **What you must do:** nothing to upgrade. But a durable run from before this
  fix that completed successfully may be missing nodes. That applies if a queue
  adapter dispatched sibling nodes to concurrent workers, and also to
  `run_to_completion` on a graph whose siblings are declared in a different
  order from their edges. Look in your `NodeClaimStore` for nodes recorded
  `skipped` that have an inbound edge from a `completed` source which published
  the port that edge reads (a `note` is skipped on purpose and does not count).
  Those nodes never ran, and neither did anything downstream of them.

## [0.22.0] - 2026-09-14

### Fixed

- **The durable `Coordinator` now delivers the undelivered-edge warning for a
  SKIPPED target** (fancy-flow#17). This closes the 0.21.0 known gap. The
  target of an edge that was its only inbound one never gets a job. So its
  warning was emitted inside other jobs' replays and filtered out, and a host
  driving the run durably never saw it. `Coordinator.advance()` now delivers it
  at the frontier's skip decision, to `on_event`, **exactly once** per skipped
  node. A target that RUNS beside a live edge still gets its warning from its
  own job, and is not reported twice.
  - **One implementation of the check.** It moved out of `FlowRunner` into the
    public `fancy_flow.engine.diagnostics.undelivered_edge_warnings(target,
    incoming, port_values, completed, nodes_by_id, registry) -> list[RunEvent]`,
    also exported from `fancy_flow.engine`. It returns the `log`/`warn` events
    and emits nothing. `FlowRunner` and the `Coordinator` both call it, and
    `FlowRunner`'s output is unchanged.
  - **Exactly once, even when two callers reach the same skip.**
    `NodeClaimStore.skip` may now return whether it settled the node, and
    `Frontier.settle_skips` returns the nodes that call settled.
    `InMemoryClaimStore.skip` returns `False` for a row that is already settled
    and leaves that row as it was. Before this, a stale skip could overwrite a
    COMPLETED row.
  - **The replay honours `Coordinator.kinds`.** `replay_up_to` built
    `FlowRunner()` against the shared registry and ignored the registry the
    Coordinator was given. So a node with no declared outputs published on the
    shared registry's idea of its kind, and a durable run could route
    differently from a single-process run of the same graph. `replay_up_to`
    takes `kinds=` (default `None`, the shared one, as before), and the
    Coordinator passes its own.
  - **Parity is a test result.**
    `tests/conformance/test_run_diagnostics_durable_conformance.py` runs all 14
    rows of fancy-conformance `flow/run-diagnostics` through the Coordinator.
    Before this fix, 0008, 0010 and 0012 failed.

  **What you must do:** nothing. A custom `NodeClaimStore` whose `skip` returns
  `None` keeps working: every skip counts as settled by that call, so its
  warnings are still delivered. Two callers racing on the same skip can then
  both deliver one, though. Return a `bool` to get exactly-once.

## [0.21.0] - 2026-09-14

### Added

- **A run now says so when a graph delivers nothing down a path**
  (fancy-flow#17). Two `log` events at level `warn`, which fancy-flow-php
  already emitted and this engine did not. Neither changes what runs.
  - **Undelivered edge.** When a source node has COMPLETED and an edge's
    `sourceHandle` (default `out`) is not a port that source could ever
    publish, the run warns against the TARGET node: `Edge e2 reads port
    "result" from node tf, which never publishes it — nothing would reach o
    at run time. Available: out. ...`, with detail `{edge, source,
    sourceHandle}`. The target was skipped, or ran with that input missing,
    and nothing said so. An untaken branch port never warns: the rule asks
    whether a port is POSSIBLE, and the possible ports include the ones a
    node derives from its own config (`switch_case` cases plus `default`,
    `llm_router` routes plus `fallback`, `subflow`'s `stream`). When the
    handle is a field of the source's output shape, the message says to read
    it as `{{ in.<field> }}` instead. The rule lives in the new
    `fancy_flow.registry.port_resolution.possible_ports`.
  - **Route taken on an unresolved path.** When `branch` (`condition`) or
    `switch_case` (`value`) holds a single whole `{{ path }}` that does not
    resolve against the node's inputs, the node warns that it took `false` /
    `default` because the value was absent, with detail `{node, configKey,
    path, tookPort}`. A path that resolves to `None` is resolved and stays
    silent.

  Pinned by fancy-conformance `flow/run-diagnostics` (14 rows, 6 that warn and
  8 that must stay silent), whose goldens come from fancy-flow-php.

  **What you must do:** nothing. Routing is unchanged. A host that surfaces
  warn logs will now see them for graphs that were already broken.

  **Known gap:** the durable `Coordinator` forwards only the events of the node
  it is running. So an undelivered-edge warning whose target was skipped
  (the edge was its only inbound one) is emitted during replay but does not
  reach the host's `on_event`. `FlowRunner.run` delivers all of them.

### Changed

- **Tests pin fancy-conformance 0.24.0** (was 0.23.0), in
  `test_pinned_suite_version.py` and the CI checkout together, and run its new
  `flow/run-diagnostics` table. Every other table printed the same counts as
  before. Test-only: nothing installs it.

## [0.20.2] - 2026-09-14

### Fixed

- **A template that starts with `{{` and ends with `}}` but holds more than one
  reference resolved to nothing** (fancy-flow-php#16).
  `evaluate("{{ in.text }} --- {{ user.transcript }}", ...)` returned `None`:
  `_whole_expression` asked only whether the trimmed template starts with `{{`
  and ends with `}}`, so it read `in.text }} --- {{ user.transcript` as ONE path,
  which never resolves. A prompt or document template shaped like that wrote
  nothing, with every reference valid. It returned the template itself under
  `"keep"` and raised under `"throw"`. The whole-string branch now applies only
  when the inner text contains neither `}}` nor `{{`; anything else interpolates
  each reference, under every policy. `{{ a }}{{ b }}` is `"12"`.

  This was documented as a deliberate corner and mirrored in all four runtimes,
  which is why no parity table caught it. fancy-flow-php 0.52.2 fixed it first;
  `@particle-academy/fancy-flow` 0.70.4 and fancy-flow-rs carry the same rule.

  **What to do:** nothing, unless something relied on such a template returning
  `None` (or itself, under `"keep"`). It now returns the interpolated string. A
  single expression, whitespace-padded or not, still returns its typed value.

### Changed

- **Tests pin fancy-conformance 0.23.0** (was 0.22.1), in
  `test_pinned_suite_version.py` and the CI checkout together. Its `shared/expr`
  0021-0026 pin the fix above, so that table is now 26 rows; every other table
  printed the same counts as before. Test-only: nothing installs it.

## [0.20.1] - 2026-09-13

### Fixed

- **A node manifest's `name` is optional, and means "the package this node is
  published from".** `marketplace.validate()` required it as "the package name
  as installed", but no marketplace node is installed: `fancy-cli add node`
  vendors the source. First-party nodes are source served straight from the
  registry and have no package at all, so the only way to satisfy the field was
  to invent one. Every first-party manifest said
  `particle-academy/fancy-flow-nodes`, a package that never existed, and an
  agent following it ran `composer require` into a 404.

  A manifest without `name` now validates. One that has a `name` must still
  make it a non-empty string, so a blank, non-string or `None` value is an
  error, as before. `@particle-academy/fancy-flow` 0.70.1 and fancy-flow-php
  0.52.1 apply the same rule, so the three validators agree.

  **What to do:** nothing. Every manifest that validated before still
  validates. If you publish a node from a package, keep naming it. If there is
  no package, omit the field rather than filling it.

## [0.20.0] - 2026-09-13

### Changed

- **BREAKING: `lenient` no longer softens the schema version.** A lenient
  import used to turn `Unsupported workflow schema version` into a warning and
  carry on, in all three runtimes. fancy-flow-php imports leniently on every
  `run()`, so a document with no `version` ran there while a default import
  here or in TypeScript, both strict, refused it: one document, two answers,
  recorded by the fancy-conformance `flow/connector-runs` manifest.

  `lenient` exists for unknown vocabulary, a kind this host has not
  registered. A version is the format itself, and a runtime cannot honour a
  format it does not know. After migration of older numbered versions,
  `version` must now be `1` in every mode, and a refused import returns
  `ok=False` with an empty graph. The same rule now holds in all three
  runtimes.

  Two comparisons tightened on the way, so the three agree on every value:
  `True` is no longer read as version 1 (`True == 1` in Python, and the old
  `!=` check let it through), and `1.0` still is, because JavaScript cannot
  tell it from `1`.

  **What to do:** a document without `version: 1` is now refused by every
  import, lenient or not; documents exported by fancy-flow always carry it, so
  re-export or add `version: 1`. If you run `import_workflow(...).graph`
  without looking at the result, check the new `result.refused` first: a
  refused import's empty graph runs and reports success.

### Added

- **`ImportResult.refused`**: whether the importer refused the document
  outright (empty graph) rather than reading it and finding errors. A graph
  that was read but carries a connectivity error is `ok=False` and NOT
  refused, and still runs as it always has.
- **`UnreadableWorkflow`** (a `FlowError`), raised by the `subgraph` executor
  when its nested graph is refused, so that node fails with the import's
  errors instead of running nothing and passing.

## [0.19.0] - 2026-09-12

### Added

- **`load_installed_kinds()` — a declared way for a node package to say it
  exists.** Python had no discovery convention, and the absence was already
  being filled: a connector lab found node packages by scanning
  `pkgutil.iter_modules()` for `fancy_*` and guessing at a `.flow` submodule.
  That is a reasonable thing to write when the engine offers nothing, and it
  puts the convention in the HOST — where the next host writes a different one.
  Twenty-three packages were about to ship against it.

  A package now declares itself:

  ```toml
  [project.entry-points."fancy_flow.nodes"]
  stripe = "fancy_stripe.flow"
  ```

  ```python
  def register(kinds: NodeKindRegistry, executors: ExecutorRegistry) -> None:
      for kind in RUNNABLE_KINDS:
          kinds.register(kind)
      for name, fn in EXECUTORS.items():
          executors.bind(name, fn)
  ```

  and a host calls `load_installed_kinds(kinds, executors)`.

  **One function registering both is the point, not a convenience.** It removes
  the state where a kind reaches the editor with nothing behind it to run —
  authorable, draggable and dead at run time. Two hooks make that reachable by
  forgetting one; a single seam does not. It is what `#[FlowNode]` discovery
  already gives the PHP twin, reached differently because Python has no
  attribute worth leaning on here.

  Register kinds BEFORE binding executors. `ExecutorRegistry.bind` is
  alias-aware only for kinds its registry already knows, so binding first skips
  the alias fan-out and a node saved under its canonical
  `@particle-academy/...` id stops matching a binding made under the bare name.
  That exact ordering bug once walked a run straight past a human approval gate
  in the PHP twin.

  **A broken package is reported, never skipped.** `DiscoveryResult` carries
  `loaded` and `failed` — a pass that caught `ImportError` and continued would
  turn "this connector is broken" into "this connector is absent", and absent
  reads as fine. `strict=True` raises instead, for a host that would rather not
  boot than boot half-wired.

  Exported from the package root as `load_installed_kinds`, `DiscoveryResult`
  and `ENTRY_POINT_GROUP`. Nothing existing changes: a host that does not call
  it behaves exactly as before.

## [0.18.0] - 2026-09-05

### Added

- **Terminal lanes — drive a running terminal, including an agent TUI, from a
  workflow.** A `terminal_lane` owns ONE terminal for the length of a run: it
  opens when the first node inside it actually uses it, every node in the lane
  gets the same session (so `cd` persists and a TUI keeps its conversation),
  and it closes when the run finishes — **including when the run fails**.
  Membership is `parentId`, so a headless runtime resolves exactly the grouping
  a person drew on the canvas.

  Three nodes go inside one:

  - `terminal_run` — run a shell command and wait for its real **exit code**.
    Non-zero fails the run by default; set `failOnNonZero: false` to branch on
    the code instead.
  - `terminal_send` — type at whatever is running, without waiting. Presses
    Enter as a carriage return, which is what readline and Ink listen for.
  - `terminal_await` — wait until the output matches, with capture groups in
    regex mode.

  Matching runs against ACCUMULATED output with escape sequences stripped, so a
  pattern split across PTY chunks still resolves and you match what you see.
  Output that arrived before an await started is not lost. A match is consumed,
  so the same pattern does not resolve twice on one line. Matched, timed out
  and *the process exited* are three distinct outcomes — folding the last two
  is how a dead shell gets reported as "timed out waiting for X".

  **These are async, so they need `FlowRunner.arun()`.** Waiting on a process
  is not something a synchronous runner can do; `run()` already says so by
  name when it meets an awaitable.

  The PTY is a host capability (`capabilities.set_terminal_host`), so the core
  keeps its zero runtime dependencies. There is deliberately no
  `wait_for(pattern)` in the contract: matching is derivable from `on_data`,
  and putting it there would mean every host implementing the same rule twice.

  `fancy-flow-php` is excluded from this feature by design — it needs desktop
  execution.

- **`capabilities.status()` reports `terminal`.** A graph with a terminal lane
  and no host fails part-way through a run, which is precisely what asking up
  front is for.

### Fixed

- **`parentId` survives import and export.** It was neither read nor written,
  so a graph loaded here and saved back lost every grouping a person had drawn
  — silently and completely. `extent`, `width`, `height` and `style` are
  carried with it: half a restoration (a child that kept its parent but lost
  its containment rule, a lane back at the default size) reads as a canvas
  somebody nudged rather than as data a tool destroyed.

  The WorkflowSchema's own comment invited this, saying these fields exist
  "purely for the canvas" so "a runtime that only walks edges and ports ignores
  all of these". That was true when they were decoration. Terminal lanes make
  `parentId` load-bearing for EXECUTION, and the comment has been corrected on
  the TypeScript side.

  **Nothing to do** unless you round-trip graphs, in which case grouping now
  survives where it previously did not.

- **A graph containing a `lane` runs.** The TypeScript engine ships
  `@particle-academy/lane` and walks straight past it; this runtime had no lane
  kind and skipped only `note`, so the same WorkflowSchema failed here with
  `No executor registered for kind=lane` — breaking the one guarantee this
  package makes.

  The runner now skips by CATEGORY (`layout` / `annotation`) the way the
  TypeScript engine does, so a host's own swimlane needs no executor either.
  `lane` and `terminal_lane` are also matched by id, because `builtin.register()`
  is opt-in and a category lookup answers "unknown" against an empty registry.

  `analysis/graph_connectivity.py` already knew — `may_float` names the lane
  explicitly as "a swimlane its engine walks straight past". The analysis knew
  and the runner did not, and nothing compared them; `runtime/events.py` even
  documented a `"lane"` status text nothing had ever emitted. The rule now has
  **one definition** (`registry.never_executes`) that the runner, `may_float`
  and the every-kind-has-an-executor test all read.

## [0.17.0] - 2026-09-03

### Fixed

- **`inputs` is written and read at the TOP level of the WorkflowSchema, where
  the TypeScript runtime puts it.** `export_workflow` wrote it inside `graph`
  and `import_workflow` read it from there, so each runtime looked exactly
  where the other had not put it. A workflow authored in the TS editor loaded
  here with its declaration silently gone, and every prop then became
  `Unknown workflow input "..."` — an error that blames the caller for a bug in
  the loader. A Python export lost the declaration in the other direction
  (fancy-flow#10).

  `exportWorkflow` spreads `{ inputs }` beside `$schema`, `version` and
  `graph`, and `importWorkflow` reads `s.inputs` from that level. This now
  matches on both sides.

  **BREAKING for anything reading Python's output by path:** exported documents
  carry `inputs` at the root, no longer under `graph`. Reading a graph through
  `import_workflow` needs no change. Documents this exporter wrote BEFORE this
  release still load — the nested location is still accepted on import, because
  dropping those would be the same failure aimed at our own users.

  The existing test asserted the nested location on the stated belief that the
  TS editor "DOES emit `graph.inputs`". It does not, and that assertion is what
  held the divergence in place rather than catching it.

---

## [0.16.1] - 2026-08-26

### Fixed

- **`check_graph_connectivity` / `may_float` crashed when called without a
  registry.** Both fell back to `NodeKindRegistry.default()`, which is the PHP
  twin's API and does not exist here — Python's is the module-level
  `default_registry()`. Any direct call omitting the `registry` argument raised
  `AttributeError`.

  `import_workflow` always passes one, so nothing shipped in 0.16.0 hit it; the
  public helpers did. Caught by `mypy`, not by the suite — every test passed a
  registry explicitly, so the default branch had no coverage at all.

- Two test names using capitals (`N802`) and an import ordering, both of which
  failed `ruff` in CI while the tag was already cut. 0.16.0's `Tests` run was
  red for lint on `main` even though `Publish` succeeded.

## [0.16.0] - 2026-08-26

### Added

- **`import_workflow` now refuses a graph containing a node that cannot take
  part in it.** The Python twin of `fancy-flow-php` 0.48 and the TypeScript
  runtime's 0.64, so all three agree.

  Two shapes, both of which imported clean and then quietly did nothing. Both
  were MEASURED against the engine first, and neither of them fails:

  - **A floating node** — no inbound and no outbound edge. It is not skipped: a
    node with no incoming edge is a root, so the topological sort runs it. A
    three-node graph with one stray `log` executed `t,lonely,o`. It runs
    disconnected, receiving nothing and reaching nobody.
  - **An edge whose SOURCE is a terminal node** (`output`, `log` — the kinds
    declaring an empty output-port list). Measured: `t -> output -> log`
    imported clean and the `log` RAN, with `{{ input }}` resolving to `""`.

  **What may float:** a `note` (across every id it answers to), any kind
  categorised `annotation` or `layout` — a swimlane is never wired to anything,
  which is what a lane IS — and any kind the registry does not know. That last
  one is not a loophole: an unknown kind already produces its own issue, and we
  cannot know whether it is a step, an annotation or a lane, so claiming it must
  be wired would assert something unverifiable.

  New: `fancy_flow.analysis.check_graph_connectivity` / `may_float`.

### What a consumer must do

**Almost certainly nothing.** Only `import_workflow` changed; nothing about
running a graph did.

Where you WILL see it: loading a saved document with a stray node now returns
`ok=False` with an error naming that node's id (or the edge id, for a terminator
edge), and every offending node is reported at once rather than one per round
trip. If a stray node was a comment, make it a `note`.

## [0.15.0] - 2026-08-26

### Added

- **`try_resolve_path()` — telling "did not resolve" apart from "resolved to
  empty".**

  `resolve_path()` returns `None` both for a path that does not exist and for one
  that exists holding `None`, and at the interpolation layer that collapses
  further to `""`. In the reporting consumer's words: *"An unresolvable path
  yields `''`, so a wrong field is indistinguishable from an empty one at
  runtime."* A misspelled field renders as an empty string, exactly like a field
  that is legitimately empty — worst on LLM-authored graphs, where the field name
  was guessed to begin with.

  Same shape as the collapses fixed in 0.12.0–0.14.0, one layer up. A second
  return channel (a `NamedTuple` of `resolved` / `value`) rather than a cleverer
  sentinel, because **every sentinel is a legal value for somebody**: `""`,
  `None` and `False` are all things a real payload carries.

- **`evaluate(template, context, on_unresolved)`** — `"empty"` (today's
  behaviour, the DEFAULT), `"keep"` (leave the `{{ … }}` text so the failure is
  visible in the output without stopping the run), `"throw"` (raise
  `UnresolvedPathError`, which carries `.path`).

  **Nothing to do.** The default is unchanged and every existing call keeps its
  behaviour; opt-in before default was the reporting consumer's own condition.
  Implemented identically in `@particle-academy/fancy-flow` and
  `particle-academy/fancy-flow-php`, with the three test files mirroring each
  other case for case.

### Changed

- `resolve_path()` is now defined in terms of `try_resolve_path()` rather than
  repeating the walk. No answer changes — two copies of a traversal agree right
  up until someone edits one of them.

## Versions 0.12.0 – 0.14.0 were tagged but NEVER PUBLISHED

Read this before looking for them on PyPI: **`pip install fancy-flow==0.13.0`
will fail.** The index went 0.11.0 → 0.15.0, and every change described below
reached users in **0.15.0**.

The tooling behaved correctly throughout. `publish.yml` refuses a tag whose
version has no `CHANGELOG.md` entry, so all three publishes were rejected for
exactly the right reason — three red runs, and nobody was looking at them. The
same three fixes were blocked identically in `fancy-flow` (npm), so six tags
across two ecosystems carried work that never reached a consumer. Only the PHP
twin received them, because Packagist syncs from the tag with no gate.

The entries keep their own version numbers because the git tags exist and
someone reading `git log` needs to find them. A preflight now runs the same
assertion before `git tag`, which is the only moment the failure is preventable.

## [0.14.0] - 2026-08-26 — tagged, not published (see above)

### Added

- **`emits: "input-map-merged"` — merging the input MAP is not merging the
  payloads**, and one keyword was covering both. `manual_trigger` and
  `schedule_trigger` merge the raw input map; `merge` unions each port's
  PAYLOAD. Those coincide only at an entry point, because `_collect_inputs`
  seeds an entry node FLAT and keys every other node by handle.

  **Nothing to do** — a declaration about existing behaviour; no node changed
  what it emits.

## [0.13.0] - 2026-08-26 — tagged, not published (see above)

### Fixed

- **A port bound to `None` was treated as an ABSENT port**, so reading an input
  fell back to its default when the port held an explicit `None`. The fallback
  itself is right and stays — a trigger has no `in` edge — but only the ABSENT
  case may fall back. **The rule: `or` / `is None` shortcuts are safe only where
  null is not a legal value**; key presence is the only correct test.

## [0.12.0] - 2026-08-26 — tagged, not published (see above)

### Fixed

- **A branching node whose payload is `None` emitted the wrapper downstream.**
  The two port sugars unwrapped asymmetrically, so a downstream node received
  the `{branch, value}` wrapper — fields no kind declares — while the declared
  ones were absent.

## [0.11.0] - 2026-08-26

### Added

- **Runs the shared `flow/kind-declaration-surface` table** — 20 cases asserting
  this runtime declares the same things about the same kinds as the other three.

### Fixed

- **`llm_call` and `user_input` were not config-dependent here, and the shared
  table caught it on its first run.** Both are Closures in the PHP and
  TypeScript twins; here they were undeclared, so a consumer asking what
  `llm_call` emits got `None` — *nobody declared* — rather than *depends on
  config, ask the host*.

  Those are different answers requiring different responses, and the difference
  is the whole point of the field. `llm_call` now gains `data` only when the
  author set a `response_schema` (`ai.py:37`, `ai.py:80`), and `user_input`
  emits the keys its author defined (`human.py:29-32`).

  Worth recording HOW it was found: the fixture had run zero rows against this
  runtime until this release, and its first run reported exactly this. A
  parity table that nothing points at is not a check — that gap was flagged as
  remaining work before it was closed, and closing it immediately produced two
  real findings.

## [0.10.0] - 2026-08-26

### Added

- **`emits` — how a kind's output RELATES to its input.** The half a field list
  cannot express, and the reason a consumer was reimplementing our executors'
  semantics in a static analyser with nothing to fail when they changed.

  `output_shape` answers *which fields*; `emits` answers *where they come from*:
  `"input"`, `"inputs-merged"`, `"expression:<key>"`, or a callable of config.
  Read via `emits_for(config)`; `expression_config_key(config)` returns the key
  an expression relation names.

  **The config key is part of the value.** `transform` reads `expression`,
  `variable` reads `value` — a consumer hardcoding "the field called expression"
  has copied our knowledge one level down, which is the thing this removes.

  Declared: `branch`, `switch_case`, `output`, `human_approval`,
  `manual_trigger` (`input`); `variable` (`expression:value`); `transform` and
  `merge` (callables); `schedule_trigger` (`inputs-merged`, composed with its
  own `cron`/`timezone` list). Every one read from THIS runtime's executor and
  cited.

### Two rules the design needed, both from a consumer reading executors

- **A relation with no destination can only express a TOP-LEVEL merge.** `wait`
  returns `{"waited": …, "duration": …, "input": …}` — it **nests** its input
  under a key, so a relation there would make a reader accept
  `{{ in.<any inbound field> }}` at top level, which resolves to nothing at run
  time. It keeps a static list with an opaque `input` field instead.

- **`merge` in `concat` mode declares NO relation and no field list.** It emits
  a list, whose elements are not addressable as top-level fields; `[]` would
  claim "emits no fields", which is false and would refuse every reference.

  `schedule_trigger` moved the other way for the same reason: its partial
  `["cron","timezone"]` list was unsafe only while nothing could say the inputs
  also merge.

- `webhook_trigger` deliberately declares nothing — its choice is **data**-
  dependent, not config-dependent, so no relation is honest.

## [0.9.0] - 2026-08-26

### Added

- **Eight builtin kinds declare what they emit** — `api_request`,
  `embed_search`, `llm_router`, `notify`, `webhook_out`, `for_each`, `wait`,
  `log`.

  Every row was read from **this runtime's** executor and cited beside the
  declaration (`ai.py:229`, `human.py:56`, `logic.py:63`, `logic.py:118`,
  `io_.py:57-61`, `output.py:24`, …). None was copied from the PHP or
  TypeScript declarations: two declarations agreeing is not evidence, and that
  is exactly how a consumer's hand-maintained table drifted into refusing a
  legitimate field while accepting one that did not exist.

  They agree with the other two runtimes, which — arrived at independently — is
  evidence.

### Deliberately still undeclared

- `branch`, `switch_case`, `output`, `transform`, `merge`, `manual_trigger`,
  `webhook_trigger`, `human_approval`, `variable`, `schedule_trigger`. They emit
  what arrived, so their shape is not knowable from the kind alone, and `None`
  is the honest answer — read it as *unknown, do not refuse*, never as *emits
  nothing*. A test asserts they stay that way.

  `schedule_trigger` is the sharp case: it merges its inputs into the TOP level,
  so a partial list of `["cron", "timezone"]` would make a validator **refuse
  every merged-in key**. A partial static list on a merging kind is a
  false-rejection generator.

## [0.8.0] - 2026-08-26

### Added

- **`outputShape` — the FIELDS a kind emits, not its ports.** It existed in the
  TypeScript twin and in neither backend, so a host running on Python had
  nothing to check `{{ in.field }}` against.

  The consequence was not theoretical. A design partner hand-maintained a table
  of emissions derived by reading our executors' source, because the runtime
  their graphs execute in had nowhere to declare it. That table drifted: it
  **refused a legitimate `{{ in.title }}` while accepting a field that does not
  exist** — a false rejection an author cannot comply with.

  Three states, and the third is the point:

  | | means |
  |---|---|
  | `null` | NOT DECLARED — nobody has said |
  | `[]` | declares that it emits no fields |
  | a list | `[{ path: "text", type: "string" }, …]` |

  Collapsing "not declared" into "declares nothing" is the bug. It is the same
  shape as `graph.inputs` dropped on import and `sideEffects` declared by
  nothing: **a capability present in one runtime and absent in the others, where
  absent reads as a legitimate answer.**

  **A callable of config is a first-class form**, not an escape hatch: a
  `user_input` emits the keys its author defined and a `system_event` its
  event's payload, and no static list knows either. Read it through
  `output_shape_for(config)` rather than the property directly, so both forms resolve
  identically and a caller cannot handle only the one it met first.

  Serialising a dynamic shape writes `"dynamic"` rather than omitting it —
  omission would say "no outputShape", which reads as "emits nothing" and would
  reintroduce the exact failure at the serialisation seam. It comes back as a
  callable yielding null: *a shape exists, and this process cannot resolve it.*

  **What a consumer must DO:** nothing. Purely additive — every existing kind
  reads `null`, which is the honest answer for a kind that has never declared
  one. Populating the builtins follows.

## [0.7.0] - 2026-08-25

### Added

- **`migrate_schema()` — a stored graph written against an OLDER schema now
  upgrades on read instead of being rejected.**

  The version has always been on the document. Only the TypeScript runtime acted
  on it — this runtime compared it and errored on any mismatch. So the day schema
  v2 was cut, **every stored graph would have hard-failed to import here.** On the
  PHP twin, which shares the defect, that is where durable runs RESUME, so a run
  parked on a human approval would have become unresumable.

  It could only ever be fixed BEFORE the bump: afterwards the documents are
  already unreadable by the very code meant to migrate them.

  Three rules — a **past** version migrates forward step by step; a **future**
  version is left ALONE, because we cannot know what a later schema means and
  guessing downward is worse than the version check reporting it; and a **gap**
  in the step table is left alone for the same reason.

  **What to do: nothing.** The table is empty because v1 is current, so every
  document passes through untouched.

  `steps` is a parameter rather than a hard-coded lookup because otherwise the
  seam could not be tested: with only v1 in existence there is no old document to
  migrate, so a test against the built-in table would pass identically against a
  function that did nothing.

  The PHP twin ships the identical seam in 0.31.0, and TypeScript gained the same
  step-table shape in 0.56.0. One design, three runtimes.

## [0.6.1] - 2026-08-25

### Fixed

- **`graph.inputs` was dropped on import and never written on export**, so a
  workflow's own declaration of what it ACCEPTS did not survive this runtime.

  That declaration is what `resolve_workflow_props` validates against, so every
  imported graph declared nothing and **every prop was rejected** with *"this
  workflow declares no inputs"*. Props shipped in 0.4.0 and could not be used on
  any graph loaded from a schema — which is every graph that came from anywhere.

  Export had the mirror problem: a graph designed in the TypeScript editor —
  which does emit `graph.inputs` — passed through here and came out silently
  undeclared.

  **The PHP twin had the identical gap, found the same day and reported by a
  consumer who hit it there.** Both ports transcribed the node/edge loop and
  neither carried the declaration beside it — a shape worth naming, because
  nothing failed: the graph imported cleanly, ran cleanly, and simply refused
  every value.

  A malformed entry is dropped rather than aborting the import. A bad
  declaration should not cost a consumer their whole graph, and
  `resolve_workflow_props` judges values anyway.

  **What to do: nothing.** A graph that declares no inputs behaves exactly as
  before, and `export` still omits the key entirely when there is nothing to
  write — an always-present `"inputs": []` would change the bytes of every graph
  ever saved.

## [0.6.0] - 2026-08-25

### Added

- **`RunOptions.entry_nodes` — run only the trigger that actually fired.** Names
  the live entry points; everything reachable only from the others is skipped.

  A graph may hold more than one trigger — a `manual_trigger` for hand-testing
  beside the event trigger that runs it for real — and a trigger has no inbound
  edges, which **is** the readiness rule. So every trigger's branch ran on every
  run, whichever one fired.

  The triggers themselves were harmless; everything downstream of the ones that
  did not fire was not. Measured in production against the PHP twin: an empty
  payload winning a race into a shared `transform`, and — with no workaround — a
  `user_input` on the manual branch executing during an **event**-triggered run,
  parking it to ask a person for data the event had already supplied.

  ```python
  FlowRunner().run(graph, executors, options=RunOptions(entry_nodes=["evt"]))
  ```

  **What to do: nothing.** Leaving it `None` behaves exactly as before, and that
  compatibility guarantee is row `0101` of the shared table.

  Two edges worth knowing, both pinned: **`None` is not `[]`** — unset runs every
  entry point, an empty list says none is live and runs nothing; and naming a
  node that HAS inbound edges names no entry point, so nothing runs. Validate
  your ids if you want a typo to be loud — the runtime cannot tell one from a
  deliberate empty selection.

  Pinned by `flow/entry-points` in `fancy-conformance` (7 rows), written as a
  specification before any runtime implemented it. Verified red: removing the
  gate fails exactly 5 of the 7, and the same 5 fail in the TypeScript and PHP
  twins — the shared corpus doing its job rather than three runtimes each
  re-deriving a paragraph.

## [0.5.0] - 2026-08-25

### Fixed

- **Binding one ordinary kind could silently install a GLOBAL FALLBACK for every
  unmatched node.** `bind` expands a kind into every id it answers to, and
  already refused to expand the `*` sentinel *outwards* — but nothing stopped an
  alias expanding *inwards* to it. A kind whose alias list contains `*` therefore
  turned `bind("everything", …)` into `bind("*", …)`, and from then on every node
  with no executor of its own ran that one.

  Silent by construction: a fallback that exists and a fallback that does not
  both let the run complete, and both produce a value. The `*` slot may now only
  be written by an explicit `bind("*")`.

  **This runtime and the PHP twin had the identical defect, for the identical
  reason** — both expand aliases at BIND time. TypeScript was unaffected only
  because it expands at LOOKUP time and never looks the sentinel up as a kind.
  One fixture row found it in two runtimes on the day it was written, which is
  the argument for the shared corpus made better than any prose about it.

  **What to do: nothing**, unless you registered a kind literally named `*`.

### Added

- **`flow/executor-resolution` runs here** — the `node id → kind → *` order,
  alias resolution in both directions, and failing closed when nothing matches.
  Eight rows run; the six `0200` rows carry a stated structural skip, because
  this runtime's `FlowNode` is FLATTENED: `type` IS the kind and there is no
  `data` slot for a `data.kind` to disagree from.

  The TypeScript runtime could run the WRONG executor when `type` and
  `data.kind` named two different registered kinds — with the correct executor
  registered and unused. This runtime cannot, structurally rather than by care.
  Adding a `data.kind` field here so it could answer rows about one would be
  writing code to satisfy a table, which is the inversion the conformance
  package exists to prevent, so the asymmetry is recorded on the rows instead.

## [0.4.1] - 2026-08-25

Everything here came from the runtime's FIRST OUTSIDE CONSUMER, who ran the
same 5-node graph on this engine and on the TypeScript one and diffed them.
Their headline was that the runtime works and the outputs and event types match
exactly; these are the edges that differ.

### Fixed

- **`__version__` reported a version three releases old.** It was the literal
  `"0.1.0"` while the distribution was `0.4.0`, and nothing compared them — so
  `pip install fancy-flow` handed you 0.4.0 and the package told you 0.1.0.
  Anything gating on the version at runtime branched on a release that no longer
  existed.

  It is now read from the installed distribution metadata, which removes the
  second copy rather than re-syncing it. A test asserts the property AND that
  the literal has not come back, because re-introducing one would pass on the
  day it was written and drift on the next release — which is how this happened
  the first time.

- **Passing a plain dict of executors raised `AttributeError: 'dict' object has
  no attribute 'resolve_for'`** from inside the runner. A mapping is now
  ACCEPTED and wrapped, matching the TypeScript engine, which takes a plain
  object — porting a graph between runtimes should not require rewriting the
  registry. Anything that is neither a registry nor a mapping raises a
  `TypeError` naming both.

- **Passing a dict as the graph raised `AttributeError: 'dict' object has no
  attribute 'nodes'`.** It now raises a `TypeError` naming `FlowGraph` and
  pointing at `import_workflow` for WorkflowSchema JSON.

  A dict graph is deliberately NOT accepted: a mapping could be a `FlowGraph`
  literal or a WorkflowSchema document, and guessing would make one of them
  quietly wrong. The consumer's framing was exact — *the errors surface an
  internal protocol name instead of telling the caller what to pass* — and both
  entry points (`run` and `arun`) get the same treatment, since a fix applied to
  one door makes the bug look intermittent.

## [0.4.0] - 2026-08-25

### Added

- **Workflow props — the Python twin.** `FlowGraph.inputs` declares what a
  workflow accepts and `RunOptions.props` carries what a caller passed, by NAME
  rather than keyed by node id.

  Unknown key, missing required value and wrong type each **fail the run before
  any node executes**. What this replaces was silence: `initial_inputs` is keyed
  by node id, so a caller had to know the trigger was called `t`, and a
  misspelled key was not an error — the value sat unread while the run reported
  success.

  Entry nodes are seeded by bare name (so an existing graph reading
  `{{ topic }}` keeps working unchanged) and every node gets `$props` when the
  workflow declares inputs. The expression resolver needed no change: `$props`
  is an ordinary input key and it already walks dot-paths.

  `bool` is tested before `int` in the type check, because
  `isinstance(True, int)` is true in Python — a `number` declaration would
  otherwise accept `True`, which is a check that runs, passes and asserts
  nothing.

  Pinned by `flow/workflow-props` in `fancy-conformance` (21 cases), run from
  the same file by the TypeScript and PHP runtimes.

### Fixed

- **The conformance loader skipped rows meant for OTHER languages.**
  `run_table` tested the whole `skip` map for truthiness, so a case skipped for
  PHP alone was skipped on Python too — and the log still read green, because a
  skip is not a failure. The empty-reason guard beside it was simultaneously
  unreachable, since `str({"php": "..."})` is never blank.

  This is precisely the defect `fancy-conformance`'s own notes predicted for
  the private loader copies, and it cost a real row: `0106` is skipped for PHP
  (its input is unrepresentable there) and must RUN here. The suite now reports
  21 passed / 0 skipped where it previously reported 20 / 1.

  The copy still exists only because the promoted `fancy-conformance` Python
  loader is not published on PyPI yet; when it is, this file should be deleted
  rather than maintained.

## [0.3.0] - 2026-08-24

### Added

- **A node's inputs are now addressable by the SOURCE NODE'S ID**, alongside the
  port, whenever the edge declared no `targetHandle` (fancy-flow-php#8).

  ```
  {{ in.text }}    // still works, unchanged
  {{ n2.text }}    // now works too
  ```

  **The failure this closes is silence, not inconvenience.** Authors reach for
  node ids — it is how every graph tool addresses nodes, and it is the first
  thing an assistant generating a graph writes. That resolved to nothing, and
  *nothing failed*: an unresolvable path yields an empty string, so the node
  ran, the run reported success, and the damage was output that was quietly
  wrong. The reporting consumer shipped a `document.md` containing the literal
  text of its own template, on a green run, and found out when a human opened
  the file.

  `targetHandle` is unchanged and remains the mechanism for reading something
  other than the immediate predecessor. The model was never wrong — the obvious
  spelling just meant nothing.

  **Strictly additive.** The alias is written only for edges that named no
  handle (an edge that named one said what it meant), and never over a key
  already present from the host's initial inputs or an earlier edge. A dead
  branch contributes nothing, as before.

  **What you must do: nothing.**

## [0.2.0] - 2026-08-24

### Fixed

- **`subflow` now runs its child against the parent's registry.** It fell back
  to `builtin_executors(...)` — the BARE builtins — so a host-registered kind
  resolved at top level and vanished one level down, and a host that had
  REPLACED a builtin got the package's version inside the child. The same graph
  behaved two ways depending on nesting depth, and nothing warned, because an
  unregistered kind fails closed with no outputs.

  The registry now rides on `ExecutionContext.executors`, so any executor that
  starts a nested run inherits it without opting in.

  Reported against the PHP twin as `fancy-flow-php#7` and fixed in all three
  runtimes together — found here by checking parity rather than assuming it.

### Added

- **Per-node status messages**, matching `@particle-academy/fancy-flow` 0.49.0
  and `particle-academy/fancy-flow-php` 0.21.0. A `FlowNode` may carry
  `starting_msg` / `stopping_msg`; the runner announces them around that node as
  `RunEvent.node_message()` (`node-message`, `phase` of `start` or `end`).
  Carried through `import_workflow` / `export_workflow`, and omitted from the
  document entirely when unset.

  Opt-in per node — most nodes in a graph are plumbing, and narrating all of
  them buries the steps a person follows.

  **`stopping_msg` fires only when the node SUCCEEDS.** A completion message
  after a raise tells a human the opposite of what happened.

### Added

- **`RunIdentity` on the execution context, so a node that WRITES can send an
  idempotency key.** `ctx.run` is new, and `ctx.run.step_key(ctx.node.id)` is
  the key.

  Nothing in `{node, inputs, emit, depth}` could produce a key that is the same
  on a retry and different on a different execution, so a writing connector had
  to declare `unsafe-to-replay` and send none — meaning a timed-out payment
  could never be retried, because retrying it would charge the card twice.

  What identifies a step is deliberately **not** `(run, node)`: a node
  legitimately runs many times in one run, once per subflow invocation and once
  per loop iteration. The key is the run key plus the *path of invocations* that
  led here plus an optional occurrence — `run_9f2c:billing/pay#3` — and
  `attempt` is carried on the identity but **deliberately absent from the key**.

  `is_replay_safe(window_seconds, now)` answers the other half: providers forget
  keys (Stripe after 24h), and past that window resending the key and minting a
  fresh one BOTH write twice, so the caller must refuse. Attempt 1 is always
  safe, which is what lets a run park on a human gate for a week and then write.

  Pinned across Python, TypeScript and PHP by `shared/flow-run-identity` in
  `fancy-conformance` (25 rows).

### Fixed

- **`Coordinator.retry` was wired to nothing.** `RetryPolicy` was a declared
  field with **no read site anywhere in the package** — so a host constructing
  `Coordinator(retry=RetryPolicy(tries=3))` got exactly one attempt per node and
  no error to say otherwise. `unsafe-to-replay` appeared to be honoured only
  because nothing retried at all.

  `run_to_completion()` now consults the policy: a failed node whose attempts
  are not exhausted is retried under the **same owner token**, so it re-enters
  its own claim and derives the **same** step key — which is what makes the
  retry idempotent rather than duplicative. A node declaring `unsafe-to-replay`
  is still pinned to one attempt whatever `tries` says.

  `NodeOutcome` gains `attempt` and `retryable`. A failed-but-retryable node is
  deliberately left CLAIMED rather than recorded FAILED: a FAILED node settles,
  and settling one mid-retry skips everything downstream while the run reports a
  tidy finish.

### Changed

- **BREAKING (unreleased): `Coordinator.run_key` is now `Coordinator.run`**, and
  takes a `RunIdentity` or a bare run-key string. *What to do:* rename the
  keyword — `Coordinator(..., run="run_9f2c")`. `coordinator.run_key` still
  reads the key.
- `NodeState` gains `first_attempt_at`, the retry clock. It is stamped on the
  first claim and **must never move**: a store that refreshed it per attempt
  would report a retry 25 hours late as seconds old, and a connector would reuse
  a key the provider forgot yesterday. Adapters constructing `NodeState` get a
  sane default and need no change.

## [0.1.0] - unreleased

The first cut: the pure engine, the node contracts, the registries, and a
durable layer that needs no queue library.

### Added

- **`FlowRunner`** — the port of `runFlow`. Kahn topological order, the three
  port-activation conventions (`__port`, `branch`, declared outputs), cycle
  detection, timeout, host abort, and `resume_outputs`.
  - One graph walk, driven two ways: `run()` is synchronous, `arun()` awaits
    awaitable executors. Both drive the same generator, so the routing rules
    exist once.
  - `run()` **refuses** an awaitable rather than storing a coroutine object that
    would look like success and reach every downstream node.
- **WorkflowSchema v1** — `import_workflow` / `export_workflow` / `to_json`,
  with `ImportIssue` diagnostics for unknown kinds, missing required config and
  dangling edges.
- **Registries** — `NodeKindRegistry` (kinds, aliases, config defaults and
  validation) and `ExecutorRegistry` (node id → kind → `*`, alias-aware in both
  directions, callables / objects / classes through a `Resolver`).
- **24 built-in kinds** across trigger / logic / data / ai / io / human / output,
  plus structural `note` and `subgraph`, each with a framework-free default
  executor and an offline client.
- **`{{ }}` expressions** — dot-paths only, no evaluation. Scanned rather than
  matched with a regex, so the linear-time property is structural rather than
  pattern-dependent.
- **Capabilities** — `LlmClient` and `WorkflowResolver` as host seams, so core
  ships an opinionated `llm_router` and `subflow` without any consumer
  inheriting a provider SDK.
- **`fancy_flow.durable`** — resumable runs with no queue dependency:
  `NodeClaimStore` (+ an in-memory reference), `Frontier`, per-node `replay`,
  `RetryPolicy`, fail-closed human gates, and a `Coordinator` exposing the two
  operations a queue adapter dispatches.
- **`GraphPolicy`** — kind allow/deny lists, size caps, byte hygiene and host
  rules for a graph that arrived over the wire.
- **Node manifests** — `validate`, `check_runtime_support`,
  `check_capabilities`, `satisfies_range`. The `runtimes` map is open, so a node
  can declare a `py` backend with no change to any runtime's validator.
- **Parity suites** — `shared/expr` and `shared/satisfies-range` from
  `particle-academy/fancy-conformance`; the 23 golden `WorkflowSchema` fixtures;
  a provenance check against the PHP twin's copies; and every fixture run a
  second time through the durable driver.

### Changed

Three deliberate divergences from the PHP twin, each tested and each explained
at the point of divergence:

- **`GraphPolicy.untrusted()` fails closed.** The PHP twin's leaves the
  allowlist *absent*, which permits every kind — so a caller who forgets
  `allowKinds()` gets size caps and byte hygiene from a method named
  `untrusted`. Here nothing is permitted until something is named.
  **What you must do:** pass the kinds you permit, either as
  `GraphPolicy.untrusted(allow=[...])` or with `.allow_kinds([...])`. Any policy
  that already named its kinds is unaffected.
- **No LLM auto-detection.** PHP probes for Prism / laravel-ai with
  `class_exists()`. The Python equivalent is importing a candidate to find out
  whether it is installed. **What you must do:** call
  `fancy_flow.capabilities.set_llm_client(...)`. A missing client aborts the
  node with a message naming that call.
- **`{{ list.length }}` resolves to `None`,** matching PHP rather than
  JavaScript. **What you must do:** nothing, unless a graph authored against the
  Node runtime relied on it — in which case it was already broken on PHP.

[Unreleased]: https://github.com/Particle-Academy/fancy-flow-py/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Particle-Academy/fancy-flow-py/releases/tag/v0.1.0
