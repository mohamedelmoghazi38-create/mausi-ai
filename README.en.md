# Musaedi (مساعدي)

[العربية](README.md)

Musaedi is a small Arabic-language AI assistant written in Python. It is an open-source learning project.

What can it do?

- Answer questions in plain Egyptian Arabic.
- Summarize a text in three bullet points with the `لخّص` command.
- Remember your conversation after you close the program by saving it in `history.json`.
- Demonstrate how dictionaries work. Enter `القاعات` or `قاعة أخناتون` to look up real wedding venues and see their names, locations, capacities, and starting prices.
- Look up venues and show help through `مساعدة` without an API key or internet access.

## Run the assistant

1. Get an API key from <https://dev.meta.ai>.
2. Install the dependency once:

```bash
pip install -r requirements.txt
```

3. Run the program. Replace `XXX` with your key. Do not put the key in the source code. The first example uses Windows Command Prompt; the second uses a macOS or Linux shell.

```bash
# ويندوز
set MODEL_API_KEY=XXX
python musaedi.py

# ماك / لينكس
MODEL_API_KEY=XXX python musaedi.py
```

## Commands inside the assistant

| Command | What it does |
|---|---|
| Any question | Answers in Arabic. |
| `لخّص` | Summarizes pasted text in three bullet points. |
| `القاعات` | Lists the venues the assistant knows about. |
| `قاعة أخناتون` | Shows details for a specific venue, Akhenaten Hall. |
| `قاعات ل 300` | Lists venues that can hold 300 or more guests. |
| `امسح السجل` | Clears the history and starts a new conversation. |
| `مساعدة` | Lists the available commands. |
| `خروج` | Saves the conversation and exits. |

## Tests

```bash
python -m unittest discover -s tests
```

The tests run without a key or internet access.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for ideas for a first contribution.

## What I learned while building it

I learned variables, lists, loops, and functions, then dictionaries, how to save and load JSON, and how to call an API from Python without hardcoding the key.

## License

MIT. You're welcome to use and modify it.
