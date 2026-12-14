"""Lint a release body before the release goes out.

Pass `--tag` to name the release. The check reads the body from the event.
"""

# Code and string literals are not doc comments, so none of these count, however
# long the text inside them runs.
TEMPLATE = """Usage: notes.py --tag v1.2.0

The release adds a namespace option. It also fixes a retry bug. The client now
reports the server's message. The names below are the people who helped ship
it, listed in the order their first change landed, with a link to each change
and the issue it closed, so readers can follow every thread back to where it
started and see the full discussion that led to each decision in this release.
"""


def lint(body, tag):
    """Lint the body against the release-notes rules, i.e. SDKReleaseNotes.

    Args:
        body: The release body as Markdown, such as the text of `notes.md`.
        tag: The release tag, which must exist.

    Returns:
        The alerts, one per line, in the order Vale prints them.
    """
    return body, tag
