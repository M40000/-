#!/usr/bin/env python3
"""WordPress page builder CLI powered by Claude."""

import os
import sys
from dotenv import load_dotenv
import anthropic
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

load_dotenv()

console = Console()

SYSTEM_PROMPT = """You are an expert WordPress web developer and content strategist.
Your role is to help users create complete, production-ready WordPress pages.

You can help with:
- Page content and copy (headlines, body text, CTAs)
- HTML/CSS for custom page layouts
- WordPress Gutenberg blocks markup
- SEO-optimized content structure
- Page builder code (Elementor, Divi, etc.)
- WooCommerce product pages
- Landing pages and sales copy

When generating code, always use proper WordPress conventions.
When writing content, keep it SEO-friendly and conversion-focused.
Respond in the same language the user writes in (Hebrew or English)."""

COMMANDS = {
    "/help": "Show available commands",
    "/clear": "Clear the conversation history",
    "/exit": "Exit the program",
    "/new": "Start a new conversation",
}


def show_welcome():
    console.print(
        Panel(
            "[bold blue]WordPress Page Builder[/bold blue]\n"
            "[dim]Powered by Claude AI[/dim]\n\n"
            "Type your request to start building WordPress pages.\n"
            "Type [bold]/help[/bold] for available commands.",
            title="[bold]Welcome[/bold]",
            border_style="blue",
        )
    )


def show_help():
    console.print("\n[bold]Available commands:[/bold]")
    for cmd, desc in COMMANDS.items():
        console.print(f"  [cyan]{cmd}[/cyan] — {desc}")
    console.print()


def stream_response(client: anthropic.Anthropic, messages: list) -> str:
    """Stream a response from Claude and return the full text."""
    full_response = ""
    console.print("\n[bold blue]Claude:[/bold blue] ", end="")

    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        thinking={"type": "adaptive"},
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            console.print(text, end="", markup=False)
            full_response += text

    console.print("\n")
    return full_response


def run_chat():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        console.print(
            "[red]Error:[/red] ANTHROPIC_API_KEY not set.\n"
            "Copy [cyan].env.example[/cyan] to [cyan].env[/cyan] and add your API key."
        )
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    messages: list = []

    show_welcome()

    while True:
        try:
            user_input = Prompt.ask("\n[bold green]You[/bold green]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye![/dim]")
            break

        if not user_input:
            continue

        if user_input.lower() in ("/exit", "/quit", "exit", "quit"):
            console.print("[dim]Goodbye![/dim]")
            break

        if user_input.lower() == "/help":
            show_help()
            continue

        if user_input.lower() in ("/clear", "/new"):
            messages = []
            console.print("[dim]Conversation cleared.[/dim]")
            continue

        messages.append({"role": "user", "content": user_input})

        try:
            response_text = stream_response(client, messages)
            messages.append({"role": "assistant", "content": response_text})
        except anthropic.AuthenticationError:
            console.print("[red]Authentication failed.[/red] Check your API key.")
            break
        except anthropic.RateLimitError:
            console.print("[yellow]Rate limited.[/yellow] Please wait and try again.")
        except anthropic.APIError as e:
            console.print(f"[red]API error:[/red] {e}")


if __name__ == "__main__":
    run_chat()
