<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SingVoz - Descubre el ADN de tu voz</title>
    <link rel="manifest" href="manifest.json">
    <link rel="icon" href="favicon.svg" type="image/svg+xml">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { width: 100vw; overflow-x: hidden; margin: 0; padding: 0; }
    </style>
</head>
<body class="bg-slate-950 text-white min-h-screen flex flex-col justify-between w-full">
    <script>
        const CONFIG = {
            stripePaymentLink: "https://buy.stripe.com/placeholder",
            stripeCustomerPortal: "https://billing.stripe.com/p/login/placeholder",
            telegramChannelEs: "https://t.me/placeholder",
            telegramChannelEn: "https://t.me/placeholder"
        };
    </script>

    <!-- CABECERA Y DESTACADO VIP A PANTALLA COMPLETA -->
    <header class="w-full bg-gradient-to-r from-purple-900 via-indigo-900 to-slate-900 border-b border-purple-800/40 shadow-2xl">
        <!-- BANNER VIP ILIMITADO -->
        <div class="w-full bg-gradient-to-r from-amber-500 via-yellow-400 to-amber-600 text-slate-950 py-4 px-4 text-center font-black tracking-wide shadow-inner">
            <div class="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-center gap-3">
                <span class="bg-slate-950 text-yellow-400 text-xs px-3 py-1 rounded-full uppercase tracking-widest font-bold shadow">¡Oferta Especial!</span>
                <p class="text-base sm:text-lg font-extrabold m-0">¡Consigue el Pase VIP Ilimitao y desbloquea todo el poder de tu voz al instante!</p>
                <a href="https://buy.stripe.com/placeholder" class="bg-slate-950 hover:bg-slate-900 text-yellow-400 px-6 py-2 rounded-xl text-sm font-black shadow-lg transition transform hover:scale-105 inline-block uppercase">¡Quiero ser VIP por solo 2,99 €/mes!</a>
            </div>
        </div>

        <!-- NAVEGACIÓN PRINCIPAL -->
        <div class="w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-col sm:flex-row justify-between items-center gap-4">
            <div class="flex items-center gap-3">
                <div class="w-12 h-12 bg-purple-600 rounded-2xl flex items-center justify-center font-black text-2xl shadow-lg shadow-purple-600/40">🎤</div>
                <div>
                    <h1 class="text-2xl font-black tracking-tight text-white m-0">SingVoz</h1>
                    <p class="text-xs text-purple-300 m-0 font-medium">Descubre el ADN de tu voz</p>
                </div>
            </div>
            <div class="flex items-center gap-3 w-full sm:w-auto justify-center">
                <a href="#planes" class="bg-purple-600 hover:bg-purple-500 text-white font-bold px-5 py-2.5 rounded-xl text-sm shadow-lg shadow-purple-600/30 transition text-center">Planes y Precios</a>
                <a href="#estudio" class="bg-slate-800 hover:bg-slate-700 text-purple-200 font-bold px-5 py-2.5 rounded-xl text-sm border border-purple-500/30 transition text-center">Ir al Estudio</a>
            </div>
        </div>
    </header>

    <!-- CONTENIDO PRINCIPAL A ANCHO COMPLETO -->
    <main class="w-full flex-grow flex flex-col items-center">
        <!-- SECCIÓN HERO -->
        <section class="w-full py-16 px-4 sm:px-6 lg:px-8 text-center bg-gradient-to-b from-slate-900 to-slate-950">
            <div class="w-full max-w-5xl mx-auto">
                <h2 class="text-4xl sm:text-6xl font-black tracking-tight mb-6 bg-gradient-to-r from-white via-purple-200 to-purple-400 bg-clip-text text-transparent">
                    Tu voz tiene un superpoder. Descúbrelo hoy.
                </h2>
                <p class="text-lg sm:text-xl text-slate-300 mb-10 max-w-3xl mx-auto font-normal leading-relaxed">
                    Canta solo 15 segundos y obtén tu tipo de voz, rango, afinación y puntuación exacta. Todo procesado directamente en tu móvil con la máxima seguridad y calidad profesional.
                </p>
                <div class="flex flex-col sm:flex-row justify-center gap-4 w-full max-w-md mx-auto">
                    <a href="#escanner" class="w-full sm:w-auto bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-black py-4 px-8 rounded-2xl shadow-xl shadow-purple-600/30 text-lg transition transform hover:scale-105">
                        Iniciar Escáner Vocal
                    </a>
                </div>
            </div>
        </section>

        <!-- SECCIÓN DEL ESCÁNER Y ESTUDIO -->
        <section id="estudio" class="w-full py-16 px-4 sm:px-6 lg:px-8 bg-slate-950 border-t border-slate-900">
            <div class="w-full max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
                <div class="bg-slate-900/80 border border-purple-500/20 rounded-3xl p-8 shadow-2xl backdrop-blur-sm">
                    <div class="w-14 h-14 bg-purple-600/20 rounded-2xl flex items-center justify-center text-purple-400 text-2xl font-bold mb-6 border border-purple-500/30">🎧</div>
                    <h3 class="text-2xl sm:text-3xl font-black mb-4 text-white">Escáner y Grabación Profesional</h3>
                    <p class="text-slate-300 mb-6 leading-relaxed">
                        Graba tu voz sobre bases originales compuestas cada día. Nuestro motor ajusta la afinación, añade efectos de estudio y te prepara el audio listo para triunfar en redes sociales.
                    </p>
                    <ul class="space-y-3 text-slate-300 font-medium mb-8">
                        <li class="flex items-center gap-3">✅ Análisis de rango, estabilidad y pureza armónica.</li>
                        <li class="flex items-center gap-3">✅ Catálogo diario con bases musicales originales.</li>
                        <li class="flex items-center gap-3">✅ Descarga directa en WAV o vídeo vertical para TikTok y Reels.</li>
                    </ul>
                    <div id="escanner"></div>
                </div>

                <div class="bg-gradient-to-br from-purple-900/30 to-slate-900/80 border border-purple-500/30 rounded-3xl p-8 shadow-2xl">
                    <span class="bg-amber-500/20 text-amber-300 text-xs px-3 py-1 rounded-full uppercase tracking-wider font-bold border border-amber-500/30 inline-block mb-4">Pase VIP Ilimitao</span>
                    <h3 class="text-3xl font-black mb-4 text-white">Lleva tu talento al siguiente nivel</h3>
                    <p class="text-slate-300 mb-6 leading-relaxed">
                        Disfruta de grabaciones ilimitadas, prioridad absoluta en el ranking diario de SingVoz y herramientas exclusivas para creadores de contenido.
                    </p>
                    <div class="text-3xl font-black text-amber-400 mb-6">2,99 € <span class="text-sm font-normal text-slate-400">/ mes</span></div>
                    <a href="https://buy.stripe.com/placeholder" class="block w-full bg-gradient-to-r from-amber-500 to-yellow-400 hover:from-amber-400 hover:to-yellow-300 text-slate-950 font-black py-4 px-6 rounded-2xl text-center shadow-xl shadow-amber-500/20 text-lg transition transform hover:scale-105 uppercase">
                        Obtener Pase VIP Ilimitao
                    </a>
                </div>
            </div>
        </section>

        <!-- SECCIÓN DE PLANES -->
        <section id="planes" class="w-full py-20 px-4 sm:px-6 lg:px-8 bg-slate-900/50 border-t border-slate-900">
            <div class="w-full max-w-7xl mx-auto text-center">
                <h3 class="text-3xl sm:text-5xl font-black mb-4 text-white">Elige tu plan perfecto</h3>
                <p class="text-slate-400 mb-12 max-w-2xl mx-auto">Empieza gratis o desbloqueta todo el potencial con nuestro Pase VIP Ilimitao impulsado de forma segura por Stripe.</p>
                
                <div class="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
                    <!-- PLAN GRATIS -->
                    <div class="bg-slate-900 border border-slate-800 rounded-3xl p-8 text-left flex flex-col justify-between shadow-xl">
                        <div>
                            <h4 class="text-xl font-bold text-white mb-2">Plan Gratuito</h4>
                            <p class="text-slate-400 text-sm mb-6">Ideal para descubrir el potencial de tu voz y empezar a divertirte.</p>
                            <div class="text-3xl font-black text-white mb-6">0 € <span class="text-sm font-normal text-slate-400">/ siempre</span></div>
                            <ul class="space-y-3 text-slate-300 text-sm mb-8">
                                <li>✅ Escáner de potencial vocal</li>
                                <li>✅ Acceso a canciones del catálogo</li>
                                <li>✅ Grabación básica en el navegador</li>
                            </ul>
                        </div>
                        <button class="w-full bg-slate-800 hover:bg-slate-700 text-white font-bold py-3 rounded-xl transition">Plan Actual</button>
                    </div>

                    <!-- PLAN PRO / VIP -->
                    <div class="bg-gradient-to-b from-purple-950/60 to-slate-900 border-2 border-purple-500 rounded-3xl p-8 text-left flex flex-col justify-between shadow-2xl relative overflow-hidden">
                        <div class="absolute top-0 right-0 bg-purple-600 text-white text-xs font-black px-4 py-1.5 rounded-bl-2xl uppercase tracking-wider">Recomendado</div>
                        <div>
                            <h4 class="text-xl font-bold text-white mb-2">Pase VIP Ilimitao</h4>
                            <p class="text-purple-200 text-sm mb-6">Todo lo que necesitas para destacar y triunfar en redes sociales.</p>
                            <div class="text-3xl font-black text-amber-400 mb-6">2,99 € <span class="text-sm font-normal text-slate-400">/ mes</span></div>
                            <ul class="space-y-3 text-slate-200 text-sm mb-8">
                                <li>✅ Grabaciones y mezclas ilimitadas</li>
                                <li>✅ Prioridad máxima en el ranking diario</li>
                                <li>✅ Código PRO automático por correo</li>
                                <li>✅ Licencia completa para redes sociales</li>
                            </ul>
                        </div>
                        <a href="https://buy.stripe.com/placeholder" class="block w-full bg-gradient-to-r from-amber-500 to-yellow-400 hover:from-amber-400 hover:to-yellow-300 text-slate-950 font-black py-3 px-6 rounded-xl text-center shadow-lg transition uppercase">
                            ¡Comprar Pase VIP Ahora!
                        </a>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <!-- PIE DE PÁGINA OBLIGATORIO A ANCHO COMPLETO -->
    <footer class="w-full bg-slate-950 border-t border-slate-900 py-12 px-4 sm:px-6 lg:px-8 text-center text-slate-400 text-sm">
        <div class="w-full max-w-7xl mx-auto flex flex-col items-center gap-4">
            <p class="font-bold text-white text-base m-0">Community16 LLC</p>
            <p class="m-0 text-slate-400">500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · Tel: +1 505 437 5675</p>
            <p class="m-0">Contacto: <a href="mailto:community16jalda@gmail.com" class="text-purple-400 hover:underline">community16jalda@gmail.com</a></p>
            <div class="flex flex-wrap justify-center gap-6 mt-4 font-semibold text-purple-300">
                <a href="aviso-legal.html" class="hover:underline">Aviso Legal</a>
                <a href="privacidad.html" class="hover:underline">Política de Privacidad</a>
            </div>
            <p class="mt-6 text-xs text-slate-600 m-0">© 2023-2026 Community16 LLC. Todos los derechos reservados.</p>
        </div>
    </footer>
</body>
</html>