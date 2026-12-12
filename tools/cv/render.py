"""Final CV (design 2, ATS-friendly) in English and Spanish. Spanish version includes the photo."""
import asyncio
import html
import subprocess
from pathlib import Path

SITE = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
e = lambda s: html.escape(s, quote=True)

ICON = {
    "home": '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/><path d="M10 19.5v-5h4v5"/>',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="m3.5 7 8.5 6.5L20.5 7"/>',
    "phone": '<path d="M20.5 11.6a8.5 8.5 0 0 1-12.6 7.4L3.5 20.5l1.5-4.3A8.5 8.5 0 1 1 20.5 11.6z"/><path d="M9 8.8c0 3 2.6 6 6 6.4l1.4-1.5-2-1-1 .8c-1-.5-2-1.5-2.5-2.5l.8-1-1-2z"/>',
    "in": '<rect x="3.5" y="3.5" width="17" height="17" rx="2.5"/><path d="M8 10.5v6M8 7.6v.1M11.5 16.5v-6m0 2.8c0-1.6 1-2.8 2.4-2.8s2.1 1 2.1 2.6v3.4"/>',
    "web": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.3 3.6 5.1 3.6 8.5s-1.2 6.2-3.6 8.5c-2.4-2.3-3.6-5.1-3.6-8.5S9.6 5.8 12 3.5z"/>',
}
svg = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'

EN = {
    "lang": "en",
    "title": "Product & Visual Designer",
    "contact": [
        ("home", None, "Buenos Aires, Argentina", None),
        ("mail", None, "jsolaresc@hotmail.com", "mailto:jsolaresc@hotmail.com"),
        ("phone", None, "+54 9 11 6376-1359", "https://api.whatsapp.com/send?phone=541163761359"),
        ("in", "LinkedIn:", "linkedin.com/in/jsolaresc", "https://www.linkedin.com/in/jsolaresc/"),
        ("web", "Portfolio:", "jsolaresc.github.io", "https://jsolaresc.github.io/"),
    ],
    "summary": "Product & Visual Designer with 10+ years in design and 4+ in UX/UI, designing enterprise platforms, fintech products and design systems for U.S.-based clients. I lead features from discovery to delivery with PMs, engineers and stakeholders, backed by a graphic design and branding background and an AI-assisted workflow.",
    "h": {"ach": "Key Achievements", "exp": "Experience", "skills": "Skills", "edu": "Education", "langs": "Languages"},
    "ach": [
        "Customized digital banking solutions for 50+ U.S.-based brands, reaching ~100,000 users.",
        "Contributed to internal applications used by 5,000+ employees across a global organization.",
        "Improved consistency across 6 products through the Design System.",
        "Professor of Campaign Planning and Creative Strategy, mentoring 100+ students per year.",
    ],
    "exp": [
        ("Apr 2022 - Present", "Hitachi Digital (GlobalLogic)", "UX/UI Designer", [
            ("Enterprise platforms · Global social media company", [
                "Design enterprise platforms that simplify complex internal workflows for 5,000+ users.",
                "Lead initiatives from discovery to delivery with PMs, engineers and stakeholders in agile teams, running design reviews.",
                "Contribute to the Design System across 6 products, including a Text Field component with 160+ variants.",
            ]),
            ("White-label banking platform · U.S. fintech", [
                "Customized a white-label banking app for 50+ financial brands across iOS, Android and web (~100,000 users).",
                "Adapted design systems and UI components to each brand; 9 out of 10 clients approved the first mockups.",
            ]),
        ]),
        ("Mar 2025 - Dec 2026", "Universidad de Palermo", "Professor - Campaign Planning I & II (3rd year)", [
            (None, ["Taught campaign planning, branding and creative strategy, mentoring 100+ third-year students per year."]),
        ]),
        ("Jul 2017 - Jun 2024", "Universidad de Palermo", "Assistant Professor - Campaign Planning I", [
            (None, ["Assisted in class preparation, project reviews, feedback and evaluations."]),
        ]),
        ("Jan 2015 - Mar 2022", "Solares Consultores", "Graphic Designer", [
            (None, ["Led branding and visual communication for clients across industries: identities, marketing materials, presentations and digital campaigns."]),
        ]),
    ],
    "skills": [
        ("UX/UI Skills", ["User Research & Testing", "User Flows", "Wireframing", "Prototyping", "Accessibility"]),
        ("Product Skills", ["Product Thinking", "Information Architecture", "Design Systems", "Usability Testing", "Agile Methodologies"]),
        ("Tools & AI", ["Figma", "Adobe CC", "AI-Assisted Design", "Claude, Google Gemini", "HTML / CSS"]),
        ("Soft Skills", ["Stakeholder Management", "Cross-functional Collab.", "Leadership", "Mentoring", "Workshop Facilitation"]),
    ],
    "edu": [
        ("Jul 2026 - Dec 2026", "Basic Programming with Python", "Buenos Aires Aprende - Codo a Codo 4.0"),
        ("Jan 2024 - May 2024", "UX/UI Designer certification", "Buenos Aires Aprende - Codo a Codo 4.0"),
        ("Jul 2015 - Nov 2019", "Graphic Designer degree", "Universidad de Palermo"),
    ],
    "langs": [("English", "Fluent (C2)"), ("Spanish", "Native"), ("Italian", "Basic")],
    "doc": "CV",
}

