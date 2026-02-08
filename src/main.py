"""
Main entry point for the Russian Bench Press CLI.
"""
import argparse
import sys
import traceback
from datetime import datetime, date, timedelta, time
from typing import List, Tuple, Optional

# Third-party imports
try:
    from tzlocal import get_localzone_name
except ImportError:
    get_localzone_name = None

# Local imports
from .program import RussianBenchProgram
from .calendar_gen import generate_calendar_events, save_calendar

def parse_schedule(schedule_args: List[str]) -> List[Tuple[int, time]]:
    """
    Parses the schedule arguments into a list of (weekday_int, time_obj) tuples.
    Expected format: "Day [Time] Day [Time] Day [Time]"
    If Time is omitted, defaults to 09:00.
    """
    parsed_schedule = []

    # Map valid day names to integer (0=Monday, 6=Sunday)
    days_map = {
        "monday": 0, "mon": 0,
        "tuesday": 1, "tue": 1, "tues": 1,
        "wednesday": 2, "wed": 2,
        "thursday": 3, "thu": 3, "thur": 3, "thurs": 3,
        "friday": 4, "fri": 4,
        "saturday": 5, "sat": 5,
        "sunday": 6, "sun": 6
    }

    i = 0
    while i < len(schedule_args):
        day_str = schedule_args[i].lower()

        if day_str not in days_map:
            raise ValueError(
                f"Invalid day: '{schedule_args[i]}'. "
                "Please use full English names or 3-letter abbreviations."
            )

        weekday = days_map[day_str]

        # Check if next arg is a time
        t_val = time(9, 0) # Default

        if i + 1 < len(schedule_args):
            possible_time = schedule_args[i+1]
            if possible_time.lower() in days_map:
                # It's a day, so use default time
                pass
            else:
                try:
                    t_val = datetime.strptime(possible_time, "%H:%M").time()
                    i += 1 # Consume time arg
                except ValueError:
                    # Not a valid time, assume it's meant to be next token
                    pass

        parsed_schedule.append((weekday, t_val))
        i += 1

    if len(parsed_schedule) != 3:
        raise ValueError(
            f"Schedule must consist of exactly 3 days. Found {len(parsed_schedule)}."
        )

    return parsed_schedule

def get_start_date(start_date_str: Optional[str]) -> date:
    """
    Determines the start date. Defaults to next Monday.
    """
    if start_date_str:
        try:
            return datetime.strptime(start_date_str, "%Y-%m-%d").date()
        except ValueError:
            print("Error: Invalid date format for --start-date. Use YYYY-MM-DD.")
            sys.exit(1)

    # Default to next Monday
    today = date.today()
    days_ahead = 0 - today.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    return today + timedelta(days=days_ahead)

def get_timezone(timezone_arg: Optional[str]) -> str:
    """
    Determines the timezone string.
    """
    if timezone_arg:
        return timezone_arg

    if get_localzone_name:
        try:
            return get_localzone_name()
        except Exception as e: # pylint: disable=broad-except
            print(f"Warning: Could not determine local timezone ({e}), defaulting to UTC.")
    else:
        print("Warning: tzlocal not found, defaulting to UTC. Please install requirements.")

    return "UTC"

def main():
    """
    Main function to run the CLI.
    """
    parser = argparse.ArgumentParser(
        description="Generate a Russian Bench Press program (6 weeks, 18 workouts)."
    )

    parser.add_argument(
        "-1rm", dest="one_rep_max", type=float, required=True,
        help="Your current 1 Rep Max (e.g., 100.0)."
    )

    parser.add_argument(
        "--start-date", type=str, default=None,
        help="Start date in YYYY-MM-DD format. Defaults to next Monday."
    )

    parser.add_argument(
        "--schedule", nargs='+', required=True,
        help="Schedule for the 3 weekly workouts. Format: Day [Time] ... "
             "Time is optional (default 09:00). Example: 'Mon 18:00 Wed Fri 19:00'"
    )

    parser.add_argument(
        "--duration", type=int, default=30,
        help="Duration of each workout in minutes (default: 30)."
    )

    parser.add_argument(
        "--timezone", type=str, default=None,
        help="IANA Timezone (e.g. 'America/New_York'). Defaults to system local."
    )

    parser.add_argument(
        "--output", type=str, default="program.ics",
        help="Output .ics file path (default: program.ics)"
    )

    args = parser.parse_args()

    # 1. Parse Schedule
    try:
        schedule = parse_schedule(args.schedule)
    except ValueError as e:
        print(f"Error parsing schedule: {e}")
        sys.exit(1)

    # 2. Determine Start Date
    start_date = get_start_date(args.start_date)

    # 2b. Determine Timezone
    timezone_str = get_timezone(args.timezone)

    # 3. Generate Program Workouts
    try:
        program = RussianBenchProgram(args.one_rep_max)
        workouts = program.generate_plan()
    except Exception as e: # pylint: disable=broad-except
        print(f"Error generating program: {e}")
        sys.exit(1)

    # 4. Generate & Save Calendar
    try:
        calendar = generate_calendar_events(
            workouts, start_date, schedule,
            duration_minutes=args.duration,
            timezone_str=timezone_str
        )

        save_calendar(calendar, args.output)

        print(
            f"Successfully created '{args.output}' with {len(workouts)} workouts "
            f"starting from {start_date} in {timezone_str}."
        )

    except Exception as e: # pylint: disable=broad-except
        print(f"Error saving calendar: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
