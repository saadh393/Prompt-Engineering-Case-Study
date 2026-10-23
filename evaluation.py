import re

LEVELS = ["easy", "medium", "hard"]


def parse_answer(text, case):
    words = "|".join(case["labels"])
    found = re.findall(rf'{case["answer"]}\s*[:\-]\s*\**\s*({words})\b', text, re.IGNORECASE)
    if found:
        return found[-1].capitalize()
    bare = re.match(rf"^\W*({words})\W*$", text.strip(), re.IGNORECASE)
    return bare.group(1).capitalize() if bare else None


def ratio(hits, total):
    return hits / total if total else None


def average(rows, key):
    return sum(r[key] for r in rows) / len(rows) if rows else 0


def cost(row, model):
    paid_output = row["output_tokens"] + row["thinking_tokens"]
    return (row["input_tokens"] * model["input_price"] + paid_output * model["output_price"]) / 1_000_000


def summarize(results, techniques, model):
    summary = []
    for technique in techniques:
        rows = [r for r in results if r["technique"] == technique]
        done = [r for r in rows if not r["error"]]
        correct = [r for r in done if r["predicted"] == r["expected"]]
        s = {
            "technique": technique,
            "failed": len(rows) - len(done),
            "accuracy": ratio(len(correct), len(done)),
            "by_level": {
                level: ratio(
                    sum(r["level"] == level for r in correct),
                    sum(r["level"] == level for r in done),
                )
                for level in LEVELS
            },
            "format_ok": ratio(sum(r["predicted"] is not None for r in done), len(done)),
            "input": average(done, "input_tokens"),
            "output": average(done, "output_tokens"),
            "thinking": average(done, "thinking_tokens"),
            "ms": average(done, "ms"),
            "run_cost": sum(cost(r, model) for r in done),
        }
        s["cost_1k"] = s["run_cost"] / len(done) * 1000 if done else 0
        s["total"] = s["input"] + s["output"] + s["thinking"]
        summary.append(s)
    return summary
