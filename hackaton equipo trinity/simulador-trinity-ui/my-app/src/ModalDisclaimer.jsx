// src/components/ModalDisclaimer.jsx
import React from 'react';
import './ModalDisclaimer.css';

const ModalDisclaimer = ({ isOpen, onClose }) => {
  if (!isOpen) return null; // Si no está abierto, no renderiza nada

  return (
    <div className="modal-overlay">
      <div className="modal-container">
        <div className="modal-header">
          <h2>Consentimiento Informado</h2>
        </div>
        <div className="modal-body">
          <p>
            <strong>Importante:</strong> Este simulador es una herramienta informativa. 
            Los resultados son estimaciones y no garantizan rentabilidad. 
            Recuerda que toda inversión implica riesgos y los resultados pueden variar. 
            Te recomendamos analizar bien tus decisiones o consultar con un asesor financiero.
          </p>
        </div>
        <div className="modal-footer">
          <button className="btn-accept" onClick={onClose}>
            Acepto y Continuar
          </button>
        </div>
      </div>
    </div>
  );
};

export default ModalDisclaimer;