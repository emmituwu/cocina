# 🚀 Comandos Rápidos para Ejecutar el Proyecto

## 📋 PRIMERA VEZ (Solo una vez - Instalar dependencias nuevas)

### Backend - Instalar dependencias de autenticación:
```bash
cd ~/Desktop/comida/backend
source venv/Scripts/activate
pip install python-jose[cryptography] passlib[bcrypt] bcrypt
```

### Frontend - Instalar dependencias de rutas:
```bash
cd ~/Desktop/comida/frontend
npm install
```

---

## 🖥️ SIEMPRE QUE QUIERAS EJECUTAR EL PROYECTO:

### Terminal 1 - Backend (API)

Abre **Git Bash** o **PowerShell** y ejecuta:

```bash
cd ~/Desktop/comida/backend
source venv/Scripts/activate
python -B main.py
```

**Nota:** El flag `-B` previene la generación de archivos `__pycache__`

**IMPORTANTE:**
- ✅ Debes ver `(venv)` al inicio del prompt después de activar
- ✅ El servidor estará corriendo en: http://localhost:8000
- ⚠️ **NO cierres esta terminal** - déjala corriendo

---

### Terminal 2 - Frontend (Interfaz Web)

Abre una **NUEVA** terminal (Git Bash o PowerShell) y ejecuta:

```bash
cd ~/Desktop/comida/frontend
npm run dev
```

**IMPORTANTE:**
- ✅ El frontend estará corriendo en: http://localhost:3000
- ⚠️ **NO cierres esta terminal** - déjala corriendo

---

## 🌐 Abrir la Aplicación

Abre tu navegador y ve a:
- **http://localhost:3000** → Te redirigirá automáticamente a `/login`
- Primero crea una cuenta o inicia sesión
- Luego podrás usar la aplicación

---

## 📝 Resumen de Comandos (Copia y Pega)

### Terminal 1 - Backend:
```bash
cd ~/Desktop/comida/backend && source venv/Scripts/activate && python -B main.py
```

### Terminal 2 - Frontend:
```bash
cd ~/Desktop/comida/frontend && npm run dev
```

---

## 🔐 Flujo de Autenticación:

1. **Primera vez:** Ve a http://localhost:3000
2. **Crear cuenta:** Haz clic en "Regístrate aquí"
3. **Completa el formulario:** Nombre, Apellido, Username, Email, Contraseña
4. **Inicia sesión:** Con tu username y contraseña
5. **¡Listo!** Ya puedes usar la aplicación

---

## ⚠️ Si el Backend no Funciona:

Si ves error de módulos faltantes, ejecuta:
```bash
cd ~/Desktop/comida/backend
source venv/Scripts/activate
pip install -r requirements.txt
pip install python-jose[cryptography] passlib[bcrypt] bcrypt
python main.py
```

---

## ⚠️ Si el Frontend no Funciona:

Si ves error de módulos faltantes, ejecuta:
```bash
cd ~/Desktop/comida/frontend
npm install
npm run dev
```

---

## 🛑 Para Detener el Proyecto:

- En cualquier terminal, presiona: **Ctrl + C**
- Repite en ambas terminales si es necesario

---

## ✅ Verificar que Todo Funciona:

1. **Backend:** Abre http://localhost:8000/docs (deberías ver la documentación de la API)
2. **Frontend:** Abre http://localhost:3000 (deberías ver la página de login)
3. **Login:** Crea una cuenta o inicia sesión
4. **App:** Deberías ver la interfaz de recetas con tu nombre arriba

---

## 🎯 Checklist Rápido:

- [ ] Terminal 1 abierta con backend corriendo
- [ ] Terminal 2 abierta con frontend corriendo  
- [ ] Navegador abierto en http://localhost:3000
- [ ] Puedo ver la página de login
- [ ] Puedo crear una cuenta o iniciar sesión
- [ ] Puedo ingresar ingredientes y generar recetas

---

## 💡 Tips:

- **Guarda estos comandos** en un archivo de texto para tenerlos a mano
- **Usa pestañas** en tu terminal para tener ambas ventanas visibles
- **Si olvidas tu contraseña:** Por ahora puedes crear una nueva cuenta con otro username/email

¡Listo! 🎉
