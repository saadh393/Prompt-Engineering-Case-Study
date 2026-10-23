from rich.console import Console
from rich.table import Table

from evaluation import LEVELS

console = Console()


def pct(value):
    return "n/a" if value is None else f"{value:.0%}"


def print_row(row, n, total):
    if row["error"]:
        mark = "[yellow]error[/]"
    elif row["predicted"] == row["expected"]:
        mark = "[green]✓[/]"
    else:
        mark = "[red]✗[/]"
    console.print(
        f"[{n}/{total}] {mark} {row['technique']:<16} #{row['id']:<2} "
        f"expected {row['expected']:<11} got {row['predicted'] or '—'}"
    )


def colored(value):
    if value is None:
        return "[dim]n/a[/]"
    color = "green" if value >= 0.9 else "yellow" if value >= 0.7 else "red"
    return f"[{color}]{value:.0%}[/]"


def bar(value, top, width=20):
    filled = round(width * value / top) if top else 0
    return "█" * filled + "[dim]" + "░" * (width - filled) + "[/]"


def print_summary(summary, title):
    accuracy = Table(title=f"Accuracy ({title}, reasoning=minimal)")
    accuracy.add_column("Technique", style="bold", no_wrap=True)
    accuracy.add_column("Accuracy", no_wrap=True)
    for level in LEVELS:
        accuracy.add_column(level.capitalize(), justify="right")
    accuracy.add_column("Format OK", justify="right")
    accuracy.add_column("Failed", justify="right")
    for s in summary:
        accuracy.add_row(
            s["technique"],
            f"{bar(s['accuracy'] or 0, 1)} {colored(s['accuracy'])}",
            *[colored(s["by_level"][level]) for level in LEVELS],
            colored(s["format_ok"]),
            f"[red]{s['failed']}[/]" if s["failed"] else "0",
        )
    console.print(accuracy)

    most = max(s["total"] for s in summary)
    cheapest = min((s["total"] for s in summary if s["total"]), default=0)
    cost = Table(title="Average tokens and cost per request")
    cost.add_column("Technique", style="bold", no_wrap=True)
    cost.add_column("Total", no_wrap=True)
    for column in ["In", "Out", "Think", "ms", "$ / 1K requests", "Run $"]:
        cost.add_column(column, justify="right")
    for s in summary:
        total = f"[green]{s['total']:.0f}[/]" if s["total"] == cheapest else f"{s['total']:.0f}"
        cost.add_row(
            s["technique"],
            f"{bar(s['total'], most)} {total}",
            f"{s['input']:.0f}",
            f"{s['output']:.0f}",
            f"{s['thinking']:.0f}",
            f"{s['ms']:.0f}",
            f"${s['cost_1k']:.3f}",
            f"${s['run_cost']:.4f}",
        )
    console.print(cost)
    console.print(f"Total run cost: [bold]${sum(s['run_cost'] for s in summary):.4f}[/]")


def print_misses(results):
    misses = [r for r in results if r["predicted"] != r["expected"]]
    if not misses:
        console.print("[green]Every answer was correct.[/]")
        return

    table = Table(title="Wrong, unparsed or failed answers")
    for column in ["Technique", "#", "Level", "Expected", "Got", "Detail"]:
        table.add_column(column)
    for r in misses:
        detail = r["error"][:60] if r["error"] else ("" if r["predicted"] else f"Unparsed: {r['text'][:60]!r}")
        table.add_row(r["technique"], str(r["id"]), r["level"], r["expected"], r["predicted"] or "—", detail)
    console.print(table)
