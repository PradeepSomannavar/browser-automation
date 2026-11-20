# browser-use-test

Give a browser agent an instruction in plain English and it drives a real browser to do it.

## Setup

```bash
uv sync
```

Create `.env` (never committed):

```env
INDICSTACK_API_KEY=your_key_here
```

## Usage

Open Chrome and sign in to the sites you need first. The agent attaches to that
Chrome session, so it can use its tabs and logged-in state.

One-shot — the agent does the task, prints the result:

```bash
python main.py "Open https://news.ycombinator.com and list the top 5 stories"
```

Interactive — the browser stays open and later instructions continue from the current page, `exit` to quit:

```bash
python main.py
```

Set per-instruction runtime limits:

```bash
python main.py --max-steps 30 --timeout 600 "Research three sources and compare them"
```

The agent is instructed to verify important actions and stop before consequential
actions (such as sending, purchasing, deleting, or final submission) to request
confirmation. This is model guidance, not a technically enforced approval
barrier; supervise the browser and do not rely on it for high-impact actions.
Because this attaches to your normal Chrome, close sensitive tabs before running it.

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `INDICSTACK_API_KEY` | — | API key (required) |
| `BROWSER_USE_MODEL` | `qwen38-27b` | Model name |
| `BROWSER_USE_BASE_URL` | `https://api.indicstack.ai/v1` | OpenAI-compatible endpoint |
