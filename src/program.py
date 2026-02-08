"""
Module containing the Russian Bench Press program logic.
"""
from typing import List, Dict

class RussianBenchProgram: # pylint: disable=too-few-public-methods
    """
    Class to generate the 6-week Russian Bench Press Peaking Program.
    """
    def __init__(self, one_rep_max: float):
        self.one_rep_max = one_rep_max

    def _round_weight(self, weight: float) -> float:
        """
        Rounds weight to the nearest 2.5 lbs/kg.
        """
        return 2.5 * round(weight / 2.5)

    def generate_plan(self) -> List[Dict[str, str]]:
        """
        Generates the 18-workout sequence.
        """
        workouts = []
        plan_template = [
            # Week 1
            (6, 2, 80, 'Steady'),
            (6, 3, 80, 'Progressive'),
            (6, 2, 80, 'Steady'),
            # Week 2
            (6, 4, 80, 'Progressive'),
            (6, 2, 80, 'Steady'),
            (6, 5, 80, 'Progressive'),
            # Week 3
            (6, 2, 80, 'Steady'),
            (6, 6, 80, 'Progressive'),
            (6, 2, 80, 'Steady'),
            # Week 4
            (5, 5, 85, 'Progressive'), # 5x5 @ 85%
            (6, 2, 80, 'Steady'),
            (4, 4, 90, 'Progressive'), # 4x4 @ 90%
            # Week 5
            (6, 2, 80, 'Steady'),
            (3, 3, 95, 'Progressive'), # 3x3 @ 95%
            (6, 2, 80, 'Steady'),
            # Week 6
            (2, 2, 100, 'Progressive'), # 2x2 @ 100%
            (6, 2, 80, 'Steady'),
            (1, 1, 105, 'Progressive'), # 1x1 @ 105% (Peak)
        ]

        for sets, reps, pct, w_type in plan_template:
            weight = self._round_weight(self.one_rep_max * (pct / 100.0))
            workouts.append({
                "sets": str(sets),
                "reps": str(reps),
                "weight": str(weight),
                "percentage": str(pct),
                "type": w_type
            })

        return workouts
