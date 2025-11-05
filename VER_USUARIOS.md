# 👥 Ver Usuarios en la Base de Datos

## Opción 1: SQL Shell (psql) - Más Rápido

1. **Abre SQL Shell (psql)** desde el menú de Windows
2. Presiona **Enter** varias veces (usa valores por defecto)
3. Escribe tu contraseña de PostgreSQL
4. Conéctate a la base de datos:
   ```sql
   \c recetas_db
   ```
5. Ver todos los usuarios:
   ```sql
   SELECT id, username, email, first_name, last_name, created_at FROM users;
   ```
6. Ver solo información básica:
   ```sql
   SELECT id, username, email, first_name, last_name FROM users;
   ```
7. Contar cuántos usuarios hay:
   ```sql
   SELECT COUNT(*) FROM users;
   ```
8. Ver un usuario específico:
   ```sql
   SELECT * FROM users WHERE username = 'nombre_de_usuario';
   ```

---

## Opción 2: pgAdmin (Interfaz Gráfica)

1. **Abre pgAdmin 4** desde el menú de Windows
2. Conéctate al servidor (si no lo has hecho):
   - Clic derecho en **"Servers"** → **"Create"** → **"Server"**
   - **General**: Nombre: `PostgreSQL Local`
   - **Connection**: Host `localhost`, Port `5432`, Username `postgres`, Password (tu contraseña)
3. **Navega a los datos:**
   - Expande **"PostgreSQL Local"** → **"Databases"** → **"recetas_db"** → **"Schemas"** → **"public"** → **"Tables"** → **"users"**
   - Clic derecho en **"users"** → **"View/Edit Data"** → **"All Rows"**
4. Verás una tabla con todos los usuarios

---

## Opción 3: Endpoint API (Para Desarrollo)

Si quieres verlo desde el navegador o una herramienta como Postman, puedo crear un endpoint simple. ¿Quieres que lo agregue?

---

## Comandos SQL Útiles

```sql
-- Ver todos los usuarios con información básica
SELECT id, username, email, first_name, last_name, created_at 
FROM users 
ORDER BY created_at DESC;

-- Ver solo usuarios activos
SELECT id, username, email, first_name, last_name 
FROM users 
WHERE is_active = true;

-- Ver estructura de la tabla
\d users

-- Ver todas las tablas
\dt

-- Salir
\q
```

---

¡La forma más rápida es usar SQL Shell (psql) con el comando `SELECT`! 🚀

