from ai_agent import (
    initialize_agent,
    plan_next_guess,
    apply_feedback,
    simulate_agent_games,
)
from logic_utils import check_guess


def test_agent_initializes_valid_bounds():
    state = initialize_agent(1, 100)
    assert state["low_bound"] == 1
    assert state["high_bound"] == 100
    assert state["step"] == 0


def test_agent_plans_midpoint_guess():
    state = initialize_agent(1, 100)
    guess, rationale = plan_next_guess(state, history=[])
    assert guess == 50
    assert "midpoint" in rationale


def test_agent_feedback_updates_bounds():
    state = initialize_agent(1, 100)

    updated = apply_feedback(state, guess=50, outcome="Too Low")
    assert updated["low_bound"] == 51
    assert updated["high_bound"] == 100

    updated = apply_feedback(updated, guess=75, outcome="Too High")
    assert updated["high_bound"] == 74


def test_agent_simulation_reliability_baseline():
    metrics = simulate_agent_games(
        low=1,
        high=100,
        check_guess_fn=check_guess,
        games=200,
        seed=42,
    )

    assert metrics["wins"] == 200
    assert metrics["failures"] == 0
    assert metrics["win_rate"] == 1.0
    # Binary search on [1,100] should average well under 9 steps.
    assert metrics["avg_steps"] < 9
