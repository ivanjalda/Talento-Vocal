# Segmentos de Brevo

> Motor `mail_segmentos` · SingVoz · 2026-12-11
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Atributos a guardar en el alta (solo con consentimiento): LANG (texto), INTEREST (texto), SOURCE (texto: canal UTM), PLAN (texto), SIGNUP_DATE (fecha)

| Segmento | Filtro |
|---|---|
| Idioma ES | LANG = es |
| Idioma EN | LANG = en |
| Nuevos 7 dias | SIGNUP_DATE >= hoy-7 |
| Inactivos 30 dias | ultima apertura o clic hace mas de 30 dias |
| Plan de pago | PLAN = pro/premium |
| Gratis con alta actividad | PLAN = free Y 3+ clics en 14 dias |
| Interes: canciones | INTEREST contiene canciones |
| Interes: canciones-genero | INTEREST contiene canciones-genero |
| Interes: songs | INTEREST contiene songs |
| Interes: guias | INTEREST contiene guias |
| Interes: guides | INTEREST contiene guides |

Nota: es un borrador para crear en Brevo; no se importa ni se envia nada desde este motor.

— Compas, Email y retencion de SingVoz
