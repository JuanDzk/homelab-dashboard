"""
Homelab Dashboard — Cliente SSH
Ejecuta comandos en el servidor remoto y retorna el output.
"""

import paramiko
import os
from dotenv import load_dotenv
load_dotenv()

SSH_HOST     = os.getenv("SSH_HOST", "")
SSH_PORT     = int(os.getenv("SSH_PORT", "22"))
SSH_USER     = os.getenv("SSH_USER", "")
SSH_PASSWORD = os.getenv("SSH_PASSWORD", "")


def run_command(command: str) -> str:
    """Ejecuta un comando en el servidor remoto y retorna el stdout."""
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            SSH_HOST,
            port=SSH_PORT,
            username=SSH_USER,
            password=SSH_PASSWORD,
            timeout=5,
        )
        _, stdout, _ = client.exec_command(command)
        return stdout.read().decode().strip()
    finally:
        client.close()
