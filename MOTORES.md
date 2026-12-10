# Motores de SingVoz — equipo Diapason

Informa cada dia a **ALTAIR** (Direccion de Producto, Contenido y Portafolio) con `INFORME_AL_DIRECTOR.md`. Todo queda dentro de este negocio.

**Resumen:** 150 motores reales = 15 que ya existian + 135 nuevos (de ellos 95 impulsan ventas o captacion de clientes, 70%).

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

## Motores nuevos (135)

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
| 63 | `seo_contenido_fino` | Armonia | Lista las paginas indexables con poco texto (menos de 200 palabras) por carpeta para ampliarlas, fusionarlas o dejarlas fuera de buscadores. | sitio | diario |  | no (propuesta/estado) | operativo |
| 64 | `seo_titulos_arreglo` | Armonia | Acorta los titulos de mas de 65 caracteres que repiten la misma idea («A | B · Marca» pasa a «A · Marca»); el resto lo deja propuesto. | sitio | diario | si | si (aditivo) | operativo |
| 65 | `seo_migas_schema` | Armonia | Anade datos estructurados BreadcrumbList a las paginas que cuelgan de carpetas con indice, con los nombres reales de cada nivel. | sitio | diario | si | si (aditivo) | operativo |
| 66 | `seo_descripciones_ajuste` | Armonia | Recorta por frase completa las meta descripciones de mas de 165 caracteres para que el resultado de busqueda no salga cortado. | sitio | diario |  | si (aditivo) | operativo |
| 67 | `seo_paginas_pais_ciudad` | Armonia | Cruza las busquedas semilla con cada mercado (pais) y propone una pagina propia solo donde la web no responde ya a esa busqueda local. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 68 | `seo_hreflang_pares` | Armonia | Comprueba que cada pagina con hreflang se cita a si misma, que su pareja existe, que la pareja le responde y que hay x-default. | sitio | diario | si | no (propuesta/estado) | operativo |
| 69 | `seo_sitemap_calidad` | Armonia | Revisa los sitemap.xml: URLs que no existen, con noindex o alias, duplicadas, fechas viejas y si robots.txt los declara. | sitio | diario |  | no (propuesta/estado) | operativo |
| 70 | `seo_profundidad_clics` | Armonia | Calcula a cuantos clics de la portada esta cada pagina; las que estan a mas de 3 clics o fuera del recorrido pierden visitas y ventas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 71 | `seo_meta_duplicadas` | Armonia | Detecta titulos y meta descripciones exactamente iguales en paginas distintas del mismo idioma (el buscador no sabe cual mostrar). | sitio | diario |  | no (propuesta/estado) | operativo |
| 72 | `seo_intencion_busqueda` | Armonia | Clasifica cada pagina por intencion (comprar, comparar, aprender, local) y señala la intencion que mas dinero mueve y menos paginas tiene. | sitio | diario | si | no (propuesta/estado) | operativo |
| 73 | `seo_keywords_compradoras` | Armonia | Combina las busquedas semilla con palabras de compra (precio, mejor, alternativa, gratis, app) y lista las que ninguna pagina responde, ordenadas por valor. | sitio | diario | si | no (propuesta/estado) | operativo |
| 74 | `seo_comparativas` | Armonia | Prepara briefs de paginas «alternativa a X» y «X vs nosotros» con criterios verificables y sin afirmar nada que no se pueda comprobar. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 75 | `contenido_actualizacion` | Letra | Ordena las paginas escritas a mano por antiguedad real (git) y valor, y deja un brief de actualizacion de las mas viejas con datos de este mes. | sitio | diario | si | no (propuesta/estado) | operativo |
| 76 | `idiomas_nuevos` | Letra | Propone el siguiente idioma a anadir segun el tamano del mercado, la paridad ya lograda entre los dos idiomas actuales y el coste de traducir. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 77 | `calidad_json_ld_validez` | Afinador | Lee todos los bloques JSON-LD: marca los que no son JSON valido, los que no declaran @type y los que repiten el mismo tipo en la misma pagina. | sitio | diario |  | no (propuesta/estado) | operativo |
| 78 | `calidad_contraste` | Afinador | Calcula el contraste (WCAG) entre las variables de color de texto y fondo de la web y avisa de las parejas por debajo de 4,5:1. | sitio | diario |  | no (propuesta/estado) | operativo |
| 79 | `calidad_a11y_basica` | Afinador | Comprueba accesibilidad basica: idioma de la pagina, botones y enlaces sin nombre, campos sin etiqueta, orden de encabezados y enlace de salto. | sitio | diario |  | no (propuesta/estado) | operativo |
| 80 | `calidad_enlaces_externos` | Afinador | Audita enlaces a otros sitios: http sin cifrar, target=_blank sin rel=noopener, dominios que mas se enlazan y enlaces con parametros de seguimiento ajenos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 81 | `cro_prueba_ab_real` | Estribillo | Prepara pruebas A/B reales de titular y boton en las paginas mas vistas, con regla de reparto, eventos de la analitica propia y criterio de decision. | sitio | diario | si | no (propuesta/estado) | operativo |
| 82 | `cro_popup_salida` | Estribillo | Deja listo (sin aplicar) un aviso de salida accesible que ofrece el iman de captacion de cada seccion, una vez por visitante y semana. | sitio | diario | si | no (propuesta/estado) | operativo |
| 83 | `cro_cta_arriba` | Estribillo | Mide en que punto de cada pagina aparece la primera llamada a la accion; las que la dejan por debajo del 35 % del contenido pierden clics. | sitio | diario | si | no (propuesta/estado) | operativo |
| 84 | `cro_friccion_checkout` | Estribillo | Revisa el camino hacia el pago: clics desde la portada, precio visible, cancelacion explicita, pago seguro y contacto. Solo lectura; no toca pagos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 85 | `cro_garantias_confianza` | Estribillo | Inventaria que frases de confianza ya dice la web (cancelacion, pago seguro, privacidad, contacto) y en que paginas con llamada a la accion faltan. | sitio | diario | si | no (propuesta/estado) | operativo |
| 86 | `cro_landings_canal` | Estribillo | Para cada red social elige la pagina de destino que mas habla de esa red (titulo, encabezados, texto) y propone el titular exacto que ve quien llega desde ahi. | sitio | diario | si | no (propuesta/estado) | operativo |
| 87 | `cro_upsell_momentos` | Estribillo | Mapa de momentos en los que ofrecer el plan de pago dentro de la propia web (sin presionar) y cuantas paginas de cada momento ya lo ofrecen. | sitio | diario | si | no (propuesta/estado) | operativo |
| 88 | `cro_boton_microcopy` | Estribillo | Lee el texto de todos los botones: marca los genericos («Enviar», «Click aqui»), los muy largos y los que no dicen que se obtiene, con alternativas de la propia marca. | sitio | diario | si | no (propuesta/estado) | operativo |
| 89 | `cro_formularios_friccion` | Estribillo | Cuenta formularios y campos: pide telefono sin necesitarlo, muchos campos, sin autocompletado o sin texto de privacidad cerca. | sitio | diario | si | no (propuesta/estado) | operativo |
| 90 | `soc_mejor_hora` | Eco | Elige dia y hora de publicacion por red: con datos medidos si los hay y, si no, con horas de partida por audiencia y huso horario, probando una distinta cada semana. | sitio | diario | si | no (propuesta/estado) | operativo |
| 91 | `soc_reciclaje_contenido` | Eco | Guarda cada pieza social detectada y propone volver a publicar las de mas de 60 dias con un gancho nuevo; dice cuando sera elegible la primera. | sitio | diario | si | no (propuesta/estado) | operativo |
| 92 | `soc_videos_cortos_guion_largo` | Eco | Convierte las guias con mas contenido en guiones de video de 3 a 5 minutos con capitulos, descripcion y enlace a la guia. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 93 | `soc_series_contenido` | Eco | Define series recurrentes (un dia fijo, un formato fijo) a partir de las secciones reales de la web para que la audiencia sepa cuando volver. | sitio | diario | si | no (propuesta/estado) | operativo |
| 94 | `soc_ugc_ideas` | Eco | Ideas de contenido de usuarios (retos, historias) con texto de permiso, reglas de moderacion y etiqueta propia, sin pedir nada a cambio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 95 | `soc_bio_enlaces` | Eco | Prepara los 4-5 enlaces de la biografia de cada red (con UTM propio) y comprueba que cada destino existe y se puede indexar. | sitio | diario | si | no (propuesta/estado) | operativo |
| 96 | `soc_pinterest_tableros` | Eco | Disena los tableros de Pinterest a partir de las secciones reales (nombre con palabra clave, descripcion) y comprueba que las paginas tienen datos para pines enriquecidos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 97 | `soc_youtube_seo` | Eco | Plantillas de titulo, descripcion con capitulos, listas de reproduccion y pantalla final para YouTube, con las palabras clave reales del negocio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 98 | `mail_segmentos` | Compas | Define los segmentos de Brevo (idioma, interes, actividad, plan) y los atributos que hay que guardar al alta, como borrador importable. | sitio | diario | si | no (propuesta/estado) | operativo |
| 99 | `mail_pruebas_asunto` | Compas | Para los correos clave (bienvenida, reactivacion, boletin) propone 4 asuntos por idioma con su preheader y descarta los que parecen spam o pasan de 45 caracteres. | sitio | diario | si | no (propuesta/estado) | operativo |
| 100 | `mail_onboarding_7dias` | Compas | Secuencia de bienvenida de 5 correos en 7 dias (valor primero, una sola accion por correo) con pie legal, en cada idioma. Borrador; no se envia. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 101 | `mail_estacional_campanas` | Compas | Redacta el correo de cada fecha clave de los proximos 120 dias (de la agenda estacional del negocio) con asunto, preheader, cuerpo corto y enlace. | sitio | diario | si | no (propuesta/estado) | operativo |
| 102 | `mail_borradores_calidad` | Compas | Revisa todos los borradores de correo de las propuestas: palabras de spam, mayusculas, signos de exclamacion, promesas prohibidas, pie legal y baja. | sitio | diario | si | no (propuesta/estado) | operativo |
| 103 | `captacion_directorios` | Escenario | Seguimiento de directorios gratuitos donde dar de alta la marca (estado persistente) con el texto de la ficha ya preparado en ambos idiomas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 104 | `captacion_colaboradores` | Escenario | Define tipos de colaboradores reales del sector, como encontrarlos con busquedas publicas y un mensaje corto de colaboracion con beneficio para ambos. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 105 | `captacion_podcasts` | Escenario | Preparacion para aparecer como invitado en podcasts del sector: temas con datos propios, 3 angulos de propuesta y ficha de presentacion. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 106 | `captacion_embed_insignias` | Escenario | Prepara una insignia o bloque para que otros sitios enlacen a la marca (con texto honesto) y comprueba que el logo y el destino existen. | sitio | diario | si | no (propuesta/estado) | operativo |
| 107 | `com_respuestas_resenas` | Coro | Plantillas de respuesta a resenas de 1 a 5 estrellas y a casos delicados de la marca, en el tono del negocio y sin discutir nunca en publico. | sitio | diario | si | no (propuesta/estado) | operativo |
| 108 | `datos_embudo_real` | Partitura | Calcula el embudo visita, clic al plan de pago, registro y pago con la analitica propia cuando hay datos; si esta en seco, dice exactamente que falta activar. | sitio | diario | si | no (propuesta/estado) | operativo |
| 109 | `datos_competencia_precios` | Partitura | Lee las paginas publicas de precios de los competidores (si su robots.txt lo permite), anota los precios que muestran y los compara con los propios. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 110 | `datos_vivo_status` | Partitura | Visita las paginas clave publicadas (portadas, pago y las mas enlazadas) y anota codigo, tiempo y tamano; avisa de las que fallan o tardan mas de 3 segundos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 111 | `datos_dns_correo` | Licencia | Comprueba en DNS publico que el dominio tiene SPF, DMARC, MX y la firma de Brevo (DKIM), para que los correos de la marca lleguen a la bandeja. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 112 | `datos_dependencias_externas` | Licencia | Inventario de los servidores de terceros que cargan las paginas (fuentes, scripts, iframes, imagenes) y que implica cada uno para la privacidad y la velocidad. | sitio | diario |  | no (propuesta/estado) | operativo |
| 113 | `datos_tendencia_kpi` | Partitura | Compara los indicadores propios de hoy con los de hace 7 y 30 dias y marca lo que sube, lo que baja y lo que lleva dias sin moverse. | sitio | diario | si | no (propuesta/estado) | operativo |
| 114 | `datos_alertas_caida` | Partitura | Detecta caidas bruscas en paginas publicadas, tamaño del mapa del sitio y motores que fallan varios dias seguidos, y las pone arriba del informe. | sitio | diario |  | no (propuesta/estado) | operativo |
| 115 | `calidad_velocidad_real` | Afinador | Mide con PageSpeed Insights (API gratuita de Google) la velocidad en movil de las paginas clave y guarda nota, LCP y CLS, rotando 3 paginas por vuelta. | sitio | semanal |  | no (propuesta/estado) | operativo |
| 116 | `cumplimiento_cambios_normativa` | Licencia | Vigila las paginas oficiales de las normas que afectan al negocio y avisa cuando su texto cambia, para revisar los avisos legales de la web. | sitio | semanal |  | no (propuesta/estado) | operativo |
| 117 | `leg_cookies_consentimiento` | Licencia | Comprueba que la medicion y los scripts de terceros solo arrancan tras aceptar cookies, y que el aviso ofrece Aceptar y Rechazar con el mismo peso. | sitio | diario |  | no (propuesta/estado) | operativo |
| 118 | `voz_letras_originales_guardia` | Licencia | Garantia de derechos: las canciones son originales de la marca. Busca enlaces a webs de letras, marcas de versiones o homenajes de terceros y primeras lineas repetidas en el catalogo. | sitio | diario |  | no (propuesta/estado) | operativo |
| 119 | `voz_citas_en_redes` | Licencia | Revisa los textos de redes ya preparados: toda frase de letra entre comillas debe ser de una cancion propia y no puede pasar de una linea. | sitio | diario |  | no (propuesta/estado) | operativo |
| 120 | `voz_registro_obras` | Licencia | Libro de obras: huella digital (SHA-256) y fecha de primera aparicion de cada cancion, como prueba de autoria, mas la lista lista para registrarlas. | sitio | diario |  | no (propuesta/estado) | operativo |
| 121 | `voz_licencias_creadores` | Licencia | Compara lo que dicen las paginas («sin copyright», «libre de derechos») con la licencia real de cada cancion y señala las que no explican las condiciones de uso. | sitio | diario | si | no (propuesta/estado) | operativo |
| 122 | `voz_calidad_musical` | Afinador | Valida cada cancion generada: melodia dentro de lo cantable (1,5 octavas), tempo, compases, patron de bateria, acordes y letras ES/EN con el mismo numero de lineas. | sitio | diario |  | no (propuesta/estado) | operativo |
| 123 | `voz_repeticion_progresiones` | Afinador | Mide la variedad del catalogo (progresion de acordes, tonalidad, tempo, tema por genero) y avisa cuando una formula se repite demasiado. | sitio | diario |  | no (propuesta/estado) | operativo |
| 124 | `voz_catalogo_salud` | Partitura | Cuadra el catalogo: ids unicos, pagina publicada, entrada en el mapa del sitio y en el RSS (fechas validas), titulos repetidos y contadores de crecimiento. | sitio | diario |  | no (propuesta/estado) | operativo |
| 125 | `voz_rango_canciones` | Estudio | Calcula el rango real de cada cancion (nota mas grave y mas aguda) y que tipos de voz pueden cantarla comodamente; deja la base para paginas «canciones para voz de tenor». | sitio | diario | si | no (propuesta/estado) | operativo |
| 126 | `voz_dificultad_canciones` | Estudio | Puntua la dificultad de cantar cada cancion (amplitud, saltos, densidad, tempo) y prepara la lista «canciones faciles para empezar» con enlaces reales. | sitio | diario | si | no (propuesta/estado) | operativo |
| 127 | `voz_bpm_paginas` | Estudio | Agrupa el catalogo por tempo y modo (creadores buscan «base a 120 BPM») y propone paginas por bloque de BPM con el numero real de canciones de cada uno. | sitio | diario | si | no (propuesta/estado) | operativo |
| 128 | `voz_paginas_en_huecos` | Estudio | El publico de TikTok en ingles es el mas grande y las canciones solo tienen pagina en espanol: lista cada cancion sin pagina propia en ingles, con titulo y direccion ya preparados. | sitio | diario | si | no (propuesta/estado) | operativo |
| 129 | `voz_reto_semanal` | Estudio | Reto semanal de canto para 4 semanas: elige canciones faciles de generos distintos, escribe el texto ES/EN con una sola linea de letra propia y el enlace con UTM. | sitio | diario | si | no (propuesta/estado) | operativo |
| 130 | `voz_marketplaces_metadatos` | Estudio | Prepara la hoja de metadatos de todo el catalogo (titulo, genero, tempo, tonalidad, animo, duracion estimada, licencia) para tiendas de musica y bancos de sonido. | sitio | diario | si | no (propuesta/estado) | operativo |
| 131 | `voz_estacional_musical` | Estudio | Temas de temporada para los proximos 120 dias frente a los temas que ya tiene el catalogo y las paginas de tema publicadas; propone que canciones originales generar. | sitio | diario | si | no (propuesta/estado) | operativo |
| 132 | `voz_cross_sell_cancion` | Estudio | En cada pagina de cancion anade «Mas canciones de su genero» y el camino al test de voz y a la pagina del genero (todo dentro de SingVoz). | sitio | diario | si | si (aditivo) | operativo |
| 133 | `aprendizaje` | Metronomo | Puntua la utilidad de cada motor en sus ultimas 30 ejecuciones (fiabilidad, productividad, novedad, impacto) y ordena el ranking. | sitio | diario |  | no (propuesta/estado) | operativo |
| 134 | `evolucion` | Metronomo | Propone sustituir el 10% de motores menos utiles y crear motores nuevos para los huecos detectados. Solo propone; no borra nada. | sitio | diario |  | no (propuesta/estado) | operativo |
| 135 | `informe_director` | Metronomo | Escribe INFORME_AL_DIRECTOR.md: ventas y clientes nuevos, 5 acciones, cambios aplicados y lo que necesita el dueno. | sitio | diario |  | no (propuesta/estado) | operativo |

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
