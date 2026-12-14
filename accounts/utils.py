import random

def generate_math_captcha(request):
    """Generates a simple math captcha and stores the answer in session."""
    num1 = random.randint(1, 10)
    num2 = random.randint(1, 10)
    operator = random.choice(['+', '-', '*'])
    
    if operator == '+':
        answer = num1 + num2
    elif operator == '-':
        if num1 < num2:
            num1, num2 = num2, num1
        answer = num1 - num2
    else:
        answer = num1 * num2
        
    question = f"{num1} {operator} {num2}"
    request.session['captcha_answer'] = str(answer)
    return question

def validate_math_captcha(request, user_answer):
    """Validates the user's captcha answer."""
    expected_answer = request.session.get('captcha_answer')
    if expected_answer and str(user_answer).strip() == str(expected_answer):
        # Clear it after successful validation
        del request.session['captcha_answer']
        return True
    return False
