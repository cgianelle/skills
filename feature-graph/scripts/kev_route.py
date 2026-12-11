#!/usr/bin/env python3
"""Route a feature-graph PRD with a Kev decision model.

Asks Kev (POST /v1/systemone) whether a PRD needs UX design, architecture,
and whether it is small enough for the fast path, then writes routing.md.

Fails open: if no decision server answers, every node runs (the full
diamond), and the command still exits 0.

Usage:
  kev_route.py --prd docs/<slug>/prd.md --out docs/<slug>/routing.md
  kev_route.py --out docs/<slug>/routing.md --set ux=run arch=skip fast=no --by "Gate 1: user"
  kev_route.py --probe
  kev_route.py --eval scripts/fixtures/labels.json

Environment:
  KEV_URL      decision server base URL, tried first (e.g. http://127.0.0.1:8008)
  KEV_MODEL    model name to send (default: discovered from /v1/models, else kev-latest)
  KEV_API_KEY  bearer token, if the server requires one

Python standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = SKILL_DIR / "routing-questions.json"
TEMPLATE_PATH = SKILL_DIR / "templates" / "routing-template.md"

DEFAULT_BACKENDS = ("http://127.0.0.1:1234", "http://127.0.0.1:8008")
CONNECT_TIMEOUT_S = 2.0
INFERENCE_TIMEOUT_S = 30.0
TOTAL_BUDGET_S = 40.0  # hard ceiling across all backends and models

NODES = ("ux", "arch", "fast")
NODE_LABELS = {"ux": "ux-designer", "arch": "architect", "fast": "fast path"}
# Rank = how much work a value keeps in the graph. Routing may only raise it.
AGENT_RANK = {"skip": 0, "ask": 1, "run": 2}
FAST_RANK = {"yes": 0, "ask": 1, "no": 2}
FULL_DIAMOND = {"ux": "run", "arch": "run", "fast": "no"}


class DecisionUnavailable(Exception):
    """No decision server gave a usable answer."""


# ---------------------------------------------------------------------------
# Decision server client
# ---------------------------------------------------------------------------

@dataclass
class KevAnswer:
    backend: str
    model: str
    answers: dict
    latency_ms: float
    request_id: str


def candidate_backends() -> list[str]:
    seen: list[str] = []
    for url in (os.environ.get("KEV_URL"), *DEFAULT_BACKENDS):
        if url and url.rstrip("/") not in seen:
            seen.append(url.rstrip("/"))
    return seen


def can_connect(base: str) -> bool:
    parsed = urllib.parse.urlparse(base)
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        with socket.create_connection((parsed.hostname, port), timeout=CONNECT_TIMEOUT_S):
            return True
    except OSError:
        return False


def http_json(url: str, payload: dict | None, timeout: float) -> tuple[dict, dict]:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("Content-Type", "application/json")
    if os.environ.get("KEV_API_KEY"):
        req.add_header("Authorization", f"Bearer {os.environ['KEV_API_KEY']}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode() or "{}"), dict(resp.headers)
    except urllib.error.HTTPError as err:
        body = err.read().decode(errors="replace")[:300]
        raise DecisionUnavailable(f"HTTP {err.code} from {url}: {body}") from err
    except (urllib.error.URLError, TimeoutError, socket.timeout) as err:
        raise DecisionUnavailable(f"{url}: {err}") from err
    except json.JSONDecodeError as err:
        raise DecisionUnavailable(f"{url}: response is not JSON") from err


def model_candidates(base: str) -> list[str]:
    if os.environ.get("KEV_MODEL"):
        return [os.environ["KEV_MODEL"]]
    ids: list[str] = []
    try:
        listing, _ = http_json(f"{base}/v1/models", None, CONNECT_TIMEOUT_S + 3)
        for entry in listing.get("data", listing.get("models", [])):
            name = entry.get("id") or entry.get("name") if isinstance(entry, dict) else entry
            if isinstance(name, str) and "kev" in name.lower():
                ids.append(name)
    except DecisionUnavailable:
        pass
    # Prefer sizes known to fit a 48 GB Mac and to ship a working decision head.
    preference = ("9b", "4b", "0.8b")
    ids.sort(key=lambda n: next((i for i, p in enumerate(preference) if p in n.lower()), len(preference)))
    return [*ids[:3], "kev-latest"] if "kev-latest" not in ids else ids[:3]


def validate_answers(answers: object, questions: dict) -> dict:
    if not isinstance(answers, dict):
        raise DecisionUnavailable("response has no 'answers' object")
    for qid, spec in questions.items():
        ans = answers.get(qid)
        if not isinstance(ans, dict):
            raise DecisionUnavailable(f"answer for '{qid}' missing")
        if spec["type"] == "noul" and not isinstance(ans.get("noul"), (int, float)):
            raise DecisionUnavailable(f"answer for '{qid}' has no numeric 'noul'")
        if spec["type"] in ("score", "choice") and not isinstance(ans.get("probabilities"), dict):
            raise DecisionUnavailable(f"answer for '{qid}' has no 'probabilities'")
    return answers


def ask_kev(state: str, questions: dict) -> KevAnswer:
    reasons: list[str] = []
    deadline = time.monotonic() + TOTAL_BUDGET_S
    for base in candidate_backends():
        if time.monotonic() >= deadline:
            reasons.append(f"gave up after {TOTAL_BUDGET_S:.0f} s")
            break
        if not can_connect(base):
            reasons.append(f"{base} not reachable")
            continue
        for model in model_candidates(base):
            remaining = deadline - time.monotonic()
            if remaining <= 1:
                break
            payload = {"state": state, "model": model, "questions": questions}
            started = time.monotonic()
            try:
                body, headers = http_json(f"{base}/v1/systemone", payload, min(INFERENCE_TIMEOUT_S, remaining))
                if "error" in body:
                    raise DecisionUnavailable(f"{base} ({model}): {str(body['error'])[:200]}")
                answers = validate_answers(body.get("answers"), questions)
            except DecisionUnavailable as err:
                reasons.append(str(err))
                continue
            latency = body.get("latency_ms") or (time.monotonic() - started) * 1000
            request_id = next((v for k, v in headers.items() if k.lower() == "x-typesafe-request-id"), "")
            return KevAnswer(base, body.get("model", model), answers, float(latency), request_id)
    raise DecisionUnavailable("; ".join(reasons) or "no backends configured")


# ---------------------------------------------------------------------------
# Decision policy
# ---------------------------------------------------------------------------

@dataclass
class Routing:
    recommended: dict
    why: dict
    source: str
    reason: str = ""
    kev: KevAnswer | None = None
    rows: list = field(default_factory=list)


def gate(p: float, t: dict) -> str:
    if p >= t["run"]:
        return "run"
    if p <= t["skip"]:
        return "skip"
    return "ask"


def decide(answers: dict, t: dict) -> tuple[dict, dict]:
    p_ux = float(answers["needs_ux"]["noul"])
    p_arch = float(answers["needs_architecture"]["noul"])
    p_trivial = float(answers["change_size"]["probabilities"].get("0", 0.0))
    ux, arch = gate(p_ux, t), gate(p_arch, t)

    if "run" in (ux, arch):
        fast, fast_why = "no", "a spec is needed"
    elif p_trivial >= t["fast_yes"] and ux == arch == "skip":
        fast, fast_why = "yes", f"P(trivial)={p_trivial:.2f} ≥ {t['fast_yes']:.2f}, both specs skip"
    elif p_trivial >= t["fast_ask"]:
        fast, fast_why = "ask", f"P(trivial)={p_trivial:.2f}"
    else:
        fast, fast_why = "no", f"P(trivial)={p_trivial:.2f} < {t['fast_ask']:.2f}"

    def why(p: float, verdict: str) -> str:
        op = {"run": "≥", "skip": "≤", "ask": "between"}[verdict]
        if verdict == "ask":
            return f"P={p:.2f}, between {t['skip']:.2f} and {t['run']:.2f}"
        return f"P={p:.2f} {op} {t[verdict]:.2f}"

    return ({"ux": ux, "arch": arch, "fast": fast},
            {"ux": why(p_ux, ux), "arch": why(p_arch, arch), "fast": fast_why})


def apply_floor(rec: dict, why: dict, floor: dict) -> None:
    """Routing only adds agents: never go below what an earlier Final chose."""
    for node in NODES:
        prev = floor.get(node)
        if prev in (None, "pending"):
            continue
        rank = FAST_RANK if node == "fast" else AGENT_RANK
        if rank.get(prev, 0) > rank[rec[node]]:
            rec[node] = prev
            why[node] += f"; kept '{prev}' from earlier Final (routing only adds agents)"


def answer_rows(answers: dict, questions: dict) -> list[str]:
    rows = []
    for qid, spec in questions.items():
        ans = answers[qid]
        if spec["type"] == "noul":
            rows.append(f"| `{qid}` | noul | P(yes)={ans['noul']:.2f} | — |")
        else:
            probs = ", ".join(f"{k}: {float(v):.2f}" for k, v in ans["probabilities"].items())
            result = ans.get("score", ans.get("choice", ""))
            result = f"{result:.2f}" if isinstance(result, (int, float)) else result
            rows.append(f"| `{qid}` | {spec['type']} | {result} (conf {float(ans.get('confidence', 0)):.2f}) | {probs} |")
    return rows


# ---------------------------------------------------------------------------
# routing.md read/write
# ---------------------------------------------------------------------------

KV_RE = re.compile(r"(\w+)=([\w-]+)")


def parse_kv(text: str) -> dict:
    return dict(KV_RE.findall(text))


def read_existing(path: Path) -> tuple[dict, str]:
    if not path.exists():
        return {}, ""
    text = path.read_text()
    final = re.search(r"<!-- kev-route final ([^>]*)-->", text)
    log = re.search(r"<!-- log:start -->\n(.*?)<!-- log:end -->", text, re.S)
    return (parse_kv(final.group(1)) if final else {}), (log.group(1).rstrip("\n") if log else "")


def final_block(final: dict, set_by: str) -> str:
    rows = ["| Node | Final | Set by |", "|------|-------|--------|"]
    rows += [f"| {NODE_LABELS[n]} | {final.get(n, 'pending')} | {set_by} |" for n in NODES]
    kv = " ".join(f"{n}={final.get(n, 'pending')}" for n in NODES)
    return "\n".join(rows) + f"\n\n<!-- kev-route final {kv} -->"


def replace_between(text: str, start: str, end: str, body: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    return pattern.sub(lambda _: f"{start}\n{body}\n{end}", text, count=1)


def now() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def carried_final(recommended: dict, prior_final: dict) -> dict:
    """Keep an earlier gate's Final unless routing now asks for more work there."""
    final = {}
    for node in NODES:
        prev = prior_final.get(node, "pending")
        rank = FAST_RANK if node == "fast" else AGENT_RANK
        if prev == "pending" or rank[recommended[node]] > rank.get(prev, 0):
            final[node] = "pending"
        else:
            final[node] = prev
    return final


