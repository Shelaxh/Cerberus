import sys
from rich.console import Console
from rich.prompt import Prompt, IntPrompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from core.banner import print_banner, simulated_loading, BLOOD_RED, BRIGHT_RED
from core.key_manager import KeyManager
from core.utils import secure_wipe, get_all_files, secure_shred
from core.stego import hide_data_in_image, extract_data_from_image

console = Console()

class CerberusMenu:
    def __init__(self, ctx):
        self.ctx = ctx
        self.km = KeyManager()

    def show_main_menu(self):
        while True:
            print_banner()
            
            table = Table(box=box.SIMPLE, show_header=False, expand=True, border_style=BLOOD_RED)
            table.add_column("Option", style=f"bold {BRIGHT_RED}", width=4)
            table.add_column("Description", style="white")
            
            options = [
                ("1", "🔒 Encrypt File/Directory"),
                ("2", "🔓 Decrypt File/Directory"),
                ("3", "🗝️  Manage Keys"),
                ("4", "🛠️  Tools (Wipe, Hash, Stego)"),
                ("5", "❓ System Status"),
                ("0", "🚪 Exit")
            ]
            
            for key, desc in options:
                table.add_row(key, desc)
                
            console.print(table)
            console.print(f"\n[{BRIGHT_RED}]root@cerberus:~#[/{BRIGHT_RED}] ", end="")
            
            try:
                choice = IntPrompt.ask("", choices=[str(i) for i in range(6)], show_choices=False, show_default=False)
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
                # Llama al comando 'status' del CLI original
                from cerberus import status
                self.ctx.invoke(status)
                Prompt.ask("\nPress Enter to continue")

    def encrypt_menu(self):
        console.print(f"\n[{BRIGHT_RED}]>> ENCRYPT MODE <<[/{BRIGHT_RED}]")
        input_path = Prompt.ask("Input file/folder path") # Limpiar comillas si el usuario arruina el copy paste
        input_path = input_path.strip('"\'')
        
        # Listar llaves disponibles
        keys = list(self.km.public_dir.glob("*_public.pem"))
        if not keys:
            console.print("[red]No public keys found! Generate one first.[/red]")
            input("Enter to continue...")
            return

        console.print("[cyan]Available Public Keys:[/cyan]")
        for i, k in enumerate(keys):
            console.print(f"{i+1}. {k.name}")
            
        key_idx = IntPrompt.ask("Select Key", choices=[str(i+1) for i in range(len(keys))])
        selected_key = str(keys[key_idx-1])
        
        # Llamar al comando encrypt CLI
        from cerberus import encrypt
        simulated_loading("INITIALIZING ENCRYPTION ENGINE")
        try:
            self.ctx.invoke(encrypt, input=input_path, key=selected_key)
        except SystemExit:
            pass # Click lanza SystemExit al terminar
        Prompt.ask("\nPress Enter to continue")

    def decrypt_menu(self):
        console.print(f"\n[{BRIGHT_RED}]>> DECRYPT MODE <<[/{BRIGHT_RED}]")
        input_path = Prompt.ask("Input file path (encrypted)").strip('"\'')
        
        keys = list(self.km.private_dir.glob("*_private.pem"))
        if not keys:
            console.print("[red]No private keys found![/red]")
            return

        console.print("[cyan]Available Private Keys:[/cyan]")
        for i, k in enumerate(keys):
            console.print(f"{i+1}. {k.name}")
            
        key_idx = IntPrompt.ask("Select Key", choices=[str(i+1) for i in range(len(keys))])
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
        console.print(f"\n[{BRIGHT_RED}]>> KEY MANAGEMENT <<[/{BRIGHT_RED}]")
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
        console.print(f"\n[{BRIGHT_RED}]>> TOOLS <<[/{BRIGHT_RED}]")
        console.print("1. Wipe File (Basic)")
        console.print("2. Shred File (DoD Secure)")
        console.print("3. Calculate Hash")
        console.print("4. Steganography (Hide .cerb in .png)")
        console.print("5. Extract from Image")
        console.print("0. Back")
        
        choice = IntPrompt.ask("Select", choices=["0", "1", "2", "3", "4", "5"])
        
        if choice == 1:
            from cerberus import wipe
            f = Prompt.ask("File to wipe").strip('"\'')
            if Prompt.ask("Are you sure?", choices=["y", "n"]) == "y":
                passes = IntPrompt.ask("Passes", default=3)
                simulated_loading("WIPING")
                try:
                    self.ctx.invoke(wipe, file=f, passes=passes)
                except SystemExit:
                    pass
        elif choice == 2:
            f = Prompt.ask("File to SHRED").strip('"\'')
            if Prompt.ask("[bold red]DESTROY FILE FOREVER?[/bold red]", choices=["y", "n"]) == "y":
                simulated_loading("SHREDDING (DoD 5220.22-M)")
                if secure_shred(f):
                    console.print(f"[green]File {f} shredded into oblivion.[/green]")
                else:
                    console.print("[red]Shred failed.[/red]")
        elif choice == 3:
            from cerberus import hash
            f = Prompt.ask("File").strip('"\'')
            try:
                self.ctx.invoke(hash, file=f)
            except SystemExit:
                pass
        elif choice == 4:
            img = Prompt.ask("Source Image (.png)").strip('"\'')
            data = Prompt.ask("File to hide").strip('"\'')
            simulated_loading("INJECTING PAYLOAD")
            try:
                out = hide_data_in_image(img, data)
                console.print(f"[green]Payload hidden in {out}[/green]")
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
        elif choice == 5:
            img = Prompt.ask("Stego Image (.png)").strip('"\'')
            out = Prompt.ask("Output file name")
            simulated_loading("EXTRACTING PAYLOAD")
            try:
                extract_data_from_image(img, out)
                console.print(f"[green]Extracted to {out}[/green]")
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
        
        if choice != 0:
            Prompt.ask("\nPress Enter to continue")
