"""
Integration tests for calendar generation and CLI argument parsing.
"""
import unittest
from datetime import date, time, timedelta

from src.main import parse_schedule
from src.calendar_gen import generate_calendar_events
from src.program import RussianBenchProgram

class TestIntegration(unittest.TestCase):
    """
    Integration test suite.
    """
    def test_calendar_generation(self):
        """
        Test the generation of calendar events.
        """
        program = RussianBenchProgram(100.0)
        workouts = program.generate_plan()

        start_date = date(2023, 1, 1) # Sunday
        # Schedule: Mon, Wed, Fri
        schedule = [(0, time(18, 0)), (2, time(10, 0)), (4, time(19, 0))]

        # Use UTC for testing predictability
        calendar = generate_calendar_events(
            workouts, start_date, schedule,
            duration_minutes=45, timezone_str="UTC"
        )

        events = calendar.walk('VEVENT')

        self.assertEqual(len(events), 19)

        # Check that they all share UID
        uids = set(e.get('uid') for e in events)
        self.assertEqual(len(uids), 1)

        # Check recurrence ID presence
        overrides = [e for e in events if e.get('recurrence-id')]
        self.assertEqual(len(overrides), 18)

        # Sort overrides by start time
        first_override = sorted(overrides, key=lambda x: x.get('dtstart').dt)[0]

        # icalendar uses dtstart.dt to get datetime object
        self.assertEqual(first_override.get('dtstart').dt.date(), date(2023, 1, 2))

        # Check duration
        # icalendar duration is a timedelta
        self.assertEqual(first_override.get('duration').dt, timedelta(minutes=45))

        # Check title
        self.assertTrue(str(first_override.get('summary')).startswith("Bench")) # Bench ...

    def test_parse_schedule_explicit(self):
        """
        Test parsing schedule with explicit times.
        """
        args = ["Mon", "18:00", "Wed", "10:00", "Fri", "19:00"]
        schedule = parse_schedule(args)
        # Mon=0, Wed=2, Fri=4
        self.assertEqual(schedule[0], (0, time(18, 0)))
        self.assertEqual(schedule[1], (2, time(10, 0)))
        self.assertEqual(schedule[2], (4, time(19, 0)))

    def test_parse_schedule_optional_mixed(self):
        """
        Test parsing schedule with mixed optional times.
        """
        # Mon (def 09:00), Wed 18:00, Fri (def 09:00)
        args = ["Mon", "Wed", "18:00", "Fri"]
        schedule = parse_schedule(args)

        self.assertEqual(schedule[0], (0, time(9, 0)))
        self.assertEqual(schedule[1], (2, time(18, 0)))
        self.assertEqual(schedule[2], (4, time(9, 0)))

if __name__ == '__main__':
    unittest.main()