ES = {
    "lang": "es",
    "title": "Product & Visual Designer",
    "contact": [
        ("home", None, "Buenos Aires, Argentina", None),
        ("mail", None, "jsolaresc@hotmail.com", "mailto:jsolaresc@hotmail.com"),
        ("phone", None, "+54 9 11 6376-1359", "https://api.whatsapp.com/send?phone=541163761359"),
        ("in", "LinkedIn:", "linkedin.com/in/jsolaresc", "https://www.linkedin.com/in/jsolaresc/"),
        ("web", "Portfolio:", "jsolaresc.github.io", "https://jsolaresc.github.io/"),
    ],
    "summary": "Product & Visual Designer con más de 10 años en diseño y más de 4 en UX/UI, diseñando plataformas enterprise, productos fintech y design systems para clientes de Estados Unidos. Lidero funcionalidades desde el discovery hasta la entrega junto a PMs, desarrolladores y stakeholders, con una base en diseño gráfico y branding y un flujo de trabajo asistido por IA.",
    "h": {"ach": "Logros destacados", "exp": "Experiencia", "skills": "Habilidades", "edu": "Educación", "langs": "Idiomas"},
    "ach": [
        "Personalicé banca digital para más de 50 marcas de EE.\u00a0UU., con un alcance de ~100.000 usuarios.",
        "Participé en el diseño de aplicaciones internas usadas por más de 5.000 empleados de una organización global.",
        "Mejoré la consistencia de 6 productos a través del Design System.",
        "Profesor de Planificación de Campañas y Estrategia Creativa, con más de 100 alumnos por año.",
    ],
    "exp": [
        ("Abr 2022 - Actualidad", "Hitachi Digital (GlobalLogic)", "UX/UI Designer", [
            ("Plataformas enterprise · Empresa global de redes sociales", [
                "Diseño plataformas enterprise que simplifican flujos internos complejos para más de 5.000 usuarios.",
                "Lidero iniciativas desde el discovery hasta la entrega con PMs, desarrolladores y stakeholders en equipos ágiles, y coordino design reviews.",
                "Contribuyo al Design System de 6 productos, incluido un componente Text Field con más de 160 variantes.",
            ]),
            ("Plataforma bancaria white-label · Fintech de EE.\u00a0UU.", [
                "Personalicé una app bancaria white-label para más de 50 marcas financieras en iOS, Android y web (~100.000 usuarios).",
                "Adapté design systems y componentes de UI a cada marca; 9 de cada 10 clientes aprobaron los primeros mockups.",
            ]),
        ]),
        ("Mar 2025 - Dic 2026", "Universidad de Palermo", "Profesor - Planificación de Campañas I y II (3.er año)", [
            (None, ["Dicté planificación de campañas, branding y estrategia creativa, acompañando a más de 100 alumnos por año."]),
        ]),
        ("Jul 2017 - Jun 2024", "Universidad de Palermo", "Profesor asistente - Planificación de Campañas I", [
            (None, ["Asistí en la preparación de clases, correcciones de proyectos, devoluciones y evaluaciones."]),
        ]),
        ("Ene 2015 - Mar 2022", "Solares Consultores", "Diseñador gráfico", [
            (None, ["Lideré proyectos de branding y comunicación visual para clientes de distintas industrias: identidades, piezas de marketing, presentaciones y campañas digitales."]),
        ]),
    ],
    "skills": [
        ("UX/UI", ["Investigación y testeo", "User Flows", "Wireframing", "Prototipado", "Accesibilidad"]),
        ("Producto", ["Product Thinking", "Arquitectura de información", "Design Systems", "Tests de usabilidad", "Metodologías ágiles"]),
        ("Herramientas e IA", ["Figma", "Adobe CC", "Diseño asistido por IA", "Claude, Google Gemini", "HTML / CSS"]),
        ("Habilidades blandas", ["Gestión de stakeholders", "Trabajo interdisciplinario", "Liderazgo", "Mentoría", "Facilitación de talleres"]),
    ],
    "edu": [
        ("Jul 2026 - Dic 2026", "Programación básica con Python", "Buenos Aires Aprende - Codo a Codo 4.0"),
        ("Ene 2024 - May 2024", "Certificación UX/UI Designer", "Buenos Aires Aprende - Codo a Codo 4.0"),
        ("Jul 2015 - Nov 2019", "Diseñador gráfico (título de grado)", "Universidad de Palermo"),
    ],
    "langs": [("Español", "Nativo"), ("Inglés", "Fluido (C2)"), ("Italiano", "Básico")],
    "doc": "CV",
    "photo": True,
}

