# Motores de SingVoz — equipo Diapason

Informa cada dia a **ALTAIR** (Direccion de Producto, Contenido y Portafolio) con `INFORME_AL_DIRECTOR.md`. Todo queda dentro de este negocio.

**Resumen:** 80 motores reales = 15 que ya existian + 65 nuevos (de ellos 45 impulsan ventas o captacion de clientes, 69%).

Todos los motores nuevos corren en una sola vuelta diaria (`motores/ejecutar.py`, flujo `motores80.yml`), en paralelo y con tope de tiempo. Los que usan IA gratuita (Gemini, Groq, OpenRouter, Cloudflare) se reparten por dias de la semana y, sin claves, usan plantillas propias con datos reales de la web. Los cambios en la web solo son aditivos y pasan una puerta de calidad que revierte lo que falle; precios, pagos, correos a clientes y publicaciones en redes solo son propuestas.

## Equipo

| Rol | Responsable | Que hace |
|---|---|---|
| seo | **Armonia** (Jefa de SEO) | SEO y visibilidad |
| contenido | **Letra** (Editora de guias y canciones) | Contenido y producto |
| conversion | **Estribillo** (Jefe de conversion) | Conversion y ventas |
| captacion | **Escenario** (Captacion y alianzas) | Captacion y alianzas |
| social | **Eco** (Redes sociales) | Redes sociales |
| email | **Compas** (Email y retencion) | Correo y retencion |
| calidad | **Afinador** (Calidad tecnica) | Calidad tecnica |
| datos | **Partitura** (Datos y fiabilidad) | Datos y fiabilidad |
| cumplimiento | **Licencia** (Legal y derechos) | Cumplimiento y legal |
| comunidad | **Coro** (Atencion y comunidad) | Atencion y comunidad |
| aprendizaje | **Metronomo** (Aprendizaje y evolucion) | Aprendizaje y evolucion |
| negocio | **Estudio** (Especialista en canciones) | Especialidad del negocio |

## Motores nuevos (65)

