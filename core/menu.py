import sys
import os
from rich.console import Console
from rich.prompt import Prompt, IntPrompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from rich.layout import Layout
from rich.align import Align
from rich.text import Text
from core.banner import print_banner, simulated_loading, BLOOD_RED, BRIGHT_RED, print_section_header
from core.key_manager import KeyManager
from core.transfer import LocalWebPortal

console = Console()

class CerberusMenu:
    def __init__(self, ctx):
        self.ctx = ctx
        self.km = KeyManager()

    def show_main_menu(self):
        while True:
            print_banner()
            
            dashboard = Table.grid(expand=True, padding=(0, 2))
            dashboard.add_column("Left", ratio=1)
            dashboard.add_column("Right", ratio=1)
            
            # --- Columna izquierda: CRYPTO & SECURITY ---
            crypto_table = Table(box=box.SIMPLE, show_header=False, expand=True, border_style=BLOOD_RED)
            crypto_table.add_row("[bold white]1.[/bold white]", "[cyan]Encrypt Data[/cyan]")
            crypto_table.add_row("[bold white]2.[/bold white]", "[cyan]Decrypt Data[/cyan]")
            crypto_table.add_row("[bold white]3.[/bold white]", "[cyan]Key Management[/cyan]")
            
            security_table = Table(box=box.SIMPLE, show_header=False, expand=True, border_style=BLOOD_RED)
            security_table.add_row("[bold white]4.[/bold white]", "[red]Tools (Wipe/Hash)[/red]")
            security_table.add_row("[bold white]5.[/bold white]", "[green]Exfiltration (Local)[/green]")
            
            left_grid = Table.grid()
            left_grid.add_row(Panel(crypto_table, title="[bold white]CRYPTOGRAPHY[/bold white]", border_style=BLOOD_RED))
            left_grid.add_row(Panel(security_table, title="[bold white]OPERATIONS[/bold white]", border_style=BLOOD_RED))
            
            left_panel = Panel(
                Align.center(left_grid),
                border_style=BLOOD_RED,
                title="[bold red]MODULES[/bold red]"
            )

            # --- Columna derecha: SYSTEM STATUS ---
            user = os.getlogin()
            cwd = os.getcwd()
            
            status_text = Text()
            status_text.append(f"USER: {user}\n", style="bold green")
            status_text.append(f"PATH: {cwd}\n", style="dim white")
            status_text.append(f"KEYS: {len(list(self.km.public_dir.glob('*')))}\n", style="yellow")
            status_text.append(f"\n[SYSTEM ONLINE]", style="bold green blink")
            
            right_panel = Panel(
                Align.center(status_text, vertical="middle"),
                border_style=BLOOD_RED,
                title="[bold red]SYSTEM STATUS[/bold red]",
                height=12 
            )
            
            # Dashboard
            dashboard.add_row(left_panel, right_panel)
            console.print(dashboard)
            
            console.print(Align.center("[dim]Press [0] to Exit | Select Option [1-5][/dim]"))
            console.print(f"\n[{BRIGHT_RED}]root@cerberus:~#[/{BRIGHT_RED}] ", end="")
            
            try:
                choice = IntPrompt.ask("", choices=[str(i) for i in range(7)], show_choices=False, show_default=False)
            except KeyboardInterrupt:
                sys.exit(0)
                
            if choice == 0:
                sys.exit(0)
            elif choice == 1:
                self.encrypt_menu()
            elif choice == 2:
                self.decrypt_menu()
            elif choice == 3:
                self.keys_menu()
            elif choice == 4:
                self.tools_menu()
            elif choice == 5:
                self.run_portal()
            elif choice == 6:
                pass

    def run_portal(self):
        print_section_header("LOCAL EXFILTRATION PORTAL")
        file_path = Prompt.ask("File to share").strip('"\'')
        if not os.path.exists(file_path):
            console.print("[red]File not found.[/red]")
            Prompt.ask("Enter to return")
            return
        
        portal = LocalWebPortal()
        portal.start_server(file_path)
        
    def encrypt_menu(self):
        print_section_header("ENCRYPTION ENGINE")
        input_path = Prompt.ask("Input file/folder path").strip('"\'')
        
        keys = list(self.km.public_dir.glob("*_public.pem"))
        if not keys:
            console.print("[red]No public keys found! Generate one first.[/red]")
            Prompt.ask("Enter to return")
            return

        # Simple list for keys
        console.print("[cyan]Select Recipient Key:[/cyan]")
        for i, k in enumerate(keys):
            console.print(f"{i+1}. {k.name}")
            
        key_idx = IntPrompt.ask("Select", choices=[str(i+1) for i in range(len(keys))])
        selected_key = str(keys[key_idx-1])
        
        from cerberus import encrypt
        simulated_loading("ENCRYPTING")
        try:
            self.ctx.invoke(encrypt, input=input_path, key=selected_key)
        except SystemExit:
            pass
        Prompt.ask("\nPress Enter to continue")

    def decrypt_menu(self):
        print_section_header("DECRYPTION ENGINE")
        input_path = Prompt.ask("Input file path (encrypted)").strip('"\'')
        
        keys = list(self.km.private_dir.glob("*_private.pem"))
        if not keys:
            console.print("[red]No private keys found![/red]")
            return

        console.print("[cyan]Select Private Key:[/cyan]")
        for i, k in enumerate(keys):
            console.print(f"{i+1}. {k.name}")
            
        key_idx = IntPrompt.ask("Select", choices=[str(i+1) for i in range(len(keys))])
        selected_key = str(keys[key_idx-1])
        
        password = Prompt.ask("Key Password", password=True)
        
        from cerberus import decrypt
        simulated_loading("DECRYPTING")
        try:
            self.ctx.invoke(decrypt, input=input_path, key=selected_key, password=password)
        except SystemExit:
            pass
        Prompt.ask("\nPress Enter to continue")

    def keys_menu(self):
        print_section_header("KEY MANAGEMENT")
        console.print("1. Generate New Keypair")
        console.print("2. List Keys")
        console.print("0. Back")
        
        choice = IntPrompt.ask("Select", choices=["0", "1", "2"])
        
        if choice == 1:
            from cerberus import generate_keys
            name = Prompt.ask("Key Name")
            password = Prompt.ask("Password", password=True)
            confirm = Prompt.ask("Confirm Password", password=True)
            
            if password != confirm:
                console.print("[red]Passwords do not match![/red]")
            else:
                simulated_loading("GENERATING RSA-4096")
                try:
                    self.ctx.invoke(generate_keys, name=name, size=4096, password=password)
                except SystemExit:
                    pass
        elif choice == 2:
            console.print(Panel("\n".join([f"[green]{k.name}[/green]" for k in self.km.public_dir.glob("*")]), title="Public Keys"))
            console.print(Panel("\n".join([f"[red]{k.name}[/red]" for k in self.km.private_dir.glob("*")]), title="Private Keys"))
        
        if choice != 0:
            Prompt.ask("\nPress Enter to continue")

    def tools_menu(self):
        print_section_header("SECURITY TOOLS")
        console.print("1. Wipe File (Basic)")
        console.print("2. Shred File (DoD Secure)")
        console.print("3. Calculate Hash")
        console.print("4. Steganography")
        console.print("0. Back")
        
        choice = IntPrompt.ask("Select", choices=["0", "1", "2", "3", "4"])
        
        if choice == 1:
            from cerberus import wipe
            f = Prompt.ask("File").strip('"\'')
            simulated_loading("WIPING")
            try:
                self.ctx.invoke(wipe, file=f, passes=1)
            except SystemExit:
                pass
        elif choice == 2:
            f = Prompt.ask("File").strip('"\'')
            if Prompt.ask("[bold red]DESTROY?[/bold red]", choices=["y", "n"]) == "y":
                simulated_loading("SHREDDING")
                if secure_shred(f):
                    console.print(f"[green]Shredded {f}[/green]")
        elif choice == 3:
            from cerberus import hash
            f = Prompt.ask("File").strip('"\'')
            try:
                self.ctx.invoke(hash, file=f)
            except SystemExit:
                pass
        elif choice == 4:
            self.stego_menu()
            
        if choice != 0:
            Prompt.ask("\nPress Enter to continue")

    def stego_menu(self):
        console.print("1. Hide Data")
        console.print("2. Extract Data")
        c = IntPrompt.ask("Select", choices=["1", "2"])
        if c == 1:
            img = Prompt.ask("Source PNG").strip('"\'')
            data = Prompt.ask("File to hide").strip('"\'')
            simulated_loading("INJECTING")
            try:
                out = hide_data_in_image(img, data)
                console.print(f"[green]Saved to {out}[/green]")
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
        elif c == 2:
            img = Prompt.ask("Stego PNG").strip('"\'')
            out = Prompt.ask("Output file")
            simulated_loading("EXTRACTING")
            try:
                extract_data_from_image(img, out)
                console.print(f"[green]Extracted to {out}[/green]")
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")