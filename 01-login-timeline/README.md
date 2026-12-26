# Login timeline investigation

Which successful login followed at least three failed attempts from the same account and source within five minutes?

## Reproduce the investigation

From this folder, run the following command with Python 3.9 or later. It reads the CSV locally and prints the timeline and findings. No packages or network connection are required.

```sh
python3 timeline.py events.csv
```

All eight events in events.csv are synthetic. The rows arrive out of order and use two time offsets. The analyzer converts them to UTC and preserves the event IDs so each finding can be traced back to its source row. It counts failures since the last success for each account and IP pair. The time window includes its lower boundary. Tied timestamps retain input order.

## Finding

At 12:04:30 UTC, lab-07 signed in from 192.0.2.17 (L08). L02, L03 and L06 show three failures from that pair over the previous three minutes and thirty seconds. L01 falls outside the window. L05 belongs to the same account but comes from a different address. The complete output is in example-output.txt.

## Limits

The sequence warrants review. A legitimate user retrying a password could produce these records. The sample has no device identifiers, MFA results or user confirmation to establish who signed in. Clock accuracy is assumed.

## Try it

Run `python3 timeline.py events.csv --minutes 2`. Identify which of the three failures still falls inside the shorter window, then explain the change in the finding count.