| # | Motor | Rol | Que hace | Datos | Frecuencia | Ventas | Cambia la web | Estado |
|---|---|---|---|---|---|---|---|---|
| 1 | `seo_enlaces_rotos` | Armonia | Detecta enlaces internos e imagenes que apuntan a archivos que no existen. | sitio | diario |  | no (propuesta/estado) | operativo |
| 2 | `seo_canibalizacion` | Armonia | Detecta paginas que compiten por las mismas palabras clave en el titulo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 3 | `seo_robots` | Armonia | Mantiene robots.txt: mapa del sitio declarado y carpetas internas fuera de buscadores. | sitio | diario |  | si (aditivo) | operativo |
| 4 | `seo_sitemap_huerfanas` | Armonia | Publica sitemap-motores.xml con las paginas indexables que faltan en los mapas del sitio. | sitio | diario | si | si (aditivo) | operativo |
| 5 | `seo_indexnow` | Armonia | Avisa a Bing/Yandex (IndexNow) de las paginas nuevas o cambiadas por los motores. | IndexNow | diario | si | no (propuesta/estado) | operativo |
| 6 | `seo_og` | Armonia | Completa las etiquetas Open Graph (titulo, descripcion, imagen) para que los enlaces compartidos luzcan bien. | sitio | diario | si | si (aditivo) | operativo |
| 7 | `seo_enlaces_internos` | Armonia | Anade un bloque «Te puede interesar» con enlaces internos utiles a las paginas con pocos enlaces. | sitio | diario | si | si (aditivo) | operativo |
| 8 | `web_ancho_completo` | Afinador | Regla del dueno: toda pagina ocupa todo el ancho; detecta contenedores con max-width fijo. | sitio | diario |  | no (propuesta/estado) | operativo |
| 9 | `web_logo_marca` | Afinador | Regla del dueno: comprueba que el logo y el nombre de la marca estan en cada pagina. | sitio | diario |  | no (propuesta/estado) | operativo |
| 10 | `web_correo_marca` | Licencia | Decision del dueno: el contacto visible es el correo de la marca, nunca el personal. | sitio | diario |  | si (aditivo) | operativo |
| 11 | `kw_huecos` | Armonia | Cruza las palabras clave semilla del negocio con la web y lista las paginas nuevas que faltan (huecos de busqueda). | sitio | diario | si | no (propuesta/estado) | operativo |
| 12 | `kw_briefs` | Letra | Redacta briefs completos (esquema, preguntas, enlaces internos) para las 5 paginas nuevas mas prometedoras. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 13 | `kw_preguntas` | Armonia | Genera preguntas largas de busqueda (tipo «como», «cuanto», «que pasa si») por cada tema fuerte de la web. | sitio | diario | si | no (propuesta/estado) | operativo |
| 14 | `cro_cta_paginas` | Estribillo | Lista las paginas mas visibles que no llevan a la suscripcion o al alta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 15 | `cro_embudo_pasos` | Estribillo | Mide cuantos clics hay desde la portada hasta el alta/suscripcion (grafo real de enlaces). | sitio | diario | si | no (propuesta/estado) | operativo |
| 16 | `cro_autoridad_enlaces` | Estribillo | Calcula que paginas tienen mas autoridad interna (PageRank) y cuales no empujan al alta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 17 | `cro_precios_coherencia` | Estribillo | Solo lectura: compara los precios que aparecen en la web con los de yarvis/negocio.json y avisa de incoherencias. No cambia precios. | sitio | diario | si | no (propuesta/estado) | operativo |
| 18 | `cro_prueba_social` | Estribillo | Reune cifras reales de la propia web (paginas, secciones, idiomas) para usar como prueba de confianza sin inventar nada. | sitio | diario | si | no (propuesta/estado) | operativo |
| 19 | `cro_titulares` | Estribillo | Propone 3 variantes de titular y de boton para las 8 paginas mas importantes (pruebas A/B). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 20 | `cro_faq_objeciones` | Estribillo | Redacta las objeciones tipicas de compra o registro y sus respuestas honestas, para la FAQ. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 21 | `cro_imanes` | Estribillo | Propone 5 imanes de captacion gratuitos (guias, listas, plantillas) a partir de los temas reales de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 22 | `cro_estacional` | Estribillo | Calendario de los proximos 90 dias con fechas y temporadas que mueven la demanda del negocio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 23 | `cro_paquetes` | Estribillo | Propone estructura de planes y paquetes (gratis, premium, anual) como propuesta. No toca precios ni pagos. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 24 | `soc_calendario` | Eco | Calendario de publicaciones de 30 dias (canal, idioma, gancho, formato, enlace con UTM) con las paginas reales mas fuertes. | sitio | diario | si | no (propuesta/estado) | operativo |
| 25 | `soc_calidad_filtro` | Afinador | Filtro de calidad de redes (redes_calidad.json): rechaza piezas con renders planos, recortes feos o sin logo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 26 | `soc_pinterest` | Eco | Pines listos para revisar: titulo, descripcion con palabras clave, tablero y enlace con UTM por cada tema fuerte. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 27 | `soc_tiktok` | Eco | Guiones de TikTok de 15-30 segundos con gancho, 3 beats y cierre, sobre los temas reales de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 28 | `soc_instagram` | Eco | Carruseles e ideas de reel para Instagram y Facebook con portada, laminas y texto de apoyo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 29 | `soc_shorts` | Eco | Ideas de YouTube Shorts con titulo SEO y descripcion para cada tema fuerte. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 30 | `soc_ganchos` | Eco | Banco de 40 ganchos de apertura probados (preguntas, cifras, errores, promesas honestas) con los temas reales. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 31 | `soc_hashtags` | Eco | Hashtags y palabras clave por tema, sacados de los textos reales de la web (sin hashtags prohibidos de la marca). | sitio | diario | si | no (propuesta/estado) | operativo |
| 32 | `soc_utm` | Partitura | Hoja de enlaces con UTM para cada canal y tema, para medir de donde llegan las visitas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 33 | `soc_telegram_posts` | Eco | Mensajes para el canal de Telegram del negocio: novedades reales de la semana con enlace. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 34 | `soc_foros` | Eco | Borradores de respuestas utiles (con aviso de que eres de la marca) para foros, Reddit y Quora; sin spam. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 35 | `soc_backlinks` | Escenario | Lista de objetivos de enlaces (directorios, blogs, universidades, medios) y borrador de mensaje de contacto. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 36 | `soc_afiliados` | Escenario | Propone programas de afiliacion y alianzas gratuitas adecuados al negocio, con el mensaje de propuesta. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 37 | `soc_prensa` | Escenario | Angulos de prensa con datos reales de la web y borrador de nota para medios y bloggers. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 38 | `soc_mercados` | Escenario | Borradores de fichas para plataformas de venta de productos digitales (Gumroad, Hotmart, KDP, Udemy, Etsy) cuando encajan. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 39 | `mail_bienvenida` | Compas | Secuencia de bienvenida de 5 correos (borradores para Brevo) con la ayuda mas util de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 40 | `mail_reactivacion` | Compas | Correos para recuperar a suscriptores inactivos (win-back), 3 pasos, borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 41 | `mail_alta_abandonada` | Compas | Correos para quien empezo el alta o miro Premium y no termino (recuperacion), borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 42 | `mail_asuntos` | Compas | Banco de asuntos de correo (30) por tema real, con longitud adecuada y sin trucos engañosos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 43 | `mail_boletin_semanal` | Compas | Borrador del boletin semanal con las paginas nuevas o mas fuertes de la semana. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 44 | `com_resenas` | Coro | Mensajes para pedir resenas reales a usuarios satisfechos (borrador; nunca se compran ni se inventan). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 45 | `com_nps` | Coro | Encuesta NPS de 3 preguntas para medir satisfaccion y detectar a quienes recomendarian la marca. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 46 | `com_asistente_cobertura` | Coro | Compara los temas fuertes de la web con la base de conocimiento del asistente virtual y lista lo que le falta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 47 | `com_macros` | Coro | Respuestas tipo para soporte (precio, cancelacion, datos, errores) con el tono de la marca, para revisar. | sitio + IA gratuita | semanal |  | no (propuesta/estado) | operativo |
| 48 | `datos_kpi` | Partitura | Recoge las cifras clave del negocio (altas, suscriptores, paginas, visitas) y su evolucion diaria. | sitio | diario | si | no (propuesta/estado) | operativo |
| 49 | `datos_ejecuciones` | Partitura | Lee de GitHub las ultimas 30 ejecuciones de cada flujo y calcula fiabilidad y duracion. | API de GitHub | diario |  | no (propuesta/estado) | operativo |
| 50 | `datos_presupuesto_minutos` | Partitura | Suma el tiempo diario de todos los flujos del repositorio y avisa si pasa del tope de 20 minutos al dia. | sitio | diario |  | no (propuesta/estado) | operativo |
| 51 | `datos_workflows_audit` | Partitura | Audita los flujos de GitHub Actions: tiempo limite, concurrencia y permisos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 52 | `datos_secretos` | Licencia | Busca claves o datos personales que no deben estar en un repositorio publico. Nunca imprime el valor. | sitio | diario |  | no (propuesta/estado) | operativo |
| 53 | `datos_cambios_dia` | Partitura | Compara la web con la de ayer: paginas nuevas, borradas y cambiadas (crecimiento real). | sitio | diario | si | no (propuesta/estado) | operativo |
| 54 | `datos_idiomas` | Partitura | Compara los idiomas: paginas que no tienen su version en el otro idioma. | sitio | diario |  | no (propuesta/estado) | operativo |
| 55 | `leg_frases_prohibidas` | Licencia | Busca en toda la web y en las colas de redes promesas o frases que la marca nunca debe decir. | sitio | diario |  | no (propuesta/estado) | operativo |
| 56 | `leg_paginas_legales` | Licencia | Comprueba que existen privacidad, terminos y cookies y que se enlazan desde las paginas. | sitio | diario |  | no (propuesta/estado) | operativo |
| 57 | `leg_avisos_pie` | Licencia | Anade el aviso obligatorio de la marca (no es asesoria, juego responsable, seguridad...) a las paginas que lo necesitan. | sitio | diario |  | si (aditivo) | operativo |
| 58 | `leg_fuentes` | Licencia | Comprueba que las paginas que dan informacion delicada citan fuentes oficiales o de referencia. | sitio | diario |  | no (propuesta/estado) | operativo |
| 59 | `leg_enlaces_legales` | Licencia | Anade enlaces a privacidad y terminos al pie de las paginas que no los tienen (cumplimiento y confianza). | sitio | diario |  | si (aditivo) | operativo |
| 60 | `voz_cobertura_generos` | Estudio | Compara los generos de las canciones creadas con las paginas de genero publicadas y propone las que faltan. | sitio | diario | si | no (propuesta/estado) | operativo |
| 61 | `voz_licencia_aviso` | Estudio | Comprueba que cada pagina de cancion deja clara la propiedad y la licencia de uso (cumplimiento de la promesa «sin copyright»). | sitio | diario |  | no (propuesta/estado) | operativo |
| 62 | `voz_canciones_para_redes` | Estudio | Selecciona las canciones nuevas con mejor encaje para TikTok/Reels (genero, bpm) y prepara el texto de apoyo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 63 | `aprendizaje` | Metronomo | Puntua la utilidad de cada motor en sus ultimas 30 ejecuciones (fiabilidad, productividad, novedad, impacto) y ordena el ranking. | sitio | diario |  | no (propuesta/estado) | operativo |
| 64 | `evolucion` | Metronomo | Propone sustituir el 10% de motores menos utiles y crear motores nuevos para los huecos detectados. Solo propone; no borra nada. | sitio | diario |  | no (propuesta/estado) | operativo |
| 65 | `informe_director` | Metronomo | Escribe INFORME_AL_DIRECTOR.md: ventas y clientes nuevos, 5 acciones, cambios aplicados y lo que necesita el dueno. | sitio | diario |  | no (propuesta/estado) | operativo |

