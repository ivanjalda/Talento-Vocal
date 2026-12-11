# Embudo real: pendiente de datos

> Motor `datos_embudo_real` · SingVoz · 2026-12-11
> Estado: **informe** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Sin datos reales todavia: la analitica propia esta EN SECO (no envia nada).

Para medir el embudo hace falta: 1) activar `window.C16_ANALITICA = {sink:"firestore"}` (o un endpoint propio) en las paginas, 2) exportar un resumen diario a `data/analitica_resumen.json` con el formato `{"eventos": {"pagina": N, "clic_premium": N, "registro": N, "pago": N}}`. Hasta entonces no se inventa ninguna cifra.

— Partitura, Datos y fiabilidad de SingVoz
