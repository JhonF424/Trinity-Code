import TuFuturoAmarillo from "./assets/TuFuturoAmarillo.png";
import React, { useState } from "react";
import "./Login.css";
import LogoProte from "./assets/LogoProte.png";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [touched, setTouched] = useState({ email: false, password: false });

  const isEmailValid = email.includes("@") && email.length > 5;
  const isPasswordValid = password.length >= 6;
  const isFormValid = isEmailValid && isPasswordValid;

  return (
    <div className="login-container">
      <img src={TuFuturoAmarillo + '?v=' + Date.now()} alt="Tu Futuro Amarillo" className="tufuturo-bg-logo" />
      <div className="login-card">
        <img src={LogoProte} alt="Logo Proteccion" className="login-logo" />
        {/* <h2 className="login-title">Bienvenido</h2> */}
        {/* <p className="login-subtitle">Inicia sesión para continuar</p> */}
        <form className="login-form" autoComplete="off">
          <label htmlFor="email">Correo electrónico</label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            onBlur={() => setTouched(t => ({ ...t, email: true }))}
            className={touched.email && !isEmailValid ? "invalid" : ""}
            placeholder="usuario@correo.com"
          />
          {touched.email && !isEmailValid && (
            <span className="error">Correo inválido</span>
          )}

          <label htmlFor="password">Contraseña</label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            onBlur={() => setTouched(t => ({ ...t, password: true }))}
            className={touched.password && !isPasswordValid ? "invalid" : ""}
            placeholder="••••••••"
          />
          {touched.password && !isPasswordValid && (
            <span className="error">Mínimo 6 caracteres</span>
          )}

          <button type="button" className="login-btn" disabled={!isFormValid}>
            Ingresar
          </button>
        </form>
        <div style={{ height: '2.4rem' }} />
        <div className="login-footer" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.5rem' }}>
          <a href="#" style={{ color: '#0033A0', textDecoration: 'underline', fontWeight: 600 }}>Crear cuenta</a>
          <a href="#" className="forgot-link">¿Olvidaste tu contraseña?</a>
        </div>
      </div>
    </div>
  );
}
