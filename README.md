# Homelab Dashboard · ubuntu-kun

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat&logo=fastapi&logoColor=white)
![WebSockets](https://img.shields.io/badge/WebSockets-tiempo%20real-4a9eff?style=flat)
![SSH](https://img.shields.io/badge/SSH-paramiko-yellow?style=flat)

Dashboard de monitoreo en tiempo real para un servidor Linux домашний. Muestra CPU, RAM, temperatura, discos y contenedores Docker — todo actualizado automáticamente cada 4 segundos vía WebSockets, sin recargar la página.

La arquitectura es deliberadamente simple: el backend corre en la PC principal, se conecta al servidor por SSH, recolecta las métricas y las transmite al navegador. Sin agentes instalados en el servidor, sin dependencias extras.

---

## ¿Qué monitorea?

| Métrica | Detalle |
|---------|---------|
| CPU | Uso en % en tiempo real |
| RAM | Uso en % + GB usados / total |
| Temperatura | Sensor hwmon0 en °C |
| Almacenamiento | Disco sistema + disco de datos |
| Contenedores Docker | Estado de cada contenedor (activo/inactivo) |
| Uptime | Tiempo encendido del servidor |

---

## Requisitos

- Python 3.12+
- Acceso SSH al servidor (usuario + contraseña)
- El usuario SSH debe poder correr `docker` sin contraseña (ver configuración abajo)

---

## Instalación

```bash
# 1. Clonar el repo
git clone https://github.com/JuanDzk/homelab-dashboard.git
cd homelab-dashboard

# 2. Crear entorno virtual e instalar dependencias
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Configurar credenciales SSH
cp .env.example .env
nano .env  # completar con tus datos
```

---

## Configuración (.env)

```env
SSH_HOST=IP_AQUI       # IP del servidor
SSH_PORT=PORT_AQUI                  # Puerto SSH
SSH_USER=USER_AQUI                # Usuario del servidor
SSH_PASSWORD=tu_password     # Contraseña SSH
REFRESH_INTERVAL=4           # Segundos entre actualizaciones
```

> El archivo `.env` nunca se sube a GitHub — está en `.gitignore`.

---

## Configuración del servidor (una sola vez)

Para que el dashboard pueda listar los contenedores Docker, el usuario SSH necesita permiso para correr `docker` sin contraseña:

```bash
# En el servidor, ejecutar:
sudo visudo

# Agregar al final del archivo:
user_aqui ALL=(ALL) NOPASSWD: /usr/bin/docker
```

---

## Ejecución

```bash
# Terminal 1 — Backend (API + WebSocket)
source venv/bin/activate
python main.py

# Terminal 2 — Frontend
python3 -m http.server 5500
```

Abrí el navegador en **http://127.0.0.1:5500**

> El backend escucha en el puerto **9000** y el frontend en el **5500**.

---

## Estructura del proyecto

```
homelab-dashboard/
├── main.py          # FastAPI — endpoints REST + WebSocket
├── metrics.py       # Recolección de métricas via SSH
├── ssh_client.py    # Cliente SSH (paramiko)
├── index.html       # Frontend (vanilla JS, sin framework)
├── requirements.txt
├── .env.example     # Plantilla de configuración
└── .gitignore
```

---

## Decisiones de diseño

**Por qué SSH y no un agente instalado en el servidor**
Instalar un agente (Prometheus, Netdata, etc.) requiere internet en el servidor, configuración adicional y mantenimiento. Conectarse por SSH usa infraestructura que ya existe y no agrega dependencias al servidor.

**Por qué WebSockets y no polling**
Con polling el navegador hace una petición cada N segundos — con WebSockets la conexión se abre una vez y el servidor empuja los datos. Menos overhead, actualizaciones más fluidas.

**Por qué el backend corre en la PC principal y no en el servidor**
El servidor no tiene acceso a internet, por lo que instalar dependencias Python ahí sería complejo. La PC principal tiene todo disponible y puede alcanzar el servidor por red local.

---

## Qué le faltaría para producción

- Autenticación en el dashboard (login básico)
- Alertas cuando CPU/RAM superen un umbral
- Histórico de métricas en SQLite (gráficas de las últimas horas)
- Soporte para múltiples servidores
- Notificaciones cuando un contenedor se cae
