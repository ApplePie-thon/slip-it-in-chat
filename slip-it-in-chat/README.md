# Slip It In — Chat Edition (local core-loop build)

## Run locally
1. Make sure Python 3.9+ is installed.
2. In this folder run `python local_server.py`
3. Open http://127.0.0.1:3000 in your browser.
4. Open a second browser profile or private window to test a second player; create/join with the room code.

This local version uses lightweight HTTP polling for shared state so it can run without installing Node packages. It supports room creation/joining, private phrase assignment, chat, phrase insertion, accusations, score updates, and round timing.

The phrase bank is family-friendly and excludes profanity and explicit content.

This is a local prototype. Rooms live in server memory and reset when the server stops. It is not yet an internet-hosted multiplayer service.

## Room-code diagnostics (updated build)
The lobby displays a short **Server** identifier. If a join fails, the error now includes
that server identifier, the code received by the server, and the room codes known to
that process. The server terminal also logs `CREATE`, `JOIN_OK`, or `JOIN_MISS`.

Interpret the diagnostic:
- Different server identifiers between host and joiner means the browsers are not
  reaching the same running server instance.
- The host's code is absent from `known rooms` means that process does not have the
  host's room in memory (for example, the host created it before a restart or against
  another instance).
- `received` differs from the code displayed by the host means the code entry/paste
  path is changing it. The updated build removes spaces and hyphens and uppercases it.
- If the error does not include the bracketed diagnostic, the browser is likely still
  running an older backend build.

Run the built-in HTTP integration test from this folder with:
`python tests/test_join_flow.py`
