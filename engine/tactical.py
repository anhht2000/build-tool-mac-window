from dataclasses import dataclass
from typing import List, Optional
from engine.config import TacticalRule

@dataclass
class MatchContext:
    score_diff: int = 0           # negative = losing, positive = winning
    prev_score_diff: int = 0      # score_diff from previous tick (for transition detection)
    minute: int = 0
    half: int = 1
    extra_time: bool = False
    penalty_shootout: bool = False
    session_match_n: int = 1
    session_streak_loss: int = 0
    session_streak_win: int = 0

_PER_MATCH_TRIGGERS = {
    "score_losing", "score_winning", "score_drawing", "score_equalised",
    "time_reached", "halftime", "extra_time_start", "overtime_start",
    "penalty_shootout", "time_and_score",
}

class TacticalEngine:
    def __init__(self, rules: List[TacticalRule]):
        self.rules = rules
        self._fired: set = set()  # indices of rules that have already fired

    def on_match_start(self) -> Optional[str]:
        """Reset per-match fired flags, execute match_start rule if present."""
        self._fired = {
            i for i in self._fired
            if self.rules[i].trigger not in _PER_MATCH_TRIGGERS
        }
        for i, rule in enumerate(self.rules):
            if rule.trigger == "match_start":
                return rule.formation
        return None

    def evaluate(self, ctx: MatchContext) -> Optional[str]:
        for i, rule in enumerate(self.rules):
            if rule.trigger == "match_start":
                continue  # handled by on_match_start()
            if i in self._fired:
                continue
            if self._matches(rule, ctx):
                self._fired.add(i)
                return rule.formation
        return None

    def _matches(self, rule: TacticalRule, ctx: MatchContext) -> bool:
        t = rule.trigger
        if t == "score_losing":
            return ctx.score_diff <= -(rule.value or 1)
        if t == "score_winning":
            return ctx.score_diff >= (rule.value or 1)
        if t == "score_drawing":
            return ctx.score_diff == 0
        if t == "score_equalised":
            # "Equalised" = trailing team scored to level (losing → drawing)
            return ctx.prev_score_diff < 0 and ctx.score_diff == 0
        if t == "time_reached":
            return ctx.minute >= (rule.minute or 0)
        if t == "halftime":
            return ctx.half == 2 and ctx.minute == 0
        if t == "extra_time_start":
            return ctx.extra_time
        if t == "overtime_start":
            return ctx.minute >= 90
        if t == "penalty_shootout":
            return ctx.penalty_shootout
        if t == "time_and_score":
            minute_ok = ctx.minute >= (rule.minute or 0)
            score_map = {
                "losing": ctx.score_diff < 0,
                "winning": ctx.score_diff > 0,
                "drawing": ctx.score_diff == 0,
            }
            return minute_ok and score_map.get(rule.score or "drawing", False)
        if t == "session_match_n":
            return ctx.session_match_n == (rule.value or 1)
        if t == "session_streak_loss":
            return ctx.session_streak_loss >= (rule.value or 1)
        if t == "session_streak_win":
            return ctx.session_streak_win >= (rule.value or 1)
        return False
