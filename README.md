# Página de práctica — Burp Suite

Página web **vulnerable a propósito** para practicar con **Burp Suite** en Kali Linux.
Es un formulario de inicio de sesión con fallos de seguridad puestos adrede, para
aprender a interceptar y analizar el tráfico web.

> ⚠️ **Solo para uso académico y en local (127.0.0.1).**
> No la publiques en internet ni uses estas técnicas contra sitios que no sean tuyos.

---

## ¿Qué contiene?

| Archivo | Qué hace |
|---|---|
| `servidor.py` | El "servidor" de la página. Enciende el sitio y responde a las peticiones. Usa **solo Python 3** (nada que instalar). |
| `index.html` | La página de inicio de sesión (el formulario que ve el usuario). |
| `style.css` | Los estilos (solo apariencia). |
| `README.md` | Este archivo. |

---

## Requisitos

- **Python 3** — ya viene incluido en Kali Linux (no se instala nada).

Para comprobar que lo tienes: en una terminal escribe `python3 --version`.

---

## Cómo ejecutarla

1. Descarga y descomprime esta carpeta.
2. Abre una **terminal** dentro de la carpeta.
3. Enciende el servidor:
   ```bash
   python3 servidor.py
   ```
4. **Deja esa terminal abierta.** Abre el navegador en:
   ```
   http://127.0.0.1:8080
   ```
5. Para detener el servidor: `Ctrl + C` en la terminal.

> ❗ No abras `index.html` con doble clic: así se abre como archivo (`file://`)
> y no viaja por HTTP, por lo que Burp no vería nada. **Tiene que ser por el servidor.**

---

## Datos de la práctica (resumen)

- **Usuario / contraseña:** `cliente` / `cliente123`
- **Cookie de sesión:** `sesion` → guarda el rol en Base64 (`rol=cliente`).
  Cambiándola a `rol=admin` se entra al panel de administrador (Ejercicio 4).
- **PIN de respaldos:** `742` (objetivo del Intruder, Ejercicio 5).
- **Rutas ocultas:** `/respaldo` y `/config` responden `200`; `/admin` responde `403`
  (Ejercicio 6).

---

## Cómo subirla a GitHub

### Opción A — desde la web (la más fácil)
1. Entra a <https://github.com> e inicia sesión.
2. Arriba a la derecha: **+ → New repository**.
3. Nombre del repositorio: **`practica-burp`** (así el ZIP se llama `practica-burp-main`,
   igual que en la presentación). Ponlo en **Public**.
4. Crea el repositorio y entra a **Add file → Upload files**.
5. Arrastra los 4 archivos (`servidor.py`, `index.html`, `style.css`, `README.md`).
6. **Commit changes.** Listo: comparte el link del repositorio.

### Opción B — por comandos (git)
```bash
cd practica-burp
git init
git add .
git commit -m "Pagina de practica Burp Suite"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/practica-burp.git
git push -u origin main
```

Los que hagan la práctica entran al link → **Code → Download ZIP** → descomprimen →
`python3 servidor.py`.
