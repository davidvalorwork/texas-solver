# Texas Solver Setup Project

## Objective
Instalar y ejecutar `TexasSolver` (un solver GTO de Texas Hold'em open source) utilizando Docker. Luego, generar un código (en Python) que se comunique con este solver y documentar todo el proceso en un archivo `README.md`.

## Pasos del Proyecto
1. **Investigación**: Buscar el repositorio oficial de `TexasSolver` (identificado como `bupticybee/TexasSolver`). [COMPLETADO]
2. **Dockerización**: Crear un `Dockerfile` para ejecutar el solver en un contenedor Docker aislado. [COMPLETADO]
3. **Código de Integración Base**: Escribir un script en Python (`solver_wrapper.py`) que interactúe con el contenedor de Docker. [COMPLETADO]
4. **Integración con Scraper**:
    - Clonar `poker-hack-apuestas-royale`. [COMPLETADO]
    - Crear un "puente" (`poker_bridge.py`) que tome los datos del scraper (Cartas de mano y Mesa). [COMPLETADO]
    - Mapear estos datos a los comandos `set_board` y `set_range_ip`/`set_range_oop` del solver. [COMPLETADO]
    - Ejecutar el solver en tiempo real cada vez que el scraper detecte un cambio en la mesa. [COMPLETADO - Se provee guía de integración]
5. **Documentación**: Actualizar `README.md` detallando la integración completa. [COMPLETADO]

## Tareas Pendientes para Integración Total
- [ ] **Extracción de Bote y Stacks**: Implementar selectores Selenium para extraer dinámicamente el tamaño del bote y stacks de los jugadores.
- [ ] **Mapeo de Rangos Dinámico**: Ajustar rangos de IP/OOP basados en la posición de la mesa detectada por el scraper.
- [ ] **Optimización del Árbol de Juego**: Configurar perfiles de apuesta (bet sizings) más realistas para situaciones comunes.
- [ ] **Dashboard en Tiempo Real**: Crear una interfaz web (vía Flask/Streamlit) para visualizar la estrategia GTO junto a la mesa de póker.

## Reglas
- No usar credenciales o configuraciones quemadas en el código.
- Todo debe ser reproducible y estar bien documentado.
