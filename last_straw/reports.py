"""Deterministic text, JSON, CSV, and standalone HTML reports."""

from __future__ import annotations

import csv
import html
import io
import json
from typing import Any


DISCLAIMER = (
    "Pivotal shares are conditional on hypothetical uniform orderings; "
    "they do not establish real-world causation or blame."
)
SAMPLE_NOTE = "Monte Carlo estimate; minimal sets and removal optimization not computed."


def render_json(report: dict[str, Any]) -> str:
    """Render a report as stable, UTF-8-friendly JSON with one final LF."""
    return json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def _require_analysis(report: dict[str, Any]) -> None:
    if report.get("mode") == "sensitivity":
        raise ValueError("sensitivity reports support JSON rendering only")


def _format_sets(sets: list[list[str]] | None) -> str:
    if sets is None:
        return "not computed"
    if not sets:
        return "none"
    return "; ".join(
        "{" + ", ".join(values) + "}" if values else "{empty set}" for values in sets
    )


def render_text(report: dict[str, Any]) -> str:
    """Render all analysis details as deterministic plain text."""
    _require_analysis(report)
    lines = [
        report["title"],
        f"Scenario: {report['scenario']}",
        f"Mode: {report['mode']}",
        f"Baseline: {report['baseline']}",
        f"Capacity: {report['capacity']}",
        f"Total: {report['total']}",
        f"Excess: {report['excess']}",
        f"Headroom: {report['headroom']}",
        f"Status: {report['status']}",
        f"Observed trigger: {report['observed_trigger'] or 'none'}",
        f"Pivotal denominator: {report['pivotal_denominator']}",
    ]
    if report["mode"] == "sample":
        lines.extend(
            [
                f"Sample seed: {report['sample_seed']}",
                SAMPLE_NOTE,
            ]
        )
    lines.append("")
    lines.append("Pivotal contributions:")
    if report["pivotal"]:
        for row in report["pivotal"]:
            lines.append(
                f"- {row['id']} ({row['label']}): weight {row['weight']}, "
                f"removal cost {row['removal_cost']}, count {row['count']}, "
                f"share {row['share']}"
            )
    else:
        lines.append("- none")
    lines.extend(
        [
            "",
            "Minimal overload sets: "
            + _format_sets(report["minimal_overload_sets"]),
        ]
    )
    removal = report["minimum_removal"]
    if removal["status"] == "not-computed":
        lines.append("Minimum-cost removal: not computed")
    elif removal["status"] == "infeasible":
        lines.append("Minimum-cost removal: infeasible (baseline exceeds capacity)")
    else:
        lines.append(
            f"Minimum-cost removal: cost {removal['cost']}, "
            f"items {removal['count']}; sets {_format_sets(removal['sets'])}"
        )
    lines.extend(["", DISCLAIMER])
    return "\n".join(lines) + "\n"


def render_csv(report: dict[str, Any]) -> str:
    """Render pivotal rows as spreadsheet-safe RFC-style CSV."""
    _require_analysis(report)
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "label",
            "weight",
            "removal_cost",
            "pivotal_count",
            "pivotal_denominator",
            "pivotal_share",
        ]
    )
    denominator = report["pivotal_denominator"]
    for row in report["pivotal"]:
        label = row["label"]
        if label.lstrip()[:1] in ("=", "+", "-", "@"):
            label = "'" + label
        writer.writerow(
            [
                row["id"],
                label,
                row["weight"],
                row["removal_cost"],
                row["count"],
                denominator,
                row["share"],
            ]
        )
    return output.getvalue()


def _html_set_list(sets: list[list[str]] | None) -> str:
    if sets is None:
        return "<p>Not computed.</p>"
    if not sets:
        return "<p>None.</p>"
    values = []
    for coalition in sets:
        if not coalition:
            values.append("<li>(empty set)</li>")
        else:
            values.append(
                "<li>{" + ", ".join(html.escape(item, quote=True) for item in coalition) + "}</li>"
            )
    return "<ol>" + "".join(values) + "</ol>"


