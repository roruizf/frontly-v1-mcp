# Contexto para Claude Code — frontly-v1-mcp

**Frontly V1** = editor clásico en `https://app.frontly.ai` (NO la V2 en v2.frontly.ai).
Este proyecto es un MCP + CLI no oficial para que un agente construya apps en Frontly V1.

Lee primero, en este orden:
1. `docs/PROJECT.md` — qué es, hallazgos, alcance, riesgos.
2. `docs/PLAN.md` — plan por fases. **Ejecútalo de forma autónoma**, fase por fase.
3. `docs/API.md` y `docs/BLOCKS.md` — API interna y formato de páginas/bloques.
4. `docs/PROGRESS.md` — bitácora (créala si no existe). Retoma desde donde quedó.

Material de investigación: `research/` (git-ignored; el bundle del editor V1, ver README para obtenerlo: la verdad
sobre endpoints y propiedades de bloques está ahí). `examples/frontly-mcp-demo/` tiene las páginas de la app demo.

## Modo de trabajo
- Trabaja de forma independiente: investiga, implementa, prueba, documenta y haz commit al cerrar cada fase.
- Detente a preguntar solo en los puntos 🛑 del plan o ante cualquier acción destructiva.
- Registra en `docs/PROGRESS.md` cada verificación real contra la API (endpoint, body, respuesta resumida).

## Reglas
- App de pruebas y de la documentación: **Frontly MCP Demo, app_id 35173** (`frontly-mcp-demo.frontly.ai`, datos
  ficticios; se construye con `tools/pages/demo_portal.py`). No modificar otras apps sin permiso explícito.
- **Repo público:** ejemplos, docs, tests y bitácora usan solo la app demo o datos inventados. Las apps reales del
  dueño y de sus clientes viven en un repo privado aparte; nunca copies aquí sus ids, subdominios, planillas ni datos.
- Antes de experimentos: `frontly backup-all`.
- No editar páginas originales: crea (`create_page`) o duplica (`duplicate_page`) y trabaja ahí.
- `save_page` reemplaza la página completa: parte siempre del JSON actual. Primero `dry_run`.
- Páginas nuevas con `newLayoutSystem: true`, `columnSpan`/`rowSpan`, `Row`/`Column` + `layoutParent`.
- Nunca borrar apps (`DELETE /app_settings/`) ni data sources.
- Nunca imprimir, loguear ni commitear `FRONTLY_TOKEN`, la carpeta `backups/` ni claves `app.*_api_key`.
- No obtengas el token tú: pídeselo al usuario (cookie `accessToken`, ver README).