def render(routing: Routing, prd: Path, out: Path, thresholds: dict,
           prior_final: dict, prior_log: str) -> str:
    template = TEMPLATE_PATH.read_text()
    if routing.kev:
        k = routing.kev
        source = (f"kev — `{k.backend}`, model `{k.model}`, {k.latency_ms:.0f} ms"
                  + (f", request `{k.request_id}`" if k.request_id else ""))
    else:
        source = f"**fallback** — Kev unavailable ({routing.reason}). Defaulting to the full diamond."
    rec_kv = " ".join(f"{n}={routing.recommended[n]}" for n in NODES) + f" source={routing.source}"
    log_line = f"- {now()} routed (source={routing.source}): {rec_kv.rsplit(' source=', 1)[0]}"
    values = {
        "slug": out.parent.name or "feature",
        "date": now(),
        "prd": str(prd),
        "source_line": source,
        "answers_rows": "\n".join(routing.rows) or "| — | — | not asked (fallback) | — |",
        "t_run": f"{thresholds['run']:.2f}", "t_skip": f"{thresholds['skip']:.2f}",
        "t_fast_yes": f"{thresholds['fast_yes']:.2f}", "t_fast_ask": f"{thresholds['fast_ask']:.2f}",
        "recommended_rows": "\n".join(
            f"| {NODE_LABELS[n]} | {routing.recommended[n]} | {routing.why[n]} |" for n in NODES),
        "recommended_kv": rec_kv,
        "final_block": final_block(carried_final(routing.recommended, prior_final),
                                   "carried from earlier gate; `pending` = needs a gate decision"
                                   if any(v != "pending" for v in prior_final.values()) else "—"),
        "log_block": "\n".join(filter(None, [prior_log, log_line])),
    }
    for key, val in values.items():
        template = template.replace("{{" + key + "}}", val)
    return template


