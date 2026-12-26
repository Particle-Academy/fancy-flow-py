"""Shared pre-release rows; expected values stay in fancy-conformance."""

from __future__ import annotations

import os
from copy import deepcopy
from pathlib import Path

import pytest
from fancy_conformance import cases

from tests.support.graph_case import graph_case

IDS = [
    "0043-router-object-routes",
    "0044-router-host-decision",
    "0045-subflow-unmapped-output",
    "0046-subflow-unmapped-stream",
    "0047-subflow-unmapped-both",
]
ROOT = os.environ.get("FANCY_FLOW_ROUTING_CONFORMANCE_ROOT")
ROWS = [
    row for row in cases("flow/graph-runs", root=Path(ROOT) if ROOT else None) if row["id"] in IDS
]


def test_all_five_shared_rows_are_required() -> None:
    assert [row["id"] for row in ROWS] == IDS


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["id"])
def test_shared_routing_row(row) -> None:
    assert graph_case(row["input"]) == row["expected"]


@pytest.mark.parametrize(
    "row", [row for row in ROWS if "workflows" in row["input"]], ids=lambda row: row["id"]
)
def test_removing_workflows_fails_the_shared_answer(row) -> None:
    doc = deepcopy(row["input"])
    del doc["workflows"]
    assert graph_case(doc) != row["expected"]


@pytest.mark.parametrize("fault", ["missing", "port", "reason"])
def test_changing_route_choice_fails_the_shared_answer(fault: str) -> None:
    row = next(row for row in ROWS if row["id"] == "0044-router-host-decision")
    doc = deepcopy(row["input"])
    if fault == "missing":
        del doc["routeChoice"]
    elif fault == "port":
        doc["routeChoice"]["port"] = "billing"
    else:
        doc["routeChoice"]["reason"] = "altered host reason"
    assert graph_case(doc) != row["expected"]
