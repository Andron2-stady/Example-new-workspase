"""Итоговая статистика прогона по файлам allure-results.

Запуск после pytest:
    python tools/allure_summary.py
    python tools/allure_summary.py --output docs/test-summary.md
Таблицу из вывода можно вставить в README.md.
"""
import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

STATUSES = ("passed", "failed", "broken", "skipped")
GROUPS = ("api", "ui")


def read_results(results_dir: Path) -> list[dict[str, Any]]:
    """Прочитать все *-result.json из папки результатов Allure."""
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(results_dir.glob("*-result.json"))
    ]


def group_of(result: dict[str, Any]) -> str:
    """Набор теста (api/ui) по тегам — маркерам pytest."""
    tags = {
        label.get("value")
        for label in result.get("labels", [])
        if label.get("name") == "tag"
    }
    for group in GROUPS:
        if group in tags:
            return group
    return "other"


def table_row(name: str, counter: Counter[str]) -> str:
    total = sum(counter.values())
    passed = counter["passed"]
    percent = round(passed / total * 100, 1) if total else 0.0
    cells = [name, str(total)] + [str(counter[s]) for s in STATUSES]
    return "| " + " | ".join(cells) + f" | {percent} % |"


def build_report(results: list[dict[str, Any]]) -> str:
    by_group: dict[str, Counter[str]] = {g: Counter() for g in GROUPS}
    total: Counter[str] = Counter()
    failed_names: list[str] = []
    for result in results:
        status = str(result.get("status", "unknown"))
        by_group.setdefault(group_of(result), Counter())[status] += 1
        total[status] += 1
        if status in ("failed", "broken"):
            failed_names.append(f"- {result.get('name')} — {status}")

    starts = [r["start"] for r in results if "start" in r]
    stops = [r["stop"] for r in results if "stop" in r]
    duration = (max(stops) - min(starts)) / 1000 if starts and stops else 0
    started = (
        datetime.fromtimestamp(min(starts) / 1000).strftime("%d.%m.%Y %H:%M")
        if starts
        else "—"
    )

    lines = [
        f"Дата прогона: {started}, длительность: {duration:.0f} с",
        "",
        "| Набор | Всего | Passed | Failed | Broken | Skipped | Успешно |",
        "|-------|-------|--------|--------|--------|---------|---------|",
    ]
    for group, counter in by_group.items():
        if sum(counter.values()):
            lines.append(table_row(group.upper(), counter))
    lines.append(table_row("Итого", total))
    if failed_names:
        lines += ["", "Упавшие тесты:", *failed_names]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", default="allure-results")
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    results = read_results(Path(args.results))
    if not results:
        raise SystemExit(f"В {args.results} нет результатов: запустите pytest")
    report = build_report(results)
    print(report)
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
