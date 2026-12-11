"""Run the eval suite.

    python -m evals.run_evals --provider ollama --repeats 3
    python -m evals.run_evals --provider gemini --repeats 3 --sleep 2
    python -m evals.run_evals --only edit        # run cases whose id contains "edit"

Run it from the project root so the server subprocess finds mcp_server.py.
"""
import argparse
import asyncio
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from evals import EVAL_DATABASE_URL  # must come first: points the app at the test DB
from dotenv import load_dotenv

load_dotenv()  # loads GEMINI_API_KEY etc. (does not override DATABASE_URL)

from core.cli_chat import CliChat  # noqa: E402
from core.gemini_service import GeminiService  # noqa: E402
from core.ollama_service import OllamaService  # noqa: E402
from evals.fixtures import read_doc_content, reset_db  # noqa: E402
from evals.graders import grade  # noqa: E402
from mcp_client import MCPClient  # noqa: E402

EVALS_DIR = Path(__file__).parent

def load_cases(path: Path, only: str | None) -> list[dict]:
    cases = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            cases.append(json.loads(line))
    if only:
        cases = [c for c in cases if only in c["id"]]
    return cases


def make_llm(provider: str):
    if provider == "gemini":
        return GeminiService(model=os.getenv("GEMINI_MODEL", "gemini-3.6-flash"))
    return OllamaService(
        model=os.getenv("OLLAMA_MODEL", "qwen3.5:4b"),
        host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
    )


async def run_once(client: MCPClient, llm, case: dict) -> dict:
    reset_db()  # identical starting data for every run
    chat = CliChat(clients={"doc_client": client}, llm=llm)  # fresh history for every run
    await chat.load_resources()
    await chat.initialize()

    error = None
    reply = ""
    start = time.perf_counter()
    try:
        reply = await chat.ask(case["prompt"])
    except Exception as e:  # a crash is a failed run, not a crashed eval
        error = f"{type(e).__name__}: {e}"
    seconds = round(time.perf_counter() - start, 2)

    checks = grade(case, reply, chat.trace, read_doc_content, chat.resource_trace) if error is None else {}
    if error is not None:
        passed = False
    elif not checks:
        passed = None  # nothing automatic to check: a human has to decide
    else:
        passed = all(checks.values())
    return {
        "case_id": case["id"],
        "prompt": case["prompt"],
        "rubric": case.get("rubric"),
        "passed": passed,
        # a human looks at: flagged cases, anything unscored, and every failure
        # (a failure may be a real bug or just a too-strict check)
        "needs_review": bool(case.get("human_review")) or passed is not True,
        "checks": checks,
        "error": error,
        "reply": reply,
        "trace": chat.trace,
        "resource_reads": chat.resource_trace,
        "tool_calls": len(chat.trace),
        "seconds": seconds,
    }


def summarize(runs: list[dict]) -> dict:
    n = len(runs)
    scored = [r for r in runs if r["passed"] is not None]
    check_names = sorted({name for r in runs for name in r["checks"]})
    summary = {
        "runs": n,
        "task_success_pct": (
            round(100 * sum(r["passed"] is True for r in scored) / len(scored), 1) if scored else None
        ),
        "runs_waiting_for_human": n - len(scored),
        "avg_tool_calls": round(sum(r["tool_calls"] for r in runs) / n, 2),
        "avg_seconds": round(sum(r["seconds"] for r in runs) / n, 2),
        "errors": sum(1 for r in runs if r["error"]),
        "per_check_pct": {},
    }
    for name in check_names:
        relevant = [r for r in runs if name in r["checks"]]
        summary["per_check_pct"][name] = round(
            100 * sum(r["checks"][name] for r in relevant) / len(relevant), 1
        )
    return summary


