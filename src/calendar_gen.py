"""
Module for generating ICS calendars from workout programs.
"""
import sys
import uuid
from datetime import datetime, timedelta, date, time
from typing import List, Dict, Tuple

# Third-party imports
from icalendar import Calendar, Event
import dateutil.rrule as rrule_module

if sys.version_info >= (3, 9):
    from zoneinfo import ZoneInfo
else:
    from backports.zoneinfo import ZoneInfo # pylint: disable=no-name-in-module

def _get_timezone(timezone_str: str):
    """
    Returns a ZoneInfo object or UTC if invalid.
    """
    try:
        return ZoneInfo(timezone_str)
    except Exception: # pylint: disable=broad-except
        return ZoneInfo("UTC")

def _create_master_event(uid: str, start_dt: datetime, duration_minutes: int,
                        days_map: List[str], count: int) -> Event:
    """
    Creates the master event with RRULE.
    """
    master = Event()
    master.add('summary', 'Russian Bench Press Program (Series)')
    master.add('dtstart', start_dt)
    master.add('duration', timedelta(minutes=duration_minutes))
    master.add('uid', uid)
    # FREQ=WEEKLY;BYDAY=MO,WE,FR;COUNT=18
    master.add('rrule', {'FREQ': 'WEEKLY', 'BYDAY': days_map, 'COUNT': count})
    return master

def _find_start_date_and_index(start_date: date,
                               sorted_schedule: List[Tuple[int, time]]) -> Tuple[datetime, int]:
    """
    Finds the first valid workout date and its index in the schedule.
    """
    current_dt = start_date
    while True:
        wkday = current_dt.weekday()
        match = next((s for s in sorted_schedule if s[0] == wkday), None)
        if match:
            return current_dt, sorted_schedule.index(match)
        current_dt += timedelta(days=1)

def _generate_workout_dates(start_date: date, count: int, # pylint: disable=too-many-locals
                            sorted_schedule: List[Tuple[int, time]],
                            timezone_str: str) -> List[datetime]:
    """
    Generates a list of timezone-aware datetimes for the workouts.
    """
    current_cycle_date, cycle_idx = _find_start_date_and_index(start_date, sorted_schedule)

    workout_dates = []
    tz_info = _get_timezone(timezone_str)

    # Pre-calculate lengths to avoid repeated calls
    sched_len = len(sorted_schedule)

    for _ in range(count):
        day_time = sorted_schedule[cycle_idx][1]
        dt_naive = datetime.combine(current_cycle_date, day_time)
        dt_aware = dt_naive.replace(tzinfo=tz_info)
        workout_dates.append(dt_aware)

        next_cycle_idx = (cycle_idx + 1) % sched_len
        current_wkday = sorted_schedule[cycle_idx][0]
        next_wkday = sorted_schedule[next_cycle_idx][0]
        days_diff = next_wkday - current_wkday
        if days_diff <= 0:
            days_diff += 7
        current_cycle_date += timedelta(days=days_diff)
        cycle_idx = next_cycle_idx

    return workout_dates

def _create_individual_event(uid: str, recurrence_id: datetime, # pylint: disable=too-many-arguments, too-many-positional-arguments
                             workout: Dict[str, str], real_dt: datetime,
                             duration_minutes: int, tz_info: ZoneInfo,
                             index: int) -> Event:
    """
    Creates a single workout event exception.
    """
    event = Event()
    event.add('uid', uid)
    event.add('recurrence-id', recurrence_id)
    event.add(
        'summary',
        f"Bench {workout['weight']}lbs {workout['reps']}r "
        f"{workout['sets']}s {workout['type']} {workout['percentage']}%"
    )
    event.add('dtstart', real_dt)
    event.add('duration', timedelta(minutes=duration_minutes))
    event.add('dtstamp', datetime.now(tz=tz_info))

    desc = [
        f"Workout #{index+1}",
        f"Type: {workout['type']}",
        f"Load: {workout['sets']} sets x {workout['reps']} reps @ {workout['weight']} lbs",
        f"Percentage: {workout['percentage']}%",
    ]
    if workout.get("type") == "Progressive":
        desc.append("Focus: Progressive Overload")
    else:
        desc.append("Focus: Volume / Technique")
    event.add('description', "\n".join(desc))
    return event

def _generate_virtual_occurrences(start_dt: datetime, count: int,
                                  sorted_schedule: List[Tuple[int, time]]) -> List[datetime]:
    """
    Generates the expected recurrence start times (virtual occurrences).
    """
    rrule_days = [
        rrule_module.MO, rrule_module.TU, rrule_module.WE,
        rrule_module.TH, rrule_module.FR, rrule_module.SA, rrule_module.SU
    ]
    rule_by_days = [rrule_days[s[0]] for s in sorted_schedule]

    return list(rrule_module.rrule(
        rrule_module.WEEKLY,
        dtstart=start_dt,
        count=count,
        byweekday=rule_by_days
    ))

def generate_calendar_events(workouts: List[Dict[str, str]], # pylint: disable=too-many-locals
                             start_date: date,
                             schedule: List[Tuple[int, time]],
                             duration_minutes: int = 30,
                             timezone_str: str = "UTC") -> Calendar:
    """
    Generates an ICS calendar from the workouts and schedule using icalendar.
    """
    cal = Calendar()
    cal.add('prodid', '-//Russian Bench Press CLI//mxm.dk//')
    cal.add('version', '2.0')

    # Sort schedule by weekday
    sorted_schedule = sorted(schedule, key=lambda x: x[0])

    # Generate dates (TimeZone Aware)
    workout_dates = _generate_workout_dates(
        start_date, len(workouts), sorted_schedule, timezone_str
    )

    # Master Event Setup
    uid = str(uuid.uuid4())
    ics_days = ['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU']
    by_days = [ics_days[s[0]] for s in sorted_schedule]

    master_event = _create_master_event(
        uid, workout_dates[0], duration_minutes, by_days, len(workouts)
    )
    cal.add_component(master_event)

    # Generate virtual occurrences (for Recurrence-ID)
    virtual_occurrences = _generate_virtual_occurrences(
        workout_dates[0], len(workouts), sorted_schedule
    )

    # Create individual events (overrides)
    tz_info = _get_timezone(timezone_str)
    for i, (workout, real_dt) in enumerate(zip(workouts, workout_dates)):
        pk = virtual_occurrences[i]
        event = _create_individual_event(
            uid, pk, workout, real_dt, duration_minutes, tz_info, i
        )
        cal.add_component(event)

    return cal

def save_calendar(calendar: Calendar, filename: str):
    """
    Saves the calendar object to a file.
    """
    with open(filename, 'wb') as f: # icalendar write to binary
        f.write(calendar.to_ical())
