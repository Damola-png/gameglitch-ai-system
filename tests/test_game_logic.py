from logic_utils import check_guess, parse_guess

def test_winning_guess():
    # If the secret is 50 and guess is 50, it should be a win
    outcome, message = check_guess(50, 50)
    assert outcome == "Win"

def test_guess_too_high():
    # If secret is 50 and guess is 60, hint should be "Too High"
    outcome, message = check_guess(60, 50)
    assert outcome == "Too High"

def test_guess_too_low():
    # If secret is 50 and guess is 40, hint should be "Too Low"
    outcome, message = check_guess(40, 50)
    assert outcome == "Too Low"
def test_numeric_comparison_not_string():
    # This test targets the bug where secret was converted to string on even attempts
    # With string comparison, "100" < "50" (because '1' < '5')
    # But with numeric comparison, 100 > 50, so it should be "Too High"
    outcome, message = check_guess(100, 50)
    assert outcome == "Too High"
    
    # Another case: with string comparison, "9" > "50" is False (because '9' < '5'... wait no, '9' > '5')
    # Let me test: "9" vs "50" - '9' > '5'? Yes. So "9" > "50" would be True.
    # Numerically, 9 < 50, so it should be "Too Low"
    outcome, message = check_guess(9, 50)
    assert outcome == "Too Low"

def test_out_of_range_guess_rejected():
    # Guesses outside the valid range should be rejected with ok=False
    ok, _, err = parse_guess("-1000", 1, 100)
    assert ok is False
    assert "between 1 and 100" in err

    ok, _, err = parse_guess("0", 1, 100)
    assert ok is False

    ok, _, err = parse_guess("101", 1, 100)
    assert ok is False

    # A valid in-range guess should be accepted
    ok, value, err = parse_guess("50", 1, 100)
    assert ok is True
    assert value == 50