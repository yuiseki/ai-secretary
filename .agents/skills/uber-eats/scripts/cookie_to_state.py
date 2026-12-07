#!/usr/bin/env python3
"""Convert a browser-extension cookie export into a Playwright storageState file.

    python3 .agents/skills/uber-eats/scripts/cookie_to_state.py \
        .cookie/user-eats.cookie.json .ai-secretary/uber-auth-state.json

Keeps only the fields Playwright accepts, maps sameSite (no_restriction -> None,
lax -> Lax, strict -> Strict, anything else -> Lax) and expirationDate -> expires.
The output holds session cookies: never print it or commit it.
"""

import json
import sys
from pathlib import Path

SAME_SITE = {"no_restriction": "None", "none": "None", "lax": "Lax", "strict": "Strict"}


def convert(cookies: list[dict]) -> dict:
    out = []
    for c in cookies:
        if "name" not in c or "value" not in c:
            continue
        new = {
            "name": c["name"],
            "value": c["value"],
            "domain": c.get("domain", ""),
            "path": c.get("path", "/"),
            "secure": c.get("secure", True),
            "httpOnly": c.get("httpOnly", False),
            "sameSite": SAME_SITE.get(str(c.get("sameSite", "")).lower(), "Lax"),
        }
        if "expirationDate" in c:
            new["expires"] = c["expirationDate"]
        out.append(new)
    return {"cookies": out, "origins": []}


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("usage: cookie_to_state.py <cookie export json> <storageState json>")
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    state = convert(json.loads(src.read_text()))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(state))
    dst.chmod(0o600)
    print(f"wrote {len(state['cookies'])} cookies to {dst}")


if __name__ == "__main__":
    main()
