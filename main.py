import utils.session
import json
import sys
from datetime import date
from pathlib import Path

from cases import CASES
from charts import draw_charts
from evaluation import parse_answer, summarize
from models import MODEL
from prompts import TECHNIQUES
from report import print_misses, print_row, print_summary


def run(case, results_file):
    from llm import ask

    items = json.loads(Path(case["data"]).read_text())
    total = len(items) * len(TECHNIQUES)
    results = []

    for technique, make_prompt in TECHNIQUES.items():
        for item in items:
            row = {
                "technique": technique,
                "id": item["id"],
                "level": item["level"],
                "expected": item["label"],
                "text": "",
                "error": None,
            }
            row.update(ask(make_prompt(case, item["text"]), MODEL["id"]))
            row["predicted"] = parse_answer(row["text"], case)
            results.append(row)
            print_row(row, len(results), total)

    data = {"model": MODEL["id"], "date": str(date.today()), "items": len(items), "results": results}
    results_file.parent.mkdir(parents=True, exist_ok=True)
    results_file.write_text(json.dumps(data, indent=2))
    return data


def main():
    name = sys.argv[sys.argv.index("--case") + 1] if "--case" in sys.argv else "routing"
    case = CASES[name]
    folder = Path("results") / name
    results_file = folder / "results.json"

    if "--charts-only" in sys.argv:
        data = json.loads(results_file.read_text())
    else:
        data = run(case, results_file)

    summary = summarize(data["results"], list(TECHNIQUES), MODEL)
    print_summary(summary, f"{name}, {data['model']}")
    print_misses(data["results"])
    draw_charts(summary, f"{name} · {data['model']} · {data['items']} {case['item'].lower()}s · {data['date']}", folder / "charts")
    print(f"\nResults: {results_file}\nCharts: {folder / 'charts'}")


if __name__ == "__main__":
    main()
