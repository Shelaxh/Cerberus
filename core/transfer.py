import os
import socket
import threading
import http.server
import socketserver
import qrcode
from rich.console import Console

console = Console()

class LocalWebPortal:
    def __init__(self, port=8080):
        self.port = port
        self.httpd = None

    def get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"

    def start_server(self, file_path):
        directory = os.path.dirname(os.path.abspath(file_path))
        filename = os.path.basename(file_path)
        
        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=directory, **kwargs)
            
            def log_message(self, format, *args):
                pass # No logs para mantener limpia la terminal

        try:
            socketserver.TCPServer.allow_reuse_address = True
            self.httpd = socketserver.TCPServer(("", self.port), Handler)
            local_ip = self.get_local_ip()
            url = f"http://{local_ip}:{self.port}/{filename}"
            
            # QR Code
            qr = qrcode.QRCode()
            qr.add_data(url)
            qr.make(fit=True)
            
            console.print(f"\n[bold green]🌐 PORTERO ACTIVO AT:[/bold green] [bold underline blue]{url}[/bold underline blue]")
            console.print("[yellow]Escanea este QR para descargar:[/yellow]")
            qr.print_ascii(invert=True)
            console.print("\n[bold red]Presiona Ctrl+C para detener el servidor...[/bold red]")

            # Non-blocking loop
            self.httpd.timeout = 1
            while True:
                try:
                    self.httpd.handle_request()
                except KeyboardInterrupt:
                    raise
            
        except OSError:
            console.print(f"[red]El puerto {self.port} está ocupado o ha ocurrido un error de red.[/red]")
        except KeyboardInterrupt:
            self.stop_server()

    def stop_server(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            console.print("\n[bold red]Portal compartido cerrado correctamente.[/bold red]")