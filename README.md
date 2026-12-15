# BotVerdict

An evaluation suite for a customer-support chatbot: does it answer policy questions correctly, hand over when it should, and never invent a policy?

**Status: early work.** There are no results yet. The plan is in [docs/PROJECT-BRIEF.md](docs/PROJECT-BRIEF.md).

The store, "A - Mart", is fictional. Any resemblance to a real business is coincidental.

## Try the bot

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com/). No key is needed.

```
ollama pull qwen3.5:4b
uv run python -m bot "Can I return a sale item?"
```

The bot is a small LangGraph flow: it finds the four closest policy sections with ChromaDB, asks the model to answer only from those, and hands over to a person when the model says so or its reply is broken.
