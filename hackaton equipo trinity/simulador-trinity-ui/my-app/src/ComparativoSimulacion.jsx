import React from 'react';
// 1. IMPORTA TU LOGO AQUÍ
import logoProteccion from './assets/LogoProte.png'; 

const ComparativoSimulacion = ({ datosExternos }) => {
  const datos = datosExternos || {
    conservador: 295577516,
    moderadoRentabilidad: "85%",
    agresivoRentabilidad: "125%",
    agresivoRiesgo: "Alto"
  };

  return (
    <div style={{
      maxWidth: '900px',
      margin: '20px auto',
      padding: '40px',
      backgroundColor: '#ffffff',
      borderRadius: '15px',
      boxShadow: '0 4px 25px rgba(0,0,0,0.1)',
      fontFamily: 'Segoe UI, Roboto, sans-serif',
      color: '#333'
    }}>
      
      {/* HEADER CON LOGO */}
      <div style={{ marginBottom: '40px' }}>
        <img 
          src={logoProteccion} 
          alt="Logo Protección" 
          style={{ height: '60px', width: 'auto', marginBottom: '10px' }} 
        />
        <p style={{ 
          color: '#0033a0', 
          fontSize: '14px', 
          fontStyle: 'italic', 
          margin: '0',
          paddingLeft: '5px' 
        }}>Una empresa SURA</p>
      </div>

      <h2 style={{ fontSize: '26px', fontWeight: 'bold', marginBottom: '35px', color: '#002d72' }}>
        Compara perfiles de inversión
      </h2>

      {/* ÁREA DE LA GRÁFICA */}
      <div style={{
        height: '250px',
        display: 'flex',
        alignItems: 'flex-end',
        justifyContent: 'space-around',
        backgroundColor: '#f8fafc',
        borderBottom: '2px solid #e2e8f0',
        padding: '20px 60px',
        marginBottom: '40px',
        borderRadius: '12px',
        position: 'relative'
      }}>
        {/* Barra Conservador */}
        <div style={{ textAlign: 'center', zIndex: 2 }}>
          <div style={{ width: '70px', height: '110px', backgroundColor: '#ffed00', borderRadius: '6px 6px 0 0', boxShadow: '0 4px 8px rgba(0,0,0,0.1)' }}></div>
          <p style={{ fontSize: '11px', fontWeight: 'bold', color: '#64748b', marginTop: '12px' }}>CONSERVADOR</p>
        </div>
        
        {/* Barra Agresivo */}
        <div style={{ textAlign: 'center', zIndex: 2 }}>
          <div style={{ width: '70px', height: '190px', backgroundColor: '#0033a0', borderRadius: '6px 6px 0 0', boxShadow: '0 4px 8px rgba(0,0,0,0.1)' }}></div>
          <p style={{ fontSize: '11px', fontWeight: 'bold', color: '#64748b', marginTop: '12px' }}>AGRESIVO</p>
        </div>
      </div>

      {/* BLOQUES DE DATOS */}
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        borderTop: '1px solid #edf2f7', 
        paddingTop: '35px',
        gap: '20px'
      }}>
        <div style={{ flex: 1 }}>
          <h3 style={{ margin: '0 0 10px 0', fontSize: '18px', color: '#1a202c' }}>Conservador</h3>
          <p style={{ fontSize: '12px', color: '#718096', margin: '0' }}>Valor final estimado</p>
          <p style={{ fontSize: '24px', fontWeight: '900', color: '#0033a0', margin: '5px 0' }}>
            ${datos.conservador?.toLocaleString('es-CO')}
          </p>
        </div>

        <div style={{ flex: 1, borderLeft: '1px solid #edf2f7', borderRight: '1px solid #edf2f7', padding: '0 25px' }}>
          <h3 style={{ margin: '0 0 10px 0', fontSize: '18px', color: '#1a202c' }}>Moderado</h3>
          <p style={{ fontSize: '12px', color: '#718096', margin: '0' }}>Rentabilidad estimada</p>
          <p style={{ fontSize: '24px', fontWeight: '900', color: '#0033a0', margin: '5px 0' }}>
            {datos.moderadoRentabilidad}
          </p>
        </div>

        <div style={{ flex: 1 }}>
          <h3 style={{ margin: '0 0 10px 0', fontSize: '18px', color: '#1a202c' }}>Agresivo</h3>
          <p style={{ fontSize: '12px', color: '#718096', margin: '0' }}>Rentabilidad / Riesgo</p>
          <p style={{ fontSize: '24px', fontWeight: '900', color: '#0033a0', margin: '5px 0' }}>
            {datos.agresivoRentabilidad} <span style={{fontSize: '14px', color: '#dc2626', verticalAlign: 'middle'}}>( {datos.agresivoRiesgo} )</span>
          </p>
        </div>
      </div>

      {/* BOTONES */}
      <div style={{ marginTop: '50px', display: 'flex', gap: '15px' }}>
        <button style={{
          backgroundColor: '#ffed00',
          color: '#0033a0',
          border: 'none',
          padding: '16px 32px',
          borderRadius: '10px',
          fontWeight: 'bold',
          fontSize: '15px',
          cursor: 'pointer',
          transition: '0.2s shadow'
        }}>Guardar simulación</button>
        
        <button style={{
          backgroundColor: '#0033a0',
          color: '#fff',
          border: 'none',
          padding: '16px 32px',
          borderRadius: '10px',
          fontWeight: 'bold',
          fontSize: '15px',
          cursor: 'pointer'
        }}>Exportar PDF</button>
      </div>

      {/* FOOTER */}
      <div style={{ 
        marginTop: '50px', 
        borderTop: '1px solid #edf2f7', 
        paddingTop: '25px', 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center' 
      }}>
        <span style={{ fontSize: '10px', color: '#cbd5e1', letterSpacing: '2px', fontWeight: 'bold' }}>CLASIFICACIÓN – CONFIDENCIAL</span>
        <span style={{ color: '#0033a0', fontStyle: 'italic', fontWeight: 'bold', fontSize: '20px' }}>Tu futuro desde hoy</span>
      </div>
    </div>
  );
};

export default ComparativoSimulacion;