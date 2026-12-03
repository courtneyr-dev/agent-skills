"""Check that a design review receipt has separate reviewers and local state captures."""

import argparse
import json
from pathlib import Path


def check_receipt(receipt_path):
    receipt = json.loads(receipt_path.read_text())
    producer = receipt["producer"].strip()
    reviewer = receipt["reviewer"].strip()
    if not producer or not reviewer or producer.casefold() == reviewer.casefold():
        yield "Record distinct producer and reviewer identifiers."

    states = receipt["required_states"]
    if not isinstance(states, list) or not states or any(
        not isinstance(state, str) or not state.strip() for state in states
    ):
        yield "Record required states as a nonempty list of names."
        return

    directory = receipt_path.resolve().parent
    for state in states:
        relative = receipt["captures"].get(state)
        if not relative:
            yield f"Missing capture for {state}."
            continue
        artifact = (directory / relative).resolve()
        if Path(relative).is_absolute() or not artifact.is_relative_to(directory) or not artifact.is_file():
            yield f"Capture for {state} must be a local file inside the receipt directory."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        failures = list(check_receipt(args.receipt))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.error(f"Invalid receipt: {error}")
    if failures:
        print("\n".join(failures))
        return 1
    print("Receipt records separate reviewers and local captures for every required state.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
