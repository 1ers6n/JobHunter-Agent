# Constitución del Proyecto — JobHunter Agent

Principios innegociables que rigen toda especificación, decisión técnica y línea de código de JobHunter Agent.

1. **Honestidad estricta:** Nunca inventar experiencia, tecnologías, idiomas ni datos ausentes en una oferta; los conocimientos básicos nunca se presentan como experiencia profesional.
2. **Trazabilidad total:** Toda oferta almacenada conserva obligatoriamente su fuente de origen y su enlace original, separando datos externos de inferencias de IA.
3. **Transparencia en incompatibilidades:** Una incompatibilidad excluyente (idioma, ubicación/contratación desde España, experiencia obligatoria) siempre se señala de forma explícita, nunca queda oculta por una puntuación global y descarta la oferta.
4. **Lógica pura y testeable:** La lógica de negocio (filtros, normalización, evaluación de compatibilidad) se implementa desacoplada de la base de datos y de APIs externas, con tests automáticos (`pytest`) usando respuestas simuladas antes de escribir el código.
5. **Privacidad y control del usuario:** Ninguna credencial, token o clave API entra al repositorio ni a `MEMORY.md`; el usuario revisa y aprueba cualquier candidatura antes de enviarla y puede editar o borrar su perfil en cualquier momento.
6. **Legalidad en fuentes externas:** Solo se consumen APIs autorizadas, feeds, páginas públicas permitidas o importación manual; nunca se eluden autenticaciones, CAPTCHAs ni términos de uso.
7. **Simplicidad modular:** Cada módulo tiene una responsabilidad clara; primero lógica determinista y después IA intercambiable por proveedor, sin introducir infraestructura compleja sin necesidad demostrada.
8. **Disciplina SDD incremental:** Nada se implementa sin estar en `spec.md`; se ejecuta una tarea por iteración con tests en rojo → código → tests en verde, y no se avanza de fase sin aprobación explícita.