def write_review_file(path: Path, provider: str, model_name: str, runs: list[dict]) -> int:
    """Markdown file for a human: transcript of every run that needs a person's judgement."""
    lines = [
        f"# Human review: {provider} / {model_name}",
        "",
        "Read each run, then tick one box. The automatic verdict is only a hint.",
        "If you disagree with it, the grader or the case needs fixing, not just the model.",
        "",
    ]
    count = 0
    for r in runs:
        if not r["needs_review"]:
            continue
        count += 1
        auto = {True: "PASS", False: "FAIL", None: "no automatic checks"}[r["passed"]]
        lines += [f"## {r['case_id']} (run {r['run']}) - automatic verdict: {auto}", ""]
        lines += [f"**Prompt:** {r['prompt']}", ""]
        if r.get("rubric"):
            lines += [f"**Rubric:** {r['rubric']}", ""]
        failed = [k for k, v in r["checks"].items() if not v]
        if failed:
            lines += [f"**Failed automatic checks:** {', '.join(failed)}", ""]
        if r["error"]:
            lines += [f"**Error:** {r['error']}", ""]
        lines.append("**Tool calls:**")
        if r["trace"]:
            for step in r["trace"]:
                lines.append(f"- `{step['tool']}` {json.dumps(step['args'])} -> {step['output'][:200]!r}")
        else:
            lines.append("- (none)")
        if r["resource_reads"]:
            lines.append(f"**Resources read:** {', '.join(x['name'] for x in r['resource_reads'])}")
        quoted_reply = (r["reply"] or "(empty)").replace("\n", "\n> ")
        lines += ["", "**Reply:**", "", f"> {quoted_reply}", ""]
        lines += ["**Human verdict:** [ ] pass  [ ] fail   **Notes:**", "", "---", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return count


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", default=os.getenv("PROVIDER", "ollama"), choices=["ollama", "gemini"])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--cases", default=str(EVALS_DIR / "cases.jsonl"))
    parser.add_argument("--only", default=None, help="run only cases whose id contains this text")
    parser.add_argument("--sleep", type=float, default=0.0, help="seconds to wait between runs (free-tier rate limits)")
    args = parser.parse_args()

    cases = load_cases(Path(args.cases), args.only)
    all_runs: list[dict] = []

    async with make_llm(args.provider) as llm, MCPClient(
        command=sys.executable,
        args=["mcp_server.py"],
        env={"DATABASE_URL": EVAL_DATABASE_URL},  # the server subprocess uses the test DB too
    ) as client:
        await llm.verify_model()
        model_name = getattr(llm, "model", None) or getattr(llm, "_model", "?")
        print(f"provider={args.provider} model={model_name} cases={len(cases)} repeats={args.repeats}\n")

        for case in cases:
            for i in range(args.repeats):
                result = await run_once(client, llm, case)
                result["run"] = i + 1
                all_runs.append(result)
                status = {True: "PASS", False: "FAIL", None: "REVIEW"}[result["passed"]]
                failed = [k for k, v in result["checks"].items() if not v]
                detail = result["error"] or (", ".join(failed) if failed else "")
                print(f"{status}  {case['id']:<12} run {i + 1}  {result['seconds']:>6}s  {detail}")
                if args.sleep:
                    await asyncio.sleep(args.sleep)

    print("\n--- per case ---")
    for case in cases:
        runs = [r for r in all_runs if r["case_id"] == case["id"]]
        scored = [r for r in runs if r["passed"] is not None]
        wins = sum(r["passed"] is True for r in scored)
        waiting = len(runs) - len(scored)
        print(f"{case['id']:<22} {wins}/{len(scored)} passed" + (f" ({waiting} waiting for human)" if waiting else ""))

    summary = summarize(all_runs)
    print("\n--- summary ---")
    print(json.dumps(summary, indent=2))

    out_dir = EVALS_DIR / "results"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_file = out_dir / f"{stamp}-{args.provider}.json"
    out_file.write_text(
        json.dumps({"provider": args.provider, "model": model_name, "summary": summary, "runs": all_runs}, indent=2),
        encoding="utf-8",
    )
    print(f"\nSaved {out_file}")
    review_file = out_dir / f"{stamp}-{args.provider}-review.md"
    n_review = write_review_file(review_file, args.provider, model_name, all_runs)
    print(f"{n_review} runs need a human look: {review_file}")


if __name__ == "__main__":
    asyncio.run(main())
