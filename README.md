# Monitor de ensayos

Aplicación web sencilla para comparar dos entregas de un ensayo estudiantil y estimar
si hay cambios significativos entre ellas.

## ¿Qué evalúa?

- Porcentaje de similitud entre ambas versiones.
- Conteo de palabras, oraciones y diversidad léxica.
- Señales simples de mejora o cambio.

## Uso local

1. Instala dependencias:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Ejecuta la app:
   ```bash
   python app.py
   ```
3. Abre `http://localhost:5000` en tu navegador.

## Ajustes

El umbral de cambio significativo (20%) se define en `app.py` y se puede ajustar
según el criterio docente.
