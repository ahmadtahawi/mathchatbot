"""A very small chatbot that can add, subtract and multiply two numbers."""

import re
from decimal import Decimal

NUMBER = r"(-?\d+(?:\.\d+)?)"
OPERATOR = r"(\+|-|\*|x|plus|minus|times|multiplied by)"
PATTERN = re.compile(rf"(?:what is |what's )?{NUMBER}\s*{OPERATOR}\s*{NUMBER}\s*[?=]?")

HELP = "I can do plus, minus and multiply. Try: 5 + 3, 10 minus 4, or 6 times 7."


def reply(message):
    """Return the bot's answer to one message."""
    text = message.strip().lower()

    if text in ("hi", "hello", "hey"):
        return "Hello! " + HELP
    if text == "help":
        return HELP

    match = PATTERN.fullmatch(text)
    if not match:
        return "Sorry, I didn't understand. " + HELP

    first, operator, second = match.groups()
    a, b = Decimal(first), Decimal(second)

    if operator in ("+", "plus"):
        result = a + b
    elif operator in ("-", "minus"):
        result = a - b
    else:
        result = a * b

    answer = f"{result:f}"
    if "." in answer:
        answer = answer.rstrip("0").rstrip(".")
    return f"The answer is {answer}"


def main():
    print("Bot: Hi! " + HELP + " Type 'exit' to quit.")
    while True:
        try:
            message = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Bye!")
            break
        if message.strip().lower() in ("exit", "quit", "bye"):
            print("Bot: Bye!")
            break
        print("Bot: " + reply(message))


if __name__ == "__main__":
    main()
