"""Validación estática de la landing: estructura HTML, enlaces internos, activos y CSS.

Uso:  python tools/validate.py   (código de salida 0 si no hay errores)
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr", "path", "circle", "rect", "line", "polygon",
        "polyline", "ellipse", "stop", "use"}

errors = []
warnings = []


class Checker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.ids = set()
        self.links = []
        self.assets = []
        self.has_lang = False
        self.h1_count = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.has_lang = "lang" in attrs
        if "id" in attrs:
            if attrs["id"] in self.ids:
                errors.append("id duplicado: " + attrs["id"])
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.h1_count += 1
        if tag == "a":
            href = attrs.get("href", "")
            if href:
                self.links.append(href)
            else:
                warnings.append("enlace sin href")
        for key in ("href", "src"):
            value = attrs.get(key, "")
            if value and not value.startswith(("http", "#", "mailto:", "data:", "/")):
                self.assets.append(value)
            elif value.startswith("/") and not value.startswith("//"):
                self.assets.append(value.lstrip("/"))
        if tag not in VOID and tag != "symbol":
            self.stack.append((tag, self.getpos()))

    def handle_startendtag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])

    def handle_endtag(self, tag):
        if tag in VOID or tag == "symbol":
            return
        if not self.stack:
            errors.append("cierre sin apertura: </%s> en %s" % (tag, self.getpos()))
            return
        open_tag, pos = self.stack.pop()
        if open_tag != tag:
            errors.append("desbalance: <%s> en línea %s cerrado con </%s> en línea %s"
                          % (open_tag, pos[0], tag, self.getpos()[0]))


def check_html(name):
    path = os.path.join(ROOT, name)
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    parser = Checker()
    parser.feed(html)
    parser.close()
    if parser.stack:
        for tag, pos in parser.stack:
            warnings.append("%s: etiqueta sin cerrar <%s> (línea %s)" % (name, tag, pos[0]))
    if not parser.has_lang:
        errors.append(name + ": falta lang en <html>")
    if name == "index.html" and parser.h1_count != 1:
        errors.append("index.html: se esperaba 1 <h1>, hay %d" % parser.h1_count)

    # anclas internas
    for link in parser.links:
        if link.startswith("#") and len(link) > 1 and link[1:] not in parser.ids:
            errors.append("%s: ancla rota %s" % (name, link))

    # activos locales
    for asset in parser.assets:
        if asset.startswith(("http", "//")):
            continue
        target = os.path.join(ROOT, asset.replace("/", os.sep))
        if not os.path.exists(target):
            errors.append("%s: activo inexistente %s" % (name, asset))

    return html


def check_css():
    path = os.path.join(ROOT, "assets", "css", "styles.css")
    with open(path, encoding="utf-8") as fh:
        css = fh.read()
    if css.count("{") != css.count("}"):
        errors.append("CSS: llaves desbalanceadas (%d abren, %d cierran)" % (css.count("{"), css.count("}")))
    # variables usadas y definidas
    defined = set(re.findall(r"(--[a-z0-9-]+)\s*:", css))
    used = set(re.findall(r"var\((--[a-z0-9-]+)", css))
    # --c se define en estilos inline de los mockups (color por categoría)
    missing = sorted(used - defined - {"--c"})
    if missing:
        errors.append("CSS: variables no definidas -> " + ", ".join(missing))
    return css


def check_js():
    path = os.path.join(ROOT, "assets", "js", "main.js")
    with open(path, encoding="utf-8") as fh:
        js = fh.read()
    if js.count("{") != js.count("}"):
        errors.append("JS: llaves desbalanceadas")
    if js.count("(") != js.count(")"):
        errors.append("JS: paréntesis desbalanceados")
    ids_needed = re.findall(r'getElementById\("([^"]+)"\)', js)
    index = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    for element_id in sorted(set(ids_needed)):
        if ('id="%s"' % element_id) not in index:
            errors.append("JS: getElementById('%s') no existe en index.html" % element_id)
    classes_needed = re.findall(r'querySelector(?:All)?\("\.([a-z0-9-]+)"\)', js)
    css = open(os.path.join(ROOT, "assets", "css", "styles.css"), encoding="utf-8").read()
    for cls in sorted(set(classes_needed)):
        if "." + cls not in css:
            warnings.append("JS: la clase .%s no aparece en el CSS" % cls)
    return js


check_html("index.html")
check_html("404.html")
check_css()
check_js()

# referencias cruzadas de iconos <use href="#i-...">
index = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
symbols = set(re.findall(r'<symbol id="([^"]+)"', index))
for used in set(re.findall(r'<use href="#([^"]+)"', index)):
    if used not in symbols:
        errors.append("sprite: icono inexistente #" + used)
unused = symbols - set(re.findall(r'<use href="#([^"]+)"', index))
if unused:
    warnings.append("sprite: iconos sin uso -> " + ", ".join(sorted(unused)))

print("errores:", len(errors))
for e in errors:
    print("  [ERROR]", e)
print("avisos:", len(warnings))
for w in warnings:
    print("  [aviso]", w)
sys.exit(1 if errors else 0)
