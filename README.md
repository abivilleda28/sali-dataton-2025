# SALI — Sistema de Análisis de Alertas

Dashboard web para el **análisis y detección de anomalías en declaraciones patrimoniales** de servidores públicos. Proyecto desarrollado durante el [**Datatón 2025**](https://dataton2025.plataformadigitalnacional.org/) de la Plataforma Digital Nacional, por el equipo **Tortilla con sal**.

🔗 **Demo en vivo:** https://abivilleda28.github.io/Dataton-2025---Tortilla-con-sal/

---

## ⚠️ Aviso sobre los datos

> **Los datos que se muestran en esta demo son HIPOTÉTICOS y fueron generados únicamente con fines ilustrativos.**
>
> Este despliegue **no contiene ni expone datos reales** de declaraciones patrimoniales ni información personal de servidor público alguno. Las instituciones, cifras, marcas de vehículos y porcentajes de anomalías del dashboard son valores de muestra inventados (ver `components/staticData.js`), pensados solo para demostrar el funcionamiento de la interfaz.
>
> El motor de análisis real (procesamiento de las bases de datos originales) vive en el backend y no forma parte de este sitio estático.

---

## 🧩 ¿Qué hace el proyecto?

SALI procesa declaraciones patrimoniales y genera **alertas automáticas** ante posibles inconsistencias:

- 🚗 **Vehículos no declarados** o con datos inconsistentes
- 📈 **Crecimientos patrimoniales** fuera de rango
- 💰 **Anomalías en ingresos** declarados
- 📊 Detección estadística de valores atípicos (método IQR / One-Class SVM)

La interfaz presenta estos hallazgos en **dashboards interactivos** con gráficas de barras, pastel y comparativas entre bases de datos.

## 🛠️ Tecnologías

| Capa | Stack |
|------|-------|
| Frontend | Next.js (App Router), React, Tailwind CSS v4, Recharts |
| Backend  | FastAPI, pandas, SQLite |
| Análisis | Python, scikit-learn (One-Class SVM), procesamiento por streaming |
| Deploy   | GitHub Actions → GitHub Pages (exportación estática) |

## 💻 Ejecutar en local

**Frontend (Next.js):**
```bash
npm install
npm run dev
```
Abre http://localhost:3000

**Backend (FastAPI) — opcional, para usar datos reales:**
```bash
cd backend
pip install fastapi uvicorn pandas
python -m uvicorn main:app --reload
```
API en http://localhost:8000

> Nota: el sitio publicado en GitHub Pages usa los datos hipotéticos de `components/staticData.js`.
> Para conectar el backend real, ajusta las llamadas en los componentes del dashboard.

## 📁 Estructura

```
├── app/              # Páginas de Next.js (App Router)
├── components/       # Componentes React + datos de muestra (staticData.js)
├── backend/          # API FastAPI (análisis real, no se despliega en Pages)
├── Code/             # Script de análisis y detección de anomalías (Python)
├── public/           # Imágenes y recursos estáticos
└── .github/workflows/pages.yml   # Despliegue automático a GitHub Pages
```

## 👥 Créditos — Equipo "Tortilla con sal"

Proyecto colaborativo desarrollado para el [Datatón 2025](https://dataton2025.plataformadigitalnacional.org/) de la Plataforma Digital Nacional:

- **Abigail Flores Villeda** — [@abivilleda28](https://github.com/abivilleda28)
- **Antonio** — [@Antoniowtd](https://github.com/Antoniowtd)
- **César Martínez**

La autoría del proyecto es compartida por todo el equipo.

---

### Nota sobre este repositorio

Este repositorio es una versión **independiente y adaptada para portafolio** del proyecto original del datatón, con los datos reemplazados por datos hipotéticos y ajustes para su publicación como sitio estático.
