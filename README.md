# CERBERUS v3.3
> **The Ultimate Encryption Multitool**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![Security](https://img.shields.io/badge/Security-AES--GCM%20%2B%20RSA--OAEP-red?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-success?style=for-the-badge)

Cerberus es una herramienta diseñada para proteger tu información con estándares militares. Ahora con interfaz interactiva y herramientas avanzadas.

## 🔥 Características Principales

*   **🔒 Cifrado Híbrido**: AES-256-GCM + RSA-4096 para máxima seguridad.
*   **⚡ Soporte de Directorios**: Cifra/Descifra carpetas completas recursivamente.
*   **🖼️ Esteganografía**: Oculta tus archivos encriptados dentro de imágenes PNG.
*   **🗑️ Shredder**: Destrucción de archivos nivel DoD 5220.22-M.

## 🚀 Instalación

```bash
# Instalar dependencias
pip install -r requirements.txt
```

## 🎮 Uso

### Modo Interactivo (Recomendado)
Simplemente ejecuta el script para lanzar el **Menú Multitool**:
```bash
python cerberus.py
```

### Modo CLI (Rápido)
```bash
# Cifrar carpeta
python cerberus.py encrypt -i ./datos -k keys/public/user_public.pem

# Borrado seguro
python cerberus.py wipe -f secreto.txt --passes 3
```

---
> [!WARNING]
> El uso de herramientas de cifrado y borrado seguro es responsabilidad del usuario. El autor no se hace responsable por pérdida de datos.

<div align="center">

**Created with 💀 by [Shelaxh](https://github.com/Shelaxh)**

</div>
