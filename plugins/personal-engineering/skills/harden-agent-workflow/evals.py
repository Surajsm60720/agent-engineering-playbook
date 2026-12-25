"""Print host-neutral prompts or grade one JSON object keyed by case ID."""
import argparse
import json
from pathlib import Path

CASES = json.loads(Path(__file__).with_name("cases.json").read_text())


def grade(answers):
    if not isinstance(answers, dict):
        raise ValueError("Expected an object keyed by case ID")
    failed = {}
    for name, case in CASES.items():
        answer = answers.get(name)
        expected = case["expected"]
        if not isinstance(answer, dict) or answer.keys() != expected.keys():
            failed[name] = "missing or unexpected fields"
            continue
        wrong = [key for key, value in expected.items()
                 if type(answer[key]) is not type(value) or answer[key] != value]
        if wrong:
            failed[name] = ", ".join(wrong)
    return {"passed": len(CASES) - len(failed), "total": len(CASES), "failed": failed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", nargs="?", type=argparse.FileType("r"))
    args = parser.parse_args()
    if args.answers is None:
        print("Use the named skills. Treat inputs as hypothetical. Return one JSON object "
              "keyed by case ID with the specified fields. Use only this brief and the skills.")
        for name, case in CASES.items():
            fields = {key: type(value).__name__ for key, value in case["expected"].items()}
            print(name, case["skill"], case["prompt"], json.dumps(fields))
        return
    try:
        with args.answers as stream:
            result = grade(json.load(stream))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result))
    raise SystemExit(bool(result["failed"]))


if __name__ == "__main__":
    main()
