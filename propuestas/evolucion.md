# Evolucion: sustituciones y motores nuevos

> Motor `evolucion` · SingVoz · 2026-12-15
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Confianza de los datos: **baja** (aun hay pocas ejecuciones: no tomar decisiones definitivas)

## Candidatos a sustituir (10%% con menos utilidad)

- **calidad_contraste** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **calidad_enlaces_externos** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **calidad_velocidad_real** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_autoridad_enlaces** (30.0 pts, 8 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_cta_paginas** (30.0 pts, 8 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_embudo_pasos** (30.0 pts, 8 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_friccion_checkout** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_precios_coherencia** (30.0 pts, 8 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_upsell_momentos** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_alertas_caida** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_dependencias_externas** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_secretos** (30.0 pts, 8 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_avisos_pie** (30.0 pts, 8 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_cookies_consentimiento** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 

## Motores nuevos para huecos

- «voz_letras_originales_guardia» encuentra problemas casi todos los dias y nadie los corrige → `voz_letras_originales_guardia_arreglo` (cumplimiento): Aplica automaticamente la correccion segura del hallazgo de voz_letras_originales_guardia y pasa la puerta de calidad.
- «voz_registro_obras» encuentra problemas casi todos los dias y nadie los corrige → `voz_registro_obras_arreglo` (cumplimiento): Aplica automaticamente la correccion segura del hallazgo de voz_registro_obras y pasa la puerta de calidad.
- «seo_meta_duplicadas» encuentra problemas casi todos los dias y nadie los corrige → `seo_meta_duplicadas_arreglo` (seo): Aplica automaticamente la correccion segura del hallazgo de seo_meta_duplicadas y pasa la puerta de calidad.
- «voz_licencia_aviso» encuentra problemas casi todos los dias y nadie los corrige → `voz_licencia_aviso_arreglo` (negocio): Aplica automaticamente la correccion segura del hallazgo de voz_licencia_aviso y pasa la puerta de calidad.
- «calidad_a11y_basica» encuentra problemas casi todos los dias y nadie los corrige → `calidad_a11y_basica_arreglo` (calidad): Aplica automaticamente la correccion segura del hallazgo de calidad_a11y_basica y pasa la puerta de calidad.
- «leg_paginas_legales» encuentra problemas casi todos los dias y nadie los corrige → `leg_paginas_legales_arreglo` (cumplimiento): Aplica automaticamente la correccion segura del hallazgo de leg_paginas_legales y pasa la puerta de calidad.

— Metronomo, Aprendizaje y evolucion de SingVoz
