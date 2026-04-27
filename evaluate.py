"""
evaluate.py — Test Harness and Evaluation Script
=================================================
Runs the Game Glitch Investigator AI system on a set of predefined
inputs and prints a structured pass/fail summary with confidence scores.

Usage:
    python evaluate.py
"""

from logic_utils import check_guess, parse_guess, get_range_for_difficulty
from ai_agent import (
    initialize_agent,
    plan_next_guess,
    apply_feedback,
    compute_confidence,
    simulate_agent_games,
)

PASS = "PASS"
FAIL = "FAIL"
results: list[dict] = []


def record(name: str, passed: bool, detail: str = "") -> None:
    status = PASS if passed else FAIL
    results.append({"name": name, "status": status, "detail": detail})
    symbol = "✅" if passed else "❌"
    print(f"  {symbol}  [{status}]  {name}" + (f"  —  {detail}" if detail else ""))


# ──────────────────────────────────────────────
# Section 1: Game Logic Checks
# ──────────────────────────────────────────────
print("\n━━━  Section 1: Game Logic  ━━━")

cases = [
    ("Win on exact match",       50, 50, "Win"),
    ("Too High",                 60, 50, "Too High"),
    ("Too Low",                  40, 50, "Too Low"),
    ("Numeric: 100 vs 50",      100, 50, "Too High"),   # string-compare bug would fail
    ("Numeric: 9 vs 50",          9, 50, "Too Low"),    # string-compare bug would fail
    ("Edge: guess == low",        1,  1, "Win"),
    ("Edge: guess == high",     100,100, "Win"),
    ("Edge: 1 vs 100",            1,100, "Too Low"),
    ("Edge: 100 vs 1",          100,  1, "Too High"),
]

for label, guess, secret, expected in cases:
    outcome, _ = check_guess(guess, secret)
    record(label, outcome == expected, f"check_guess({guess}, {secret}) → {outcome}")

# ──────────────────────────────────────────────
# Section 2: Input Validation Checks
# ──────────────────────────────────────────────
print("\n━━━  Section 2: Input Validation  ━━━")

validation_cases: list[tuple[str, str | None, int, int, bool]] = [
    ("Valid in-range guess",    "50",    1, 100, True),
    ("Reject below range",      "0",     1, 100, False),
    ("Reject above range",      "101",   1, 100, False),
    ("Reject negative",         "-1000", 1, 100, False),
    ("Reject non-numeric",      "abc",   1, 100, False),
    ("Reject empty string",     "",      1, 100, False),
    ("Reject None",             None,    1, 100, False),
    ("Easy mode: reject 21",    "21",    1,  20, False),
    ("Easy mode: accept 20",    "20",    1,  20, True),
    ("Hard mode: accept 50",    "50",    1,  50, True),
]

for label, raw, low, high, should_pass in validation_cases:
    ok, _, _ = parse_guess(raw, low, high)
    record(label, ok == should_pass, f"parse_guess({raw!r}, {low}, {high}) → ok={ok}")

# ──────────────────────────────────────────────
# Section 3: Difficulty Range Checks
# ──────────────────────────────────────────────
print("\n━━━  Section 3: Difficulty Ranges  ━━━")

range_cases = [
    ("Easy range",   "Easy",   1, 20),
    ("Normal range", "Normal", 1, 100),
    ("Hard range",   "Hard",   1, 50),
]

for label, difficulty, exp_low, exp_high in range_cases:
    low, high = get_range_for_difficulty(difficulty)
    record(label, low == exp_low and high == exp_high,
           f"get_range_for_difficulty({difficulty!r}) → ({low}, {high})")

# ──────────────────────────────────────────────
# Section 4: AI Agent Behavior Checks
# ──────────────────────────────────────────────
print("\n━━━  Section 4: AI Agent Behavior  ━━━")

state = initialize_agent(1, 100)
record("Agent initializes correctly",
       state["low_bound"] == 1 and state["high_bound"] == 100 and state["step"] == 0,
       f"state={state}")

guess, rationale = plan_next_guess(state, history=[])
record("First guess is midpoint 50", guess == 50, f"guess={guess}")
record("Rationale mentions confidence",
       "confidence" in rationale, f"rationale={rationale!r}")

