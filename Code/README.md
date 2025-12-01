# 📊 Sistema de Análisis de Declaraciones Patrimoniales

Sistema automatizado para el análisis, procesamiento y detección de anomalías en declaraciones patrimoniales de servidores públicos. El sistema procesa archivos JSON grandes, calcula crecimientos de ingresos, detecta patrones anómalos usando machine learning y genera alertas automáticas.

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [Estructura del Código](#-estructura-del-código)
- [Funciones Principales](#-funciones-principales)
- [Tipos de Análisis](#-tipos-de-análisis)
- [Alertas Generadas](#-alertas-generadas)
- [Archivos Generados](#-archivos-generados)
- [Metodología](#-metodología)
- [Parámetros y Umbrales](#-parámetros-y-umbrales)
- [Troubleshooting](#-troubleshooting)

---

## ✨ Características

- ✅ **Procesamiento de archivos grandes**: Maneja archivos JSON de hasta 23GB usando streaming
- ✅ **Cálculo automático de crecimientos**: Calcula tasas de crecimiento año a año
- ✅ **Detección de anomalías con ML**: Usa One-Class SVM para identificar patrones anómalos
- ✅ **Múltiples tipos de alertas**: Detecta inconsistencias, valores fuera de rango, y más
- ✅ **Procesamiento paralelo**: Acelera el procesamiento usando múltiples núcleos
- ✅ **Bases de datos organizadas**: Separa resultados por tipo de alerta
- ✅ **Compatibilidad flexible**: Funciona con o sin sklearn (usa métodos alternativos)

---

## 🔧 Requisitos

- Python 3.7 o superior
- Mínimo 8GB de RAM (recomendado 16GB para archivos grandes)
- Espacio en disco suficiente para archivos de salida

---

## 📦 Instalación

### 1. Clonar o descargar el repositorio

```bash
cd https://github.com/Antoniowtd/Dataton-2025---Tortilla-con-sal.git
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### Dependencias principales:

- `pandas` - Manipulación de datos
- `numpy` - Cálculos numéricos
- `tqdm` - Barras de progreso
- `openpyxl` - Lectura/escritura de Excel
- `ijson` - Procesamiento de JSON grandes

### Dependencias opcionales (recomendadas):

- `scikit-learn` - Machine Learning (One-Class SVM)
- `matplotlib` - Visualización
- `seaborn` - Visualización avanzada

**Nota**: Si `scikit-learn` no está disponible, el sistema usa métodos estadísticos alternativos (Z-score).

---

## 🚀 Uso

### Uso básico

```python
from analizar_declaraciones import analizar_declaraciones

# Ejecutar análisis
archivo_json = 'declaraciones/AGUASCALIENTEScompleto.json'
archivo_excel = 'analisis_declaraciones.xlsx'

df = analizar_declaraciones(archivo_json, archivo_excel)
```

### Uso desde línea de comandos

```bash
python analizar_declaraciones.py
```

El script procesará el archivo configurado en la línea 1096 del código.

### Personalizar número de workers

```python
# Usar 4 workers para procesamiento paralelo
df = analizar_declaraciones(archivo_json, archivo_excel, num_workers=4)
```

---

## 🏗️ Estructura del Código

### Archivos principales

```
S1-Data/
├── analizar_declaraciones.py    # Script principal de procesamiento
├── analisis.ipynb                # Notebook para análisis exploratorio
├── requirements.txt              # Dependencias del proyecto
└── README.md                     # Este archivo
```

### Módulos del sistema

El código está organizado en los siguientes módulos:

1. **Extracción de datos** (líneas 19-221)
2. **Normalización y limpieza** (líneas 435-463)
3. **Cálculo de crecimientos** (líneas 466-920)
4. **Detección de anomalías** (líneas 821-913)
5. **Verificación de alertas** (líneas 549-731)
6. **Organización y almacenamiento** (líneas 733-809)
7. **Función principal** (líneas 1106-1091)

---

## 🔍 Funciones Principales

### 1. `procesar_declaracion(declaracion)`

**Líneas**: 230-432

**Propósito**: Extrae y estructura los datos de una declaración individual del JSON.

**Parámetros**:

- `declaracion`: Diccionario con los datos de una declaración

**Retorna**: Diccionario con los datos estructurados o `None` si hay error

**Campos extraídos**:

- Identificación (id, tipo, institución, año, mes)
- Datos personales (nombre, apellidos)
- Ingresos (remuneración, otros ingresos, totales)
- Bienes (vehículos, inmuebles)
- Actividades económicas (con conteos y máximos)

---

### 2. `calcular_crecimientos(df, num_workers=None)`

**Líneas**: 995-920

**Propósito**: Calcula las tasas de crecimiento año a año para cada variable de ingreso.

**Parámetros**:

- `df`: DataFrame con todas las declaraciones
- `num_workers`: Número de procesos paralelos (None = automático)

**Retorna**: DataFrame con columnas de crecimiento agregadas

**Proceso**:

1. Filtra solo declaraciones MODIFICACIÓN
2. Ordena por `id_persona` y `anio` (orden cronológico)
3. Para cada persona, calcula crecimiento comparando con el año anterior inmediato
4. Fórmula: `((valor_actual - valor_anterior) / valor_anterior) * 100`

**Variables calculadas**:

- `Crecimiento` (ingresoNetoDeclarante)
- `remuneracionCargoPublico_crecimiento`
- `otrosIngresosTotal_crecimiento`
- `totalIngresosNetos_crecimiento`

---

### 3. `calcular_rangos_normales_crecimientos(df)`

**Líneas**: 821-913

**Propósito**: Establece rangos normales para los crecimientos usando machine learning o estadística.

**Parámetros**:

- `df`: DataFrame con declaraciones y crecimientos calculados

**Retorna**: Diccionario con rangos (percentil 5 y 95) para cada columna

**Proceso detallado**:

#### Fase 1: Preparación de datos

1. Filtra solo MODIFICACIÓN con crecimientos válidos
2. Convierte valores a numérico (maneja 'N/A' y None)
3. Limpia datos incompletos (elimina NaN)
4. Valida muestra mínima (mínimo 10 registros)

#### Fase 2: Detección de anomalías

**Método A: One-Class SVM** (si sklearn está disponible)

1. Estandariza los datos (media=0, std=1)
2. Entrena One-Class SVM con kernel RBF
   - Parámetros: `nu=0.05` (espera 5% de anomalías), `gamma='auto'`
3. Predice anomalías (1 = anómalo, 0 = normal)
4. Filtra solo datos normales

**Método B: Z-score** (si sklearn no está disponible)

1. Calcula Z-scores para cada variable
2. Identifica anomalías (Z-score > 3.0)
3. Filtra solo datos normales

#### Fase 3: Cálculo de rangos

1. Calcula percentiles 5% y 95% para cada columna
2. Almacena rangos en diccionario
3. Retorna rangos normales

**Ejemplo de resultado**:

```python
{
    'Crecimiento': {
        'percentil_5': -58.45,
        'percentil_95': 252.31
    },
    'remuneracionCargoPublico_crecimiento': {
        'percentil_5': -43.70,
        'percentil_95': 598.69
    },
    ...
}
```

---

### 4. `verificar_crecimientos_fuera_rango(df, rangos_normales)`

**Líneas**: 916-975

**Propósito**: Verifica si los crecimientos están fuera del rango normal y genera alertas.

**Parámetros**:

- `df`: DataFrame con declaraciones
- `rangos_normales`: Diccionario con rangos calculados

**Retorna**: DataFrame modificado con alertas en `mensajeError`

**Proceso**:

1. Para cada declaración MODIFICACIÓN
2. Compara cada crecimiento con su rango normal (percentil 5-95)
3. Si está fuera del rango, agrega alerta: `"El crecimiento de {variable} esta fuera del rango"`
4. Agrega alertas a la columna `mensajeError`

---

### 5. `verificar_alertas(df, num_workers=None)`

**Líneas**: 646-731

**Propósito**: Verifica múltiples tipos de alertas usando procesamiento paralelo.

**Parámetros**:

- `df`: DataFrame con declaraciones
- `num_workers`: Número de procesos paralelos

**Retorna**: DataFrame con columna `mensajeError` actualizada

**Tipos de alertas verificadas**:

1. **Salario fuera de rango**: Mínimo o máximo según año y tipo
2. **Inconsistencias en sumas**: Verifica que las sumas sean correctas
3. **Más de 3 vehículos**: Alerta por exceso de vehículos
4. **Incrementos anómalos**: Vehículos o inmuebles incrementados >1 por año
5. **ID duplicado**: Detecta IDs de declaración repetidos
6. **Registro no actualizado**: Última declaración no es CONCLUSIÓN y es antigua

---

### 6. `analizar_declaraciones(archivo_json, archivo_excel, num_workers=None)`

**Líneas**: 1106-1091

**Propósito**: Función principal que ejecuta todo el proceso de análisis.

**Parámetros**:

- `archivo_json`: Ruta al archivo JSON de declaraciones
- `archivo_excel`: Ruta donde se guardará el Excel
- `num_workers`: Número de procesos paralelos (None = automático)

**Retorna**: DataFrame con todos los resultados

**Flujo completo**:

1. Lee archivo JSON
2. Procesa declaraciones en paralelo
3. Asigna IDs de persona
4. Calcula crecimientos
5. Calcula rangos normales
6. Verifica crecimientos fuera del rango
7. Verifica todas las alertas
8. Guarda resultados en Excel y SQLite
9. Separa y guarda alertas por tipo

---

## 📊 Tipos de Análisis

### 1. Análisis Estadísticos

#### Análisis Descriptivo

- Medidas de tendencia central (media, mediana)
- Medidas de dispersión (desviación estándar)
- Percentiles (5%, 25%, 75%, 95%)

#### Análisis de Z-score

- Calcula desviaciones estándar desde la media
- Umbral: Z-score > 3.0
- Usado como alternativa cuando sklearn no está disponible

#### Análisis de Percentiles

- Ordena datos y calcula percentiles 5 y 95
- Define rangos normales (90% de datos normales)

### 2. Análisis Comparativos

#### Comparación Temporal

- Compara valores del mismo declarante entre años consecutivos
- Calcula tasas de crecimiento
- Solo para declaraciones MODIFICACIÓN

#### Comparación con Rangos Normales

- Compara cada crecimiento con percentiles 5-95
- Identifica valores fuera del rango normal

#### Comparación con Parámetros de Referencia

- Compara con umbrales fijos (salarios mínimos/máximos)
- Compara con estándares (número de vehículos)

### 3. Machine Learning

#### One-Class SVM

- Algoritmo de aprendizaje no supervisado
- Aprende una "frontera" que encierra datos normales
- Detecta anomalías multivariadas
- Parámetros: `kernel='rbf'`, `nu=0.05`, `gamma='auto'`

---

## 🚨 Alertas Generadas

### Clasificación por Categoría

#### Alertas de Vehículos

- `"Se encuentra fuera del parametro de referencia"` - Más de 3 vehículos
- `"El incremento se encuentra fuera del parametro de referencia"` - Incremento >1 vehículo/año

#### Alertas de Ingresos

- `"El ingreso del declarante es menor al salario minimo"`
- `"El ingreso del declarante es mayor al salario maximo"`
- `"Los valores no son concordantes"` - Sumas inconsistentes
- `"El crecimiento de {variable} esta fuera del rango"` - Crecimiento anómalo

#### Alertas de Integridad

- `"El id de la declaracion se repite"` - ID duplicado
- `"No cuenta con un registro actualizado"` - Declaración antigua

### Clasificación por Severidad

- **Alta**: Salario fuera de rango, crecimientos extremos, IDs duplicados
- **Media**: Inconsistencias en sumas, incrementos anómalos, más de 3 vehículos
- **Baja**: Registro no actualizado (puede ser temporal)

---

## 📁 Archivos Generados

El sistema genera los siguientes archivos:

### Archivos principales

- `analisis_declaraciones.xlsx` - Resultados completos en Excel
- `analisis_declaraciones.db` - Base de datos SQLite con todos los datos

### Archivos de alertas

- `analisis_declaraciones_alertas.db` - Todas las alertas
- `analisis_declaraciones_alertas_vehiculos.db` - Alertas de vehículos
- `analisis_declaraciones_alertas_ingresos.db` - Alertas de ingresos
- `analisis_declaraciones_alertas_crecimiento.db` - Alertas de crecimiento fuera del rango

### Estructura de las bases de datos

Todas las bases de datos SQLite contienen tablas con las siguientes columnas principales:

- Identificación: `id`, `tipo`, `institucion`, `anio`, `mes`, `id_persona`
- Datos personales: `nombre`, `primerApellido`, `segundoApellido`
- Ingresos: `remuneracionCargoPublico`, `otrosIngresosTotal`, `ingresoNetoDeclarante`, `totalIngresosNetos`
- Crecimientos: `Crecimiento`, `remuneracionCargoPublico_crecimiento`, etc.
- Bienes: `vehiculo`, `bienInmueble`
- Alertas: `mensajeError`

---

## 🔬 Metodología

### Flujo del Proceso

```
1. INGRESO DE DECLARACIONES
   ↓
2. PROCESAMIENTO AUTOMÁTICO
   ├─ Extracción de datos
   ├─ Normalización
   └─ Cálculo de crecimientos
   ↓
3. DETECCIÓN DE PATRONES
   ├─ Análisis estadístico (One-Class SVM o Z-score)
   └─ Establecimiento de rangos normales
   ↓
4. GENERACIÓN DE ALERTAS
   ├─ Verificación de reglas de negocio
   ├─ Verificación de integridad
   └─ Verificación de crecimientos
   ↓
5. REVISIÓN POR AUTORIDAD
   ↓
6. SOLICITUD DE ACLARACIÓN (si aplica)
```

### Detección de Rangos Normales

El proceso de detección de rangos normales sigue estos pasos:

1. **Separar lo normal de lo anómalo**: Usa One-Class SVM o Z-score para identificar patrones anómalos
2. **Analizar solo datos normales**: Ignora anomalías para no distorsionar los rangos
3. **Calcular percentiles**: Calcula percentiles 5% y 95% de los datos normales
4. **Establecer rangos**: El rango normal contiene el 90% de los datos normales

**Ventaja**: Los rangos se adaptan automáticamente a los datos reales, sin necesidad de umbrales manuales.

---

## ⚙️ Parámetros y Umbrales

### Salarios Mínimos por Año

| Año  | Salario Mínimo Diario (MXN) |
| ---- | --------------------------- |
| 2020 | 123.22                      |
| 2021 | 141.70                      |
| 2022 | 172.87                      |
| 2023 | 207.44                      |
| 2024 | 248.93                      |
| 2025 | 278.80                      |

### Factores Integradores

- 2020-2022: 1.0452
- 2023-2025: 1.0493

### Cálculo de Salario Mínimo

- **INICIAL**: `salario_minimo * factor_integrador * 30` (mensual)
- **MODIFICACIÓN**: `salario_minimo * factor_integrador * 365` (anual)
- **CONCLUSIÓN**: No se verifica

### Salario Máximo

- Salario máximo mensual: 133,000 MXN
- Salario máximo anual: 2,171,364 MXN

### Parámetros de Bienes

- **Vehículos**: Umbral de alerta >3 vehículos, incremento máximo 1/año
- **Bienes inmuebles**: Incremento máximo 1 propiedad/año

### Parámetros Estadísticos

- **One-Class SVM**: `nu=0.05` (espera 5% de anomalías), `gamma='auto'`
- **Z-score**: Umbral 3.0 desviaciones estándar
- **Rangos normales**: Percentiles 5% y 95%

### Tolerancias

- **Verificación de sumas**: ±2 unidades (para redondeo)
- **Mínimo de datos**: 10 registros MODIFICACIÓN con crecimientos completos

---

## 🔧 Troubleshooting

### Error: MemoryError al leer JSON

**Solución**: El sistema usa `ijson` para procesamiento streaming. Si el archivo es muy grande, el sistema procesa en chunks automáticamente.

### Error: sklearn no disponible

**Solución**: El sistema usa métodos estadísticos alternativos (Z-score) automáticamente. No es necesario instalar sklearn, pero se recomienda para mejor detección de anomalías.

### Error: NumPy 2.x incompatibilidad

**Solución**: Si encuentras errores con NumPy 2.x y sklearn/seaborn:

```bash
pip install "numpy<2.0" "scikit-learn<1.4"
```

### Error: No se calculan rangos normales

**Causa**: Menos de 10 declaraciones MODIFICACIÓN con crecimientos completos.

**Solución**: Verifica que haya suficientes datos. El sistema requiere mínimo 10 registros para análisis estadístico.

### Procesamiento muy lento

**Solución**:

- Aumenta el número de workers: `analizar_declaraciones(..., num_workers=8)`
- Verifica que tengas suficientes recursos (RAM, CPU)

---

## 📝 Ejemplos de Uso

### Ejemplo 1: Análisis básico

```python
from analizar_declaraciones import analizar_declaraciones

df = analizar_declaraciones(
    'declaraciones/AGUASCALIENTEScompleto.json',
    'resultados.xlsx'
)

print(f"Total de declaraciones: {len(df)}")
print(f"Declaraciones con alertas: {len(df[df['mensajeError'].notna()])}")
```

### Ejemplo 2: Consultar alertas de crecimiento

```python
import sqlite3
import pandas as pd

# Conectar a base de datos de alertas de crecimiento
conn = sqlite3.connect('analisis_declaraciones_alertas_crecimiento.db')
df_alertas = pd.read_sql_query("SELECT * FROM alertas_crecimiento", conn)
conn.close()

# Ver alertas
print(df_alertas[['id', 'nombre', 'primerApellido', 'mensajeError']].head())
```

### Ejemplo 3: Filtrar por tipo de alerta

```python
# Alertas de vehículos
df_vehiculos = df[df['mensajeError'].str.contains('vehiculo|parametro', case=False, na=False)]

# Alertas de crecimiento
df_crecimiento = df[df['mensajeError'].str.contains('crecimiento.*fuera del rango', case=False, na=False)]
```

---

## 🔒 Seguridad y Resguardo de Datos

### Manejo de Datos Sensibles

- Los datos se procesan localmente (sin transmisión por red)
- Los archivos se guardan en el directorio de trabajo
- Se recomienda proteger los archivos generados con permisos adecuados

### Recomendaciones

- Control de acceso: Limitar quién puede ejecutar el script
- Respaldo: Hacer copias de seguridad de los archivos .db y .xlsx
- Cifrado: Considerar cifrar archivos con datos sensibles
- Eliminación segura: Eliminar archivos de forma segura cuando ya no se necesiten

---

## 📚 Referencias

### Librerías Utilizadas

- [Pandas](https://pandas.pydata.org/) - Manipulación de datos
- [NumPy](https://numpy.org/) - Cálculos numéricos
- [scikit-learn](https://scikit-learn.org/) - Machine Learning
- [ijson](https://github.com/ICRAR/ijson) - Procesamiento de JSON streaming

### Conceptos Clave

- **One-Class SVM**: Algoritmo de detección de anomalías
- **Percentiles**: Medidas estadísticas de posición
- **Z-score**: Medida de desviación estándar

---

**Última actualización**: 2025
