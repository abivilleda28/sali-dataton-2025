// ============================================================================
// DATOS ESTÁTICOS PARA EL DESPLIEGUE EN GITHUB PAGES
// ----------------------------------------------------------------------------
// GitHub Pages es un hosting 100% ESTÁTICO: no puede correr el backend FastAPI.
// Por eso los dashboards leen los datos desde este archivo en vez de hacer
// fetch a http://localhost:8000.
//
// 👉 Estos son DATOS DE MUESTRA para que el portafolio se vea completo.
//    Para usar tus datos reales:
//      1. Corre tu backend local:  cd backend && uvicorn main:app --reload
//      2. Abre cada endpoint en el navegador y copia el JSON:
//           /api/database-names
//           /api/dashboard-stats
//           /api/database/<nombre>/charts
//           /api/database/<nombre>/anomalies
//           /api/database/<nombre>/stats
//      3. Pega los resultados aquí abajo respetando la misma estructura.
// ============================================================================

// GET /api/database-names  ->  { databases: [...] }
export const DATABASE_NAMES = [
  'alertas_vehiculos',
  'alertas_crecimiento',
  'alertas_ingresos',
  'alertas_vehiculos_extra',
];

// GET /api/dashboard-stats  (pestaña "Alertas Vehículos")
export const DASHBOARD_STATS = {
  alertas_por_institucion: [
    { institucion: 'Secretaría de Salud', count: 142 },
    { institucion: 'Secretaría de Educación', count: 118 },
    { institucion: 'Secretaría de Seguridad', count: 97 },
    { institucion: 'Fiscalía General', count: 84 },
    { institucion: 'Secretaría de Finanzas', count: 73 },
    { institucion: 'Secretaría de Obras', count: 61 },
    { institucion: 'Secretaría de Bienestar', count: 55 },
    { institucion: 'Instituto Electoral', count: 42 },
    { institucion: 'Secretaría de Movilidad', count: 38 },
    { institucion: 'Secretaría de Cultura', count: 29 },
  ],
  tipos_anomalias: [
    { tipo: 'Vehículo no declarado', count: 96 },
    { tipo: 'Valor fuera de rango', count: 74 },
    { tipo: 'Dato faltante', count: 58 },
    { tipo: 'Marca inconsistente', count: 41 },
    { tipo: 'Año inválido', count: 33 },
    { tipo: 'Duplicado', count: 21 },
  ],
};

// GET /api/database/<nombre>/{charts,anomalies,stats}
export const DATABASE_DATA = {
  alertas_vehiculos: {
    charts: [
      {
        table: 'alertas_vehiculos',
        type: 'distribution',
        column: 'INSTITUCION',
        data: [
          { name: 'Secretaría de Salud', value: 142 },
          { name: 'Secretaría de Educación', value: 118 },
          { name: 'Secretaría de Seguridad', value: 97 },
          { name: 'Fiscalía General', value: 84 },
          { name: 'Secretaría de Finanzas', value: 73 },
          { name: 'Secretaría de Obras', value: 61 },
        ],
      },
    ],
    anomalies: {
      alertas_vehiculos: { anomaly_count: 37, total_rows: 480, anomaly_percentage: 7.71 },
    },
    stats: { alertas_vehiculos: 480 },
  },

  alertas_crecimiento: {
    charts: [
      {
        table: 'alertas_crecimiento',
        type: 'distribution',
        column: 'RANGO_CRECIMIENTO',
        data: [
          { name: '0 - 25%', value: 210 },
          { name: '25 - 50%', value: 134 },
          { name: '50 - 100%', value: 88 },
          { name: '100 - 200%', value: 47 },
          { name: '> 200%', value: 19 },
        ],
      },
    ],
    anomalies: {
      alertas_crecimiento: { anomaly_count: 66, total_rows: 498, anomaly_percentage: 13.25 },
    },
    stats: { alertas_crecimiento: 498 },
  },

  alertas_ingresos: {
    charts: [
      {
        table: 'alertas_ingresos',
        type: 'distribution',
        column: 'FUENTE_INGRESO',
        data: [
          { name: 'Sueldo público', value: 320 },
          { name: 'Actividad privada', value: 145 },
          { name: 'Inversiones', value: 78 },
          { name: 'Arrendamiento', value: 54 },
          { name: 'Otros', value: 33 },
        ],
      },
    ],
    anomalies: {
      alertas_ingresos: { anomaly_count: 52, total_rows: 630, anomaly_percentage: 8.25 },
    },
    stats: { alertas_ingresos: 630 },
  },

  alertas_vehiculos_extra: {
    charts: [
      {
        table: 'alertas_vehiculos_extra',
        type: 'distribution',
        column: 'MARCA',
        data: [
          { name: 'Nissan', value: 88 },
          { name: 'Volkswagen', value: 71 },
          { name: 'Toyota', value: 64 },
          { name: 'Chevrolet', value: 59 },
          { name: 'Kia', value: 41 },
          { name: 'Mazda', value: 30 },
        ],
      },
    ],
    anomalies: {
      alertas_vehiculos_extra: { anomaly_count: 29, total_rows: 353, anomaly_percentage: 8.22 },
    },
    stats: { alertas_vehiculos_extra: 353 },
  },
};
