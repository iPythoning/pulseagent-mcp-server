import argparse
import asyncio
import json
import sys
from uuid import uuid4

from pulseagent_mcp.client import PulseAgentClient, ServiceError, validated_uuid


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="pulseagent", description="PulseAgent service client. Results are JSON; credentials come from the environment.")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("capabilities", help="Verify access and discover current service limits.")
    brief = commands.add_parser("brief", help="Create a source-linked brief from existing CRM and saved research.")
    brief.add_argument("--query")
    brief.add_argument("--country")
    brief.add_argument("--limit", type=int, help="Omit to use the server default from capabilities.")
    brief.add_argument("--request-id", help="UUID; reuse the same ID and input for retries.")
    brief.add_argument("--source", choices=("cli", "skill"), default="cli")
    for name in ("task", "cancel"):
        command = commands.add_parser(name)
        command.add_argument("task_id")
    return root


async def execute(args: argparse.Namespace) -> dict:
    client = PulseAgentClient()
    if args.command == "brief":
        result = await client.brief(args.request_id, query=args.query, country=args.country, limit=args.limit, source=args.source)
        return {**result, "request_id": args.request_id}
    if args.command == "capabilities":
        return await client.capabilities()
    if args.command == "task":
        return await client.task(args.task_id)
    return await client.cancel(args.task_id)


def main() -> None:
    args = parser().parse_args()
    if args.command == "brief" and args.request_id is None:
        args.request_id = str(uuid4())
    try:
        result = asyncio.run(execute(args))
    except ServiceError as exc:
        result = {"error": exc.as_dict()}
        if args.command == "brief":
            # Preserve a valid retry identifier, never arbitrary argument text.
            try:
                result["request_id"] = validated_uuid(args.request_id)
            except ServiceError:
                pass
        print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1) from None
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