def render_html(report: dict[str, Any]) -> str:
    """Render a self-contained accessible HTML document."""
    _require_analysis(report)
    title = html.escape(report["title"], quote=True)
    scenario = html.escape(report["scenario"], quote=True)
    summary = [
        ("Scenario", scenario),
        ("Mode", html.escape(report["mode"], quote=True)),
        ("Baseline", str(report["baseline"])),
        ("Capacity", str(report["capacity"])),
        ("Total", str(report["total"])),
        ("Excess", str(report["excess"])),
        ("Headroom", str(report["headroom"])),
        ("Status", html.escape(report["status"], quote=True)),
        (
            "Observed trigger",
            html.escape(report["observed_trigger"] or "none", quote=True),
        ),
        ("Pivotal denominator", str(report["pivotal_denominator"])),
    ]
    if report["mode"] == "sample":
        summary.append(("Sample seed", str(report["sample_seed"])))
    summary_rows = "".join(
        f"<tr><th scope=\"row\">{html.escape(name, quote=True)}</th>"
        f"<td>{value}</td></tr>"
        for name, value in summary
    )
    pivotal_rows = []
    denominator = report["pivotal_denominator"]
    for row in report["pivotal"]:
        bar = 0 if denominator == 0 else min(100, row["count"] * 10000 // denominator) / 100
        pivotal_rows.append(
            "<tr>"
            f"<th scope=\"row\">{html.escape(row['id'], quote=True)}</th>"
            f"<td>{html.escape(row['label'], quote=True)}</td>"
            f"<td>{row['weight']}</td><td>{row['removal_cost']}</td>"
            f"<td>{row['count']}</td>"
            f"<td><progress max=\"100\" value=\"{bar}\">{row['share']}</progress> "
            f"{row['share']}</td></tr>"
        )
    pivotal_body = "".join(pivotal_rows) or (
        "<tr><td colspan=\"6\">No items.</td></tr>"
    )
    minimal = _html_set_list(report["minimal_overload_sets"])
    removal = report["minimum_removal"]
    if removal["status"] == "not-computed":
        removal_html = "<p>Not computed.</p>"
    elif removal["status"] == "infeasible":
        removal_html = "<p>Infeasible: baseline exceeds capacity.</p>"
    else:
        removal_html = (
            f"<p>Cost {removal['cost']}; items {removal['count']}.</p>"
            + _html_set_list(removal["sets"])
        )
    extra = ""
    if report["mode"] == "sample":
        extra = f"<p>{html.escape(SAMPLE_NOTE, quote=True)}</p>"
    return (
        "<!doctype html>\n"
        '<html lang="en"><head><meta charset="utf-8">'
        f"<title>{title}</title>"
        "<style>body{font-family:system-ui,sans-serif;max-width:70rem;margin:2rem auto;"
        "padding:0 1rem}table{border-collapse:collapse;margin:1rem 0;width:100%}"
        "caption{text-align:left;font-weight:bold}th,td{border:1px solid #888;padding:.4rem;"
        "text-align:left}progress{max-width:12rem}</style></head><body>"
        f"<h1>{title}</h1>{extra}"
        "<table><caption>Resource summary</caption><tbody>"
        f"{summary_rows}</tbody></table>"
        "<table><caption>Pivotal contributions</caption><thead><tr>"
        "<th scope=\"col\">ID</th><th scope=\"col\">Label</th>"
        "<th scope=\"col\">Weight</th><th scope=\"col\">Removal cost</th>"
        "<th scope=\"col\">Pivotal count</th><th scope=\"col\">Share</th>"
        f"</tr></thead><tbody>{pivotal_body}</tbody></table>"
        "<details open><summary>Minimal overload sets</summary>"
        f"{minimal}</details>"
        "<details open><summary>Minimum-cost removal</summary>"
        f"{removal_html}</details>"
        f"<p>{html.escape(DISCLAIMER, quote=True)}</p>"
        "</body></html>\n"
    )
