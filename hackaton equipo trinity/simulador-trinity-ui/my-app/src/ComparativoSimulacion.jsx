import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import "./ComparativoSimulacion.css";
import LogoProte from "./assets/LogoProte.png";
import TuFuturoBlanco from "./assets/TuFuturoBlanco.png";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

/* ── Formato COP ─────────────────────────────────────────────────── */
function formatCOP(value) {
  if (value == null) return "—";
  return (
    "$ " + Number(value).toLocaleString("es-CO", { maximumFractionDigits: 0 })
  );
}

/* ── Etiquetas de riesgo ─────────────────────────────────────────── */
function riskLabel(pct) {
  if (pct <= 5) return "Bajo";
  if (pct <= 8) return "Medio";
  return "Alto";
}

function riskClass(pct) {
  if (pct <= 5) return "risk-low";
  if (pct <= 8) return "risk-mid";
  return "risk-high";
}

/* ── Colores por perfil ──────────────────────────────────────────── */
const PROFILE_COLORS = {
  conservador: "#ffed00",
  moderado: "#0033a0",
  agresivo: "#e63946",
};

/* ═════════════════════════════════════════════════════════════════ */
export default function ComparativoSimulacion({ authToken }) {
  const location = useLocation();
  const navigate = useNavigate();

  const formData = location.state?.formData ?? {};
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const currentAge = formData.currentAge ?? 35;
    const retirementAge = formData.retirementAge ?? 55;
    const monthly = formData.monthlyContribution ?? "1000000";
    const increase = formData.annualIncrease ?? 0;

    const params = new URLSearchParams({
      currentAge: String(currentAge),
      retirementAge: String(retirementAge),
      monthlyContribution: String(monthly),
      annualIncrease: String(increase),
    });

    fetch(`${API_BASE_URL}/simulation/compare?${params}`, {
      headers: authToken ? { Authorization: `Bearer ${authToken}` } : undefined,
    })
      .then((res) => {
        if (!res.ok) throw new Error("Error al comparar perfiles");
        return res.json();
      })
      .then((data) => setComparison(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  /* ── Máximo capital para escalar barras ─────────────────────── */
  const maxCapital =
    comparison?.perfiles.reduce(
      (m, p) => Math.max(m, p.capital_proyectado),
      0
    ) ?? 1;

  return (
    <div className="compare-page">
      {/* Header */}
      <header className="compare-header">
        <img src={LogoProte} alt="Protección" className="compare-header-logo" />
      </header>

      <main className="compare-content">
        <button
          type="button"
          className="compare-back"
          onClick={() => navigate(-1)}
        >
          ← Volver
        </button>

        <h2 className="compare-title">Compara perfiles de inversión</h2>

        {loading && <p className="compare-loading">Calculando escenarios…</p>}
        {error && <p className="compare-error">{error}</p>}

        {comparison && (
          <>
            {/* ── Contexto ──────────────────────────────────── */}
            <p className="compare-context">
              Edad {comparison.edad_actual} → {comparison.edad_retiro} años
              &nbsp;·&nbsp; Aporte {formatCOP(comparison.aporte_mensual)}/mes
              &nbsp;·&nbsp; Horizonte {comparison.horizonte_anios} años
              {comparison.incremento_anual_aporte_pct > 0 &&
                ` · Incremento ${comparison.incremento_anual_aporte_pct}%/año`}
            </p>

            {/* ── Gráfica de barras ─────────────────────────── */}
            <section className="compare-chart">
              {comparison.perfiles.map((p) => {
                const pct = (p.capital_proyectado / maxCapital) * 100;
                return (
                  <div key={p.perfil} className="chart-col">
                    <span className="chart-value">
                      {formatCOP(p.capital_proyectado)}
                    </span>
                    <div
                      className="chart-bar"
                      style={{
                        height: `${pct}%`,
                        backgroundColor:
                          PROFILE_COLORS[p.perfil] ?? "#0033a0",
                      }}
                    />
                    <span className="chart-label">
                      {p.perfil.charAt(0).toUpperCase() + p.perfil.slice(1)}
                    </span>
                  </div>
                );
              })}
            </section>

            {/* ── Tarjetas de detalle ───────────────────────── */}
            <section className="compare-cards">
              {comparison.perfiles.map((p) => (
                <div key={p.perfil} className="compare-card">
                  <div
                    className="card-accent"
                    style={{
                      backgroundColor: PROFILE_COLORS[p.perfil] ?? "#0033a0",
                    }}
                  />
                  <h3 className="card-profile">
                    {p.perfil.charAt(0).toUpperCase() + p.perfil.slice(1)}
                  </h3>
                  <p className="card-desc">{p.descripcion}</p>

                  <div className="card-row">
                    <span className="card-label">Capital proyectado</span>
                    <span className="card-amount">
                      {formatCOP(p.capital_proyectado)}
                    </span>
                  </div>
                  <div className="card-row">
                    <span className="card-label">Total aportado</span>
                    <span className="card-amount">
                      {formatCOP(p.total_aportado)}
                    </span>
                  </div>
                  <div className="card-row">
                    <span className="card-label">Rendimiento</span>
                    <span className="card-amount card-amount--green">
                      {formatCOP(p.rendimiento_estimado)}
                    </span>
                  </div>
                  <div className="card-row">
                    <span className="card-label">Rentabilidad</span>
                    <span className="card-amount">
                      {p.rentabilidad_anual_pct}% anual
                    </span>
                  </div>
                  <div className="card-row">
                    <span className="card-label">Riesgo</span>
                    <span
                      className={`card-risk ${riskClass(p.riesgo_anual_pct)}`}
                    >
                      {riskLabel(p.riesgo_anual_pct)} ({p.riesgo_anual_pct}%)
                    </span>
                  </div>
                </div>
              ))}
            </section>

            {/* ── Botones ───────────────────────────────────── */}
            <div className="compare-actions">
              <button
                type="button"
                className="compare-btn compare-btn--primary"
                onClick={() => navigate("/simulator")}
              >
                Nueva simulación
              </button>
              <button
                type="button"
                className="compare-btn compare-btn--secondary"
                onClick={() => navigate(-1)}
              >
                Volver al resumen
              </button>
            </div>
          </>
        )}
      </main>

      {/* Footer */}
      <footer className="compare-footer">
        <span className="compare-footer-class">
          Clasificación - Confidencial
        </span>
        <img
          src={TuFuturoBlanco}
          alt="Tu futuro desde hoy"
          className="compare-footer-logo"
        />
      </footer>
    </div>
  );
}