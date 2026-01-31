import os
import sys
import json
import time
import click
from pathlib import Path
from typing import Optional, Callable
from core.config import setup_directories
from core.key_manager import KeyManager
from core.file_handler import CerberusFileHandler
from core.utils import secure_wipe, get_all_files

# ===== CÓDIGO DEL CIFRADOR =====
def calculate_hash(filepath: str, algorithm: str = 'sha256') -> str:
    """Calcula hash optimizado con buffer grande"""
    import hashlib
    hash_obj = hashlib.new(algorithm)
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):  # 64KB buffer
            hash_obj.update(chunk)
    return hash_obj.hexdigest()

from core.banner import print_banner
from core.menu import CerberusMenu

# ===== INTERFAZ CLI =====
def display_banner():
    """Wrapper para mantener compatibilidad"""
    print_banner()

@click.group(invoke_without_command=True)
@click.version_option("2.0.1", prog_name="Cerberus")
@click.pass_context
def cli(ctx):
    """Cerberus - Herramienta de cifrado CLI"""
    setup_directories()
    if ctx.invoked_subcommand is None:
        # Modo Multitool por defecto
        menu = CerberusMenu(ctx)
        menu.show_main_menu()
    else:
        setup_directories()

@cli.command()
@click.option('--name', prompt='Nombre para las llaves', help='Nombre identificador')
@click.option('--size', default=4096, type=click.IntRange(2048, 8192), help='Tamaño de llave RSA')
@click.option('--password', prompt=True, hide_input=True, confirmation_prompt=True, help='Contraseña para la llave privada')
def generate_keys(name, size, password):
    """Genera un par de llaves RSA"""
    display_banner()
    
    try:
        from rich.console import Console
        from rich.progress import Progress, SpinnerColumn, TextColumn
        
        console = Console()
        km = KeyManager()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
        ) as progress:
            task = progress.add_task("[cyan]Generando llaves RSA...", total=None)
            
            # Generación REAL sin delays artificiales
            private_key, public_key = km.generate_rsa_keypair(size, password)
            progress.update(task, advance=50)
            
            private_path = km.save_private_key(private_key, name, password)
            public_path = km.save_public_key(public_key, name)
            progress.update(task, completed=100)
        
        console.print(f"\n✅ [bold green]Llaves generadas:[/bold green]")
        console.print(f"   🔑 [yellow]Privada:[/yellow] {private_path}")
        console.print(f"   🔑 [yellow]Pública:[/yellow] {public_path}")
        console.print(f"   📊 [cyan]Tamaño:[/cyan] {size} bits")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")
        sys.exit(1)

@cli.command()
@click.option('--input', '-i', required=True, help='Archivo o carpeta a encriptar')
@click.option('--key', '-k', required=True, help='Archivo de llave pública')
@click.option('--output', '-o', help='Carpeta de salida (para directorios) o archivo')
@click.option('--chunk-size', default=4096, help='Tamaño de chunk en KB')
def encrypt(input, key, output, chunk_size):
    """Encripta un archivo o carpeta completa"""
    display_banner()
    chunk_size_bytes = chunk_size * 1024
    
    try:
        if not os.path.exists(input):
            click.echo(f"❌ No encontrado: {input}")
            sys.exit(1)
        
        km = KeyManager()
        public_key = km.load_public_key(key)
        handler = CerberusFileHandler(chunk_size_bytes)
        
        files_to_process = []
        if os.path.isdir(input):
            files_to_process = get_all_files(input)
            if not output:
                output = "encrypted"
            os.makedirs(output, exist_ok=True)
        else:
            files_to_process = [input]
            if not output:
                output = f"encrypted/{Path(input).stem}.cerb"
        
        from rich.console import Console
        from rich.progress import Progress, BarColumn, TextColumn
        
        console = Console()
        
        with Progress(
            BarColumn(bar_width=None),
            TextColumn("[progress.description]{task.description}"),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=console,
        ) as progress:
            for file_path in files_to_process:
                file_p = Path(file_path)
                file_size = file_p.stat().st_size
                
                if len(files_to_process) > 1:
                    actual_out = Path(output) / f"{file_p.name}.cerb"
                else:
                    actual_out = output
                
                task = progress.add_task(f"[green]Procesando {file_p.name}...", total=file_size)
                handler.encrypt_file(
                    file_path, str(actual_out), public_key,
                    progress_callback=lambda x: progress.update(task, advance=x)
                )
                progress.remove_task(task)
        
        console.print(f"\n✅ [bold green]Proceso completado:[/bold green]")
        console.print(f"   📁 [yellow]Archivos procesados:[/yellow] {len(files_to_process)}")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")
        sys.exit(1)

