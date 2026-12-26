"""Build a UTC timeline from synthetic login evidence."""
import argparse
import csv
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone


def load_events(path):
    events = []
    seen = set()
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["id", "time", "account", "source", "result"]:
            raise ValueError("Expected columns: id,time,account,source,result")
        for row in reader:
            if None in row or not all(row.values()):
                raise ValueError(f"Invalid fields on line {reader.line_num}")
            stamp = datetime.fromisoformat(row["time"].replace("Z", "+00:00"))
            if stamp.tzinfo is None or row["id"] in seen:
                raise ValueError(f"Missing timezone or duplicate ID on line {reader.line_num}")
            if row["result"] not in {"success", "failure"}:
                raise ValueError(f"Unknown outcome on line {reader.line_num}")
            seen.add(row["id"])
            events.append((stamp.astimezone(timezone.utc), row))
    return sorted(events, key=lambda event: event[0])


def report(events, window):
    histories = defaultdict(deque)
    findings = []
    print("UTC | ID | Account | Source | Outcome")
    for stamp, row in events:
        key = row["account"], row["source"]
        history = histories[key]
        while history and stamp - history[0][0] > window:
            history.popleft()
        print(stamp.isoformat(), row["id"], *key, row["result"], sep=" | ")
        if row["result"] == "failure":
            history.append((stamp, row["id"]))
        else:
            if len(history) >= 3:
                evidence = ", ".join(event_id for _, event_id in history)
                findings.append(f'{row["id"]}: {key[0]} from {key[1]} after {evidence}')
            history.clear()
    print("Findings:", len(findings))
    for finding in findings:
        print(finding)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence")
    parser.add_argument("--minutes", type=int, default=5)
    args = parser.parse_args()
    if not 1 <= args.minutes <= 1440:
        parser.error("--minutes must be between 1 and 1440")
    try:
        report(load_events(args.evidence), timedelta(minutes=args.minutes))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Error: {error}\n")
