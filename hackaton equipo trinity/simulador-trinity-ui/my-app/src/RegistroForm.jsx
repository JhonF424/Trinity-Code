// src/components/RegistroForm.js
import React, { useState } from 'react';
import axios from 'axios';
import './RegistroForm.css';
import ModalDisclaimer from './ModalDisclaimer.jsx';
import logoProteccion from '/src/assets/LogoProte.png';

const CheckIcon = () => (
    <svg width="60" height="60" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="11" fill="#4CAF50" stroke="#4CAF50" strokeWidth="2"/>
        <path d="M7 12.5L10 15.5L17 8.5" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
);

const RegistroForm = () => {
    const [formData, setFormData] = useState({
        tipoDocumento: 'Cédula de Ciudadanía',
        numeroDocumento: '',
        nombres: '',
        apellidos: '',
        correoElectronico: '',
        contrasena: '',
        confirmarContrasena: '',
        aceptoTerminos: false,
    });

    const [isLoading, setIsLoading] = useState(false);
    const [errors, setErrors] = useState({}); 
    const [serverError, setServerError] = useState(''); 
    const [registroExitoso, setRegistroExitoso] = useState(false); 
    const [showModal, setShowModal] = useState(false);

    // --- 1. FUNCIÓN DE VALIDACIÓN LOCAL ---
    const validarLocal = () => {
        let erroresTemporales = {};
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        const soloNumerosRegex = /^\d+$/;

        if (!formData.numeroDocumento) {
            erroresTemporales.numeroDocumento = "El número de documento es obligatorio";
        } else if (!soloNumerosRegex.test(formData.numeroDocumento)) {
            erroresTemporales.numeroDocumento = "Solo se permiten números";
        }

        if (formData.nombres.trim().length < 2) {
            erroresTemporales.nombres = "El nombre debe tener al menos 2 caracteres";
        }

        if (formData.apellidos.trim().length < 2) {
            erroresTemporales.apellidos = "El apellido debe tener al menos 2 caracteres";
        }

        if (!emailRegex.test(formData.correoElectronico)) {
            erroresTemporales.correoElectronico = "Ingrese un correo electrónico válido";
        }

        if (formData.contrasena.length < 6) {
            erroresTemporales.contrasena = "La contraseña debe tener al menos 6 caracteres";
        }

        if (formData.contrasena !== formData.confirmarContrasena) {
            erroresTemporales.confirmarContrasena = "Las contraseñas no coinciden";
        }

        if (!formData.aceptoTerminos) {
            erroresTemporales.aceptoTerminos = "Debe aceptar los términos para continuar";
        }

        setErrors(erroresTemporales);
        return Object.keys(erroresTemporales).length === 0;
    };

    const handleChange = (e) => {
        const { name, value, type, checked } = e.target;
        setFormData({
            ...formData,
            [name]: type === 'checkbox' ? checked : value,
        });
        // Limpiar error del campo específico mientras el usuario escribe
        if (errors[name]) {
            setErrors(prev => ({ ...prev, [name]: null }));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        
        // --- 2. VALIDAR ANTES DE ENVIAR ---
        if (!validarLocal()) return; 

        setIsLoading(true);
        setServerError('');

        try {
            const response = await axios.post('http://localhost:8000/api/v1/register/', formData);
            localStorage.setItem('trinity_token', response.data.token);
            setRegistroExitoso(true);
            setShowModal(true);
        } catch (error) {
            if (error.response) {
                // Capturar errores 422 de FastAPI (Validación del Backend)
                if (error.response.status === 422) {
                    const backendErrors = {};
                    error.response.data.detail.forEach(err => {
                        backendErrors[err.loc[1]] = err.msg;
                    });
                    setErrors(backendErrors);
                } else {
                    setServerError(error.response.data.message || 'Error en el servidor');
                }
            } else {
                setServerError('No se pudo conectar con el servidor.');
            }
        } finally {
            setIsLoading(false);
        }
    };

    // --- RENDERS ---
    if (registroExitoso) {
        return (
            <div className="trinity-card success-screen">
                <ModalDisclaimer isOpen={showModal} onClose={() => setShowModal(false)} />
                <div className="card-header-yellow"></div>
                <div className="card-content centered">
                    <CheckIcon />
                    <h1 className="success-title">¡REGISTRO EXITOSO!</h1>
                    <p className="success-message">Bienvenido a Protección.</p>
                    <button className="btn-secondary" onClick={() => window.location.reload()}>
                        Ir al simulador
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="trinity-card">
              <div className="card-content">
                <div className="logo-container">
                <img 
                    src={logoProteccion} 
                    alt="Logo Protección" 
                    className="img-logo-top"
                />
            </div>
            <div className="card-header-yellow"></div>
                <h1 className="form-title">REGISTRO DE USUARIO</h1>
                {serverError && <div className="error-general" style={{color: 'red', marginBottom: '10px'}}>{serverError}</div>}

                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label>Tipo de documento</label>
                        <select name="tipoDocumento" value={formData.tipoDocumento} onChange={handleChange}>
                            <option value="Cédula de Ciudadanía">Cédula de Ciudadanía</option>
                            <option value="Cédula de Extranjería">Cédula de Extranjería</option>
                            <option value="Pasaporte">Pasaporte</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label>Número de documento</label>
                        <input type="text" name="numeroDocumento" value={formData.numeroDocumento} onChange={handleChange} placeholder="Número de documento" />
                        {errors.numeroDocumento && <span className="error-text" style={{color: 'red', fontSize: '12px'}}>{errors.numeroDocumento}</span>}
                    </div>

                    <div className="form-group">
                        <label>Nombres</label>
                        <input type="text" name="nombres" value={formData.nombres} onChange={handleChange} placeholder="Nombres" />
                        {errors.nombres && <span className="error-text" style={{color: 'red', fontSize: '12px'}}>{errors.nombres}</span>}
                    </div>

                    <div className="form-group">
                        <label>Apellidos</label>
                        <input type="text" name="apellidos" value={formData.apellidos} onChange={handleChange} placeholder="Apellidos" />
                        {errors.apellidos && <span className="error-text" style={{color: 'red', fontSize: '12px'}}>{errors.apellidos}</span>}
                    </div>

                    <div className="form-group">
                        <label>Correo electrónico</label>
                        <input type="email" name="correoElectronico" value={formData.correoElectronico} onChange={handleChange} placeholder="Correo electrónico" />
                        {errors.correoElectronico && <span className="error-text" style={{color: 'red', fontSize: '12px'}}>{errors.correoElectronico}</span>}
                    </div>

                    <div className="form-group">
                        <label>Contraseña</label>
                        <input type="password" name="contrasena" value={formData.contrasena} onChange={handleChange} placeholder="Contraseña" />
                        {errors.contrasena && <span className="error-text" style={{color: 'red', fontSize: '12px'}}>{errors.contrasena}</span>}
                    </div>

                    <div className="form-group">
                        <label>Confirmar contraseña</label>
                        <input type="password" name="confirmarContrasena" value={formData.confirmarContrasena} onChange={handleChange} placeholder="Confirma contraseña" />
                        {errors.confirmarContrasena && <span className="error-text" style={{color: 'red', fontSize: '12px'}}>{errors.confirmarContrasena}</span>}
                    </div>

                    <div className="form-group checkbox-group">
                        <div className="checkbox-container">
                            <input type="checkbox" name="aceptoTerminos" id="terms" checked={formData.aceptoTerminos} onChange={handleChange} />
                            <label htmlFor="terms">Acepto el tratamiento de datos personales.</label>
                        </div>
                        {errors.aceptoTerminos && <span className="error-text" style={{color: 'red', fontSize: '12px'}}>{errors.aceptoTerminos}</span>}
                    </div>

                    <div className="form-actions">
                        <button type="submit" className="btn-primary" disabled={isLoading}>
                            {isLoading ? 'REGISTRANDO...' : 'REGISTRARME AHORA'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default RegistroForm;