@cli.command()
@click.option('--input', '-i', required=True, help='Archivo encriptado')
@click.option('--key', '-k', required=True, help='Llave privada')
@click.option('--password', prompt=True, hide_input=True, help='Contraseña de la llave')
@click.option('--output', '-o', help='Archivo de salida')
def decrypt(input, key, password, output):
    """Desencripta un archivo"""
    display_banner()
    
    try:
        if not os.path.exists(input):
            click.echo(f"❌ Archivo no encontrado: {input}")
            sys.exit(1)
        
        km = KeyManager()
        private_key = km.load_private_key(key, password)
        
        with open(input, 'rb') as f:
            first_line = f.readline()
            metadata = json.loads(first_line.decode())
        
        if not output:
            original_name = metadata.get('original_name', Path(input).stem)
            output = f"decrypted/{original_name}"
        
        file_size = os.path.getsize(input)
        
        # Importar rich solo para este comando
        from rich.console import Console
        from rich.progress import Progress, BarColumn, TextColumn
        
        console = Console()
        
        with Progress(
            BarColumn(bar_width=None),
            TextColumn("[progress.description]{task.description}"),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TextColumn("•"),
            TextColumn("[progress.completed]{task.completed:,}/{task.total:,}"),
            console=console,
            refresh_per_second=10,
        ) as progress:
            task = progress.add_task(f"[green]Desencriptando {Path(input).name}...", total=file_size)
            
            chunk_size = metadata.get('chunk_size', 1024*1024)
            handler = CerberusFileHandler(chunk_size)
            handler.decrypt_file(
                input, output, private_key,
                progress_callback=lambda x: progress.update(task, advance=x)
            )
        
        console.print(f"\n✅ [bold green]Desencriptación completada:[/bold green]")
        console.print(f"   📁 [yellow]Salida:[/yellow] {output}")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")
        sys.exit(1)

@cli.command()
@click.option('--file', '-f', required=True, help='Archivo a eliminar de forma segura')
@click.option('--passes', '-p', default=3, help='Número de pases de sobreescritura')
def wipe(file, passes):
    """Elimina un archivo de forma segura"""
    display_banner()
    if click.confirm(f"¿Estás seguro de que quieres eliminar {file} de forma segura?"):
        if secure_wipe(file, passes):
            click.echo(f"✅ Archivo {file} eliminado con éxito ({passes} pases).")
        else:
            click.echo(f"❌ Error al intentar eliminar {file}.")

@cli.command()
@click.option('--file', '-f', required=True, help='Archivo para calcular hash')
@click.option('--algorithm', '-a', default='sha256', 
              type=click.Choice(['md5', 'sha1', 'sha256', 'sha512', 'sha3_256', 'sha3_512']),
              help='Algoritmo de hash')
def hash(file, algorithm):
    """Calcula el hash de un archivo"""
    display_banner()
    
    try:
        if not os.path.exists(file):
            click.echo(f"❌ Archivo no encontrado: {file}")
            sys.exit(1)
        
        # Sin imports pesados para este comando simple
        start_time = time.time()
        file_hash = calculate_hash(file, algorithm)
        elapsed = time.time() - start_time
        
        click.echo(f"\n🔢 Hash calculado:")
        click.echo(f"   📁 Archivo: {file}")
        click.echo(f"   ⚙️  Algoritmo: {algorithm.upper()}")
        click.echo(f"   🏷️  Hash: {file_hash}")
        click.echo(f"   ⏱️  Tiempo: {elapsed:.2f} segundos")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")
        sys.exit(1)

@cli.command()
def status():
    """Muestra el estado del sistema"""
    display_banner()
    
    from rich.console import Console
    from rich.table import Table
    
    console = Console()
    
    dirs = {
        'Llaves públicas': 'keys/public',
        'Llaves privadas': 'keys/private',
        'Encriptados': 'encrypted',
        'Desencriptados': 'decrypted'
    }
    
    table = Table(title="📁 Estado del Sistema")
    table.add_column("Directorio", style="cyan")
    table.add_column("Archivos", style="green")
    table.add_column("Tamaño", style="yellow")
    
    total_size = 0
    total_files = 0
    
    for name, path in dirs.items():
        if os.path.exists(path):
            files = list(Path(path).glob('*'))
            file_count = len([f for f in files if f.is_file()])
            size = sum(f.stat().st_size for f in files if f.is_file())
            
            total_files += file_count
            total_size += size
            
            table.add_row(
                name,
                str(file_count),
                f"{size / (1024*1024):.2f} MB" if size > 0 else "0 B"
            )
        else:
            table.add_row(name, "0", "No existe")
    
    console.print(table)
    console.print(f"\n📊 Total: {total_files} archivos, {total_size / (1024*1024):.2f} MB")

if __name__ == '__main__':
    cli()