def route(prd: Path, out: Path, config: dict) -> Routing:
    questions, thresholds = config["questions"], config["thresholds"]
    prior_final, _ = read_existing(out)
    try:
        state = prd.read_text()
        if not state.strip():
            raise DecisionUnavailable(f"{prd} is empty")
        kev = ask_kev(state, questions)
        rec, why = decide(kev.answers, thresholds)
        routing = Routing(rec, why, "kev", kev=kev, rows=answer_rows(kev.answers, questions))
    except (DecisionUnavailable, OSError, KeyError, ValueError, TypeError) as err:
        reason = str(err) or err.__class__.__name__
        complete_prior = all(prior_final.get(n) not in (None, "pending") for n in NODES)
        rec = dict(prior_final) if complete_prior else dict(FULL_DIAMOND)
        why = {n: ("kept earlier Final (Kev unavailable)" if complete_prior else "fallback: Kev unavailable")
               for n in NODES}
        routing = Routing(rec, why, "fallback", reason=reason)
    apply_floor(routing.recommended, routing.why, prior_final)
    return routing


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_route(args: argparse.Namespace, config: dict) -> int:
    prd, out = Path(args.prd), Path(args.out)
    prior_final, prior_log = read_existing(out)
    routing = route(prd, out, config)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(routing, prd, out, config["thresholds"], prior_final, prior_log))
    line = " ".join(f"{n}={routing.recommended[n]}" for n in NODES)
    reason = f" reason={json.dumps(routing.reason)}" if routing.reason else ""
    print(f"ROUTE {line} source={routing.source}{reason}")
    print(out)
    return 0


