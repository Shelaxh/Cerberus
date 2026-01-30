from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich.text import Text
from rich.style import Style
import random
import time
import shutil
import subprocess
console = Console()

# Paleta de colores "Bloody"
BLOOD_RED = "#8a0303"
BRIGHT_RED = "#ff0000"
DARK_GREY = "#1a1a1a"
TEXT_GREY = "#a0a0a0"

def clear_screen():
    console.clear()
    subprocess.call('cls', shell=True)

def print_banner():
    clear_screen()
    
    # Arte ASCII de Cerberus (Estilizado)
    cerberus_art = """
      /\\.  /\\.  /\\.
     /  \\/  \\/  \\
    |  / \\  / \\  |
    |  |  |  |  |
   /   |  |  |   \\
  | C  | E  | R  |
   \\ B | E  | R /
    \\  | U  | S /
     \\/ -- \\/
    """
    
    # Alternativa más agresiva
    logo_text = """
██████╗███████╗██████╗ ██████╗ ███████╗██████╗ ██╗   ██╗███████╗
██╔════╝██╔════╝██╔══██╗██╔══██╗██╔════╝██╔══██╗██║   ██║██╔════╝
██║     █████╗  ██████╔╝██████╔╝█████╗  ██████╔╝██║   ██║███████╗
██║     ██╔══╝  ██╔══██╗██╔══██╗██╔══╝  ██╔══██╗██║   ██║╚════██║
╚██████╗███████╗██║  ██║██████╔╝███████╗██║  ██║╚██████╔╝███████║
 ╚═════╝╚══════╝╚═╝  ╚═╝╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
    """
    
    styled_logo = Text(logo_text, style=f"bold {BRIGHT_RED}")
    
    subtitle = Text("Version: v2.1", justify="center", style=f"bold {BLOOD_RED}")
    
    panel = Panel(
        Align.center(
            Text.assemble(
                styled_logo,
                "\n",
                subtitle
            )
        ),
        border_style=BLOOD_RED,
        padding=(1, 2),
        title="[bold red]SYSTEM TERMINAL[/bold red]",
        subtitle="[dim white]By: Shelaxh[/dim white]"
    )
    
    console.print(panel)
    console.print(Align.center(Text("⚠ AUTHORIZED PERSONNEL ONLY ⚠", style="bold red blink")))
    print("\n")

def simulated_loading(task_name="INITIALIZING"):
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    
    with Progress(
        SpinnerColumn(style=BRIGHT_RED),
        TextColumn(f"[{BLOOD_RED}]{task_name}...", justify="left"),
        BarColumn(bar_width=None, complete_style=BRIGHT_RED, finished_style="green"),
        transient=True
    ) as progress:
        task = progress.add_task("waiting", total=100)
        while not progress.finished:
            progress.update(task, advance=random.randint(1, 5))
            time.sleep(0.02)
