# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta, datetime
import re

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    dates = set()

    for date, i in checkins:
        if i == resolution:
            dates.add(date)
    return len(dates)


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    today = date.fromisoformat(today)
    dates = set()
    for day, i in checkins:
        if i == resolution:
            dates.add(date.fromisoformat(day))
    if not dates:
        return (0,0)
    sorted_dates = sorted(dates)
    longest = 1
    streak = 1
    for i in range(1,len(sorted_dates)):
        if sorted_dates[i] - sorted_dates[i-1] == timedelta(days=1):
            streak+=1
        else:
            streak =1
        longest = max(longest, streak)

    current = 0
    if today in dates:
        day = today
    else:
        day = today -timedelta(days=1)
    
    while day in dates:
        current += 1
        day -= timedelta(days=1)
    return (longest, current)




# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    today = date.fromisoformat(today)
    dates = set()

    for day, res in checkins:
        if res == resolution:
            dates.add(date.fromisoformat(day))

    if not dates:
        return (0, 0)

    first_day = min(dates)

    if today in dates:
        last_day = today
    else:
        last_day = today - timedelta(days=1)

    longest = 0
    streak = 0
    used_freezes = set()

    day = first_day

    while day <= last_day:
        if day in dates:
            streak += 1
            longest = max(longest, streak)

        else:
            month = (day.year, day.month)

            if month not in used_freezes:
                used_freezes.add(month)
            else:
                streak = 0

        day += timedelta(days=1)

    return (longest, streak)



# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    today = date.fromisoformat(today)
    dates = set()

    for day, res in checkins:
        if res == resolution:
            checkin_date = date.fromisoformat(day)
            if checkin_date <= today:
                dates.add(checkin_date)

    if not dates:
        return (0, 0)

    first_week = min(dates) - timedelta(days=min(dates).weekday())
    current_week = today - timedelta(days=today.weekday())

    longest = 0
    streak = 0
    week = first_week

    while week <= current_week:
        week_end = week + timedelta(days=7)

        days_completed = sum(
            1 for day in dates
            if week <= day < week_end
        )

        if days_completed >= per_week:
            streak += 1
            longest = max(longest, streak)

        elif week < current_week:
            streak = 0

        week += timedelta(days=7)

    return (longest, streak)


# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    today = date.fromisoformat(today)
    checkins = []
    bad_lines = []

    goal_lookup = {
        name.strip().lower(): name for name in goals
    }

    for line_number, line in enumerate(lines, start=1):
        parts = line.strip().split(",")

        if len(parts) != 2:
            bad_lines.append(line_number)
            continue

        first = parts[0].strip().lower()
        second = parts[1].strip().lower()

        
        if first == "undo":
            if second not in goal_lookup:
                bad_lines.append(line_number)
                continue

            resolution = goal_lookup[second]

            for i in range(len(checkins) - 1, -1, -1):
                if checkins[i][1] == resolution:
                    checkins.pop(i)
                    break
            else:
                bad_lines.append(line_number)

            continue

        
        try:
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", first):
                checkin_date = date.fromisoformat(first)

            elif re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", first):
                checkin_date = datetime.strptime(
                    first, "%m/%d/%Y"
                ).date()

            else:
                bad_lines.append(line_number)
                continue

        except ValueError:
            bad_lines.append(line_number)
            continue

        
        if second not in goal_lookup:
            bad_lines.append(line_number)
            continue

        if checkin_date > today:
            bad_lines.append(line_number)
            continue

        resolution = goal_lookup[second]

        checkins.append((
            checkin_date.isoformat(),
            resolution
        ))

    return checkins, bad_lines

# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, bad_lines = clean_log(lines, goals, today)

    results = []

    for resolution, goal in goals.items():

        days = days_done(checkins, resolution)

        if goal == "daily":
            longest, current = freeze_streaks(
                checkins, resolution, today
            )
            unit = "days"

        else:
            longest, current = weekly_streaks(
                checkins, resolution, goal, today
            )
            unit = "weeks"

        results.append((
            resolution,
            days,
            longest,
            current,
            unit
        ))

    results.sort(key=lambda row: (-row[1], row[0]))

    return results
if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
