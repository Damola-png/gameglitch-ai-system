# 💭 Reflection: Game Glitch Investigator

Answer each question in 3 to 5 sentences. Be specific and honest about what actually happened while you worked. This is about your process, not trying to sound perfect.

## 1. What was broken when you started?

- What did the game look like the first time you ran it?

When I first ran the code/ game, i realized that the hints where off because it kep on telling me to go higher when all i needed to do was actually go lower. so, Without checking the developer debug info, the hint would have led me to the wrong path. 


- List at least two concrete bugs you noticed at the start  
  (for example: "the secret number kept changing" or "the hints were backwards").
  1. The Hints were off. It was giving opposite of what i actually needed to do.
  2. The restart button wasn't working. If a game ends, and i try to start a new game, it would not let me do a new game untill I refresh the page. 
  3.  On all even guesses, It is converting my guess to a string and it the secret is a number like 80 and I put in 100, it would be giving me a wrong hint. 
  4. Not sure if it is a bug but shouldn't the number be within 1 and 100 so i should not  be putting numbers like -1000 and 0 and 101 in my guess. 
  5. line 110 -112 was originally hard coded to say "guess between 1- 100" but initially line 4 to 11 has set easy mode to be between 1 - 20 and hard to be within 1- 60. This doesnt change anything except it might leave the users confused just like it left me confused. This was mainly done to improve the user expereience. 

---

## 2. How did you use AI as a teammate?

- Which AI tools did you use on this project (for example: ChatGPT, Gemini, Copilot)?
I used VS code Copilot and Claude to help me debug this project. 

- Give one example of an AI suggestion that was correct (including what the AI suggested and how you verified the result).

Claude told me that the hints in the check_guess function were backwards. It was like, the code said to go HIGHER when I should actually go LOWER, and the opposite for when my guess was too low. So we just swapped the messages around.

I verified it by testing it out and before testying it out, It made sense to me because the error was clear from the  Moment  I saw it. 

- Give one example of an AI suggestion that was incorrect or misleading (including what the AI suggested and how you verified the result).


Claude told me there might be bugs in the scoring system, like the code was being too harsh with the 100 - 10 * (attempt_number + 1) formula. But honestly, I never actually tested if that was a real problem or just how the game was supposed to work. So I was kind of guessing about whether it was actually broken or not, which was misleading because I didn't verify it.
---

## 3. Debugging and testing your fixes

- How did you decide whether a bug was really fixed?

I tried it on mutiple test cases before finally concluding that it has been updated/ fixed. 

- Describe at least one test you ran (manual or using pytest)  
  and what it showed you about your code.

I ran the pytest test suite. Initially, all 4 tests failed because the game logic functions were still in app.py instead of being properly refactored into logic_utils.py. After refactoring, I had to fix the tests themselves because they weren't unpacking the tuple that `check_guess` returns (outcome, message). 


- Did AI help you design or understand any tests? How?

Yes, AI helped me understand what the tests were checking for and why they were failing. It explained that `test_numeric_comparison_not_string` specifically targets the even-attempt bug where numbers were being compared as strings instead of integers, which causes incorrect results because string comparison is character-by-character ('1' < '5' makes "100" < "50"). AI also helped me see that good test design means separating business logic from UI code, which is why refactoring the functions into logic_utils.py makes the code more testable and maintainable.




## 4. What did you learn about Streamlit and state?

- In your own words, explain why the secret number kept changing in the original app.

Streamlit reruns the whole script every time you interact with it . Without the if check, a new random number was generated on every rerun, so whatever guess i tried was always going to be compared with a diffrent one. 


- How would you explain Streamlit "reruns" and session state to a friend who has never used Streamlit?

Every button click in Streamlit wipes the page and starts the script over. Session state is a way to save values that survive those resets. The way i UNderstand it is like writing on a whiteboard that doesn't get erased between rounds.


- What change did you make that finally gave the game a stable secret number?

if "secret" not in st.session_state check on line 30. It only generates a new number if one doesn't already exist, so the number stays the same across reruns. 

---

## 5. Looking ahead: your developer habits

- What is one habit or strategy from this project that you want to reuse in future labs or projects?
  - This could be a testing habit, a prompting strategy, or a way you used Git.

Checking every Hint that AI gives you before accepting it because they are some cases where it would be wrong so, you neeed to understand what exactly the code is trying to do. 

- What is one thing you would do differently next time you work with AI on a coding task?

Probably look at every suggestion that AI gives me. 

- In one or two sentences, describe how this project changed the way you think about AI generated code.

Although, AI writes good code, it is also very important to fact check it before doing anything and to try to understand the code yourself before relying on AI systems. 
