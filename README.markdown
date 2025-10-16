# Proyecto del Chatbot

Este proyecto implementa un chatbot de WhatsApp usando FastAPI, Rasa y la API de WhatsApp Business directamente para la mensajería. Además, utiliza Chatwoot para la gestión de conversaciones, pero no para webhooks. Está desplegado en el dominio [https://admin.ghlingenieros.com/](https://admin.ghlingenieros.com/).

## Requisitos Previos

Antes de ejecutar el proyecto, asegúrate de tener las siguientes dependencias y configuraciones en su lugar. **El proyecto no funcionará sin estas.**

### 1. Configuración de la API de WhatsApp Business

- **Crear una Cuenta de Meta Business**: Regístrate en [Meta for Business](https://business.facebook.com/) si no tienes una cuenta.
- **Configurar WhatsApp Business**: Sigue las instrucciones en la [documentación oficial de Meta](https://developers.facebook.com/docs/whatsapp/cloud-api/get-started/) para configurar tu número de WhatsApp Business. Esto requiere una cuenta de Meta Developer, un perfil de negocio en Facebook y un número de teléfono verificado.
- **Obtener Credenciales de la API de WhatsApp Business**:
  - **WHATSAPP_PHONE_NUMBER_ID**: Encuentra el ID de tu número de WhatsApp Business en el [Meta Business Suite](https://business.facebook.com/business_locations). Ve a **Business Settings > WhatsApp > Tu Número de Negocio > Settings > Advanced > API Console**.
  - **WHATSAPP_ACCESS_TOKEN**: Genera un token de acceso para tu aplicación en el [portal de desarrolladores de Meta](https://developers.facebook.com/). Crea una aplicación, selecciona el tipo "Business" y genera un token permanente en la sección de configuración de la aplicación.
  - **WHATSAPP_APP_ID**: Encuentra el ID de tu aplicación en el [portal de desarrolladores de Meta](https://developers.facebook.com/). Es el ID mostrado en la sección de tu aplicación.
  - **WHATSAPP_VERIFY_TOKEN**: Define un token de verificación personalizado para tu webhook (por ejemplo, `mi_token_secreto`). Este se usa para verificar las solicitudes entrantes del webhook, si se utiliza.
- **Configurar el Webhook (si aplica)**:
  - Si tu aplicación recibe mensajes a través de un webhook, configúralo en el [portal de desarrolladores de Meta](https://developers.facebook.com/). Selecciona tu aplicación, ve a la sección de Webhooks y configura la URL: `https://admin.ghlingenieros.com/webhook/whatsapp`.
  - Asegúrate de que el evento `messages` esté habilitado para recibir mensajes entrantes.
  - Nota: Si no usas webhooks, asegúrate de que tu aplicación FastAPI esté configurada para recibir mensajes de otra manera, aunque esto no es común para la API de WhatsApp Business.


### 2. Configuración de Chatwoot

Chatwoot se utiliza para gestionar conversaciones, pero no para manejar webhooks. Sigue estos pasos:
- **Crear una Cuenta en Chatwoot**: Regístrate en [Chatwoot](https://www.chatwoot.com/) si no tienes una cuenta.
- **Obtener Credenciales de Chatwoot**:
  - **CHATWOOT_API_KEY**: Crea una aplicación de plataforma en el portal de super administrador. Ve a `super_admin/platform_apps`, haz clic en "New platform app", ingresa un nombre y crea la aplicación. Copia el token de acceso, este será tu `CHATWOOT_API_KEY`.
  - **CHATWOOT_ACCOUNT_ID**: En tu panel de Chatwoot, ve a la configuración de la cuenta y nota el ID de la cuenta desde la URL. Por ejemplo, si la URL es `app.chatwoot.com/app/accounts/123`, entonces `123` es tu `CHATWOOT_ACCOUNT_ID`.
  - **INBOX_ID**: En tu panel de Chatwoot, ve a `Settings > Inboxes`, encuentra tu bandeja de entrada y nota su ID. Este será tu `INBOX_ID`.
- Sigue la [guía oficial de Chatwoot](https://www.chatwoot.com/docs/self-hosted/) para configurar tu cuenta y bandeja de entrada.


### 3. Configuración de Odoo

Para que el chatbot pueda proporcionar acceso público a las cotizaciones generadas, es necesario crear un módulo en Odoo que genere un token público. Este token permitirá que cualquier persona acceda a la URL correspondiente sin necesidad de iniciar sesión, permitiendo que el público vea las cotizaciones proporcionadas por el bot.

Además, se deben configurar las siguientes credenciales de Odoo, las cuales se colocarán en el archivo de configuración ubicado en la carpeta `actions`:

- **ODOO_USERNAME**: development1@ghlingenieros.com
- **ODOO_PASSWORD**: 3e7b42d407d53ea852b60ab32ccdd0260d0a9d27
- **ODOO_DATABASE**: GHL

Estas credenciales son necesarias para que el chatbot se comunique con la instancia de Odoo y obtenga la información requerida.

### 4. Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto con las siguientes variables. **Nota**: Estas variables son esenciales para que el proyecto funcione correctamente. Asegúrate de configurarlas antes de ejecutar el proyecto.

```
# WhatsApp Business
WHATSAPP_PHONE_NUMBER_ID=tu_id_de_numero
WHATSAPP_ACCESS_TOKEN=tu_token_de_acceso
WHATSAPP_APP_ID=tu_id_de_app
WHATSAPP_VERIFY_TOKEN=mi_token_secreto

# Chatwoot
CHATWOOT_API_KEY=tu_api_key
CHATWOOT_ACCOUNT_ID=tu_account_id
INBOX_ID=tu_inbox_id
```

## Instrucciones de Configuración

### 1. Clonar el Repositorio
Clona el repositorio en tu servidor:
```bash
git clone git@github.com:ocamlu/agente_ia.git
cd chat-bot
```

### 2. Configurar Permisos para los Modelos de Rasa
Los modelos de Rasa en el directorio `rasa/models/` necesitan permisos adecuados para evitar errores. Ejecuta el siguiente comando:
```bash
chmod -R 777 rasa/models
```
Si omites este paso, podrías encontrarte con un error de permisos al ejecutar Rasa.

### 3. Construir y Ejecutar los Contenedores
Este proyecto usa Docker y Docker Compose para gestionar los servicios. Sigue estos pasos:
1. Asegúrate de que Docker y Docker Compose estén instalados en el servidor.
2. Construye y arranca los contenedores:
   ```bash
   docker-compose up --build
   ```
3. Revisa los logs para confirmar que los servicios (`python_app` y `rasa_app`) están en ejecución:
   - `python_app` (FastAPI) debe estar corriendo en el puerto `8000`.
   - `rasa_app` (Rasa) debe estar corriendo en el puerto `5005`.


### 4. Probar el Chatbot
- Envía un mensaje a tu número de WhatsApp Business.
- Revisa los logs para confirmar que el mensaje se recibe y procesa:
  ```bash
  docker-compose logs python_app
  ```
- El chatbot debería responder automáticamente a los mensajes entrantes, y las conversaciones se gestionarán en Chatwoot.