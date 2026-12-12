# Evolucion: sustituciones y motores nuevos

> Motor `evolucion` · SingVoz · 2026-12-12
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Confianza de los datos: **baja** (aun hay pocas ejecuciones: no tomar decisiones definitivas)

## Candidatos a sustituir (10%% con menos utilidad)

- **calidad_contraste** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **calidad_enlaces_externos** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_autoridad_enlaces** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_cta_paginas** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_embudo_pasos** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_friccion_checkout** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_precios_coherencia** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_upsell_momentos** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_alertas_caida** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_dependencias_externas** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_secretos** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_tendencia_kpi** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_avisos_pie** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_cookies_consentimiento** (30.0 pts, 3 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 

## Motores nuevos para huecos

- «voz_licencia_aviso» encuentra problemas casi todos los dias y nadie los corrige → `voz_licencia_aviso_arreglo` (negocio): Aplica automaticamente la correccion segura del hallazgo de voz_licencia_aviso y pasa la puerta de calidad.
- «seo_enlaces_rotos» encuentra problemas casi todos los dias y nadie los corrige → `seo_enlaces_rotos_arreglo` (seo): Aplica automaticamente la correccion segura del hallazgo de seo_enlaces_rotos y pasa la puerta de calidad.
- «datos_idiomas» encuentra problemas casi todos los dias y nadie los corrige → `datos_idiomas_arreglo` (datos): Aplica automaticamente la correccion segura del hallazgo de datos_idiomas y pasa la puerta de calidad.
- «datos_workflows_audit» encuentra problemas casi todos los dias y nadie los corrige → `datos_workflows_audit_arreglo` (datos): Aplica automaticamente la correccion segura del hallazgo de datos_workflows_audit y pasa la puerta de calidad.
- «web_ancho_completo» encuentra problemas casi todos los dias y nadie los corrige → `web_ancho_completo_arreglo` (calidad): Aplica automaticamente la correccion segura del hallazgo de web_ancho_completo y pasa la puerta de calidad.
- «aprendizaje» encuentra problemas casi todos los dias y nadie los corrige → `aprendizaje_arreglo` (aprendizaje): Aplica automaticamente la correccion segura del hallazgo de aprendizaje y pasa la puerta de calidad.

— Metronomo, Aprendizaje y evolucion de SingVoz