def cmd_set(args: argparse.Namespace) -> int:
    out = Path(args.out)
    if not out.exists():
        print(f"ERROR {out} does not exist; run with --prd first", file=sys.stderr)
        return 2
    final, log = read_existing(out)
    allowed = {"ux": AGENT_RANK, "arch": AGENT_RANK, "fast": FAST_RANK}
    for item in args.set:
        node, _, value = item.partition("=")
        if node not in allowed or value not in allowed[node] or value == "ask":
            print(f"ERROR bad --set value '{item}' (ux|arch=run|skip, fast=yes|no)", file=sys.stderr)
            return 2
        final[node] = value
    if final.get("fast") == "yes" and "run" in (final.get("ux"), final.get("arch")):
        print("ERROR fast=yes cannot be combined with a spec that runs", file=sys.stderr)
        return 2
    text = out.read_text()
    text = replace_between(text, "<!-- final:start -->", "<!-- final:end -->", final_block(final, args.by))
    entry = f"- {now()} final set by {args.by}: " + " ".join(f"{n}={final.get(n, 'pending')}" for n in NODES)
    text = replace_between(text, "<!-- log:start -->", "<!-- log:end -->", "\n".join(filter(None, [log, entry])))
    out.write_text(text)
    print("FINAL " + " ".join(f"{n}={final.get(n, 'pending')}" for n in NODES))
    return 0


