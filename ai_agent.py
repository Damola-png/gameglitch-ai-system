import logging
import random
from typing import Callable, Dict, List, Tuple


LOGGER_NAME = "guessing_ai_agent"


logger = logging.getLogger(LOGGER_NAME)
if not logger.handlers:
    logger.setLevel(logging.INFO)
    file_handler = logging.FileHandler("ai_agent.log", encoding="utf-8")
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


AgentState = Dict[str, int]


def initialize_agent(low: int, high: int) -> AgentState:
    """Create a fresh bounded-search agent state."""
    if low >= high:
        raise ValueError("Agent initialization requires low < high.")

    return {
        "low_bound": low,
        "high_bound": high,
        "original_low": low,
        "original_high": high,
        "step": 0,
    }


def compute_confidence(state: AgentState) -> float:
    """
    Return a 0.0–1.0 confidence score based on how much of the
    original search space has been eliminated.

    0.0 = no information (full range still open)
    1.0 = only one candidate remains
    """
    original_range = state["original_high"] - state["original_low"] + 1
    remaining_range = state["high_bound"] - state["low_bound"] + 1
    eliminated = original_range - remaining_range
    return round(eliminated / original_range, 3)


def plan_next_guess(state: AgentState, history: List[int]) -> Tuple[int, str]:
    """
    Plan the next action using a bounded binary-search strategy.

    Returns: (guess, rationale)
    """
    low_bound = state["low_bound"]
    high_bound = state["high_bound"]

    if low_bound > high_bound:
        raise RuntimeError("Invalid agent state: bounds crossed.")

    guess = (low_bound + high_bound) // 2
    # Guardrail: if midpoint was guessed before, choose a nearby unseen value.
    if guess in history:
        if guess + 1 <= high_bound and (guess + 1) not in history:
            guess = guess + 1
        elif guess - 1 >= low_bound and (guess - 1) not in history:
            guess = guess - 1

    confidence = compute_confidence(state)
    rationale = (
        f"Planning step {state['step'] + 1}: narrowed range "
        f"[{low_bound}, {high_bound}], midpoint guess = {guess} "
        f"(confidence: {confidence:.1%})."
    )

    logger.info(
        "plan | low=%s high=%s guess=%s confidence=%.3f",
        low_bound, high_bound, guess, confidence,
    )
    return guess, rationale


def apply_feedback(state: AgentState, guess: int, outcome: str) -> AgentState:
    """Update agent state after observing the environment outcome."""
    updated = dict(state)
    updated["step"] = state["step"] + 1

    if outcome == "Too High":
        updated["high_bound"] = guess - 1
    elif outcome == "Too Low":
        updated["low_bound"] = guess + 1
    elif outcome == "Win":
        pass
    else:
        raise ValueError(f"Unsupported outcome: {outcome}")

    logger.info(
        "observe | guess=%s outcome=%s new_low=%s new_high=%s step=%s",
        guess,
        outcome,
        updated["low_bound"],
        updated["high_bound"],
        updated["step"],
    )
    return updated


def simulate_agent_games(
    low: int,
    high: int,
    check_guess_fn: Callable[[int, int], Tuple[str, str]],
    games: int = 100,
    seed: int = 42,
) -> Dict[str, float | int]:
    """Run deterministic simulations and return reliability metrics."""
    if games <= 0:
        raise ValueError("games must be > 0")

    rng = random.Random(seed)
    wins = 0
    total_steps = 0
    failures = 0
    total_confidence_at_win = 0.0

    for _ in range(games):
        secret = rng.randint(low, high)
        state = initialize_agent(low, high)
        history: List[int] = []

        # Binary search upper bound + 2 for guardrails.
        max_steps = (high - low + 1).bit_length() + 2
        solved = False

        for _ in range(max_steps):
            guess, _ = plan_next_guess(state, history)
            history.append(guess)
            outcome, _ = check_guess_fn(guess, secret)
            state = apply_feedback(state, guess, outcome)
            total_steps += 1
            if outcome == "Win":
                wins += 1
                solved = True
                total_confidence_at_win += compute_confidence(state)
                break

        if not solved:
            failures += 1
            logger.warning(
                "simulation_failure | secret=%s final_state=%s history=%s",
                secret,
                state,
                history,
            )

    avg_confidence = total_confidence_at_win / wins if wins > 0 else 0.0

    return {
        "games": games,
        "wins": wins,
        "win_rate": wins / games,
        "avg_steps": total_steps / games,
        "failures": failures,
        "avg_confidence_at_win": round(avg_confidence, 3),
        "seed": seed,
    }
