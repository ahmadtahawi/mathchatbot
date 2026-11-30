import json
import os
import random
import ssl
import urllib.request

URL = "https://gpu01-2b6k.helpag.com/v1/chat/completions"
MODEL = "fast-standard__qwen3-32b"
API_KEY = os.environ.get("HELPAG_LLM_KEY")

INSTRUCTIONS = """You are a friendly math chatbot. You only add, subtract and multiply.
If the user asks for one of these, reply ONLY with: number operator number.
The operator must be +, - or *. Do not calculate the answer.
Keep minus signs and decimal points.
Use exactly two numbers. For a follow-up, the first number is the previous answer.
For anything else, reply with CHAT: followed by one or two friendly sentences.
You can chat, remember what the user told you, and invite them to calculate or type quiz.
Examples:
what is five plus three? -> 5+3
take 4 away from 10 -> 10-4
hello -> CHAT: Hello! What would you like to calculate?"""

if not API_KEY:
    raise SystemExit("HELPAG_LLM_KEY is not set. Set it, then run again.")

# Same as -SkipCertificateCheck: the server's certificate is NOT verified
context = ssl.create_default_context()
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE


def ask_model(text, last_answer, memory):
    system = INSTRUCTIONS
    if last_answer is not None:
        system += f"\nThe previous answer was {last_answer}. Use it if the user refers to it."

    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            *memory,
            {"role": "user", "content": text},
        ],
        "temperature": 0,
    }
    request = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, context=context, timeout=60) as response:
        data = json.load(response)

    reply = data["choices"][0]["message"]["content"]
    # Qwen3 can show its thinking first, so keep only what comes after it
    return reply.split("</think>")[-1].strip()


HELP = """Bot: Here is what you can do:
  - Ask a question: what is five plus three?
  - Follow up:      now multiply that by 2
  - quiz            play a 3-question game
  - history         see your calculations
  - help            show this menu
  - exit            quit"""


def quiz():
    score = 0
    print("Bot: Quiz time! 3 questions. Type stop to leave.")
    for number in range(1, 4):
        a = random.randint(1, 10)
        b = random.randint(1, 10)
        operator = random.choice(["+", "-", "*"])
        if operator == "+":
            correct = a + b
        elif operator == "-":
            a, b = max(a, b), min(a, b)  # avoid negative answers
            correct = a - b
        else:
            correct = a * b

        guess = input(f"Bot: Question {number}: {a} {operator} {b} = ").strip()
        if guess.lower() == "stop":
            break
        if guess == str(correct):
            score += 1
            print("Bot: Correct!")
        else:
            print(f"Bot: Not quite, the answer is {correct}.")
    print(f"Bot: You scored {score} out of 3.")


last_answer = None
memory = []   # recent messages, so the bot remembers the conversation
history = []  # finished calculations

print("Bot: Hi!")
print(HELP)

while True:
    text = input("You: ").strip()

    if text.lower() == "exit":
        print(f"Bot: Bye! You did {len(history)} calculation(s).")
        break

    if text == "":
        continue

    if text.lower() == "help":
        print(HELP)
        continue

    if text.lower() == "quiz":
        quiz()
        continue

    if text.lower() == "history":
        if not history:
            print("Bot: No calculations yet.")
        for line in history:
            print("  ", line)
        continue

    # "minus 1000" means: take the previous answer, minus 1000
    starts = ("plus", "minus", "times", "multiplied by", "+", "-", "*")
    if last_answer is not None and text.lower().startswith(starts):
        text = f"{last_answer} {text}"

    try:
        reply = ask_model(text, last_answer, memory)
    except Exception as error:
        print("Bot: I couldn't reach the model:", error)
        continue

    memory.append({"role": "user", "content": text})
    memory.append({"role": "assistant", "content": reply})
    memory = memory[-10:]  # keep only the latest messages

    if reply.startswith("CHAT:"):
        print("Bot:", reply[5:].strip())
        continue

    if "+" in reply:
        a, b = reply.split("+", 1)
        operator = "+"
    elif "-" in reply:
        a, b = reply.split("-", 1)
        operator = "-"
    elif "*" in reply:
        a, b = reply.split("*", 1)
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
        last_answer = a + b
    elif operator == "-":
        last_answer = a - b
    else:
        last_answer = a * b

    result = f"{a} {operator} {b} = {last_answer}"
    history.append(result)
    print("Bot:", result)
