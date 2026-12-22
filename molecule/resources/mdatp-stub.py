#!/usr/bin/env python3
"""A stand-in for the mdatp command in the Molecule containers.

A device cannot be onboarded to Defender for Endpoint in a container, so this answers
`mdatp health --field <name>` from /etc/mdatp-stub.json in the shape the real command prints: the
value on the last line, the organisation id in double quotes, and the "No license found" line
first when the device is not licensed.
"""

import json
import sys

STATE = "/etc/mdatp-stub.json"
BANNER = "ATTENTION: No license found. Contact your administrator for help."


def main():
    args = sys.argv[1:]
    if len(args) != 3 or args[:2] != ["health", "--field"]:
        sys.stderr.write("mdatp stub: only `health --field <name>` is supported\n")
        return 2
    with open(STATE) as handle:
        state = json.load(handle)
    licensed = bool(state.get("licensed"))
    values = {
        "org_id": '"{}"'.format(state.get("org_id", "")),
        "licensed": "true" if licensed else "false",
    }
    lines = [] if licensed else [BANNER]
    if args[2] not in values:
        print("\n".join(lines + ["Invalid argument"]))
        return 2
    print("\n".join(lines + [values[args[2]]]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
