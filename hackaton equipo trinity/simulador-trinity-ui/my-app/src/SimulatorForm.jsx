import { useId, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./SimulatorForm.css";
import LogoProte from "./assets/LogoProte.png";
import TuFuturoBlanco from "./assets/TuFuturoBlanco.png";

const investmentProfiles = ["Conservador", "Moderado", "Agresivo"];

export default function SimulatorForm() {
  const navigate = useNavigate();
  const currentAgeId = useId();
  const retirementAgeId = useId();
  const monthlyContributionId = useId();
  const annualIncreaseId = useId();

  const [formData, setFormData] = useState({
    currentAge: "35",
    retirementAge: "55",
    monthlyContribution: "$ 1.000.000",
    annualIncrease: 0,
    profile: "Moderado",
  });

  const handleChange = (field) => (event) => {
    setFormData((current) => ({
      ...current,
      [field]: event.target.value,
    }));
  };

  const handleSimulate = () => {
    navigate("/dashboard", { state: formData });
  };

  return (
    <main className="simulator-page">
      <section className="simulator-card">
        <header className="simulator-header">
          <img src={LogoProte} alt="Proteccion" className="simulator-logo" />
          <h1>Simula tu pensión voluntaria</h1>
          <p>Configura tus datos para estimar un escenario de ahorro alineado con tu perfil.</p>
        </header>

        <form className="simulator-form">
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

          <div className="simulator-actions">
            <button type="button" className="simulate-button" onClick={handleSimulate}>
              Simular escenario
            </button>
            <img
              src={TuFuturoBlanco}
              alt="Tu Futuro desde hoy"
              className="simulator-actions-logo"
            />
          </div>
        </form>
      </section>
    </main>
  );
}