from __future__ import annotations

import argparse
import json
import sys

from qa_client import QAClient
from scenarios import get_scenarios


def _print_json(obj: object) -> None:
    print(json.dumps(obj, indent=2, sort_keys=False))


def _prompt(text: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{text}{suffix}: ").strip()
    if not value and default is not None:
        return default
    return value


def _interactive(base_url: str) -> int:
    client = QAClient(base_url)

    menu = {
        "1": "List tickets",
        "2": "Create new ticket (full workflow)",
        "3": "Get ticket details",
        "4": "Get ticket classification",
        "5": "Get ticket duplicates",
        "6": "Get ticket response draft",
        "7": "Index historical ticket",
        "8": "Health check",
        "9": "Exit",
    }

    while True:
        print("\nQA Client Menu")
        for key, label in menu.items():
            print(f"{key}. {label}")

        choice = input("Choose action: ").strip()

        try:
            if choice == "1":
                _print_json(client.list_tickets())

            elif choice == "2":
                payload = {
                    "subject": _prompt("Subject"),
                    "description": _prompt("Description"),
                    "customer_tier": _prompt("Customer tier", "Standard"),
                    "environment": _prompt("Environment", "Prod"),
                    "outage_signal": _prompt("Outage signal (true/false)", "false").lower() == "true",
                    "region": _prompt("Region", "NA"),
                    "sla_tier": _prompt("SLA tier", "Standard"),
                }
                _print_json(client.create_ticket(payload))

            elif choice == "3":
                ticket_id = _prompt("Ticket ID")
                _print_json(client.get_ticket(ticket_id))

            elif choice == "4":
                ticket_id = _prompt("Ticket ID")
                _print_json(client.get_classification(ticket_id))

            elif choice == "5":
                ticket_id = _prompt("Ticket ID")
                _print_json(client.get_duplicates(ticket_id))

            elif choice == "6":
                ticket_id = _prompt("Ticket ID")
                _print_json(client.get_response(ticket_id))

            elif choice == "7":
                payload = [{
                    "ticket_id": _prompt("Historical ticket ID"),
                    "subject": _prompt("Historical subject"),
                    "description": _prompt("Historical description"),
                }]
                _print_json(client.index_historical(payload))

            elif choice == "8":
                _print_json(client.health())

            elif choice == "9":
                return 0

            else:
                print("Invalid option.")

        except Exception as exc:
            print(f"Request failed: {exc}")


def main() -> int:
    parser = argparse.ArgumentParser(description="QA client for workflow API")
    parser.add_argument("command", choices=["list", "run", "run-all", "qa"], help="CLI command")
    parser.add_argument("scenario", nargs="?", help="Scenario name (required for 'run')")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="API base URL")
    args = parser.parse_args()

    scenarios = get_scenarios()

    if args.command == "qa":
        return _interactive(args.base_url)

    if args.command == "list":
        for key, scenario in scenarios.items():
            print(f"- {key}: {scenario.description}")
        return 0

    if args.command == "run":
        if not args.scenario:
            print("Error: scenario is required for 'run'.", file=sys.stderr)
            return 2
        scenario = scenarios.get(args.scenario)
        if scenario is None:
            print(f"Error: unknown scenario '{args.scenario}'.", file=sys.stderr)
            return 2
        try:
            result = scenario.runner(args.base_url)
            _print_json({"scenario": scenario.name, "result": result})
            return 0
        except Exception as exc:  # pragma: no cover
            print(f"Scenario failed: {exc}", file=sys.stderr)
            return 1

    if args.command == "run-all":
        results = {}
        failed = False
        for key, scenario in scenarios.items():
            try:
                results[key] = {"ok": True, "result": scenario.runner(args.base_url)}
            except Exception as exc:  # pragma: no cover
                failed = True
                results[key] = {"ok": False, "error": str(exc)}
        _print_json(results)
        return 1 if failed else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
