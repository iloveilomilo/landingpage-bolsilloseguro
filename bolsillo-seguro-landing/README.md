# Bolsillo Seguro — Landing page

Landing promocional de **Bolsillo Seguro — Finanzas en control**, la PWA de control de
finanzas personales (transacciones, presupuestos, metas de ahorro y deudas).

Sitio **estático** (HTML + CSS + JavaScript, sin build) listo para desplegarse en
**Render → Static Site**.

---

## 1. Estructura

```
bolsillo-seguro-landing/
├─ index.html               # Landing completa (hero, funciones, mockups, FAQ, CTA)
├─ 404.html                 # Página de error personalizada
├─ render.yaml              # Blueprint de Render (sitio estático + cabeceras)
├─ robots.txt
├─ sitemap.xml
└─ assets/
   ├─ css/styles.css        # Design tokens (paleta de la app) + modo oscuro + responsive
   ├─ js/main.js            # Tema persistente, menú móvil, nav activa, scroll reveal
   └─ img/
      ├─ favicon.svg
      ├─ favicon-32.png
      ├─ apple-touch-icon.png
      ├─ icon-512.png
      ├─ logo.svg
      └─ og-image.png       # Imagen para Open Graph / Twitter (1200×630)

tools/
├─ make_assets.py           # Regenera iconos y og-image.png con Pillow
└─ validate.py              # Validación estática (HTML, anclas, activos, CSS, sprite)
```

## 2. Ver la página en local

No necesita Node ni compilación. Basta con servir la carpeta:

```powershell
cd C:\Users\Maar\AppData\Local\Cline\bolsillo-seguro-landing
python -m http.server 8080
# abre http://localhost:8080
```

También funciona abriendo `index.html` con doble clic, aunque servirlo por HTTP
reproduce mejor las condiciones reales (rutas absolutas de `/assets`, 404, etc.).

### Validación

```powershell
python tools/validate.py        # 0 errores = HTML balanceado, anclas y activos OK
python tools/make_assets.py     # regenera iconos y og-image.png (requiere Pillow)
```

## 3. Desplegar en Render (recomendado: Blueprint)

1. Sube esta carpeta a un repositorio de GitHub.
2. En Render: **New + → Blueprint**, elige el repositorio. Render leerá `render.yaml`.
3. Nombre del servicio: `bolsillo-seguro-landing` (ajústalo si ya está tomado).
4. Listo. Cada `push` a `main` vuelve a publicar automáticamente.

### Alternativa manual (Static Site)

| Campo | Valor |
| --- | --- |
| **Build Command** | *(vacío)* o `echo "sin compilación"` |
| **Publish Directory** | `.` (raíz del repo) |
| **Auto-Deploy** | Yes |

Render sirve `404.html` automáticamente cuando la ruta no existe y añade
HTTPS con certificado gestionado.

> **Importante:** si el sitio no queda en la raíz del repositorio, apunta
> *Publish Directory* a la subcarpeta correspondiente.

## 4. Qué editar antes de publicar

| Buscar en el proyecto | Reemplazar por |
| --- | --- |
| `https://http--bolsillo-seguro--z287xwkqhhn5.code.run` | URL definitiva de la app (aparece 4 veces en `index.html`: header, hero, CTA final y footer) |
| `https://bolsillo-seguro.onrender.com/` | Dominio final de la landing (`index.html` en `canonical`/`og:url`, `robots.txt`, `sitemap.xml`) |
| `https://github.com/iloveilomilo/gestor-finanzas` | Repositorio público (si decides no exponerlo, elimina los enlaces del CTA y del footer) |
| `og-image.png` | Puedes regenerarla con `tools/make_assets.py` (Pillow) o sustituirla por una captura real |

Tras cambiar el dominio, actualiza también `og:image` y `twitter:image`
(dependen de la URL absoluta para que las redes sociales muestren la tarjeta).

## 5. Paleta (tomada de los design tokens de la app)

| Token | Hex | Uso en la app |
| --- | --- | --- |
| Primario | `#4E8EA2` | `theme_color`, botones, barras, sidebar activo |
| Azul profundo | `#0A4174` | Textos de énfasis y degradados |
| Azul noche | `#001D39` | Fondo oscuro / icono adaptativo |
| Celeste | `#7BBDE8` | Acentos y gráficas |
| Verde azulado | `#2A9D8F`, `#6EA2B3` | Categorías y acentos |
| Azul medio | `#49769F` | Gráficas |
| Dorado | `#D4AF37` | Metas completadas |
| Rojo | `#E63946` | Gastos |
| Naranja | `#F4A261` | Alertas |
| Morado | `#B388EB` | Categorías y lectura con IA |
| Cian | `#48B5E4` | Categorías |
| Fondo | `#F0F5F9` | `background_color` (splash) |

Todo vive en variables CSS al inicio de `assets/css/styles.css`
(`:root` y `html[data-theme="dark"]`). Cambiar un token actualiza el sitio completo.

## 6. Contenido de la página

- **Hero** con mockup del dashboard (KPIs, dona por categoría y metas) construido en HTML/CSS.
- **9 funciones** derivadas de las vistas reales: dashboard, registro rápido, escaneo de
  tickets, dictado por voz, transacciones + CSV, categorías, presupuestos, metas y deudas.
- **Tres bloques de producto**: registro rápido/ticket con IA, presupuestos con umbral de
  alerta y metas + deudas con liquidación estimada.
- **Cómo funciona** (cuenta → instalar → registrar).
- **PWA y offline** con 6 tarjetas y el aviso honesto sobre el alcance del modo sin conexión
  (shell precacheado sí, datos financieros en caché no).
- **Seguridad** (código de 5 dígitos, JWT + cookie httpOnly, bcrypt, rate limiting, Helmet,
  foto del ticket no almacenada) y stack tecnológico.
- **FAQ** con 8 preguntas en acordeón nativo (`<details>`), CTA final y footer.

## 7. Notas técnicas

- Sin dependencias externas salvo la fuente **Plus Jakarta Sans** de Google Fonts
  (con `preconnect` y `display=swap`). Los iconos son un sprite SVG inline.
- Accesibilidad: `lang="es"`, skip link, `aria-expanded`/`aria-controls` en el menú,
  `aria-pressed` en el conmutador de tema, foco visible, contraste AA y
  `prefers-reduced-motion` respetado.
- Tema claro/oscuro persistente en `localStorage` (`bs-landing-theme`); un script
  mínimo en el `<head>` lo aplica antes del primer pintado para evitar el destello blanco.
- SEO: `title`, `description`, canonical, Open Graph, Twitter Card y JSON-LD
  `SoftwareApplication`.

---

© 2026 Bolsillo Seguro · Hecho en Puebla, México.