## Motores que ya existian (15)

| # | Motor | Archivo | Estado |
|---|---|---|---|
| 1 | Competencia semanal | `scripts/c16_competencia.py` | operativo |
| 2 | Contenido del dia para redes (datos reales) | `scripts/c16_contenido.py` | operativo |
| 3 | Analitica y prevision semanal | `scripts/c16_prediccion.py` | operativo |
| 4 | Publicacion con aviso y veto de 2 h | `scripts/c16_publicar.py` | en seco hasta tener token |
| 5 | Viralidad | `scripts/c16_viralidad.py` | en seco hasta tener token |
| 6 | Crecimiento diario (paginas, mapas) | `scripts/growth_engine.py` | operativo |
| 7 | Mejora diaria | `scripts/improvement_engine.py` | operativo |
| 8 | Biblioteca de 1000 canciones | `scripts/library_engine.py` | operativo |
| 9 | Mantenimiento | `scripts/maintenance_engine.py` | operativo |
| 10 | Catalogo musical y ranking | `scripts/music_catalog_engine.py` | operativo |
| 11 | Revision diaria de la web | `scripts/site_check.py` | operativo |
| 12 | Suscriptores PRO (Stripe) | `scripts/stripe_sync.py` | operativo |
| 13 | Aviso diario a Telegram | `scripts/telegram_notifier.py` | operativo |
| 14 | Asistente virtual (conocimiento) | `asistente/motor.py` | operativo |
| 15 | Director: informa a YARVIS | `yarvis/director.py` | operativo |

## Autoaprendizaje

`aprendizaje` puntua cada motor con sus ultimas 30 ejecuciones y `evolucion` propone sustituir el 10% menos util y crear motores para los huecos. Resultados en `estado/aprendizaje.json`, `estado/evolucion.json` y `propuestas/`. Nunca borra nada solo.
