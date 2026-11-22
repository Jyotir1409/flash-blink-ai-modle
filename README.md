# Flash Blink AI Open core risk computer opreater cmd installing process

An open-core, terminal-based AI assistant scaffold for coding help and **user-approved** computer actions.

> **Safety:** Computer control is opt-in (`--enable-computer`) and every action asks for confirmation. The assistant does not run shell commands, execute generated code, or control the computer autonomously. Review the target window before approving clicks or typing.

## What works

- Terminal chat with an OpenAI-compatible chat-completions API.
- Optional computer actions: take a screenshot, click a screen coordinate, type user-provided text, press a small set of approved hotkeys, or open a URL.
- A 30-day local trial indicator, followed by a displayed price of **$359 USD per month**.
- Open-source core; you can replace the model endpoint or extend the tool adapter.

This initial repository is a small, runnable starter—not a complete hosted SaaS product. It does not generate images or videos, process payments, or provide a secure subscription system. The trial is tracked locally and can be reset by editing/deleting its state file; real subscriptions must be enforced by a trusted server and connected to a payment provider.

## Install

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e '.[computer]'
```

Set an OpenAI-compatible API key and, optionally, a model/base URL:

```bash
export OPENAI_API_KEY="your-key"
export FLASHBLINK_MODEL="gpt-4o-mini"
# Optional, defaults to https://api.openai.com/v1
export OPENAI_BASE_URL="https://api.openai.com/v1"
flashblink
```

Without an API key, the CLI still starts and provides setup instructions, but cannot give AI-generated answers. API usage may incur separate charges from your model provider.

## Computer actions

Install the optional dependency, then opt in explicitly:

```bash
pip install -e '.[computer]'
flashblink --enable-computer
```

In chat, enter `/computer help` for commands. Examples:

```text
/computer screenshot
/computer click 500 300
/computer type Hello from Flash Blink
/computer hotkey ctrl l
/computer open https://example.com
```

Each action requires you to type `y` before it runs. The computer commands are entered directly by you; model output is never interpreted as an action. Use this only on a computer and in applications you are authorized to control. Avoid typing passwords, payment details, or other secrets into the chat or command history.

## Plan and trial

The CLI starts a 30-day trial on first launch, then displays the proposed **$359/month** plan. This is informational local state only—it does not charge users or securely enforce access. Before offering paid access, implement server-side account/subscription checks, a real checkout flow, cancellation/refund handling, and clear billing disclosures. Never use this local timer as a payment or entitlement security boundary.

## Development

```bash
python -m unittest discover -s tests
```

## Open-core

The core CLI is MIT-licensed. Hosted model access, infrastructure, and any future commercial services can be offered separately; disclose their costs and data handling clearly.