def cmd_probe(config: dict) -> int:
    tiny = {"ping": {"type": "noul", "instructions": "Is this text about software?"}}
    ok = False
    for base in candidate_backends():
        if not can_connect(base):
            print(f"{base}: not reachable")
            continue
        models = model_candidates(base)
        print(f"{base}: reachable; trying models {models}")
        for model in models:
            try:
                body, _ = http_json(f"{base}/v1/systemone",
                                    {"state": "Add a --json flag to a CLI.", "model": model, "questions": tiny},
                                    INFERENCE_TIMEOUT_S)
                if "error" in body:
                    raise DecisionUnavailable(str(body["error"])[:200])
                validate_answers(body.get("answers"), tiny)
                print(f"  {model}: OK  P(yes)={body['answers']['ping']['noul']:.2f}")
                ok = True
            except DecisionUnavailable as err:
                print(f"  {model}: FAIL {err}")
    print("PROBE ok" if ok else "PROBE none — routing will fall back to the full diamond")
    return 0 if ok else 1


def cmd_eval(labels_path: Path, config: dict) -> int:
    spec = json.loads(labels_path.read_text())
    base_dir = labels_path.parent
    t, questions = config["thresholds"], config["questions"]
    wrong_skips = wrong_runs = asks = correct = total = 0
    print(f"{'fixture':<28} {'node':<5} {'label':<5} {'rec':<5} P")
    for fx in spec["fixtures"]:
        state = (base_dir / fx["file"]).read_text()
        try:
            kev = ask_kev(state, questions)
        except DecisionUnavailable as err:
            print(f"EVAL unavailable: {err}")
            return 2
        rec, _ = decide(kev.answers, t)
        probs = {"ux": kev.answers["needs_ux"]["noul"], "arch": kev.answers["needs_architecture"]["noul"],
                 "fast": kev.answers["change_size"]["probabilities"].get("0", 0.0)}
        for node in NODES:
            label, got = fx[node], rec[node]
            total += 1
            verdict = "ok"
            if got == "ask":
                asks += 1
                verdict = "ask"
            elif got == label:
                correct += 1
            elif (node != "fast" and got == "skip") or (node == "fast" and got == "yes"):
                wrong_skips += 1
                verdict = "WRONG SKIP"
            else:
                wrong_runs += 1
                verdict = "extra run"
            print(f"{fx['file']:<28} {node:<5} {label:<5} {got:<5} {float(probs[node]):.2f}  {verdict}")
    decided = total - asks
    print(f"\nEVAL decisions={total} correct={correct} asks={asks} wrong_skips={wrong_skips} "
          f"extra_runs={wrong_runs} accept_rate={decided / total:.0%} "
          f"accuracy_when_decided={(correct / decided if decided else 0):.0%}")
    return 1 if wrong_skips else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--prd", help="path to prd.md")
    parser.add_argument("--out", help="path to routing.md")
    parser.add_argument("--set", nargs="+", metavar="NODE=VALUE", help="record the gate's Final decision")
    parser.add_argument("--by", default="orchestrator", help="who set Final (with --set)")
    parser.add_argument("--probe", action="store_true", help="report which decision server answers")
    parser.add_argument("--eval", metavar="LABELS_JSON", help="score the policy on labelled fixtures")
    parser.add_argument("--questions", default=str(QUESTIONS_PATH), help="questions/thresholds JSON")
    args = parser.parse_args(argv)

    config = json.loads(Path(args.questions).read_text())
    if args.probe:
        return cmd_probe(config)
    if args.eval:
        return cmd_eval(Path(args.eval), config)
    if args.set:
        if not args.out:
            parser.error("--set needs --out")
        return cmd_set(args)
    if not (args.prd and args.out):
        parser.error("routing needs --prd and --out")
    return cmd_route(args, config)


if __name__ == "__main__":
    sys.exit(main())
