"""
Unit tests for the workout program generation logic.
"""
import unittest
from src.program import RussianBenchProgram

class TestRussianBenchProgram(unittest.TestCase):
    """
    Test suite for RussianBenchProgram.
    """

    def setUp(self):
        """Set up the test case with a standard 1RM."""
        self.program = RussianBenchProgram(100.0)

    def test_round_weight(self):
        """Test the weight rounding logic."""
        # pylint: disable=protected-access
        self.assertEqual(self.program._round_weight(100), 100)
        self.assertEqual(self.program._round_weight(101), 100)
        # 102 -> 40.8 * 2.5 -> 102.0?
        # round(102/2.5) = round(40.8) = 41. 41*2.5 = 102.5. Correct.
        self.assertEqual(self.program._round_weight(102), 102.5)

    def test_generate_plan_length(self):
        """Test that 18 workouts are generated."""
        plan = self.program.generate_plan()
        self.assertEqual(len(plan), 18)

    def test_first_workout(self):
        """Test the first workout details (Steady)."""
        plan = self.program.generate_plan()
        # W1D1: 6x2 @ 80%
        w1 = plan[0]
        self.assertEqual(w1['type'], 'Steady')
        self.assertEqual(w1['sets'], '6')
        self.assertEqual(w1['reps'], '2')
        # 100 * 0.8 = 80
        self.assertEqual(float(w1['weight']), 80.0)

    def test_progressive_workout(self):
        """Test a progressive workout detail."""
        plan = self.program.generate_plan()
        # W1D2: 6 sets x 3 reps @ 80%
        w2 = plan[1]
        self.assertEqual(w2['type'], 'Progressive')
        self.assertEqual(w2['sets'], '6')
        self.assertEqual(w2['reps'], '3')
        self.assertEqual(float(w2['weight']), 80.0)

    def test_peak_workout(self):
        """Test the final peak workout details."""
        plan = self.program.generate_plan()
        # Last workout: 1x1 @ 105%
        w_last = plan[-1]
        self.assertEqual(w_last['type'], 'Progressive')
        self.assertEqual(w_last['sets'], '1')
        self.assertEqual(w_last['reps'], '1')
        # 100 * 1.05 = 105
        self.assertEqual(float(w_last['weight']), 105.0)

if __name__ == '__main__':
    unittest.main()
