#!/usr/bin/env python3
"""Create an offline manual review page and validate its exported feedback."""
import argparse
import hashlib
import json
from pathlib import Path

OUTCOMES = ("pass", "failed", "blocked", "skipped", "pending")

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Workhorse manual review</title>
<style>
  :root { color-scheme: light dark; }
  body { font: 1rem/1.5 system-ui, sans-serif; max-width: 58rem; margin: 2rem auto; padding: 0 1rem; }
  h1, h2, legend { line-height: 1.2; }
  fieldset { margin: 1rem 0; padding: 1rem; border: 1px solid GrayText; border-radius: .4rem; min-width: 0; }
  legend { font-weight: 700; padding: 0 .4rem; }
  label { display: block; margin-block: .6rem .2rem; }
  textarea { display: block; width: 100%; min-height: 4rem; box-sizing: border-box; }
  button, select, textarea { font: inherit; }
  button { padding: .45rem .85rem; }
  :focus-visible { outline: 2px solid Highlight; outline-offset: 3px; }
  p, li, dd, legend { overflow-wrap: anywhere; }
  dd { margin-inline-start: 1.25rem; }
</style>
</head>
<body>
<main>
<h1 id="title">Workhorse manual review</h1>
<p id="snapshot"></p>
<section aria-labelledby="judge-heading">
<h2 id="judge-heading">Recorded judge verdict</h2>
<p id="judge"></p>
</section>
<h2>Manual test cases</h2>
<p>Perform each case yourself. Mark it reviewed and choose the observed result.
Add a note for failures, blockers, or skips. Export your record before closing this page.</p>
<form id="review">
<div id="cases"></div>
<button type="submit">Export review JSON</button>
<p id="status" role="status"></p>
</form>
</main>
<script type="application/json" id="run-data">__RUN_DATA__</script>
<script>
const run = JSON.parse(document.getElementById("run-data").textContent);
document.getElementById("title").textContent = run.title;
document.getElementById("snapshot").textContent = "Run " + run.run_id + " · Revision " + run.revision;
document.getElementById("judge").textContent = run.judge.verdict + " · " + run.judge.summary;

function append(parent, tag, text) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  parent.appendChild(el);
  return el;
}
function labeled(parent, text, tag, id) {
  const label = append(parent, "label", text);
  label.htmlFor = id;
  const control = append(parent, tag);
  control.id = id;
  return control;
}

const cases = document.getElementById("cases");
const entries = run.cases.map((item, index) => {
  const fieldset = append(cases, "fieldset");
  append(fieldset, "legend", item.id + " · " + item.feature);
  append(fieldset, "p", "Steps");
  const steps = append(fieldset, "ol");
  item.steps.forEach(step => append(steps, "li", step));
  const facts = append(fieldset, "dl");
  append(facts, "dt", "Expected result");
  append(facts, "dd", item.expected);
  append(facts, "dt", "Recorded evidence");
  const evidence = append(facts, "dd");
  if (item.evidence.length) {
    const list = append(evidence, "ul");
    item.evidence.forEach(entry => append(list, "li", entry));
  } else {
    evidence.textContent = "No evidence recorded.";
  }
  const checkLabel = append(fieldset, "label");
  const checked = append(checkLabel, "input");
  checked.type = "checkbox";
  checkLabel.append(" Reviewed");
  const outcome = labeled(fieldset, "Observed result", "select", "outcome-" + index);
  [["", "Choose a result"], ["pass", "Pass"], ["failed", "Failed"],
   ["blocked", "Blocked"], ["skipped", "Skipped"]].forEach(([value, label]) => {
    append(outcome, "option", label).value = value;
  });
  const notes = labeled(fieldset, "Notes (required for failures, blockers, or skips)", "textarea", "notes-" + index);
  function update() {
    outcome.disabled = !checked.checked;
    outcome.required = checked.checked;
    if (!checked.checked) outcome.value = "";
    notes.required = checked.checked && ["failed", "blocked", "skipped"].includes(outcome.value);
    notes.setCustomValidity(notes.required && !notes.value.trim() ? "Add a note explaining the result." : "");
  }
  checked.addEventListener("change", update);
  outcome.addEventListener("change", update);
  notes.addEventListener("input", update);
  update();
  return {item, checked, outcome, notes};
});

