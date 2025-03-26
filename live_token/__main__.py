"""Command line entry point: python -m live_token ..."""
import argparse
import json
import sys

from . import issue_token


def _text(value):
    """'-' reads stdin, '@path' reads a file, anything else is used as given."""
    if value is None:
        return None
    if value == "-":
        return sys.stdin.read()
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8", newline="") as fh:
            return fh.read()
    return value


def _json(value):
    return json.loads(value)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="live-token", description='Signed, expiring tokens for liveness sessions')
    parser.add_argument('session_id')
    parser.add_argument('secret')
    parser.add_argument('now', type=int)
    parser.add_argument('ttl', type=int, nargs="?", default=120)
    args = parser.parse_args(argv)

    result = issue_token(_text(args.session_id), _text(args.secret), args.now, args.ttl)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
