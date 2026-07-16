# Homelab Dashboard

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat&logo=fastapi&logoColor=white)
![WebSockets](https://img.shields.io/badge/WebSockets-tiempo%20real-4a9eff?style=flat)
![SSH](https://img.shields.io/badge/SSH-paramiko-yellow?style=flat)

Dashboard de monitoreo en tiempo real para servidores Linux. Muestra CPU, RAM, temperatura, discos y contenedores Docker — actualizado automáticamente cada 4 segundos vía WebSockets sin recargar la página.

La arquitectura es deliberadamente simple: el backend corre en la PC principal, se conecta al servidor por SSH, recolecta las métricas y las transmite al navegador. Sin agentes instalados en el servidor, sin dependencias extras.

---

## ¿Qué monitorea?

| Métrica | Detalle |
|---------|---------|
| CPU | Uso en % en tiempo real |
| RAM | Uso en % + GB usados / total |
| Temperatura | Sensor hwmon en °C |
| Almacenamiento | Disco sistema + disco de datos |
| Contenedores Docker | Estado de cada contenedor |
| Uptime | Tiempo encendido del servidor |

---

## Instalación

```bash
# 1. Clonar e instalar dependencias
git clone https://github.com/usuario/homelab-dashboard.git
cd homelab-dashboard
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. Configurar credenciales
cp .env.example .env
nano .env
```

---

## Configuración (.env)

```env
SSH_HOST=IP_DEL_SERVIDOR
SSH_PORT=22
SSH_USER=USUARIO_SSH
SSH_PASSWORD=CONTRASEÑA_SSH
REFRESH_INTERVAL=4
```

> El archivo `.env` nunca se sube a GitHub — está en `.gitignore`.

---

## Configuración del servidor (una sola vez)

Para listar contenedores Docker sin contraseña:

```bash
sudo visudo
# Agregar al final:
TU_USUARIO ALL=(ALL) NOPASSWD: /usr/bin/docker
```

---

## Ejecución

```bash
# Terminal 1 — Backend
source venv/bin/activate
python main.py

# Terminal 2 — Frontend
python3 -m http.server 5500
```

Abrí el navegador en **http://127.0.0.1:5500**

---

## Estructura

```
homelab-dashboard/
├── main.py          # FastAPI — REST + WebSocket
├── metrics.py       # Recolección de métricas via SSH
├── ssh_client.py    # Cliente SSH (paramiko)
├── index.html       # Frontend (vanilla JS)
├── requirements.txt
└── .env.example
```

---

## Decisiones de diseño

**Por qué SSH y no un agente instalado en el servidor**
Conectarse por SSH usa infraestructura existente sin agregar dependencias al servidor.

**Por qué WebSockets y no polling**
La conexión se abre una vez y el servidor empuja los datos — menos overhead, actualizaciones más fluidas.

**Por qué el backend corre en la PC principal**
Centraliza las dependencias Python en una sola máquina y permite monitorear cualquier servidor accesible por SSH.

---

## Qué le faltaría para producción

- Autenticación en el dashboard
- Alertas configurables por umbral
- Histórico de métricas con gráficas
- Soporte para múltiples servidores
- Notificaciones cuando un contenedor se cae
