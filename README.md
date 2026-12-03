# Smash de Criaturas

## Recompensas en Supabase

1. Ejecuta [`supabase/rewards.sql`](./supabase/rewards.sql) en el SQL Editor del proyecto Supabase.
2. En **Authentication → Providers**, habilita Email y **Anonymous Sign-Ins** para permitir el acceso de invitado.
3. La aplicación da 30 gemas al terminar una partida (no Entrenamiento). Los sobres cuestan 100 gemas; pueden desbloquear un personaje o dar 50 gemas. Los personajes repetidos compensan 50 gemas.

El progreso se guarda por cuenta. No configures la `service_role` key en la web; la clave publicable del cliente es suficiente.