document.getElementById("review").addEventListener("submit", event => {
  event.preventDefault();
  if (!event.currentTarget.reportValidity()) return;
  const results = entries.map(({item, checked, outcome, notes}) => ({
    id: item.id,
    reviewed: checked.checked,
    outcome: checked.checked ? outcome.value : "pending",
    notes: notes.value.trim(),
  }));
  const data = {run_id: run.run_id, revision: run.revision, packet_id: run.packet_id, results};
  const blob = new Blob([JSON.stringify(data, null, 2) + "\\n"], {type: "application/json"});
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "workhorse-review.json";
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  document.getElementById("status").textContent = "Review export requested. Check your browser downloads.";
});
</script>
</body>
</html>
"""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def string_list(value):
    return isinstance(value, list) and all(nonempty(item) for item in value)


def read_object(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(data, dict), f"{path}: expected a JSON object")
    return data


def load_run(path):
    run = read_object(path)
    for key in ("run_id", "title", "revision"):
        require(nonempty(run.get(key)), f"run.{key} must be a nonempty string")
    require("packet_id" not in run, "run.packet_id is assigned by the renderer")
    judge = run.get("judge")
    require(isinstance(judge, dict), "run.judge must be an object")
    require(judge.get("verdict") in ("pass", "changes-required", "blocked"), "run.judge.verdict is invalid")
    require(nonempty(judge.get("summary")), "run.judge.summary must be a nonempty string")
    cases = run.get("cases")
    require(isinstance(cases, list) and bool(cases), "run.cases must contain at least one case")
    seen = set()
    for index, case in enumerate(cases):
        label = f"run.cases[{index}]"
        require(isinstance(case, dict), f"{label} must be an object")
        for key in ("id", "feature", "expected"):
            require(nonempty(case.get(key)), f"{label}.{key} must be a nonempty string")
        require(case["id"] not in seen, f"duplicate case ID: {case['id']}")
        seen.add(case["id"])
        require(string_list(case.get("steps")) and bool(case["steps"]), f"{label}.steps must contain steps")
        require(string_list(case.get("evidence")), f"{label}.evidence must be an array of strings")
    return {
        "run_id": run["run_id"], "title": run["title"], "revision": run["revision"],
        "judge": {key: judge[key] for key in ("verdict", "summary")},
        "cases": [
            {key: case[key] for key in ("id", "feature", "steps", "expected", "evidence")}
            for case in cases
        ],
    }


def packet_id(run):
    canonical = json.dumps(run, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def render(run):
    # Escape HTML raw-text delimiters before inserting JSON in a script element.
    payload = json.dumps({**run, "packet_id": packet_id(run)}, ensure_ascii=True).replace("<", "\\u003c")
    return PAGE.replace("__RUN_DATA__", payload, 1)


def validate_feedback(run, review):
    for key in ("run_id", "revision"):
        require(review.get(key) == run[key], f"review.{key} does not match the run")
    identity = packet_id(run)
    require(review.get("packet_id") == identity, "review packet does not match the current run contents")
    expected = {case["id"]: case["feature"] for case in run["cases"]}
    results = review.get("results")
    require(isinstance(results, list), "review.results must be an array")
    seen = set()
    counts = dict.fromkeys(OUTCOMES, 0)
    non_pass = []
    for result in results:
        require(isinstance(result, dict), "review result must be an object")
        case_id = result.get("id")
        require(nonempty(case_id) and case_id in expected, "unexpected review case ID")
        require(case_id not in seen, f"duplicate review case ID: {case_id}")
        seen.add(case_id)
        reviewed = result.get("reviewed")
        outcome = result.get("outcome")
        notes = result.get("notes")
        require(type(reviewed) is bool, f"{case_id}: reviewed must be a boolean")
        require(outcome in OUTCOMES, f"{case_id}: invalid outcome")
        require(reviewed == (outcome != "pending"), f"{case_id}: reviewed conflicts with outcome")
        require(isinstance(notes, str), f"{case_id}: notes must be a string")
        if outcome in ("failed", "blocked", "skipped"):
            require(nonempty(notes), f"{case_id}: {outcome} requires notes")
        counts[outcome] += 1
        if outcome != "pass":
            non_pass.append({
                "id": case_id, "feature": expected[case_id],
                "outcome": outcome, "notes": notes.strip(),
            })
    missing = expected.keys() - seen
    require(not missing, "missing review case IDs: " + ", ".join(sorted(missing)))
    if counts["failed"]:
        gate = "changes-required"
    elif non_pass:
        gate = "blocked"
    else:
        gate = "pass"
    return {
        "run_id": run["run_id"], "revision": run["revision"], "packet_id": identity,
        "judge_verdict": run["judge"]["verdict"], "manual_gate": gate,
        "summary": counts, "non_pass_cases": non_pass,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    page = commands.add_parser("render", help="Render an offline manual checklist")
    page.add_argument("run", type=Path)
    page.add_argument("output", type=Path)
    feedback = commands.add_parser("feedback", help="Write validated manual review feedback")
    feedback.add_argument("run", type=Path)
    feedback.add_argument("review", type=Path)
    feedback.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        run = load_run(args.run)
        if args.command == "render":
            output = render(run)
        else:
            result = validate_feedback(run, read_object(args.review))
            output = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(output)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
