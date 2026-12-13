# Phishing Fisher

Aplicación web con **Django + DRF** en el backend y **Svelte + Tailwind CSS** en el frontend para evaluar correos electrónicos mediante dos modelos de detección de phishing y exponer una API autenticada por API Key.

## Características implementadas

- **Autenticación y registro sin verificación de correo**:
  - Registro inmediato (`POST /api/auth/register/`) con nombre completo, correo electrónico y contraseña, generando automáticamente la **API Key** (`pf_...`).
  - Inicio de sesión (`POST /api/auth/login/`) exclusivamente mediante correo electrónico y contraseña.
- **Navegación por sidebar izquierdo**:
  - **Evaluar Correo** y **Cuenta y API Key** accesibles desde la barra lateral izquierda.
- **Vista 1 — Cuenta y API Key**:
  - Muestra los datos registrados del usuario (nombre completo, correo y fecha de registro) junto a su API Key.
  - Permite mostrar/ocultar, copiar y **regenerar** la API Key (invalidando la anterior).
  - Incluye ejemplo de consumo con `curl`.
- **Vista 2 — Evaluador manual de correos**:
  - Entradas: **Asunto**, **Cuerpo**, casilla **Contiene links** (`has_links`) y casilla **Tiene archivos adjuntos** (`has_attachments`).
  - Salidas: **Probabilidad de phishing** y **estrategia más probable** (`Autoridad`, `Persuasión`, `Urgencia`).
- **API automática (`POST /api/v1/analyze/`)**:
  - Realiza exactamente la misma evaluación que la segunda vista.
  - Exige la **API Key** del usuario mediante `X-API-Key: <API_KEY>` o `Authorization: Bearer <API_KEY>`.
- **Modelos reales integrados (`models/artifacts/`)**:
  - **Etapa 1 (Probabilidad de phishing)**: `LinearSVC` sobre `TF-IDF` con filtro de términos por fuente (`mejor_modelo_ds1_robusto.joblib` del Notebook 6).
  - **Etapa 2 supervisada (Estrategia)**: `FastText` de dominio + `kNN coseno (k=3)` (`mejor_modelo_ds2.joblib` + `fasttext_dominio_ds1.kv` del Notebook 7/8) para clasificar entre `Autoridad`, `Persuasión` y `Urgencia`.
  - **Etapa 2 no supervisada (Perfil complementario)**: `k-means` autónomo (`etapa2_no_supervisada_web.pkl` + `etapa2_web.py` del Notebook 10) para identificar el cluster de contenido y si el correo es mixto.

## Estructura del proyecto

- `backend/` — Proyecto Django (`accounts` y `analyzer`).
  - `backend/analyzer/ml/preprocess.py` y `custom_transformers.py` — Preprocesamiento NLP y transformadores (`FiltroTerminosFuente`, `EmbeddingMedio`) adaptados de los notebooks.
  - `backend/analyzer/ml/models_registry.py` — Carga con compatibilidad de `joblib` y registro de los modelos reales.
- `models/` — Notebooks de investigación y artefactos entrenados (`artifacts/clasificacion/` y `artifacts/web/`).
- `frontend/` — Aplicación Svelte + Vite + Tailwind CSS.

## Cómo ejecutar en desarrollo

### 1. Backend (Django)

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py migrate
..\.venv\Scripts\python.exe manage.py runserver
```

El servidor quedará disponible en `http://127.0.0.1:8000`.

### 2. Frontend (Svelte + Tailwind con hot-reload)

En otra terminal:

```powershell
cd frontend
npm run dev
```

Abre `http://localhost:5173`. Vite redirige automáticamente las llamadas `/api/*` hacia Django.

> Nota: También se generó el build de producción en `frontend/dist/`, por lo que si ejecutas solo `runserver` de Django, `http://127.0.0.1:8000/` servirá directamente la aplicación compilada. Si haces cambios en `frontend/`, ejecuta `npm run build` para actualizar `frontend/dist/`.

## Uso de la API automática

Endpoint: `POST /api/v1/analyze/`

Headers:
- `Content-Type: application/json`
- `X-API-Key: pf_tu_api_key` (o `Authorization: Bearer pf_tu_api_key`)

Body JSON:
```json
{
  "subject": "URGENT: account locked",
  "body": "Act now! Your account will be locked within 24 hours. Click here to secure it immediately before it is too late.",
  "has_links": true,
  "has_attachments": false
}
```

Respuesta:
```json
{
  "phishing_probability": 0.9422,
  "phishing_percentage": 94.22,
  "is_phishing_likely": true,
  "risk_level": "high",
  "most_probable_strategy": "Urgencia",
  "strategy_probabilities": {
    "Autoridad": 0.0,
    "Persuasión": 0.0,
    "Urgencia": 1.0
  },
  "unsupervised_profile": {
    "grupo": 2,
    "nombre_grupo": "Peticiones de acción y avisos (confirmar, responder, ayudar)",
    "estrategia_cluster": "otra",
    "reparto": {
      "otra": 1.0
    },
    "mixto": false,
    "n_oraciones": 3,
    "n_fuera_de_dominio": 0
  },
  "inputs_received": {
    "subject": "URGENT: account locked",
    "body_length": 115,
    "has_links": true,
    "has_attachments": false
  },
  "models_info": {
    "probability_model": "LinearSVC-TFIDF (M4 filtro términos fuente)",
    "strategy_model": "kNN coseno (k=3) (FastText dominio (prom))",
    "is_placeholder": false,
    "raw_decision_score": 1.4309,
    "adjusted_score": 1.5509,
    "has_matched_vocab": true
  }
}
```
