# Prompts usados para generación de backend

Modelo: GPT-4.1 Prompt: Hola tengo este proyecto: Tengo este proyecto: Mini-aplicación web donde un usuario registrado puede simular y comparar distintos perfiles de inversión (conservador, moderado, agresivo) para su pensión voluntaria. Incluye visualización de proyecciones y alertas por correo o notificación. Para el proyecto necesito crear la definicíon de los modelos y pienso usar pydantic. Con la información que se encuentra en el archivo dentro de la carpeta de Reglas de Negocio. Ayudame a crear los modelos dentro de la carpeta llamada models

Modelo: GPT 5.4 Prompt: 1. Ayudame a crear el endpoint del login en el backend, usando jwt 2. explicame cada uno de los codigos que creaste y como se integran

Modelo: GPT 5.4 Prompt: Necesito que se cree un endpoint tipo GET, en el que pueda enviar como query params la información para la simulación, que ya esta creada en el front como sulador y me va a retornar la información en JSON de rentabilidades estimadas.

Modelo: GPT 5.4 Prompt: ayudame a Consumir el endpoint "auth" de mi backend, y traer los datos en JSON, conectandolo con el frontend, la pantalla: login

Modelo: GPT 5.4 Prompt: Quiero utilizar este servicio para enviar notificaciones: https://docs.mailtrap.io/developers#python en especifico quiero enviar un documento o mensaje con la simulación que se realice, dime que necesito para integrarlo en el proyecto, teniendo en cuenta que hay una pantalla que aún no se desarrolla que va a tener un botón para envío de notificaciones.

(prompt seguido del prompt anterior) si lo vamos a hacer con un HTML resumen, implementa la base con mailtrap con variables de entorno y el endpoint de envio, que quede listo para conectar con el frontend

Modelo: GPT 5.4 Prompt: ayudame a Consumir el endpoint "simulacion" de mi backend, y traer los datos en JSON, conectandolo con el frontend, la pantalla: simulationForm

(prompt seguido del prompt anterior) conecta el simulador con la BD y tambíen el login

