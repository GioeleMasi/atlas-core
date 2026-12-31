from datetime import datetime


def validate_schedule(
    proposal: dict,
    minimum_minutes: dict | None = None
) -> list[str]:

    violations = []
    intervals = []
    seen = set()
    minimum_minutes = minimum_minutes or {}

    for activity in proposal["activities"]:
        name = activity["name"]
        activity_id = activity["activity_id"]

        if activity_id in seen:
            violations.append(f"{name}: duplicate activity ID")
            continue

        seen.add(activity_id)

        try:
            start = datetime.fromisoformat(activity["start"])
            end = datetime.fromisoformat(activity["end"])

            if start.utcoffset() is None or end.utcoffset() is None:
                violations.append(f"{name}: missing time zone")
                continue

        except (ValueError, TypeError):
            violations.append(f"{name}: invalid timestamp")
            continue

        if end <= start:
            violations.append(f"{name}: invalid duration")
            continue

        intervals.append((start, end, name))
        activity_id = activity.get("activity_id")

        if activity_id in minimum_minutes:
            duration = (end - start).total_seconds() / 60
            minimum = minimum_minutes[activity_id]

            if duration < minimum:
                violations.append(
                    f"{name}: {duration:g} minutes, "
                    f"minimum required is {minimum}"
                )
    intervals.sort(key=lambda activity: activity[0])

    for previous, current in zip(intervals, intervals[1:]):
        if current[0] < previous[1]:
            violations.append(
                f"Overlap: {previous[2]} and {current[2]}"
            )
    for activity_id in minimum_minutes:
        if activity_id not in seen:
            violations.append(f"Missing activity: {activity_id}")
    return violations