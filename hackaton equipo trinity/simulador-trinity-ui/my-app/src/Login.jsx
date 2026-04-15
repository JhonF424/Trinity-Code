import TuFuturoAmarillo from "./assets/TuFuturoAmarillo.png";
import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Login.css";
import LogoProte from "./assets/LogoProte.png";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function Login({ onLogin }) {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [touched, setTouched] = useState({ username: false, password: false });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [loginResponse, setLoginResponse] = useState(null);

  const isUsernameValid = username.trim().length >= 3;
  const isPasswordValid = password.length >= 6;
  const isFormValid = isUsernameValid && isPasswordValid;

  const handleSubmit = async (event) => {
    event.preventDefault();
    setTouched({ username: true, password: true });

    if (!isFormValid || isSubmitting) {
      return;
    }

    setIsSubmitting(true);
    setErrorMessage("");
    setLoginResponse(null);

    try {
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username: username.trim(),
          password,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setErrorMessage(data.detail ?? "No fue posible iniciar sesion.");
        return;
      }

      setLoginResponse(data);
      // Navegar al simulador después de autenticación exitosa
      setTimeout(() => navigate("/simulator"), 600);
      onLogin?.(data.access_token);
    } catch (error) {
      setErrorMessage("No fue posible conectar con el backend. Verifica que el servidor este activo.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="login-container">
      <img src={TuFuturoAmarillo + '?v=' + Date.now()} alt="Tu Futuro Amarillo" className="tufuturo-bg-logo" />
      <div className="login-card">
        <img src={LogoProte} alt="Logo Proteccion" className="login-logo" />
        {/* <h2 className="login-title">Bienvenido</h2> */}
        {/* <p className="login-subtitle">Inicia sesión para continuar</p> */}
        <form className="login-form" autoComplete="off" onSubmit={handleSubmit}>
          <label htmlFor="username">Usuario</label>
          <input
            id="username"
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            onBlur={() => setTouched((current) => ({ ...current, username: true }))}
            className={touched.username && !isUsernameValid ? "invalid" : ""}
            placeholder="Ingresa tu correo o nombre"
          />
          {touched.username && !isUsernameValid && (
            <span className="error">Ingresa un usuario valido</span>
          )}

          <label htmlFor="password">Contraseña</label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            onBlur={() => setTouched((current) => ({ ...current, password: true }))}
            className={touched.password && !isPasswordValid ? "invalid" : ""}
            placeholder="••••••••"
          />
          {touched.password && !isPasswordValid && (
            <span className="error">Mínimo 6 caracteres</span>
          )}

          {errorMessage && <div className="login-feedback login-feedback-error">{errorMessage}</div>}

          {loginResponse && (
            <div className="login-feedback login-feedback-success">
              Autenticacion exitosa.
            </div>
          )}

          <button type="submit" className="login-btn" disabled={!isFormValid || isSubmitting}>
            {isSubmitting ? "Ingresando..." : "Ingresar"}
          </button>
        </form>
        {loginResponse && (
          <section className="login-response" aria-live="polite">
            <h3>Respuesta JSON</h3>
            <pre>{JSON.stringify(loginResponse, null, 2)}</pre>
          </section>
        )}
        <div style={{ height: '2.4rem' }} />
        <div className="login-footer" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.5rem' }}>
          <a href="#" style={{ color: '#0033A0', textDecoration: 'underline', fontWeight: 600 }}>Crear cuenta</a>
          <a href="#" className="forgot-link">¿Olvidaste tu contraseña?</a>
        </div>
      </div>
    </div>
  );
}
