// trinity-backend/server.js
const express = require('express');
const cors = require('cors');
const jwt = require('jsonwebtoken');
const { body, validationResult } = require('express-validator');

const app = express();
const PORT = 5000; // El servidor correrá en el puerto 5000
const JWT_SECRET = 'super_secret_key_para_trinity_hackaton'; // ¡Cambia esto en producción!

// Middleware
app.use(cors()); // Permite peticiones desde el frontend (React)
app.use(express.json()); // Permite leer el cuerpo de las peticiones como JSON

// --- Simulación de Base de Datos (Para pruebas) ---
// En un proyecto real, usarías MongoDB, PostgreSQL, etc.
let usuariosRegistrados = [];

// --- Endpoint de Registro: POST /api/register ---
app.post('/api/register', [
    // 1. Validaciones de express-validator (REQUERIMIENTOS DEL USUARIO)
    
    // Tipo de documento: No nulo
    body('tipoDocumento').notEmpty().withMessage('El tipo de documento es obligatorio.'),

    // Número de documento: Solo números, no nulo
    body('numeroDocumento')
        .notEmpty().withMessage('El número de documento es obligatorio.')
        .isNumeric().withMessage('El número de documento debe contener solo números.'),

    // Nombres: Solo letras, no nulo
    body('nombres')
        .notEmpty().withMessage('Los nombres son obligatorios.')
        .isAlpha('es-ES', {ignore: ' '}).withMessage('Los nombres solo pueden contener letras y espacios.'),

    // Apellidos: Solo letras, no nulo
    body('apellidos')
        .notEmpty().withMessage('Los apellidos son obligatorios.')
        .isAlpha('es-ES', {ignore: ' '}).withMessage('Los apellidos solo pueden contener letras y espacios.'),

    // Correo electrónico: Email válido, no nulo
    body('correoElectronico')
        .notEmpty().withMessage('El correo electrónico es obligatorio.')
        .isEmail().withMessage('Debe proporcionar un correo electrónico válido.')
        .normalizeEmail(), // Limpia el email (ej. convierte a minúsculas)

    // Contraseña: No nula (agregamos longitud mínima por seguridad básica)
    body('contrasena')
        .notEmpty().withMessage('La contraseña es obligatoria.')
        .isLength({ min: 6 }).withMessage('La contraseña debe tener al menos 6 caracteres.'),

    // Confirmar Contraseña (NUEVO CAMPO REQUERIDO)
    body('confirmarContrasena')
        .notEmpty().withMessage('Debe confirmar la contraseña.')
        .custom((value, { req }) => {
            if (value !== req.body.contrasena) {
                throw new Error('Las contraseñas no coinciden.');
            }
            return true;
        })

], (req, res) => {
    // 2. Manejo de errores de validación
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
        // Si hay errores, devolvemos un estado 400 y la lista de errores
        return res.status(400).json({ errors: errors.array() });
    }

    // 3. Procesar el registro exitoso
    const nuevoUsuario = req.body;
    console.log('Intentando registrar usuario:', nuevoUsuario.correoElectronico);

    // Verificación básica de duplicados
    const usuarioExiste = usuariosRegistrados.find(u => u.correoElectronico === nuevoUsuario.correoElectronico);
    if (usuarioExiste) {
        return res.status(409).json({ message: 'El correo electrónico ya está registrado.' });
    }

    // "Guardar" el usuario (sin guardar confirmarContrasena)
    const { confirmarContrasena, ...datosAGuardar } = nuevoUsuario;
    usuariosRegistrados.push(datosAGuardar);
    console.log('Usuario registrado con éxito (simulado):', datosAGuardar);


    // 4. Generar el Token JWT
    // Creamos el payload (datos públicos del usuario a incluir en el token)
    const payload = {
        userId: datosAGuardar.numeroDocumento,
        email: datosAGuardar.correoElectronico,
        nombreCompleto: `${datosAGuardar.nombres} ${datosAGuardar.apellidos}`
    };

    // Firmamos el token con nuestra clave secreta y le damos una expiración (ej. 1 hora)
    const token = jwt.sign(payload, JWT_SECRET, { expiresIn: '1h' });

    // 5. Responder con éxito y el token
    res.status(201).json({
        message: 'Registro exitoso.',
        token: token,
        usuario: { // Devolvemos info básica útil para el front
            nombreCompleto: payload.nombreCompleto,
            email: payload.email
        }
    });
});

// --- Iniciar el servidor ---
app.listen(PORT, () => {
    console.log(`Servidor backend de Trinity corriendo en http://localhost:${PORT}`);
    console.log('Endpoint de registro listo en POST http://localhost:5000/api/register');
});