from datetime import datetime
from log_parser import parse_log


def generate_report(log_path="filewatch.log", out_path="integrity_report.md"):
    df = parse_log(log_path)
    lines = [
        "# FileWatch Integrity Report",
        "",
        f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}",
        "",
    ]

    if df.empty:
        lines.append("No change events found in the log.")
    else:
        counts = df["type"].value_counts()
        lines += [
            "## Summary",
            "",
            f"- Total changes: {len(df)}",
            f"- Added: {counts.get('ADDED', 0)}",
            f"- Modified: {counts.get('MODIFIED', 0)}",
            f"- Deleted: {counts.get('DELETED', 0)}",
            f"- Period: {df['time'].min()} to {df['time'].max()}",
            "",
            "## Change history",
            "",
            "| Time | Type | File |",
            "|---|---|---|",
        ]
        for _, row in df.sort_values("time").iterrows():
            lines.append(f"| {row['time']} | {row['type']} | {row['path']} |")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


if __name__ == "__main__":
    print("Report saved to", generate_report())