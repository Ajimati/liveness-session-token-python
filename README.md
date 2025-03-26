# Signed, expiring tokens for liveness sessions

Tie a selfie or liveness capture to one session and one short time window, so a recording of a successful check cannot be replayed.

## Install and run

Needs Python 3.8 or newer and nothing else. From the repository folder:

```bash
cd liveness-session-token-python
python -m unittest discover -s tests
```

## Usage

```python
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
```

Result:

```json
"eyJleHAiOjE3MDAwMDAxMjAsImlhdCI6MTcwMDAwMDAwMCwibm9uY2UiOiJhYmMxMjMiLCJwdXJwb3NlIjoic2VsZmllIiwic2lkIjoic2Vzcy0xIn0.iEa7xdwY7iynSYqP5eGpTT9xmOo1d9B1246gic2W4KE"
```

Or from the command line:

```bash
python -m live_token 'sess-1' 'server-secret' 1700000000 120
```

## API

- `issue_token(session_id, secret, now, ttl=120, nonce=None, claims=None)`
- `verify_token(token, secret, now, seen_nonces=None)`

## Details

- The token is `base64url(payload).base64url(hmac)` where the payload is canonical JSON (sorted keys, no spaces) with the session id, issue and expiry times, a random nonce and any claims you add.
- The HMAC-SHA256 key never leaves the server. The client only carries the token back.
- Verification checks the signature in constant time, then the expiry, then whether the nonce was already seen (you hand it a list or set of used nonces).
- Session ids are limited to letters, digits, underscore and dash to keep the canonical form identical in every language.

## Caveats

- This protects the session, not the camera. It does not detect a presentation attack by itself. That is the job of the liveness model.
- Keep the used-nonce store somewhere shared (Redis or your database) if you run more than one server, and expire entries with the token.
- Rotate the key on a schedule and keep it out of client code.

## Contributing

`python -m unittest discover -s tests` runs the test suite. Every case is a small input and the output it must produce, kept in `tests/cases.json`.

## Next step

The check this token protects is the liveness model itself. FaceOnLive's liveness detection SDK provides passive liveness checks, and you can bind its result to a session token like this one.

[FaceOnLive](https://faceonlive.com) · [GitHub](https://github.com/FaceOnLive)

## License

MIT, see [LICENSE](LICENSE).
