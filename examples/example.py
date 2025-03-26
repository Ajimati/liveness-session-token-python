import pathlib
import sys

# lets `python examples/example.py` run from a fresh clone, no install needed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from live_token import issue_token

result = issue_token(
    'sess-1',
    'server-secret',
    1700000000,
    120,
    'abc123',
    {'purpose': 'selfie'},
)
print(result)
