# CryptoChat Educativo

Aplicacion web educativa para observar algoritmos criptograficos paso a paso.

## Modulos

- Vigenere Cipher: cifrado, descifrado, validacion Cisco-style A-Z y tabla educativa.
- AES-256-CBC: key automatica de 256 bits, IV aleatorio, padding PKCS7 y panel tecnico.
- RSA-OAEP: generacion de llaves en memoria, paneles PEM y cifrado/descifrado con SHA-256.
- Criptografia Hibrida: AES cifra el mensaje y RSA cifra la key AES para la transmision.
- Chat en tiempo real: Usuario A y Usuario B en una sola pagina con Flask-SocketIO.
- Hacker View: pestana atacante que solo muestra ciphertext interceptado.

## Ejecucion local

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

La aplicacion queda disponible en `http://127.0.0.1:5000`.

## Vigenere

El laboratorio usa el alfabeto `A-Z`, ignora espacios y normaliza mayusculas/minusculas. Para el ejemplo Cisco-compatible:

```text
Texto: HELLO
Clave: TCPIP
Resultado: AGATD
```

## AES-256

El modulo AES usa `cryptography` con modo CBC. Cada cifrado genera:

- Key AES de 256 bits.
- IV aleatorio de 128 bits.
- Padding PKCS7 antes de cifrar.
- Ciphertext en hexadecimal y Base64.

Flujo educativo:

```text
Texto Plano
↓
Padding
↓
AES Encrypt
↓
Ciphertext
↓
Base64
```

## RSA

El modulo RSA usa `cryptography` con OAEP y SHA-256. Cada generacion crea:

- Private Key PEM.
- Public Key PEM derivada desde la privada.
- `key_id` temporal para guardar el par de llaves en memoria durante la ejecucion.

Flujo educativo:

```text
Mensaje
↓
Clave Publica
↓
RSA Encrypt
↓
Ciphertext
↓
Clave Privada
↓
RSA Decrypt
↓
Mensaje Original
```

## Criptografia Hibrida

El modulo hibrido simula el flujo usado en sistemas reales: RSA no cifra el mensaje completo, sino la key AES que protege el mensaje.

```text
Mensaje
↓
AES Encrypt
↓
Ciphertext

AES Key
↓
RSA Encrypt
↓
Encrypted Key

Transmision
↓
RSA Decrypt Key
↓
AES Decrypt Message
↓
Mensaje Original
```

## Chat en Tiempo Real

El modulo de chat usa Flask-SocketIO y simula dos usuarios en la misma pagina:

- Usuario A en el panel izquierdo.
- Usuario B en el panel derecho.
- Cada mensaje muestra texto original, texto cifrado, hora y algoritmo utilizado.
- Algoritmos disponibles: Vigenere, AES-256, RSA y RSA + AES.

## Hacker View

La pestana `Hacker View` se alimenta desde el evento Socket.IO `hacker_intercept`, que contiene solo:

```text
Ciphertext
```

No renderiza mensaje original ni claves privadas.
