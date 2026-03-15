# The MIT License
#
# Copyright (c) 2026 Muhammad Refansa Ali Muzky
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

# Parse a pci.ids file and emit one JSONL record per (vendor, device, subsystem)
# combination, so every row is self-contained and easy to query.
#
# pci.ids format recap:
#   vendor  vendor_name               <- no leading tab
#   \tdevice  device_name             <- 1 leading tab
#   \t\tsubvendor subdevice  name     <- 2 leading tabs
#   # anything                        <- comment, skip
#   (blank line)                      <- skip
#
# Output schema per line:
#   {
#     "vendor_id":    "0014",
#     "vendor_name":  "Loongson Technology LLC",
#     "device_id":    "7a00",          # null when record is vendor-only
#     "device_name":  "7A1000 ...",    # null when record is vendor-only
#     "subvendor_id": "0014",          # null when record has no subsystem
#     "subdevice_id": "0001",          # null when record has no subsystem
#     "subsystem_name": "...",         # null when record has no subsystem
#   }
#
# Usage:
#   uv run python parse_pci_ids.py [path/to/pci.ids] [output.jsonl]
#
# Defaults:
#   input  -> pci.ids  (next to this script)
#   output -> output/pci.jsonl

import json
import sys
from pathlib import Path
from typing import Iterator


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

type Record = dict[str, str | None]


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def _split_id_name(rest: str, id_count: int = 1) -> tuple[list[str], str]:
    """Split a line's payload into ids and a name.

    pci.ids uses two-or-more spaces as the separator between the last id
    and the name. We must honour this — splitting on any whitespace would
    truncate names that contain a single space (e.g. "Loongson Technology LLC"
    would become just "Loongson").

    For vendor/device lines:   "<id>  <name>"
    For subsystem lines:       "<subvendor> <subdevice>  <name>"
      — the two ids are separated by a single space, then two+ spaces before
        the name, so we split the id cluster on single-space first.

    Falls back to splitting on any whitespace for malformed lines that use
    only a single space as separator, so we still extract the ids even when
    the name cannot be cleanly recovered.

    Returns (ids, name).
    """
    import re

    # Primary: split on the first run of 2+ spaces → id-cluster  name
    parts = re.split(r"  +", rest, maxsplit=1)

    if len(parts) == 2:
        id_cluster = parts[0].strip()
        name = parts[1].strip()
    else:
        # Fallback: no double-space found — treat last token(s) as name
        tokens = rest.split()
        id_cluster = " ".join(tokens[:id_count])
        name = " ".join(tokens[id_count:])

    # The id cluster may contain multiple ids separated by a single space
    ids = id_cluster.split()[:id_count]

    # Pad with empty strings if the cluster had fewer ids than expected
    # (keeps callers from hitting IndexError on malformed lines)
    while len(ids) < id_count:
        ids.append("")

    return ids, name


def parse(path: Path) -> Iterator[Record]:
    """Yield one Record dict per data line in the pci.ids file."""

    current_vendor_id: str | None = None
    current_vendor_name: str | None = None
    current_device_id: str | None = None
    current_device_name: str | None = None

    with path.open(encoding="utf-8", errors="replace") as fh:
        for raw_line in fh:
            # Normalise line endings
            line = raw_line.rstrip("\n\r")

            # Skip blank lines and comments
            if not line or line.lstrip().startswith("#"):
                continue

            # Count leading tabs to determine the indent level
            indent = len(line) - len(line.lstrip("\t"))
            payload = line.lstrip("\t")

            if indent == 0:
                # ── Vendor line ────────────────────────────────────────────
                # Emit a vendor-only record (device/subsystem fields null).
                ids, name = _split_id_name(payload, id_count=1)
                current_vendor_id = ids[0].strip()
                current_vendor_name = name
                # Reset device context when we move to a new vendor
                current_device_id = None
                current_device_name = None

                yield {
                    "vendor_id":      current_vendor_id,
                    "vendor_name":    current_vendor_name,
                    "device_id":      None,
                    "device_name":    None,
                    "subvendor_id":   None,
                    "subdevice_id":   None,
                    "subsystem_name": None,
                }

            elif indent == 1:
                # ── Device line ────────────────────────────────────────────
                # Emit a device record (subsystem fields null).
                if current_vendor_id is None:
                    # Malformed file — device with no preceding vendor, skip
                    continue

                ids, name = _split_id_name(payload, id_count=1)
                current_device_id = ids[0].strip()
                current_device_name = name

                yield {
                    "vendor_id":      current_vendor_id,
                    "vendor_name":    current_vendor_name,
                    "device_id":      current_device_id,
                    "device_name":    current_device_name,
                    "subvendor_id":   None,
                    "subdevice_id":   None,
                    "subsystem_name": None,
                }

            elif indent == 2:
                # ── Subsystem line ─────────────────────────────────────────
                # Emit a fully-qualified subsystem record.
                if current_vendor_id is None or current_device_id is None:
                    # Malformed file — subsystem with no preceding vendor/device
                    continue

                ids, name = _split_id_name(payload, id_count=2)
                subvendor_id = ids[0].strip()
                subdevice_id = ids[1].strip()

                yield {
                    "vendor_id":      current_vendor_id,
                    "vendor_name":    current_vendor_name,
                    "device_id":      current_device_id,
                    "device_name":    current_device_name,
                    "subvendor_id":   subvendor_id,
                    "subdevice_id":   subdevice_id,
                    "subsystem_name": name,
                }

            # indent > 2 is not part of the pci.ids spec — silently ignore


# ---------------------------------------------------------------------------
# Writer
# ---------------------------------------------------------------------------

def write_jsonl(records: Iterator[Record], output: Path) -> int:
    """Write records to a JSONL file, return the count of written records."""
    output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
    return count


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    # Resolve paths from CLI args or fall back to sensible defaults
    script_dir = Path(__file__).parent

    input_path  = Path(sys.argv[1]) if len(sys.argv) > 1 else script_dir / "pci.ids"
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else script_dir / "output" / "pci.jsonl"

    if not input_path.exists():
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Parsing : {input_path}")
    print(f"Output  : {output_path}")

    records = parse(input_path)
    count = write_jsonl(records, output_path)

    print(f"Done    : {count:,} records written to {output_path}")


if __name__ == "__main__":
    main()
