# Autenticacion del correo del dominio

> Motor `datos_dns_correo` · SingVoz · 2026-12-11
> Estado: **informe** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Dominio: singvoz.com

| Comprobacion | Resultado |
|---|---|
| SPF | ok |
| SPF incluye Brevo | FALTA |
| DMARC | FALTA |
| DKIM (mail._domainkey) | FALTA |
| Codigo de Brevo | FALTA |
| MX (recibe correo) | ok |

Si falta algo: anadir el registro en el DNS del dominio (Cloudflare) siguiendo las indicaciones de Brevo (Remitentes y dominios > Autenticar dominio). DMARC recomendado para empezar: `v=DMARC1; p=none; rua=mailto:hola@singvoz.com`.

— Licencia, Legal y derechos de SingVoz