state_after_low = apply_feedback(state, 50, "Too Low")
record("Too Low raises lower bound",
       state_after_low["low_bound"] == 51, f"low_bound={state_after_low['low_bound']}")

state_after_high = apply_feedback(state, 50, "Too High")
record("Too High lowers upper bound",
       state_after_high["high_bound"] == 49, f"high_bound={state_after_high['high_bound']}")

# ──────────────────────────────────────────────
# Section 5: Confidence Score Checks
# ──────────────────────────────────────────────
print("\n━━━  Section 5: Confidence Scoring  ━━━")

fresh = initialize_agent(1, 100)
conf_0 = compute_confidence(fresh)
record("Fresh agent confidence is 0.0", conf_0 == 0.0, f"confidence={conf_0}")

half_range = apply_feedback(fresh, 50, "Too Low")   # range is now [51, 100] = 50 values
conf_half = compute_confidence(half_range)
record("After halving range, confidence ≈ 0.5",
       0.49 <= conf_half <= 0.51, f"confidence={conf_half}")

near_end = apply_feedback(half_range, 75, "Too Low")  # range [76, 100] = 25 values
near_end = apply_feedback(near_end, 88, "Too Low")    # range [89, 100] = 12 values
near_end = apply_feedback(near_end, 94, "Too Low")    # range [95, 100] = 6 values
conf_high = compute_confidence(near_end)
record("Confidence rises as range narrows", conf_high > 0.9, f"confidence={conf_high}")

# ──────────────────────────────────────────────
# Section 6: AI Solves Specific Secrets
# ──────────────────────────────────────────────
print("\n━━━  Section 6: AI Solves Predefined Secrets  ━━━")

predefined_secrets = [1, 50, 100, 13, 99, 37, 64, 7, 93, 42]

for secret in predefined_secrets:
    state = initialize_agent(1, 100)
    history: list[int] = []
    max_steps = (100 - 1 + 1).bit_length() + 2
    solved = False
    steps_taken = 0
    final_confidence = 0.0

    for _ in range(max_steps):
        guess, _ = plan_next_guess(state, history)
        history.append(guess)
        outcome, _ = check_guess(guess, secret)
        state = apply_feedback(state, guess, outcome)
        steps_taken += 1
        if outcome == "Win":
            solved = True
            final_confidence = compute_confidence(state)
            break

    record(
        f"AI solves secret={secret}",
        solved and steps_taken <= max_steps,
        f"steps={steps_taken}, confidence={final_confidence:.1%}",
    )

# ──────────────────────────────────────────────
# Section 7: Reliability Simulation
# ──────────────────────────────────────────────
print("\n━━━  Section 7: Reliability Simulation (200 games)  ━━━")

metrics = simulate_agent_games(low=1, high=100, check_guess_fn=check_guess,
                                games=200, seed=42)

record("200-game win rate is 100%",   metrics["win_rate"] == 1.0,
       f"win_rate={metrics['win_rate']:.1%}")
record("Zero failures",               metrics["failures"] == 0,
       f"failures={metrics['failures']}")
record("Average steps < 9",           metrics["avg_steps"] < 9,
       f"avg_steps={metrics['avg_steps']:.2f}")
record("Average confidence at win > 0.90",
       float(metrics["avg_confidence_at_win"]) > 0.90,
       f"avg_confidence_at_win={metrics['avg_confidence_at_win']:.3f}")

# ──────────────────────────────────────────────
# Final Summary
# ──────────────────────────────────────────────
passed = sum(1 for r in results if r["status"] == PASS)
failed = sum(1 for r in results if r["status"] == FAIL)
total  = len(results)
score  = passed / total * 100

print(f"""
{'━'*52}
  EVALUATION COMPLETE
{'━'*52}
  Total checks : {total}
  Passed       : {passed}  ✅
  Failed       : {failed}  ❌
  Score        : {score:.1f}%
  AI avg steps : {metrics['avg_steps']:.2f}  (max allowed: {int((100 - 1 + 1).bit_length() + 2)})
  AI win rate  : {metrics['win_rate']:.1%}
  AI confidence: {metrics['avg_confidence_at_win']:.1%} (avg at win)
{'━'*52}
""")

if failed > 0:
    print("Failed checks:")
    for r in results:
        if r["status"] == FAIL:
            print(f"  ❌  {r['name']}  —  {r['detail']}")
