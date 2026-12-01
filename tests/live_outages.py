"""Whether a live check failed because its service was down, rather than because the service or the code changed.

Only what passes by itself counts: a connection that timed out, was refused or dropped, or a gateway or rate limit
answer. A host name that no longer resolves, a certificate error, a 404, a 500 or an empty answer is a failure.
"""

import re

PREFIX = "service unavailable: "  # starts the skip reason; tests/live_badges.py shows these as unreachable
_DROPPED = re.compile(r"timed out|timeout|Network is unreachable|No route to host|Connection refused|Connection reset|"
                      r"Connection aborted|RemoteDisconnected", re.I)
_PERMANENT = re.compile(r"NameResolutionError|Failed to resolve|Name or service not known|SSLError|CERTIFICATE_VERIFY", re.I)


def outage(out: str) -> str | None:
    """The line of a command's output that says its service was down, or None. With a dataset's failure in the output
    only that counts, not the warnings before it."""
    lines = out.splitlines()
    for line in [x for x in lines if ": failed:" in x] or lines:
        if _PERMANENT.search(line):
            continue
        if "is busy" in line or re.search(r"answered HTTP (429|502|503|504)\b", line) or (
                "can't reach" in line and _DROPPED.search(line)):
            return line.strip()
    return None
