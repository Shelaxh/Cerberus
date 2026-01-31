from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich.text import Text
from rich.style import Style
from rich.table import Table
import random
import time
import shutil
import subprocess

console = Console()

BLOOD_RED = "#8a0303"
BRIGHT_RED = "#ff0000"
DEEP_CRIMSON = "#4a0000"
DARK_GREY = "#121212"
TEXT_WHITE = "#e0e0e0"

def clear_screen():
    # Use console.clear() for rich, and subprocess for raw terminal cleanliness
    console.clear()
    if os.name == 'nt':
        subprocess.call('cls', shell=True)
    else:
        subprocess.call('clear', shell=True)

import os

def print_banner():
    # Limpia la pantalla
    clear_screen()
    
    logo_text = """
 ██████╗███████╗██████╗ ██████╗ ███████╗██████╗ ██╗   ██╗███████╗
██╔════╝██╔════╝██╔══██╗██╔══██╗██╔════╝██╔══██╗██║   ██║██╔════╝
██║     █████╗  ██████╔╝██████╔╝█████╗  ██████╔╝██║   ██║███████╗
██║     ██╔══╝  ██╔══██╗██╔══██╗██╔══╝  ██╔══██╗██║   ██║╚════██║
╚██████╗███████╗██║  ██║██████╔╝███████╗██║  ██║╚██████╔╝███████║
 ╚═════╝╚══════╝╚═╝  ╚═╝╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
    """
    
    styled_logo = Text(logo_text, style=f"bold {BRIGHT_RED}")
    
    subtitle = Text("Version: v3.3", justify="center", style=f"bold {BLOOD_RED}")
    
    header = Panel(
        Align.center(
            Text.assemble(
                styled_logo,
                "\n",
                subtitle
            )
        ),
        border_style=BLOOD_RED,
        padding=(1, 2),
        title="[bold white]C E R B E R U S[/bold white]",
        subtitle="[bold red]By: Shelaxh[/bold red]"
    )
    
    console.print(header)
    console.print(Align.center(Text("⚠ AUTHORIZED PERSONNEL ONLY ⚠", style="bold red blink")))
    print("\n")

def simulated_loading(task_name="PROCESSING"):
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    
    with Progress(
        SpinnerColumn(style=BRIGHT_RED),
        TextColumn(f"[{BLOOD_RED}]{task_name}...", justify="left"),
        BarColumn(bar_width=None, complete_style=BRIGHT_RED, finished_style="green"),
        console=console,
        transient=True
    ) as progress:
        task = progress.add_task("waiting", total=100)
        while not progress.finished:
            progress.update(task, advance=random.randint(2, 8))
            time.sleep(0.04)

def print_section_header(title):
    console.print(f"\n[{BRIGHT_RED}]»»[/{BRIGHT_RED}] [bold white]{title}[/bold white] [{BRIGHT_RED}]««[/{BRIGHT_RED}]\n")