NAME = "Joaquín Solares Costa"
FONT = f"""
@font-face {{ font-family: "Roboto"; src: url("{(SITE / 'assets/fonts/roboto-latin-wght-normal.woff2').as_uri()}") format("woff2"); font-weight: 100 900; }}
@font-face {{ font-family: "Roboto"; src: url("{(SITE / 'assets/fonts/roboto-latin-ext-wght-normal.woff2').as_uri()}") format("woff2"); font-weight: 100 900; unicode-range: U+0100-024F; }}
"""
CSS = FONT + """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; }
body { font: 400 9.1pt/1.34 "Roboto", sans-serif; color: #666; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; padding: 11mm 16mm 9mm; overflow: hidden; }
h1, h2, h3, p, ul { margin: 0; padding: 0; }
a { color: #8989af; text-decoration: none; }
h2 { font: 700 12pt/1.2 "Roboto"; color: #9f968d; margin: 3.6mm 0 1.4mm; border-bottom: 1px solid #d9d5d0; padding-bottom: 1mm; }
ul { list-style: none; }
li { position: relative; padding-left: 4.5mm; margin-top: .4mm; }
li::before { content: "•"; position: absolute; left: 1mm; color: #9f968d; }
header { position: relative; }
.band { background: linear-gradient(90deg, #9f968d, #b5afa8 50%, #9f968d); color: #fff; text-align: center; padding: 2.6mm 0 3mm; }
.band h1 { font: 700 26pt/1 "Roboto"; letter-spacing: .01em; }
.title { text-align: center; font: 700 12.5pt "Roboto"; color: #9f968d; margin-top: 2.6mm; }
.contact { display: flex; flex-wrap: wrap; justify-content: center; gap: 1.2mm 6mm; margin: 2mm auto 0; max-width: 150mm; font-size: 9pt; }
.contact span { display: inline-flex; align-items: center; gap: 1.6mm; white-space: nowrap; }
.contact svg { width: 3.6mm; height: 3.6mm; fill: none; stroke: #9f968d; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.contact .lbl { color: #666; }
.photo { position: absolute; left: 3mm; top: 6mm; width: 30mm; height: 30mm; border-radius: 50%; overflow: hidden; border: .6mm solid #9f968d; background: #edebe8; }
.photo img { width: 100%; height: 100%; object-fit: cover; transform: scale(1.35); transform-origin: 50% 14%; }
.with-photo .title, .with-photo .contact, .with-photo .band h1 { margin-left: 34mm; }
.with-photo .contact { max-width: none; }
.with-photo { min-height: 37mm; }
.intro { margin-top: 4mm; text-align: justify; }
.ach { display: grid; grid-template-columns: 1fr 1fr; gap: 0 6mm; }
.job { margin-top: 4.5mm; }
.job:first-of-type { margin-top: 2mm; }
.jh { display: flex; align-items: baseline; gap: 2.5mm; }
.jh .dt { width: auto; }
.dt { flex: none; width: 29mm; font-size: 8.2pt; color: #9f968d; }
.org { font-weight: 700; color: #666; }
.role { font-weight: 600; color: #9f968d; margin-top: .8mm; }
.grp { font-weight: 500; font-size: 8.6pt; color: #7d766e; margin-top: 1mm; }
.skills { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4mm; }
.skills h3 { font: 700 10.5pt "Roboto"; color: #9f968d; margin-bottom: .6mm; }
.skills li { padding-left: 0; } .skills li::before { content: none; }
.foot { display: grid; grid-template-columns: minmax(0, 1fr) 30mm; gap: 5mm; }
.edu { display: flex; gap: 3mm; margin-top: .8mm; white-space: nowrap; }
.edu .dt { width: 27mm; }
.edu b, .lng b { color: #666; font-weight: 600; }
.lng { margin-top: .8mm; }
"""


