# Math Chatbot test

A small interactive terminal chatbot that can do **plus**, **minus** and **multiply** with two whole numbers.

A model on a LiteLLM server understands your sentence and Python calculates the answer.

## Requirements

Python 3. No extra packages.

## Run (PowerShell)

```powershell
$env:HELPAG_LLM_KEY = "your-key-here"
python chatbot.py
```

Then try `what is five plus three?` followed by `now multiply that by 2`. Type `quiz` to play, `history` to see past calculations, `help` for the menu and `exit` to quit.

Never save your real key in this repository.
