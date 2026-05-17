#!/usr/bin/env python3
"""ASCII Art Studio — interactive terminal art generator."""

import sys
import pyfiglet
from rich.console import Console
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text
from rich.prompt import Prompt
from rich.table import Table
from rich import box
import pyperclip

console = Console()

FONTS = [
    ("big",        "Big"),
    ("slant",      "Slant"),
    ("banner3",    "Banner"),
    ("block",      "Block"),
    ("bubble",     "Bubble"),
    ("digital",    "Digital"),
    ("isometric1", "Isometric"),
    ("larry3d",    "Larry 3D"),
    ("shadow",     "Shadow"),
    ("starwars",   "Star Wars"),
]

GRADIENTS = {
    "1": ("Sunset",    ["#FF6B6B", "#FFA500", "#FFD700"]),
    "2": ("Ocean",     ["#00CED1", "#1E90FF", "#8A2BE2"]),
    "3": ("Forest",    ["#00FF7F", "#32CD32", "#006400"]),
    "4": ("Candy",     ["#FF69B4", "#FF1493", "#C71585"]),
    "5": ("Neon",      ["#39FF14", "#00FFFF", "#FF00FF"]),
    "6": ("Monochrome",["#FFFFFF", "#CCCCCC", "#999999"]),
}


def apply_gradient(text: str, colors: list[str]) -> Text:
    """Color each line of text with a gradient across the given colors."""
    lines = text.split("\n")
    result = Text()
    n = len(colors)
    for i, line in enumerate(lines):
        t = i / max(len(lines) - 1, 1)
        # Interpolate between two adjacent colors
        seg = t * (n - 1)
        lo = int(seg)
        hi = min(lo + 1, n - 1)
        frac = seg - lo
        color = _lerp_hex(colors[lo], colors[hi], frac)
        result.append(line + "\n", style=f"bold {color}")
    return result


def _lerp_hex(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02X}{g:02X}{b:02X}"


def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def pick_font(text: str) -> str:
    console.print("\n[bold cyan]Choose a font:[/bold cyan]\n")
    previews = []
    for i, (font_id, label) in enumerate(FONTS, 1):
        try:
            sample = pyfiglet.figlet_format(text[:8] or "Hi", font=font_id)
            # Truncate tall previews
            lines = sample.split("\n")[:6]
            preview = "\n".join(lines)
        except Exception:
            preview = text
        previews.append(Panel(f"[dim]{preview}[/dim]", title=f"[bold]{i}. {label}[/bold]", border_style="dim"))

    # Print in rows of 3
    for row_start in range(0, len(previews), 3):
        console.print(Columns(previews[row_start:row_start + 3], equal=True))

    choice = Prompt.ask(
        "\n[bold]Font number[/bold]",
        choices=[str(i) for i in range(1, len(FONTS) + 1)],
        default="1",
    )
    return FONTS[int(choice) - 1][0]


def pick_gradient() -> list[str]:
    console.print("\n[bold cyan]Choose a color gradient:[/bold cyan]\n")
    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column("Key", style="bold yellow")
    table.add_column("Name")
    table.add_column("Preview")

    for key, (name, colors) in GRADIENTS.items():
        swatch = Text()
        for i, c in enumerate(colors):
            swatch.append("████", style=c)
        table.add_row(key, name, swatch)

    console.print(table)
    choice = Prompt.ask(
        "[bold]Gradient number[/bold]",
        choices=list(GRADIENTS.keys()),
        default="1",
    )
    return GRADIENTS[choice][1]


def render(text: str, font: str, colors: list[str]) -> str:
    art = pyfiglet.figlet_format(text, font=font)
    return art


def main():
    console.print(Panel.fit(
        "[bold magenta]  ASCII ART STUDIO  [/bold magenta]\n"
        "[dim]Turn any text into colorful terminal art[/dim]",
        border_style="magenta",
    ))

    while True:
        console.print()
        raw = Prompt.ask("[bold green]Enter text[/bold green] [dim](or 'q' to quit)[/dim]")
        if raw.strip().lower() in ("q", "quit", "exit"):
            console.print("[dim]Bye![/dim]")
            break
        if not raw.strip():
            continue

        font = pick_font(raw)
        colors = pick_gradient()

        art = render(raw, font, colors)
        colored = apply_gradient(art, colors)

        console.print()
        console.print(Panel(colored, border_style="bright_black", padding=(0, 1)))

        action = Prompt.ask(
            "\n[bold]What next?[/bold]  [dim]c=copy  s=save  n=new  q=quit[/dim]",
            default="n",
        )

        if action == "c":
            try:
                pyperclip.copy(art)
                console.print("[green]Copied to clipboard![/green]")
            except Exception:
                console.print("[yellow]Clipboard unavailable — try saving instead.[/yellow]")

        elif action == "s":
            fname = Prompt.ask("[bold]Filename[/bold]", default="art.txt")
            if not fname.endswith(".txt"):
                fname += ".txt"
            with open(fname, "w") as f:
                f.write(art)
            console.print(f"[green]Saved to [bold]{fname}[/bold][/green]")

        elif action == "q":
            console.print("[dim]Bye![/dim]")
            break
        # else: loop again


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[dim]Interrupted.[/dim]")
        sys.exit(0)
