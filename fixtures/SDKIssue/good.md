# `list_indexes` skips entries it can't parse, so failures look empty

`list_indexes` drops any index entry that fails to parse and returns the rest, so a parsing bug looks like a missing index.

## Repro

```bash
python -c "from pinecone import Pinecone; print(Pinecone().list_indexes())"
```

```text
[]
```

The project has two indexes, which the console lists.

## Expected

The call raises an error that names the entry it could not parse.

## Cause

`client/indexes.py:88` at commit `3f2a9c1` catches the parse error and continues. This may be the only cause; the async client has the same loop. Its other callers are all unverified.

## Impact

Every caller of `list_indexes` on a project with an unparseable entry. It fails silently.

## Acceptance criteria

- [ ] `list_indexes` raises when an entry fails to parse.
- [ ] A test that fails without the fix.

## Provenance

Observed on 2026-11-30 against a project in `us-east-1`, client version 10.3.0. Related to #412 (the async client shares this loop).
