# Preparación del administrador inicial

Propuesta IAM para revisión de Kelly, validada con PostgreSQL sintético; no ejecutada sobre usuarios reales.

1. Arrancar la aplicación con PostgreSQL para aplicar las migraciones IAM, incluida 003.
2. Registrar la cuenta por `POST /iam/usuarios` con el contrato habitual; no enviar rol administrador. La cuenta conserva su contraseña, que no se pasa al comando.
3. En una terminal local autorizada, configurar DATABASE_URL hacia esa misma base. No escribir la URL con contraseña en documentos, argumentos ni bitácora.
4. Ejecutar desde la raíz: `uv run python -m rescate.identity_access.adapters.bootstrap --correo administrador@example.org`, sustituyendo el correo de la cuenta creada.
5. Salida `administracion_inicializada`, código 0: iniciar sesión con la credencial ya registrada. El rol se consulta desde persistencia, no desde el JWT. Repetición: código 2, `administracion_ya_inicializada`.

Falta de DATABASE_URL, cuenta inexistente/deshabilitada o correo inválido: código 2 y error estable. Fallo técnico: código 3, sin traza ni URL. Las migraciones no se aplican desde el comando. No borrar el marcador para conceder nuevos administradores; el flujo de administración adicional/recuperación queda fuera del incremento. El operador local con acceso a PostgreSQL forma parte del límite de confianza del despliegue; este comando no verifica su identidad por sesión web.

Las pruebas requieren un usuario SQL con permiso de crear bases temporales, únicamente en el entorno aislado de validación. La cuenta de producción para el comando no requiere ese permiso: solo acceso a las tablas IAM ya migradas y su bloqueo transaccional.
