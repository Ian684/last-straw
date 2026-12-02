"""Command-line interface for Last Straw."""

from __future__ import annotations

import argparse
import sys
from typing import Any

from .config import bundled_scenario_ids, load_scenario
from .engine import analyze, analyze_sensitivity
from .reports import render_csv, render_html, render_json, render_text


class _CLIError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise _CLIError(message)


class _StoreUnique(argparse.Action):
    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: Any,
        option_string: str | None = None,
    ) -> None:
        marker = f"_seen_{self.dest}"
        if getattr(namespace, marker, False):
            parser.error(f"{option_string or self.dest} may only be specified once")
        setattr(namespace, marker, True)
        setattr(namespace, self.dest, values)


def _ascii_uint(value: str) -> int:
    if not value or any(char < "0" or char > "9" for char in value):
        raise argparse.ArgumentTypeError("must be an ASCII unsigned decimal integer")
    return int(value)


def _parser() -> _Parser:
    parser = _Parser(prog="last-straw", description="Analyze additive thresholds.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)
    commands.add_parser("list", help="list bundled scenarios")

    analyze_parser = commands.add_parser("analyze", help="analyze a scenario")
    analyze_parser.add_argument("model")
    analyze_parser.add_argument(
        "--mode",
        choices=("exact", "sample"),
        default="exact",
        action=_StoreUnique,
    )
    analyze_parser.add_argument(
        "--samples", type=_ascii_uint, default=None, action=_StoreUnique
    )
    analyze_parser.add_argument(
        "--seed", type=_ascii_uint, default=None, action=_StoreUnique
    )
    analyze_parser.add_argument(
        "--format",
        choices=("text", "json", "csv", "html"),
        default="text",
        action=_StoreUnique,
    )

    sensitivity_parser = commands.add_parser(
        "sensitivity", help="compare exact analyses at several capacities"
    )
    sensitivity_parser.add_argument("model")
    sensitivity_parser.add_argument(
        "--capacity", type=_ascii_uint, required=True, action="append"
    )
    sensitivity_parser.add_argument(
        "--format", default="json", action=_StoreUnique
    )
    return parser


def _write(stream: Any, text: str) -> None:
    data = text.encode("utf-8")
    binary = getattr(stream, "buffer", None)
    if binary is not None:
        binary.write(data)
        binary.flush()
    else:
        stream.write(text)
        stream.flush()


def _render(format_name: str, report: dict[str, Any]) -> str:
    renderers = {
        "text": render_text,
        "json": render_json,
        "csv": render_csv,
        "html": render_html,
    }
    try:
        return renderers[format_name](report)
    except KeyError as exc:
        raise ValueError(f"unsupported format: {format_name}") from exc


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return its process status."""
    parser = _parser()
    try:
        try:
            args = parser.parse_args(argv)
        except SystemExit as exc:
            return int(exc.code)
        if args.command == "list":
            _write(sys.stdout, "".join(f"{value}\n" for value in bundled_scenario_ids()))
            return 0
        model = load_scenario(args.model)
        if args.command == "analyze":
            if args.mode == "exact" and (
                getattr(args, "_seen_samples", False)
                or getattr(args, "_seen_seed", False)
            ):
                raise ValueError("samples and seed are only valid in sample mode")
            report = analyze(
                model,
                mode=args.mode,
                samples=args.samples,
                seed=args.seed,
            )
            _write(sys.stdout, _render(args.format, report))
            return 0
        if args.format != "json":
            raise ValueError("sensitivity supports --format json only")
        report = analyze_sensitivity(model, args.capacity)
        _write(sys.stdout, render_json(report))
        return 0
    except (_CLIError, OSError, ValueError) as exc:
        _write(sys.stderr, f"last-straw: error: {exc}\n")
        return 2
