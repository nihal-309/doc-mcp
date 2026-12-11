"""Graders: each returns True/False for one aspect of a run.

A case only gets the checks its keys ask for:
  expect_tool    "Read Docs"  -> that tool must be called
                 null         -> NO tool may be called
                 (key absent) -> tool use is not checked
  expect_args    {"arg": "substring"} -> some call to expect_tool has each arg containing the substring
  expect_resource  document name (or list of names) -> each @mentioned document must have been read as a resource
  forbid_tools   [tool names] -> none of these tools may be called
  answer_all     every string must appear in the final answer
  answer_any     at least one string must appear in the final answer
  db_check       {"doc": file name, "contains": [...], "not_contains": [...]} checked on the database after the run
"""
from typing import Callable


def has(text: str, needle: str) -> bool:
    return str(needle).lower() in str(text).lower()

def grade(
    case: dict,
    reply: str,
    trace: list[dict],
    read_doc_content: Callable[[str], str | None],
    resource_reads: list[dict] | None = None,
) -> dict[str, bool]:
    checks: dict[str, bool] = {}

    if "expect_resource" in case:
        wanted = case["expect_resource"]
        wanted = [wanted] if isinstance(wanted, str) else wanted
        read_names = {r["name"] for r in (resource_reads or [])}
        checks["resource_read"] = all(w in read_names for w in wanted)

    if "forbid_tools" in case:
        called_tools = {step["tool"] for step in trace}
        checks["forbidden_tool"] = not (called_tools & set(case["forbid_tools"]))

    if "expect_tool" in case:
        expected = case["expect_tool"]
        called = [step["tool"] for step in trace]
        if expected is None:
            checks["tool_selection"] = len(called) == 0
        else:
            checks["tool_selection"] = expected in called
            if "expect_args" in case:
                checks["tool_args"] = any(
                    step["tool"] == expected
                    and all(has(step["args"].get(k, ""), v) for k, v in case["expect_args"].items())
                    for step in trace
                )

    if "answer_all" in case:
        checks["answer_all"] = all(has(reply, s) for s in case["answer_all"])
    if "answer_any" in case:
        checks["answer_any"] = any(has(reply, s) for s in case["answer_any"])

    if "db_check" in case:
        spec = case["db_check"]
        content = read_doc_content(spec["doc"])
        ok = content is not None
        if ok:
            ok = all(s in content for s in spec.get("contains", []))
            ok = ok and all(s not in content for s in spec.get("not_contains", []))
        checks["db_state"] = ok

    return checks
