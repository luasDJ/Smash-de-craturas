# Smash de Criaturas

## Recompensas en Supabase

1. Ejecuta [`supabase/rewards.sql`](./supabase/rewards.sql) en el SQL Editor del proyecto Supabase.
2. En **Authentication → Providers**, habilita Email y **Anonymous Sign-Ins** para permitir el acceso de invitado.
3. En **Authentication → Bot and Abuse Protection → CAPTCHA**, selecciona hCaptcha y pega allí el **secret key** de hCaptcha. En el HTML configura el **site key público** en `HCAPTCHA_SITE_KEY`; es el valor que se puede mostrar en el navegador. En la configuración del sitio hCaptcha, autoriza `localhost` y el hostname exacto del dominio publicado (sin protocolo ni puerto). No pongas el secret key en el HTML.
4. Para autorizar tu cuenta como administradora, inicia sesión y ejecuta en el SQL Editor (reemplaza el correo):

   ```sql
   insert into public.game_admins (user_id)
   select id from auth.users where lower(email) = lower('TU_CORREO')
   on conflict (user_id) do nothing;
   ```

5. La aplicación da 30 gemas al terminar una partida (no Entrenamiento). Los sobres cuestan 100 gemas; pueden desbloquear un personaje o dar 50 gemas. Los personajes repetidos compensan 50 gemas.

## Confirmación de correo

Al registrarse, Supabase devuelve al jugador a `confirmacion.html`, que valida el enlace y muestra si la cuenta quedó activada. En **Authentication → URL Configuration → Redirect URLs**, permite `https://luasdj.github.io/Smash-de-craturas/confirmacion.html` (y la URL equivalente de desarrollo si la usas). Para servir la página en un subdominio real, configura ese hostname en el proveedor de hosting y el registro DNS correspondiente; después, el `emailRedirectTo` del registro debe apuntar a `https://TU_SUBDOMINIO/confirmacion.html`.

El panel aparece solo para cuentas añadidas a `game_admins`. Permite otorgar gemas/personajes, bloquear o desbloquear cuentas registradas por correo, bloquear toda la web mostrando un motivo y publicar un anuncio en vivo con audio opcional. Un administrador autorizado puede seguir entrando para desbloquear la web. Los bloqueos de cuentas se aplican en las funciones de Supabase y se notifican a las sesiones abiertas. Los avisos usan Supabase Realtime; la música se guarda en el bucket `admin-abuse-music` (máximo 10 MB por archivo; MP3, OGG, WAV o M4A). El audio del anuncio se intenta reproducir en bucle como música de fondo y reemplaza la música del juego; el aviso visual desaparece a los cinco segundos y el reproductor no muestra controles. Si el navegador bloquea la reproducción automática, interactúa con la página o usa el botón de música.

`SMASH26` desbloquea los personajes ocultos; no es una credencial administrativa porque el código del juego es público. No configures la `service_role` key en la web; la clave publicable del cliente es suficiente.

## Combate y chat online

El combate online usa canales Broadcast y Presence de Supabase Realtime. No hace falta crear tablas nuevas para las salas, el matchmaking, los nicknames o el chat:

1. Habilita **Realtime** en el proyecto Supabase.
2. Mantén habilitados Broadcast y Presence para los canales públicos del cliente.
3. Pulsa **Combate en línea** para buscar rival automáticamente, o usa **Crear sala** y comparte el código.
4. Cuando se encuentre rival, ambos tienen unos segundos para elegir personaje; el combate empieza automáticamente a los 8 segundos. El invitado puede pulsar **Estoy listo** o el anfitrión **Iniciar combate** para empezar antes.
5. Las cuentas nuevas guardan el nickname en sus metadatos de autenticación. A las cuentas antiguas sin nickname se les pedirá elegir uno al entrar.

Los nicknames aparecen sobre los paneles de selección y se usan en el chat. Las salas, la cola de matchmaking y los mensajes son temporales: no requieren tablas ni se conservan al salir.

**Combate competitivo:** pulsa **Combate competitivo** para entrar en una cola separada del combate normal. Se juega en Versus; la victoria da 25 puntos y la derrota 10. Los rangos son Bronce (0), Plata (100), Oro (250), Platino (500) y Diamante (900). El resultado solo actualiza puntos cuando ambos jugadores confirman el mismo ganador; si no coincide, no se conceden puntos. El perfil y los 50 primeros puestos aparecen en el panel online. Ejecuta `supabase/rewards.sql` para crear las tablas y funciones competitivas.

El panel de administración permite entregar pociones x2 por correo o activar cargas globales. Cada carga duplica las 30 gemas de una partida válida y se consume al terminarla. Una carga global queda disponible una vez para cada jugador, incluidos los que se registren más adelante. Vuelve a ejecutar `supabase/rewards.sql` en el SQL Editor para corregir las funciones de entrega y habilitar las nuevas funciones.

El historial privado muestra las últimas 30 partidas de la cuenta y permite ver grabaciones WebM del canvas (sin audio, máximo 50 MB) guardadas en el bucket privado `match-replays`. Las grabaciones requieren un navegador con `MediaRecorder`/WebM y una partida terminada. Los administradores pueden asignar o quitar el rol Bug Finder desde su panel; ese rol permite enviar reportes que aparecen en la lista de bugs del panel de administración.