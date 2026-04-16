# 🎮 Game Glitch Investigator: The Impossible Guesser

## 🚨 The Situation

You asked an AI to build a simple "Number Guessing Game" using Streamlit.
It wrote the code, ran away, and now the game is unplayable. 

- You can't win.
- The hints lie to you.
- The secret number seems to have commitment issues.

## 🛠️ Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run the broken app: `python -m streamlit run app.py`

## 🕵️‍♂️ Your Mission

1. **Play the game.** Open the "Developer Debug Info" tab in the app to see the secret number. Try to win.
2. **Find the State Bug.** Why does the secret number change every time you click "Submit"? Ask ChatGPT: *"How do I keep a variable from resetting in Streamlit when I click a button?"*
3. **Fix the Logic.** The hints ("Higher/Lower") are wrong. Fix them.
4. **Refactor & Test.** - Move the logic into `logic_utils.py`.
   - Run `pytest` in your terminal.
   - Keep fixing until all tests pass!

## 📝 Document Your Experience

- [ ] Describe the game's purpose.
The game is a number guessing game where a player tries to guess a secrte number with a limited amount of guesses. The game has three difficulty mode with diffrent hint of try a larger number or a smaller number. 

- [ ] Detail which bugs you found.

Hints were backwards — "Go Higher" showed when the guess was too high, and "Go Lower" when it was too low.
The New Game button didn't work — after a game ended, clicking it had no effect until the page was manually refreshed.
On even-numbered guesses, the guess was compared as a string instead of an integer, causing wrong hints for certain numbers.

- [ ] Explain what fixes you applied.

Swapped the hint messages in check_guess in logic_utils.py so they correctly reflect whether to go higher or lower.
Fixed the New Game button by calling st.rerun() after resetting session state, so the game properly restarts.
Refactored core logic into logic_utils.py and ensured check_guess always compares values as integers using a try/except block.

## 📸 Demo

![Winning Game](fixed,%20winning%20game.png)



## 🚀 Stretch Features

- [ ] [If you choose to complete Challenge 4, insert a screenshot of your Enhanced Game UI here]
