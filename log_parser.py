import re
import pandas as pd

LINE = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| \w+ \| (ADDED|MODIFIED|DELETED) (.+)$"
)

def parse_log(log_path="filewatch.log"):
    rows = []
    with open(log_path, encoding="utf-8") as f:
        for line in f:
            m = LINE.match(line.strip())
            if m:
                rows.append({"time": m.group(1),
                             "type": m.group(2),
                             "path": m.group(3).strip()})
    df = pd.DataFrame(rows, columns=["time", "type", "path"])
    df["time"] = pd.to_datetime(df["time"])
    return df