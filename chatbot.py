import json, os, random, re, ssl, urllib.request

URL = "https://gpu01-2b6k.helpag.com/v1/chat/completions"
MODEL = "fast-standard__qwen3-32b"
API_KEY = os.environ.get("HELPAG_LLM_KEY")

RULES = """You are a friendly math chatbot. For plus, minus or multiply questions,
reply ONLY with: number operator number (operator is +, - or *). Do not calculate.
Keep minus signs and decimal points. For a follow-up, start with the previous answer.
For anything else, reply with CHAT: and a short friendly sentence.
Examples: five plus three -> 5+3 | take 4 from 10 -> 10-4 | hello -> CHAT: Hello!"""

HELP = """Bot: Ask me: what is five plus three?  then: now multiply that by 2
Commands: quiz, history, help, exit"""


def ask_model(messages):
    request = urllib.request.Request(
        URL,
        data=json.dumps({"model": MODEL, "messages": messages, "temperature": 0}).encode(),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
    )
    context = ssl._create_unverified_context()
    with urllib.request.urlopen(request, context=context, timeout=60) as response:
        reply = json.load(response)["choices"][0]["message"]["content"]
    return reply.split("</think>")[-1].strip()


def calculate(a, operator, b):
    if operator == "+":
        return a + b
    if operator == "-":
        return a - b
    return a * b


def quiz():
    score = 0
    print("Bot: Quiz time! 3 questions. Type stop to leave.")
    for number in range(1, 4):
        a, b = random.randint(1, 10), random.randint(1, 10)
        a, b = max(a, b), min(a, b)
        operator = random.choice("+-*")
        correct = calculate(a, operator, b)
        guess = input(f"Bot: Question {number}: {a} {operator} {b} = ").strip()
        if guess.lower() == "stop":
            break
        if guess == str(correct):
            score += 1
            print("Bot: Correct!")
        else:
            print(f"Bot: Not quite, the answer is {correct}.")
    print(f"Bot: You scored {score} out of 3.")


if not API_KEY:
    raise SystemExit("HELPAG_LLM_KEY is not set. Set it, then run again.")

last_answer, memory, history = None, [], []
print("Bot: Hi!")
print(HELP)

while True:
    text = input("You: ").strip()
    command = text.lower()

    if command == "exit":
        print(f"Bot: Bye! You did {len(history)} calculation(s).")
        break
    elif command == "help":
        print(HELP)
    elif command == "quiz":
        quiz()
    elif command == "history":
        print("\n".join(history) or "Bot: No calculations yet.")
    elif text:
        starts = ("plus", "minus", "times", "multiplied by", "+", "-", "*")
        if last_answer is not None and command.startswith(starts):
            text = f"{last_answer} {text}"

        system = f"{RULES}\nPrevious answer: {last_answer}"
        question = {"role": "user", "content": text}
        try:
            reply = ask_model([{"role": "system", "content": system}, *memory, question])
        except Exception as error:
            print("Bot: I couldn't reach the model:", error)
            continue
        memory = [*memory, question, {"role": "assistant", "content": reply}][-10:]

        match = re.fullmatch(r"(\d+)\s*([+*-])\s*(\d+)", reply)
        if reply.startswith("CHAT:"):
            print("Bot:", reply[5:].strip())
        elif match:
            a, operator, b = match.groups()
            last_answer = calculate(int(a), operator, int(b))
            history.append(f"{a} {operator} {b} = {last_answer}")
            print("Bot:", history[-1])
        else:
            print("Bot: Use plus, minus or multiply with two whole numbers.")
