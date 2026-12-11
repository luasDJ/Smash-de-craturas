#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aplica a tu index.html:
  - parche_mapa.js        (fondo, isla, texturas, postprocesado, sombra)
  - parche_ui_login.txt   (hub estilo ESTE2 + login nuevo)

Uso:
    python aplicar_parches.py index.html

Pon los 3 archivos (este .py, parche_mapa.js y parche_ui_login.txt) en la
misma carpeta. Crea:
    index_backup.html  -> copia de seguridad de tu original
    index_nuevo.html   -> el resultado
"""
import re
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
avisos = []


def ok(msg):
    print("  [OK]  " + msg)


def fallo(msg):
    avisos.append(msg)
    print("  [!!]  " + msg)


def span_funcion(src, cabecera):
    """Devuelve (inicio, fin) de una función buscando su llave de cierre."""
    s = src.find(cabecera)
    if s < 0:
        return None
    i = src.index("{", s)
    depth, q, j = 0, None, i
    while j < len(src):
        ch = src[j]
        if q:
            if ch == "\\":
                j += 1
            elif ch == q:
                q = None
        else:
            if ch in "'\"":
                q = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return s, j + 1
        j += 1
    return None


def sacar_funcion(src, cabecera):
    sp = span_funcion(src, cabecera)
    if not sp:
        raise SystemExit("No encuentro '%s' en el archivo de parche." % cabecera)
    return src[sp[0]:sp[1]]


def reemplazar_funcion(texto, cabecera, nueva, nombre):
    sp = span_funcion(texto, cabecera)
    if not sp:
        fallo("No encontré %s en tu index (no se sustituyó)." % nombre)
        return texto
    ok("Sustituida " + nombre)
    return texto[:sp[0]] + nueva + texto[sp[1]:]


def reemplazar_una(texto, viejo, nuevo, nombre):
    n = texto.count(viejo)
    if n != 1:
        fallo("%s: esperaba 1 coincidencia y hay %d (no se aplicó)." % (nombre, n))
        return texto
    ok(nombre)
    return texto.replace(viejo, nuevo)


def reemplazar_regex(texto, patron, repl, nombre, flags=0):
    nuevo, n = re.subn(patron, repl, texto, count=1, flags=flags)
    if n != 1:
        fallo("%s: no encontré el sitio (no se aplicó)." % nombre)
        return texto
    ok(nombre)
    return nuevo


def main():
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "index.html"
    if not entrada.exists():
        raise SystemExit("No encuentro %s. Uso: python aplicar_parches.py index.html" % entrada)
    pm = AQUI / "parche_mapa.js"
    pu = AQUI / "parche_ui_login.txt"
    for p in (pm, pu):
        if not p.exists():
            raise SystemExit("Falta el archivo %s en la misma carpeta." % p.name)

    texto = entrada.read_text(encoding="utf-8")
    shutil.copyfile(entrada, entrada.with_name("index_backup.html"))
    print("Copia de seguridad: index_backup.html\n")
    mapa = pm.read_text(encoding="utf-8")
    ui = pu.read_text(encoding="utf-8")

    # ------------------------------------------------------------------ MAPA
    print("== MAPA Y TEXTURAS ==")
    if "function hexA(" in texto:
        ok("hexA ya existía")
    else:
        hexa = sacar_funcion(mapa, "function hexA(")
        sp = span_funcion(texto, "function rng(")
        if sp:
            fin_linea = texto.find("\n", sp[1])
            texto = texto[:fin_linea] + "\n" + hexa + texto[fin_linea:]
            ok("Añadida hexA")
        else:
            fallo("No encontré function rng en tu index.")

    for cab, nombre in (("function buildBG(", "buildBG"),
                        ("function drawBG(", "drawBG"),
                        ("function drawIslandStatic(", "drawIslandStatic")):
        texto = reemplazar_funcion(texto, cab, sacar_funcion(mapa, cab), nombre)

    if "function postFx(" in texto:
        ok("postFx ya existía")
    else:
        post = "let BL1=null,BL2=null,BL3=null,GRN=null;\n" + sacar_funcion(mapa, "function postFx(") + "\n"
        k = texto.find("function render(){")
        if k < 0:
            fallo("No encontré function render.")
        else:
            texto = texto[:k] + post + texto[k:]
            ok("Añadida postFx")

    if "postFx(c);" in texto.split("function render(){", 1)[-1][:6000] and "postFx(c);\n /* pantalla" in texto:
        ok("Llamada a postFx ya existía")
    else:
        texto = reemplazar_regex(texto, r"(c\.restore\(\);)(\s*)(/\* pantalla \*/)",
                                 r"\1\n postFx(c);\n \3", "Llamada a postFx en render")

    texto = reemplazar_una(texto, "'rgba(0,0,0,.45)');vg.fillStyle=r;",
                           "'rgba(0,0,0,.58)');vg.fillStyle=r;", "Viñeta más marcada")

    sombra_vieja = "if(f.ground){c.fillStyle=f.p>1?'rgba(90,20,130,.4)':'rgba(0,0,0,.3)';c.beginPath();c.ellipse(0,1,20*sc,5*sc,0,0,6.3);c.fill();}"
    m = re.search(r"^if\(f\.ground\)\{const s0=.*$", mapa, re.M)
    if not m:
        fallo("No encontré la sombra nueva en parche_mapa.js")
    else:
        texto = reemplazar_una(texto, sombra_vieja, m.group(0), "Sombra suave de los luchadores")

    # -------------------------------------------------------------------- UI
    print("\n== INTERFAZ (HUB) Y LOGIN ==")
    trozos = re.split(r"\n#{20,}\n", ui)
    partes = {}
    for k in range(len(trozos) - 1):
        mm = re.match(r"PARTE (\d)", trozos[k].strip())
        if mm:
            partes[int(mm.group(1))] = trozos[k + 1].strip("\n")
    for n in (1, 2, 4, 5):
        if n not in partes:
            raise SystemExit("No pude leer la PARTE %d de parche_ui_login.txt." % n)

    # Parte 1: CSS
    if ".auth-card.login{" in texto:
        ok("CSS ya aplicado")
    else:
        marca = texto.find("Interfaz arcade inspirada")
        fin = texto.find("</style>", marca if marca >= 0 else 0)
        if fin < 0:
            fallo("No encontré dónde pegar el CSS.")
        else:
            texto = texto[:fin] + "\n" + partes[1] + "\n" + texto[fin:]
            ok("CSS del hub y del login añadido")

    # Parte 2: HTML del login
    if 'id="authTabLogin"' in texto:
        ok("HTML del login ya aplicado")
    else:
        texto = reemplazar_regex(texto, r'<section id="authScreen".*?</section>',
                                 lambda _m: partes[2], "HTML del login nuevo", re.S)

    # Parte 3: cambios puntuales
    texto = reemplazar_una(texto, "const $=id=>document.getElementById(id);",
                           "const $=id=>document.getElementById(id);\nvar menuPage='home',fighterTab=0;",
                           "3.1 variables menuPage/fighterTab") if "var menuPage=" not in texto else texto

    if "if(menuPage==='home')syncHub();" not in texto:
        viejo = "if(broadcast&&onlineRole==='guest'&&p===1)window.onlineBattle.updateSelection('guest',{c:sel[1].c,s:sel[1].s});"
        texto = reemplazar_una(texto, viejo, viejo + "\n if(menuPage==='home')syncHub();", "3.2 refresh actualiza el hub")

    if "refresh(1,false);syncHub();}" not in texto:
        texto = reemplazar_una(texto, "modHelp();refresh(0,false);refresh(1,false);}",
                               "modHelp();refresh(0,false);refresh(1,false);syncHub();}", "3.3 applyMode actualiza el hub")

    esc_viejo = "if(e.code==='Escape'&&state!=='menu'){e.preventDefault();e.stopPropagation();toMenu();}"
    if "menuPage!=='home'&&document.activeElement.tagName" not in texto:
        texto = reemplazar_una(texto, esc_viejo,
                               "if(e.code==='Escape'&&state==='menu'&&menuPage!=='home'&&document.activeElement.tagName!=='SELECT'){e.preventDefault();showPage('home');}\n " + esc_viejo,
                               "3.4a Esc vuelve al inicio del hub")
    enter_viejo = "if(e.code==='Enter'&&state==='menu'&&document.activeElement===document.body)startGame();"
    texto = reemplazar_una(texto, enter_viejo,
                           "if(e.code==='Enter'&&state==='menu'&&menuPage==='home'&&document.activeElement===document.body)startGame();",
                           "3.4b Enter solo en el inicio") if enter_viejo in texto else texto

    if "showPage('home');syncGameMusic();}" not in texto:
        texto = reemplazar_regex(texto,
                                 r"(document\.body\.classList\.remove\('ingame'\);)(syncGameMusic\(\);\})(\s*function togglePause)",
                                 r"\1showPage('home');\2\3", "3.5 toMenu vuelve al inicio")

    # Partes 4 y 5: hub y animación del login
    if "function buildHub(" in texto:
        ok("Hub ya aplicado")
    else:
        texto = reemplazar_regex(texto, r"initEditor\(\);\s*requestAnimationFrame\(frame\);",
                                 lambda _m: partes[4] + "\n\n" + partes[5] + "\n\ninitEditor();\nrequestAnimationFrame(frame);",
                                 "Hub y animación del login insertados")

    salida = entrada.with_name("index_nuevo.html")
    salida.write_text(texto, encoding="utf-8")
    print("\nListo: " + str(salida))
    if avisos:
        print("\nATENCIÓN: %d cambio(s) no se pudieron aplicar:" % len(avisos))
        for a in avisos:
            print("  - " + a)
        print("Mándame estas líneas y te digo cómo arreglarlo.")
    else:
        print("Todos los cambios se aplicaron. Abre index_nuevo.html.")


if __name__ == "__main__":
    main()