def render(d):
    contact = "".join(
        f'<span>{svg(k)}{f"<span class=lbl>{e(l)}</span>" if l else ""}{f"<a href=\"{e(h)}\">{e(v)}</a>" if h else e(v)}</span>'
        for k, l, v, h in d["contact"]
    )
    exp = ""
    for dt, org, role, groups in d["exp"]:
        g = ""
        for label, items in groups:
            if label:
                g += f'<p class="grp">{e(label)}</p>'
            g += "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"
        exp += f'<div class="job"><div class="jh"><span class="dt">{e(dt)}</span><span class="org">{e(org)}</span></div><p class="role">{e(role)}</p>{g}</div>'
    skills = '<div class="skills">' + "".join(f'<div><h3>{e(t)}</h3><ul>{"".join(f"<li>{e(i)}</li>" for i in it)}</ul></div>' for t, it in d["skills"]) + "</div>"
    edu = "".join(f'<p class="edu"><span class="dt">{e(a)}</span><span><b>{e(t)}</b> | {e(o)}</span></p>' for a, t, o in d["edu"])
    langs = "".join(f'<p class="lng"><b>{e(a)}:</b> {e(b)}</p>' for a, b in d["langs"])
    photo = f'<div class="photo"><img src="{(SITE / "assets/img/o8xVQJioD0MBi8ujQbyyTXihc.webp").as_uri()}" alt="{e(NAME)}"></div>' if d.get("photo") else ""
    h = d["h"]
    return f"""<!doctype html><html lang="{d['lang']}"><head><meta charset="utf-8"><title>{e(NAME)} - {e(d['title'])} - {d['doc']}</title><style>{CSS}</style></head>
<body><div class="page">
<header class="{'with-photo' if photo else ''}"><div class="band"><h1>{e(NAME)}</h1></div>{photo}
<p class="title">{e(d['title'])}</p><div class="contact">{contact}</div></header>
<p class="intro">{e(d['summary'])}</p>
<h2>{h['ach']}</h2><ul class="ach">{"".join(f"<li>{e(a)}</li>" for a in d['ach'])}</ul>
<h2>{h['exp']}</h2>{exp}
<h2>{h['skills']}</h2>{skills}
<div class="foot"><div><h2>{h['edu']}</h2>{edu}</div><div><h2>{h['langs']}</h2>{langs}</div></div>
</div></body></html>"""


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=2)
        for name, d in (("Joaquin Solares Costa - CV EN", EN), ("Joaquin Solares Costa - CV ES", ES)):
            f = OUT / f"{name}.html"
            f.write_text(render(d))
            await pg.goto(f.as_uri())
            await pg.wait_for_timeout(600)
            info = await pg.evaluate("""(()=>{const p=document.querySelector('.page').getBoundingClientRect();let m=0;document.querySelectorAll('.page *').forEach(x=>m=Math.max(m,x.getBoundingClientRect().bottom));
              const wrap=[...document.querySelectorAll('.edu')].some(x=>x.scrollWidth>x.clientWidth+1||x.getBoundingClientRect().height>20);return [Math.round(m-p.bottom),wrap]})()""")
            await pg.screenshot(path=str(OUT / f"{name}.png"))
            await pg.pdf(path=str(OUT / f"{name}.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
            print(name, "overflow px / edu wraps:", info)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
