# DevOps Automation API

![Architecture Overview](https://img.shields.io/badge/Architecture-FastAPI%20%2B%20PostgreSQL%20%2B%20Ansible-blue)
![Build Status](https://img.shields.io/badge/build-passing-brightgreen)

Este proyecto simula un sistema de automatización de tareas operacionales escalable, orientado a un entorno empresarial real. Expone una API REST (FastAPI) que permite recibir solicitudes ("tasks") y ejecuta automáticamente playbooks de Ansible en infraestructura real/simulada, guardando el estado en una base de datos PostgreSQL.

---

## 🏗️ Arquitectura del Sistema

El flujo de trabajo es el siguiente:

1. **Cliente** realiza una petición `POST /tasks` a la API.
2. **FastAPI** crea un registro en **PostgreSQL** con estado `PENDING`.
3. FastAPI envía la ejecución a un proceso en **background** y devuelve instantáneamente el `task_id` (Async handling para no bloquear).
4. El worker lee los `params`, cambia el estado a `RUNNING` y dispara un subproceso con `ansible-playbook`.
5. **Ansible** se conecta a los nodos (o local) y ejecuta la tarea.
6. El worker captura el output de Ansible y actualiza el estado en BD a `COMPLETED` o `FAILED`.

---

## 🛠️ Tecnologías Usadas

- **Python & FastAPI**: Para construir una API asíncrona, rápida y fácil de documentar automáticamente (Swagger).
- **PostgreSQL & SQLAlchemy**: Para la persistencia de datos (ORMs, transacciones y control de concurrencia).
- **Ansible**: Motor de automatización de infraestructura. Separación de la lógica de negocio y las operaciones.
- **Docker & Docker Compose**: Contenerización de los servicios para asegurar consistencia entre entornos.
- **Jenkins**: CI/CD pipeline automatizado (Instalación -> Lint/Test -> Construcción de Imagen -> Despliegue).

---

## 📁 Estructura del Proyecto

```text
ops_automation_project/
├── app/                      # Código base de la API (Python)
│   ├── main.py               # Enrutador y endpoints de FastAPI
│   ├── database.py           # Conexión a DB y dependencias
│   ├── models.py             # ORM: tabalas de PostgreSQL
│   ├── schemas.py            # Modelos de validación con Pydantic
│   └── ansible_runner.py     # Lógica de wrapper para ejecutar Ansible
├── ansible/                  # Automatización de infraestructura
│   ├── inventory.ini         # Inventario estático/dinámico
│   └── playbooks/            # Tareas reales
│       └── create_user.yml   # Playbook para crear usuarios
├── docker-compose.yml        # Orquestación de contenedores
├── Dockerfile                # Receta de la imagen de FastAPI+Ansible
├── Jenkinsfile               # Pipeline de Integración Continua
└── requirements.txt          # Dependencias
```

---

## 🚀 Instrucciones de despliegue y uso

### 1. Levantar el entorno (Docker Compose)

Puedes levantar toda la infraestructura (base de datos y API) mediante un simple comando gracias a Docker:

```bash
docker-compose up -d --build
```
> **Nota**: El contenedor de la BD (`db`) arrancará primero debido al `healthcheck`, y luego arrancará la `api`.

### 2. Acceder y Testear la API

FastAPI autogenera la documentación interactivamente. Una vez en ejecución ve a tu navegador:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Redoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

#### 🔥 Ejemplo Práctico: Crear la Tarea

Usando `curl`:

```bash
curl -X 'POST' \
  'http://localhost:8000/tasks' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "task_type": "create_user",
  "params": {
    "username": "devops_ninja",
    "group": "users"
  }
}'
```

**Respuesta automática (Status 202):**
```json
{
  "task_type": "create_user",
  "id": 1,
  "status": "PENDING",
  "created_at": "2024-03-27T10:00:00"
}
```

#### 🔍 Consultar el estado de la Tarea

A los pocos segundos puedes consultar si Ansible terminó.

```bash
curl -X 'GET' 'http://localhost:8000/tasks/1' -H 'accept: application/json'
```

**Respuesta (si todo va bien):**
```json
{
  "task_type": "create_user",
  "id": 1,
  "status": "COMPLETED",
  "created_at": "2024-03-27T10:00:00"
}
```

---

## ⚙️ Uso de Ansible a bajo nivel

Si quisieras correr o probar los playbooks independientemente de la API:

1. Entra al contenedor de la app:
```bash
docker exec -it ops_api bash
```

2. Ejecuta ansible directamente en el inventario local:
```bash
cd ansible
ansible-playbook -i inventory.ini playbooks/create_user.yml -e '{"username": "test_cli", "group": "users"}'
```

---

## 🔁 CI/CD: Cómo ejecutar Jenkins

El proyecto incluye un `Jenkinsfile` completo. Sus stages son:

1. **Checkout**: Clonación del repo en base a triggers (ej. branch push).
2. **Install Dependencies & Lint**: Validación del formato y dependencias usando `flake8`.
3. **Build Docker Image**: Crea la versión empaquetada con su respectivo `DOCKER_TAG`.
4. **Deploy**: Ejecuta la regeneración del compose perdiendo cero `state` (debido al volumen de la DB).

Para integrarlo, crea una canalización de tipo **Pipeline** en Jenkins, vincula este repositorio, y Jenkins liderará todo el proceso automáticamente ante cada push.

---

## 🧠 Buenas Prácticas Aplicadas

- **Asincronismo Real**: La API no bloquea al cliente esperando a que Ansible finalice. Se usan `BackgroundTasks` asíncronas para procesamiento backend.
- **Validación Fuerte**: Pydantic asegura que solo lleguen paramétros correctos. Tipado fuerte en Python.
- **Inyección de Dependencias**: SQLAlchemy Sessions son inyectadas en la API.
- **Logs y Trazabilidad**: El output Stdout/Stderr de Ansible es interceptado y guardado/loggeado para depuración de fallos.
- **Infrastructure as Code (IaC)**: Tanto Docker, Jenkins como la automatización (Ansible) están versionados en Git con sintaxis imperativa/declarativa.
