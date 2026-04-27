import random
import streamlit as st
from logic_utils import get_range_for_difficulty, parse_guess, check_guess, update_score
from ai_agent import (
    initialize_agent,
    plan_next_guess,
    apply_feedback,
    simulate_agent_games,
)

st.set_page_config(page_title="Glitchy Guesser", page_icon="🎮")

st.title("🎮 Game Glitch Investigator")
st.caption("An AI-generated guessing game. Something is off.")

st.sidebar.header("Settings")

difficulty = st.sidebar.selectbox(
    "Difficulty",
    ["Easy", "Normal", "Hard"],
    index=1,
)

attempt_limit_map = {
    "Easy": 6,
    "Normal": 8,
    "Hard": 5,
}
attempt_limit = attempt_limit_map[difficulty]

low, high = get_range_for_difficulty(difficulty)

st.sidebar.caption(f"Range: {low} to {high}")
st.sidebar.caption(f"Attempts allowed: {attempt_limit}")

if "secret" not in st.session_state:
    st.session_state.secret = random.randint(low, high)

if "attempts" not in st.session_state:
    st.session_state.attempts = 0

if "score" not in st.session_state:
    st.session_state.score = 0

if "status" not in st.session_state:
    st.session_state.status = "playing"

if "history" not in st.session_state:
    st.session_state.history = []

if "ai_agent_state" not in st.session_state:
    st.session_state.ai_agent_state = initialize_agent(low, high)

if "ai_trace" not in st.session_state:
    st.session_state.ai_trace = []

if "ai_metrics" not in st.session_state:
    st.session_state.ai_metrics = {
        "games": 0,
        "wins": 0,
        "total_steps": 0,
        "failures": 0,
    }

if "ai_last_range" not in st.session_state:
    st.session_state.ai_last_range = (low, high)

if st.session_state.ai_last_range != (low, high):
    st.session_state.ai_agent_state = initialize_agent(low, high)
    st.session_state.ai_trace = []
    st.session_state.ai_last_range = (low, high)

st.subheader("Make a guess")

st.info(
    f"Guess a number between {low} and {high}. "
    f"Attempts left: {attempt_limit - st.session_state.attempts}"
)

with st.expander("Developer Debug Info"):
    st.write("Secret:", st.session_state.secret)
    st.write("Attempts:", st.session_state.attempts)
    st.write("Score:", st.session_state.score)
    st.write("Difficulty:", difficulty)
    st.write("History:", st.session_state.history)  # type: ignore[reportUnknownMemberType]

with st.expander("AI Reliability Dashboard"):
    metrics = st.session_state.ai_metrics
    st.write("Games tracked:", metrics["games"])
    st.write("AI wins:", metrics["wins"])
    st.write("AI failures:", metrics["failures"])
    if metrics["games"] > 0:
        st.write("Win rate:", f"{(metrics['wins'] / metrics['games']) * 100:.1f}%")
        st.write("Average AI steps:", f"{metrics['total_steps'] / metrics['games']:.2f}")

    if st.button("Run Reliability Check (100 simulated games)"):
        try:
            simulation = simulate_agent_games(
                low=low,
                high=high,
                check_guess_fn=check_guess,
                games=100,
                seed=42,
            )
            st.success(
                "Simulation complete | "
                f"Win rate: {simulation['win_rate'] * 100:.1f}% | "
                f"Avg steps: {simulation['avg_steps']:.2f} | "
                f"Failures: {simulation['failures']}"
            )
        except Exception as ex:
            st.error(f"Reliability simulation failed safely: {ex}")

raw_guess = st.text_input(
    "Enter your guess:",
    key=f"guess_input_{difficulty}"
)

col1, col2, col3 = st.columns(3)
with col1:
    submit = st.button("Submit Guess 🚀")
with col2:
    new_game = st.button("New Game 🔁")
with col3:
    show_hint = st.checkbox("Show hint", value=True)

ai_col1, ai_col2 = st.columns(2)
with ai_col1:
    ai_step = st.button("AI Agent: Solve One Step")
with ai_col2:
    ai_autoplay = st.button("AI Agent: Auto-Solve Round")

if new_game:
    st.session_state.attempts = 0
    st.session_state.secret = random.randint(low, high)
    st.session_state.status = "playing"
    st.session_state.history = []
    st.session_state.score = 0
    st.session_state.ai_agent_state = initialize_agent(low, high)
    st.session_state.ai_trace = []
    st.success("New game started.")
    st.rerun()

if st.session_state.status != "playing":
    if st.session_state.status == "won":
        st.success("You already won. Start a new game to play again.")
    else:
        st.error("Game over. Start a new game to try again.")
    st.stop()

if submit:
    ok, guess_int, err = parse_guess(raw_guess, low, high)

    if not ok:
        st.error(err)
    else:
        assert guess_int is not None
        st.session_state.attempts += 1
        st.session_state.history.append(guess_int)  # type: ignore[reportUnknownMemberType]

        outcome, message = check_guess(guess_int, st.session_state.secret)

        if show_hint:
            st.warning(message)

        st.session_state.score = update_score(
            current_score=st.session_state.score,
            outcome=outcome,
            attempt_number=st.session_state.attempts,
        )

        if outcome == "Win":
            st.balloons()
            st.session_state.status = "won"
            st.success(
                f"You won! The secret was {st.session_state.secret}. "
                f"Final score: {st.session_state.score}"
            )
        else:
            if st.session_state.attempts >= attempt_limit:
                st.session_state.status = "lost"
                st.error(
                    f"Out of attempts! "
                    f"The secret was {st.session_state.secret}. "
                    f"Score: {st.session_state.score}"
                )

def run_ai_step():
    """Single agentic cycle: plan -> act -> check -> update."""
    try:
        guess, rationale = plan_next_guess(
            st.session_state.ai_agent_state,
            [g for g in st.session_state.history if isinstance(g, int)],
        )
        outcome, message = check_guess(guess, st.session_state.secret)
        st.session_state.ai_agent_state = apply_feedback(
            st.session_state.ai_agent_state,
            guess,
            outcome,
        )
        st.session_state.ai_trace.append(
            {
                "guess": guess,
                "outcome": outcome,
                "reason": rationale,
            }
        )
        st.session_state.history.append(guess)
        st.session_state.attempts += 1
        st.session_state.ai_metrics["total_steps"] += 1

        if outcome == "Win":
            st.session_state.status = "won"
            st.session_state.ai_metrics["games"] += 1
            st.session_state.ai_metrics["wins"] += 1
            return f"AI guessed {guess}: {message}"

        if st.session_state.attempts >= attempt_limit:
            st.session_state.status = "lost"
            st.session_state.ai_metrics["games"] += 1
            st.session_state.ai_metrics["failures"] += 1
            return f"AI guessed {guess}: {message} | Out of attempts"

        return f"AI guessed {guess}: {message}"
    except Exception as ex:
        return f"AI step failed safely: {ex}"


if ai_step and st.session_state.status == "playing":
    st.info(run_ai_step())

if ai_autoplay and st.session_state.status == "playing":
    for _ in range(attempt_limit - st.session_state.attempts + 1):
        result = run_ai_step()
        if st.session_state.status != "playing":
            st.info(result)
            break

if st.session_state.ai_trace:  # type: ignore[reportUnknownMemberType]
    st.subheader("AI Agent Trace")
    for entry in st.session_state.ai_trace[-8:]:  # type: ignore[reportUnknownMemberType]
        st.caption(
            f"Guess {entry['guess']} -> {entry['outcome']} | {entry['reason']}"
        )

st.divider()
st.caption("Game Glitch Investigator — AI-Powered Number Guessing System")
