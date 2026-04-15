import { useLocation, useNavigate } from "react-router-dom";
import "./Dashboard.css";
import LogoProte from "./assets/LogoProte.png";
import TuFuturoBlanco from "./assets/TuFuturoBlanco.png";

/* ── Iconos inline (SVG) para las tarjetas ────────────────────────── */
function TrendIcon() {
  return (
    <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M4 20L11 13L16 18L24 8" stroke="#0033A0" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M18 8H24V14" stroke="#0033A0" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function ChartIcon() {
  return (
    <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
      <rect x="4" y="14" width="5" height="10" rx="1" fill="#0033A0" />
      <rect x="11.5" y="8" width="5" height="16" rx="1" fill="#0033A0" />
      <rect x="19" y="4" width="5" height="20" rx="1" fill="#0033A0" />
    </svg>
  );
}

function BellIcon() {
  return (
    <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path
        d="M14 3C10.134 3 7 6.134 7 10V14.5L5 18H23L21 14.5V10C21 6.134 17.866 3 14 3Z"
        stroke="#0033A0"
        strokeWidth="2"
        strokeLinejoin="round"
      />
      <path d="M11 21C11 22.657 12.343 24 14 24C15.657 24 17 22.657 17 21" stroke="#0033A0" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}

/* ── Formateador de moneda colombiana ──────────────────────────────── */
function formatCOP(value) {
  if (value == null) return "—";
  return (
    "$ " +
    Number(value)
      .toLocaleString("es-CO", { maximumFractionDigits: 0 })
  );
}

/* ── Datos placeholder (serán reemplazados cuando se integre la API) */
const PLACEHOLDER = {
  nombre: "Cristian",
  aporteMensual: 1_000_000,
  horizonte: 20,
  perfil: "Moderado",
  valorFinal: 365_893_145,
};

/* ──────────────────────────────────────────────────────────────────── */
export default function Dashboard({ onLogout }) {
  const location = useLocation();
  const navigate = useNavigate();

  /* Datos que vienen de SimulatorForm (state de react-router) */
  const routeState = location.state ?? {};
  const simulation = routeState.simulation;   // respuesta de la API
  const formData = routeState.formData ?? {};  // datos del formulario

  /* Si hay respuesta de la API, usar datos reales; si no, placeholders */
  const aporteMensual = simulation
    ? simulation.aporte_mensual
    : formData.monthlyContribution
      ? Number(String(formData.monthlyContribution).replace(/[\s$.,]/g, ""))
      : PLACEHOLDER.aporteMensual;

  const horizonte = simulation
    ? simulation.horizonte_anios
    : PLACEHOLDER.horizonte;

  const perfil = simulation
    ? simulation.perfil.charAt(0).toUpperCase() + simulation.perfil.slice(1)
    : formData.profile ?? PLACEHOLDER.perfil;

  const nombre = PLACEHOLDER.nombre;

  const valorFinal = simulation
    ? simulation.capital_proyectado
    : PLACEHOLDER.valorFinal;

  return (
    <div className="dashboard-page">
      {/* ── Header amarillo ──────────────────────────────────────── */}
      <header className="dashboard-header">
        <img src={LogoProte} alt="Protección — Una empresa SURA" className="dashboard-header-logo" />
      </header>

      {/* ── Contenido ────────────────────────────────────────────── */}
      <main className="dashboard-content">
        <h2 className="dashboard-greeting">
          Hola, <span>{nombre}</span>
        </h2>

        {/* ── Tarjetas de navegación ───────────────────────────── */}
        <nav className="dashboard-tabs">
          <button
            type="button"
            className="dashboard-tab is-active"
            onClick={() => navigate("/simulator")}
          >
            <span className="tab-icon-circle is-active">
              <TrendIcon />
            </span>
            <span className="tab-label">Simular mi pensión voluntaria</span>
          </button>

          <button type="button" className="dashboard-tab"
            onClick={() => navigate("/compare", { state: { formData } })}
          >
            <span className="tab-icon-circle">
              <ChartIcon />
            </span>
            <span className="tab-label">Comparar perfiles</span>
          </button>

          <button type="button" className="dashboard-tab">
            <span className="tab-icon-circle">
              <BellIcon />
            </span>
            <span className="tab-label">Alertas y notificaciones</span>
          </button>
        </nav>

        {/* ── Resumen de simulación ────────────────────────────── */}
        <section className="dashboard-summary">
          <h3 className="summary-title">Resumen de simulación</h3>

          <div className="summary-grid">
            <div className="summary-item">
              <span className="summary-label">Aporte mensual</span>
              <span className="summary-value">{formatCOP(aporteMensual)}</span>
            </div>

            <div className="summary-item">
              <span className="summary-label">Horizonte</span>
              <span className="summary-value">{horizonte} años</span>
            </div>

            <div className="summary-item">
              <span className="summary-label">Perfil</span>
              <span className="summary-value">{perfil}</span>
            </div>

            <div className="summary-item summary-item--highlight">
              <span className="summary-label">Valor final estimado</span>
              <span className="summary-value summary-value--big">
                {formatCOP(valorFinal)}
              </span>
            </div>
          </div>
        </section>
      </main>

      {/* ── Footer ───────────────────────────────────────────────── */}
      <footer className="dashboard-footer">
        <span className="footer-classification">Clasificación - Confidencial</span>
        <img
          src={TuFuturoBlanco}
          alt="Tu futuro desde hoy"
          className="footer-logo"
        />
      </footer>
    </div>
  );
}
