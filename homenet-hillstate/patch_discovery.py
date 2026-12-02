"""Patch YOGYUI/HomeNetwork MQTT discovery payloads to include domain prefix in default_entity_id."""

import glob
import re
import sys

DEFINE_DIR = "/repos/yogyui/HomeNetwork/Hillstate-Gwanggyosan/Include/Define"
TOPIC_RE = re.compile(r"topic\s*=\s*f['\"]\{self\.ha_discovery_prefix\}/([a-z_]+)/")
DEFAULT_ID_RE = re.compile(r'^(\s*obj\["default_entity_id"\]\s*=\s*)(.+)$')


def main() -> int:
    files = sorted(glob.glob(f"{DEFINE_DIR}/*.py"))
    if not files:
        print(f"ERROR: No python files found in {DEFINE_DIR}", file=sys.stderr)
        return 1

    total_patched = 0
    for path in files:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        current_domain = None
        modified = False
        new_lines = []

        for line in lines:
            topic_match = TOPIC_RE.search(line)
            if topic_match:
                current_domain = topic_match.group(1)

            id_match = DEFAULT_ID_RE.match(line)
            if id_match:
                if not current_domain:
                    print(f"ERROR: No domain found before default_entity_id in {path}", file=sys.stderr)
                    return 1
                prefix, expr = id_match.group(1), id_match.group(2).strip()
                if not expr.startswith(f'f"{current_domain}.') and not expr.startswith(f"f'{current_domain}."):
                    line = f'{prefix}f"{current_domain}." + ({expr})\n'
                    modified = True
                    total_patched += 1

            new_lines.append(line)

        if modified:
            with open(path, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            print(f"Patched {path}")

    print(f"Total patched default_entity_id occurrences: {total_patched}")
    if total_patched == 0:
        print("ERROR: Expected to patch at least one occurrence", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
