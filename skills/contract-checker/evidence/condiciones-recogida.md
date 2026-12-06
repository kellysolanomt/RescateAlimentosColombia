# Hallazgo RES: confirmación de condiciones de recogida

El contrato de diseño restringía el valor de condicionesConfirmadas a true. En 1f47c8a, el OpenAPI emitido por FastAPI declaraba un booleano sin restricción. La comprobación inicial de contract-checker daba cero diferencias porque solo comparaba rutas y obligatoriedad. El servicio rechazaba false, pero la documentación permitía enviarlo.

En 76d131a se restringió la entrada a Literal[True]. El OpenAPI exportado representa la regla como const: true y la prueba HTTP confirma que false devuelve 422 antes de modificar inventario o emitir eventos.

Se amplió el verificador para comparar enum y const de primer nivel. La prueba exporta OpenAPI, comprueba que enum: [true] y const: true coinciden, quita const en una copia local y verifica que aparece una diferencia para condicionesConfirmadas. Resultado: 11 pruebas aprobadas con FastAPI TestClient y almacenamiento en memoria.

Este registro documenta el contraste y la corrección observados. La validación humana corresponde al equipo durante la revisión del PR #8. El ejercicio no prueba PostgreSQL ni la entrega de eventos entre contextos.
