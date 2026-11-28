print("Bot: Hi! Type something like 5+3, 9-4 or 6*7. Type exit to quit.")

while True:
    text = input("You: ")

    if text == "exit":
        print("Bot: Bye!")
        break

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
        print("Bot: Please use +, - or *")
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
