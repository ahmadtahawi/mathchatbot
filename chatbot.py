import json
import os
import ssl
import urllib.request

URL = "https://gpu01-2b6k.helpag.com/v1/chat/completions"
MODEL = "fast-standard__qwen3-32b"
API_KEY = os.environ.get("HELPAG_LLM_KEY")

INSTRUCTIONS = """You are a friendly math chatbot. You only add, subtract and multiply.
If the user asks for one of these, reply ONLY with: number operator number.
The operator must be +, - or *. Do not calculate the answer.
Keep minus signs and decimal points.
For anything else, reply with CHAT: followed by one short friendly sentence.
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


def ask_model(text, last_answer):
    system = INSTRUCTIONS
    if last_answer is not None:
        system += f"\nThe previous answer was {last_answer}. Use it if the user refers to it."

    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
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


last_answer = None
print("Bot: Hi! Ask me to add, subtract or multiply two whole numbers. Type exit to quit.")

while True:
    text = input("You: ").strip()

    if text.lower() == "exit":
        print("Bot: Bye!")
        break

    if text == "":
        continue

    try:
        reply = ask_model(text, last_answer)
    except Exception as error:
        print("Bot: I couldn't reach the model:", error)
        continue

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

    print(f"Bot: {a} {operator} {b} = {last_answer}")
