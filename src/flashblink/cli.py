"""Terminal entry point for Flash Blink AI."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from .plan import TRIAL_DAYS, plan_status

SYSTEM_PROMPT = (
    "You are Flash Blink AI, a helpful coding assistant. Help explain and write code. "
    "You cannot operate the user's computer: never claim to have clicked, typed, "
    "opened, or changed anything. Only the user can enter explicit /computer commands."
)


def ask_model(messages: list[dict[str, str]]) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return (
            "AI is not configured. Set OPENAI_API_KEY and optionally "
            "FLASHBLINK_MODEL / OPENAI_BASE_URL, then restart."
        )

    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("FLASHBLINK_MODEL", "gpt-4o-mini")
    body = json.dumps({"model": model, "messages": messages}).encode("utf-8")
    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data: dict[str, Any] = json.loads(response.read().decode("utf-8"))
        return str(data["choices"][0]["message"]["content"])
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as exc:
        return f"Model request failed: {exc}"


def _computer_command(command: str) -> bool:
    """Run one explicitly entered, allowlisted, confirmation-gated action."""
    parts = command.strip().split()
    if not parts or parts[0] == "help":
        print(
            "Computer commands (each asks for confirmation):\n"
            "  /computer screenshot [file.png]\n"
            "  /computer click X Y\n"
            "  /computer type TEXT...\n"
            "  /computer hotkey KEY [KEY ...]  (e.g. ctrl l)\n"
            "  /computer open https://example.com\n"
            "No shell commands or model-generated actions are supported."
        )
        return True

    action = parts[0].lower()
    try:
        if action == "screenshot" and len(parts) <= 2:
            description = f"capture the screen{' to ' + parts[1] if len(parts) == 2 else ''}"
            payload = ("screenshot", parts[1] if len(parts) == 2 else "flashblink-screenshot.png")
        elif action == "click" and len(parts) == 3:
            x, y = int(parts[1]), int(parts[2])
            if x < 0 or y < 0:
                raise ValueError("Coordinates must be non-negative.")
            description, payload = f"click screen coordinate ({x}, {y})", ("click", x, y)
        elif action == "type" and len(parts) >= 2:
            text = command.strip()[len("type"):].lstrip()
            description, payload = f"type {text!r}", ("type", text)
        elif action == "hotkey" and 1 < len(parts) <= 4:
            keys = [key.lower() for key in parts[1:]]
            if any(not key.isalnum() or len(key) > 20 for key in keys):
                raise ValueError("Hotkey names must be simple key names.")
            description, payload = f"press hotkey {'+'.join(keys)}", ("hotkey", keys)
        elif action == "open" and len(parts) == 2 and parts[1].startswith(("https://", "http://")):
            description, payload = f"open URL {parts[1]}", ("open", parts[1])
        else:
            print("Invalid command. Enter /computer help for the supported commands.")
            return True
    except ValueError as exc:
        print(f"Invalid argument: {exc}")
        return True

    if input(f"Approve: {description}? [y/N] ").strip().lower() != "y":
        print("Cancelled.")
        return True

    try:
        import pyautogui
    except ImportError:
        print("Computer support is not installed. Run: pip install -e '.[computer]'")
        return True

    try:
        if payload[0] == "screenshot":
            image = pyautogui.screenshot()
            image.save(payload[1])
            print(f"Screenshot saved to {payload[1]}")
        elif payload[0] == "click":
            pyautogui.click(payload[1], payload[2])
        elif payload[0] == "type":
            pyautogui.write(payload[1], interval=0.02)
        elif payload[0] == "hotkey":
            pyautogui.hotkey(*payload[1])
        elif payload[0] == "open":
            import webbrowser
            webbrowser.open(payload[1])
    except Exception as exc:  # GUI backends vary by platform; report the failure.
        print(f"Computer action failed: {exc}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Flash Blink AI terminal assistant")
    parser.add_argument(
        "--enable-computer",
        action="store_true",
        help="opt in to confirmation-gated, allowlisted computer actions",
    )
    args = parser.parse_args()

    status = plan_status()
    print(f"Flash Blink AI — {status['message']}")
    print("Type /help for commands or /quit to exit. Your chat is not saved by this CLI.")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_text = input("\nYou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if not user_text:
            continue
        if user_text.lower() in {"/quit", "/exit"}:
            print("Goodbye.")
            break
        if user_text == "/help":
            print("Enter a coding question. /plan shows trial status. /quit exits.")
            if args.enable_computer:
                print("Computer actions are enabled; enter /computer help for the allowlist.")
            else:
                print("To enable computer actions, restart with --enable-computer.")
            continue
        if user_text == "/plan":
            print(plan_status()["message"])
            continue
        if user_text.startswith("/computer"):
            if not args.enable_computer:
                print("Computer actions are off. Restart with --enable-computer to opt in.")
            else:
                _computer_command(user_text[len("/computer"):])
            continue

        messages.append({"role": "user", "content": user_text})
        answer = ask_model(messages)
        print(f"\nFlash Blink> {answer}")
        messages.append({"role": "assistant", "content": answer})
        # Keep context bounded for long terminal sessions.
        if len(messages) > 21:
            messages = [messages[0], *messages[-20:]]


if __name__ == "__main__":
    main()
