import { useId, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./SimulatorForm.css";
import LogoProte from "./assets/LogoProte.png";
import TuFuturoBlanco from "./assets/TuFuturoBlanco.png";
import ModalDisclaimer from "./ModalDisclaimer";

const investmentProfiles = ["Conservador", "Moderado", "Agresivo"];
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function SimulatorForm({ authToken, onLogout }) {
  const navigate = useNavigate();
  const currentAgeId = useId();
  const retirementAgeId = useId();
  const monthlyContributionId = useId();
  const annualIncreaseId = useId();

  const [showDisclaimer, setShowDisclaimer] = useState(true);

  const [formData, setFormData] = useState({
    currentAge: "35",
    retirementAge: "55",
    monthlyContribution: "$ 1.000.000",
    annualIncrease: 0,
    profile: "Moderado",
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [simulationResponse, setSimulationResponse] = useState(null);

  const handleChange = (field) => (event) => {
    setFormData((current) => ({
      ...current,
      [field]: event.target.value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }

    setIsSubmitting(true);
    setErrorMessage("");
    setSimulationResponse(null);

    const queryParams = new URLSearchParams({
      currentAge: formData.currentAge,
      retirementAge: formData.retirementAge,
      monthlyContribution: formData.monthlyContribution,
      annualIncrease: String(formData.annualIncrease),
      profile: formData.profile,
    });

    try {
      const response = await fetch(`${API_BASE_URL}/simulation/estimate?${queryParams.toString()}`, {
        headers: authToken
          ? {
              Authorization: `Bearer ${authToken}`,
            }
          : undefined,
      });
      const data = await response.json();

      if (!response.ok) {
        setErrorMessage(data.detail ?? "No fue posible ejecutar la simulacion.");
        return;
      }

      setSimulationResponse(data);
      // Navegar al dashboard con la respuesta de la API y los datos del formulario
      navigate("/dashboard", { state: { simulation: data, formData } });
    } catch {
      setErrorMessage("No fue posible conectar con el backend. Verifica que el servidor este activo.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="simulator-page">
      <ModalDisclaimer isOpen={showDisclaimer} onClose={() => setShowDisclaimer(false)} />
      <section className="simulator-card">
        <header className="simulator-header">
          <img src={LogoProte} alt="Proteccion" className="simulator-logo" />
          <div className="simulator-toolbar">
            <button type="button" className="simulator-logout-button" onClick={onLogout}>
              Cerrar sesion
            </button>
          </div>
          <h1>Simula tu pensión voluntaria</h1>
          <p>Configura tus datos para estimar un escenario de ahorro alineado con tu perfil.</p>
        </header>

        <form className="simulator-form" onSubmit={handleSubmit}>
          <div className="simulator-grid">
            <label className="field-group" htmlFor={currentAgeId}>
              <span>Edad actual</span>
              <input
                id={currentAgeId}
                type="number"
                min="18"
                max="80"
                value={formData.currentAge}
                onChange={handleChange("currentAge")}
              />
            </label>

            <label className="field-group" htmlFor={retirementAgeId}>
              <span>Edad de retiro</span>
              <input
                id={retirementAgeId}
                type="number"
                min="40"
                max="85"
                value={formData.retirementAge}
                onChange={handleChange("retirementAge")}
              />
            </label>

            <label className="field-group" htmlFor={monthlyContributionId}>
              <span>Aporte mensual</span>
              <input
                id={monthlyContributionId}
                type="text"
                inputMode="numeric"
                value={formData.monthlyContribution}
                onChange={handleChange("monthlyContribution")}
              />
            </label>

            <label className="field-group field-group-range" htmlFor={annualIncreaseId}>
              <span>Incremento anual del aporte</span>
              <div className="range-shell">
                <input
                  id={annualIncreaseId}
                  type="range"
                  min="0"
                  max="20"
                  step="1"
                  value={formData.annualIncrease}
                  onChange={handleChange("annualIncrease")}
                />
                <output>{formData.annualIncrease}%</output>
              </div>
            </label>
          </div>

          <fieldset className="profile-group">
            <legend>Perfil de inversión</legend>
            <div className="profile-options">
              {investmentProfiles.map((profile) => {
                const checked = formData.profile === profile;

                return (
                  <label key={profile} className={`profile-option${checked ? " is-selected" : ""}`}>
                    <input
                      type="radio"
                      name="investmentProfile"
                      value={profile}
                      checked={checked}
                      onChange={handleChange("profile")}
                    />
                    <span className="profile-indicator" aria-hidden="true" />
                    <span>{profile}</span>
                  </label>
                );
              })}
            </div>
          </fieldset>

          {errorMessage && <div className="simulator-feedback simulator-feedback-error">{errorMessage}</div>}

          {simulationResponse && (
            <div className="simulator-feedback simulator-feedback-success">
              Simulacion ejecutada correctamente y guardada en la base de datos.
            </div>
          )}

          <div className="simulator-actions">
            <button type="submit" className="simulate-button" disabled={isSubmitting}>
              {isSubmitting ? "Simulando..." : "Simular escenario"}
            </button>
            <img
              src={TuFuturoBlanco}
              alt="Tu Futuro desde hoy"
              className="simulator-actions-logo"
            />
          </div>

          {simulationResponse && (
            <section className="simulation-response" aria-live="polite">
              <h2>Respuesta JSON</h2>
              <pre>{JSON.stringify(simulationResponse, null, 2)}</pre>
            </section>
          )}
        </form>
      </section>
    </main>
  );
}