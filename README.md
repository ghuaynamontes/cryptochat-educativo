# CryptoChat Educativo

Plataforma web educativa para aprender criptografia clasica, moderna y flujo hibrido mediante laboratorios interactivos.

## Modulos

- Vigenere Cipher con tabla paso a paso.
- AES-256-CBC con key automatica, IV aleatorio y padding PKCS7.
- RSA-OAEP con generacion de llaves en memoria.
- Criptografia hibrida: AES cifra el mensaje y RSA cifra la key AES.
- Chat en tiempo real con Flask-SocketIO.
- Hacker View con solo ciphertext interceptado.
- Historial seguro con fecha, algoritmo, emisor, receptor y ciphertext.
- `/learn` con teoria breve y diagramas de flujo.

## Stack

- Python 3.12+
- Flask
- Flask-SocketIO
- SQLAlchemy
- Flask-Migrate
- cryptography
- PyCryptodome
- Bootstrap 5
- JavaScript ES6
- SQLite local, preparado para migrar a PostgreSQL via `DATABASE_URL`

## Instalacion

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Abrir:

```text
http://127.0.0.1:5000
```

Tambien puedes ejecutar:

```powershell
.\run_local.ps1
```

## Seguridad

- No se usa `eval`.
- Las entradas se validan en servicios antes de cifrar o almacenar.
- El historial no guarda texto plano, llaves privadas ni objetos `lesson`.
- La vista atacante recibe un evento separado con solo `ciphertext`.
- Las llaves RSA se mantienen en memoria para laboratorios educativos.
- `SECRET_KEY` y `DATABASE_URL` pueden configurarse por variables de entorno.

## Rutas

- `/` laboratorios criptograficos.
- `/chat` chat en tiempo real y Hacker View.
- `/history` historial seguro.
- `/learn` teoria breve y diagramas.
- `/api/history` consulta JSON del historial.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## Comentarios tecnicos

La aplicacion usa una arquitectura modular por capas:

- `crypto/`: primitivas criptograficas educativas.
- `services/`: orquestacion, validacion y reglas de seguridad.
- `routes/`: endpoints HTTP.
- `sockets/`: eventos Socket.IO.
- `models/`: persistencia SQLAlchemy.
- `templates/` y `static/`: interfaz web.

Para PostgreSQL, configurar `DATABASE_URL` con una URI compatible con SQLAlchemy y ejecutar migraciones Flask-Migrate.
