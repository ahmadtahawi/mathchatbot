from ollama import chat

MODEL = "llama3.2"

INSTRUCTIONS = """Rewrite the user's math question as: number operator number.
The operator must be +, - or *. Do not calculate the answer.
Keep minus signs and decimal points. Reply with the expression only.
If it is not a plus, minus or multiply question, reply NO.
Examples:
what is five plus three? -> 5+3
take 4 away from 10 -> 10-4
6 times 7 -> 6*7
hello -> NO"""

print("Bot: Hi! Ask me to add, subtract or multiply two whole numbers. Type exit to quit.")

while True:
    text = input("You: ")

    if text == "exit":
        print("Bot: Bye!")
        break

    # Ask Ollama to turn the sentence into something like 5+3
    response = chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": text},
        ],
        options={"temperature": 0},
    )
    text = response.message.content.strip()
    print("Bot: I understood:", text)

    if "+" in text:
        a, b = text.split("+", 1)
        operator = "+"
    elif "-" in text:
        a, b = text.split("-", 1)
        operator = "-"
    elif "*" in text:
        a, b = text.split("*", 1)
        operator = "*"
    else:
        print("Bot: I can only do plus, minus and multiply")
        continue

    a = a.strip()
    b = b.strip()

    if not (a.isdecimal() and b.isdecimal()):
        print("Bot: Please use two whole numbers, like 5+3")
        continue

    a = int(a)
    b = int(b)

    if operator == "+":
        print("Bot:", a + b)
    elif operator == "-":
        print("Bot:", a - b)
    else:
        print("Bot:", a * b)
