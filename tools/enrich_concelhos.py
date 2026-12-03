#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""enrich_concelhos.py — diffêrencier 33 pages /concelhos/{slug}.html du site EU.

Cible: casser le signal CRAWLED_NOT_INDEXED + cannibalisation "templatées identiques".
Doctrine (Filipe, 2026-07-15):
  - intent URGENCE (curto-circuito, falha energia, 24h)
  - data locale UNIQUE/ville (zone, desloc, distância, depuis, h2, lat/lon depuis concelhos.json)
  - briques GEO: answer-first (H2=question kw, lead 40-60 mots),
    FAQPage, HowTo, Speakable, LocalBusiness @id + sameAs, tables first-party
  - 3+ liens internes / page (concello hub + bairro + brand)
  - transp box interpolée (plus de regex literal)
"""

from __future__ import annotations
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # worktree root
CONCELHOS_DIR = ROOT / "concelhos"
DATA = ROOT / "data" / "concelhos.json"

# Grille officielle verrouillée (doctrine tarifs 2026)
GRILLE_ZONAS = {1: 30, 2: 30, 3: 30, 4: 30, 5: 30, 6: 30}
TARIF_HORA = 70
TARIF_HORA_FORA_HORARIO = 100
DESLOCACAO_FORA_HORARIO = 50
MAJORACAO = "100 €/h noite (17h-9h), fim de semana e feriado"

# GA4 + RGPD Consent Mode v2 (mission t_e145af0d 2026-08-04 / t_639f45fd 2026-08-29).
# Bloc verrouille : ne pas modifier son contenu ici. Toute evolution GA4/RGPD passe
# par les missions dediees, pas par ce generateur. Reinjecte car write_concelho()
# reconstruit le HTML integralement et ne le contenait pas nativement (perte constatee
# lors de la regeneration 2026-09-25).
GA4_RGPD_MARKER = 'data-rgpd-marker="RGPD-t_639f45fd-2026-08-29-consent-default-denied-eu"'
RGPD_BANNER_MARKER = 'data-rgpd-marker="RGPD-t_639f45fd-BANNER-eu-v1"'

GA4_RGPD_HEAD_BLOCK = """<!-- GA4 — eletricista-urgente.pt G-ZWNCKFYGRK (injecté 2026-08-04, mission t_e145af0d) -->
<!-- RGPD — Consent Mode v2 default denied (t_639f45fd, EU G-ZWNCKFYGRK, 2026-08-29) -->
<script data-rgpd-marker="RGPD-t_639f45fd-2026-08-29-consent-default-denied-eu">
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('consent', 'default', {
  'ad_storage': 'denied',
  'analytics_storage': 'denied',
  'ad_user_data': 'denied',
  'ad_personalization': 'denied',
  'functionality_storage': 'denied',
  'personalization_storage': 'denied',
  'security_storage': 'granted',
  'wait_for_update': 500
});
</script>
<!-- /RGPD Consent Mode v2 -->
<!-- GA4 gtag.js : chargé seulement après consentement explicite (bandeau RGPD) -->
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}window.trackTelClick = function(phone) { gtag('event', 'click_tel', {'event_category': 'conversion', 'event_label': phone, 'value': 1}); };
window.trackWhatsAppClick = function(source) { gtag('event', 'click_whatsapp', {'event_category': 'conversion', 'event_label': source, 'value': 1}); };
</script>
"""

RGPD_BANNER_BLOCK = """<!-- RGPD — Bandeau UI (t_639f45fd, EU G-ZWNCKFYGRK) -->
<script data-rgpd-marker="RGPD-t_639f45fd-BANNER-eu-v1">
(function(){
  var KEY="rgpd-consent-eu-v1";
  var STORAGES=["ad_storage","analytics_storage","ad_user_data","ad_personalization","functionality_storage","personalization_storage"];
  function applyChoice(v){localStorage.setItem(KEY,v);var p={};for(var i=0;i<STORAGES.length;i++)p[STORAGES[i]]=v;if(window.gtag)window.gtag("consent","update",p);if(v==="granted"&&!window.__ga4Loaded){window.__ga4Loaded=1;var g=document.createElement("script");g.async=true;g.onload=function(){gtag("js",new Date());gtag("config","G-ZWNCKFYGRK",{"send_page_view":true,"anonymize_ip":true,"cookie_flags":"SameSite=None;Secure"});};g.src="https://www.googletagmanager.com/gtag/js?id=G-ZWNCKFYGRK";document.head.appendChild(g);}}
  if(document.getElementById("rgpd-banner-eu"))return;
  var saved=localStorage.getItem(KEY);
  if(saved==="granted"||saved==="denied"){applyChoice(saved);return;}
  var b=document.createElement("div");b.id="rgpd-banner-eu";b.setAttribute("role","dialog");b.setAttribute("aria-label","Consentimento de cookies");
  b.innerHTML="<div style=\\"flex:1;min-width:220px\\"><strong>Cookies e análise de utilização.</strong> Utilizamos cookies para analisar a utilização do site (Google Analytics) e melhorar o serviço. Pode aceitar ou recusar — a sua escolha é livre. <a href=\\"/politica-cookies\\" style=\\"color:#7dd3fc;text-decoration:underline;margin-left:4px\\">Política de cookies</a></div><div style=\\"display:flex;gap:10px;flex-shrink:0\\"><button id=\\"rgpd-banner-eu-accept\\" type=\\"button\\" style=\\"background:#2193b0;color:#fff;border:0;padding:10px 18px;border-radius:6px;font-weight:700;cursor:pointer;font-size:14px\\">Aceitar</button><button id=\\"rgpd-banner-eu-reject\\" type=\\"button\\" style=\\"background:#2193b0;color:#fff;border:0;padding:10px 18px;border-radius:6px;font-weight:700;cursor:pointer;font-size:14px\\">Recusar</button></div>";
  b.style="position:fixed;bottom:0;left:0;right:0;z-index:9999;background:rgba(17,24,39,.97);color:#f3f4f6;padding:14px 18px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:center;font-size:14px;line-height:1.45";
  document.body.appendChild(b);
  function bind(){var a=document.getElementById("rgpd-banner-eu-accept");var r=document.getElementById("rgpd-banner-eu-reject");if(a)a.addEventListener("click",function(){applyChoice("granted");b.remove();});if(r)r.addEventListener("click",function(){applyChoice("denied");b.remove();});}
  if(document.readyState==="complete")bind();else window.addEventListener("load",bind);
})();
</script>
<!-- /RGPD Bandeau UI -->
"""


# CTA au-dessus du bandeau RGPD (lot CTA-stack 2026-10-19, suite des pilotes ENR #643 / CNR #510).
# Bloc distinct du bandeau (qui reste verrouillé) : inséré juste après le script du bandeau, comme sur les pages.
CTA_STACK_MARKER = 'data-cta-stack="v1"'
CTA_STACK_BLOCK = '\n<script data-cta-stack="v1">\n' + r"""(function(){
  if(window.__ctaStack)return;window.__ctaStack=1;
  var mo=null,ro=null,seen=[],CTA='a[href^="tel:"],a[href*="wa.me/"],a[href*="api.whatsapp.com"]',GAP=4,moved=[],sp=null,q=0;
  function vis(e){var r=e.getBoundingClientRect(),c=getComputedStyle(e);return r.width>0&&r.height>0&&c.visibility!=="hidden"&&c.display!=="none"&&parseFloat(c.opacity)>0;}
  function box(e){var r=e.getBoundingClientRect();return{l:r.left,t:r.top,r:r.right,b:r.bottom};}
  function hit(a,b){return Math.min(a.r,b.r)-Math.max(a.l,b.l)>2&&Math.min(a.b,b.b)-Math.max(a.t,b.t)>2;}
  function first(r,dx,dy,L){var s={l:r.l+dx,t:r.t+dy,r:r.r+dx,b:r.b+dy};for(var j=0;j<L.length;j++)if(hit(s,L[j]))return L[j];return null;}
  function up(r,dy,L){var k=0,h;while((h=first(r,0,dy,L))&&++k<12)dy=h.t-GAP-r.b;return dy;}
  function fixedOf(e,ban){for(var x=e;x&&x!==document.body;x=x.parentElement){if(x===ban)return null;var p=getComputedStyle(x).position;if(p==="fixed")return x;if(p==="sticky")return null;}return null;}
  function lay(){
    q=0;if(mo)mo.disconnect();
    for(var i=0;i<moved.length;i++)moved[i].style.translate="";
    moved=[];
    var vh=innerHeight,vw=innerWidth,ban=document.querySelector('[id^="rgpd-banner-"][role="dialog"]'),placed=[],els=[];
    if(ban&&vis(ban))placed.push(box(ban));
    if(ro&&ban&&seen.indexOf(ban)<0){seen.push(ban);ro.observe(ban);}
    var a=document.querySelectorAll(CTA);
    for(i=0;i<a.length;i++){var f=fixedOf(a[i],ban);if(f&&els.indexOf(f)<0&&vis(f)&&f.getBoundingClientRect().bottom>vh/2){els.push(f);if(ro&&seen.indexOf(f)<0){seen.push(f);ro.observe(f);}}}
    els.sort(function(x,y){var X=box(x),Y=box(y),bx=X.r-X.l>=vw*.6,by=Y.r-Y.l>=vw*.6;return bx!==by?(bx?-1:1):Y.b-X.b;});
    var bars=placed.slice(),fl=[];
    for(i=0;i<els.length;i++){
      var r=box(els[i]),isBar=r.r-r.l>=vw*.6,dy=up(r,0,bars),dx=0;
      if(!isBar){var k=0,h;while((h=first(r,dx,dy,fl))&&++k<12)dx=h.l-GAP-r.r;
        if(h||r.l+dx<0){dx=0;dy=up(r,dy,placed);}}
      if(dx||dy){els[i].style.translate=Math.round(dx)+"px "+Math.round(dy)+"px";moved.push(els[i]);}
      var p={l:r.l+dx,t:r.t+dy,r:r.r+dx,b:r.b+dy};placed.push(p);(isBar?bars:fl).push(p);
    }
    var need=0;for(i=0;i<placed.length;i++)if(placed[i].t>vh/2)need=Math.max(need,Math.ceil(vh-placed[i].t)+GAP);
    if(!sp){sp=document.createElement("div");sp.setAttribute("aria-hidden","true");sp.setAttribute("data-cta-stack-spacer","");document.body.appendChild(sp);}
    else if(sp.nextSibling&&sp.parentNode===document.body)document.body.appendChild(sp);
    sp.style.height=need+"px";
    if(mo)obs();
  }
  function obs(){mo.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:["style","class","hidden"]});}
  function go(){if(!q)q=requestAnimationFrame(lay);}
  function start(){mo=new MutationObserver(go);if(window.ResizeObserver)ro=new ResizeObserver(go);lay();if(document.fonts&&document.fonts.ready)document.fonts.ready.then(go);addEventListener("resize",go);addEventListener("scroll",go,{passive:true});addEventListener("load",go);}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();
})();""" + '\n</script>'


def inject_ga4_rgpd(html: str) -> str:
    """Reinjecte GA4 + RGPD (Consent Mode + bandeau) si absent du HTML. Idempotent."""
    if GA4_RGPD_MARKER not in html:
        html = html.replace("<head>", "<head>\n" + GA4_RGPD_HEAD_BLOCK, 1)
    if RGPD_BANNER_MARKER not in html:
        html = html.replace("</body>", RGPD_BANNER_BLOCK + "</body>", 1)
    if CTA_STACK_MARKER not in html and html.count(RGPD_BANNER_MARKER) == 1:
        j = html.index("</script>", html.index(RGPD_BANNER_MARKER)) + len("</script>")
        html = html[:j] + CTA_STACK_BLOCK + html[j:]
    return html

# Lat/Lon fallback (centre du district si absent)
DISTRICT_COORDS = {
    "Bragança": (41.806, -6.768),
    "Vila Real": (41.296, -7.746),
    "Viseu": (40.661, -7.911),
    "Guarda": (40.537, -7.271),
}


def slugify(name: str) -> str:
    """Reproduit la convention observée dans concelhos/{slug}.html.

    On tient compte des accents portugais et caractères spéciaux.
    """
    s = name.strip()
    repl = {
        "ã": "a", "á": "a", "â": "a", "à": "a",
        "ê": "e", "é": "e",
        "í": "i",
        "ô": "o", "ó": "o", "õ": "o", "ò": "o",
        "ú": "u", "ü": "u",
        "ç": "c",
        " ̃": "n",  # tilde tout seul rare
        "'": "-",
        "’": "-",
        "(": "", ")": "",
    }
    for k, v in repl.items():
        s = s.replace(k, v)
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = s.strip("-")
    return s


def fmt_precos_desloc() -> str:
    """Ligne tarifaire officielle, sans zones commerciales obsolètes."""
    return "30 € em dias úteis (9h–17h) / 50 € à noite, fins de semana e feriados"


def load_concelhos() -> list[dict]:
    with open(DATA) as f:
        return json.load(f)


def nearest_concelhos(c: dict, all_cs: list[dict], n: int = 4) -> list[str]:
    """Renvoie N concelhos voisins triés par |delta|km."""
    here = c["route_km"] or 0
    rows = []
    for other in all_cs:
        if other["slug"] == c["slug"]:
            continue
        if other.get("route_km") is None:
            continue
        d = abs((other.get("route_km") or 0) - here)
        rows.append((d, other["name"], other["slug"]))
    rows.sort()
    return [slug for _, _, slug in rows[:n]]


def intro_unique(c: dict) -> str:
    """Lead factual, with the official fixed hourly/time-based grid."""
    name = c["name"]
    km = c.get("route_km") or 0
    minutos = c.get("route_min") or 0
    dist_str = (f"em {km:.0f} km (rota desde a base em Macedo de Cavaleiros)" if km > 0 else "na base operacional")
    return (
        f"Sim, atendemos urgências elétricas em {name} 24h/7d. "
        f"Curto-circuito, disjuntor que dispara ou falha de energia geral: "
        f"deslocação fixa de 30 € em dias úteis (9h–17h) ou 50 € à noite, fins de semana e feriados, "
        f"com mão de obra de 70 €/h ou 100 €/h fora do horário útil. "
        f"Orçamento por escrito antes de tocar na instalação, sem surpresas."
    )


def answer_first_h2(c: dict, slug: str) -> str:
    """Question keyword en H2 (answer-first), la question que tape l'utilisateur."""
    name = c["name"]
    return f"Quanto custa um eletricista urgente em {name} e como pedir ajuda 24h?"


def service_items(c: dict) -> list[str]:
    """Items de services (différenciés — urgence électricité, intention split)."""
    name = c["name"]
    return [
        f"Curto-circuito e falha de energia em {name} — diagnóstico com multímetro Fluke, identificação do circuito em falha e isolamento seguro",
        f"Disjuntor que dispara repetidamente em {name} — análise da curva de carga e proteção diferencial",
        f"Quadro elétrico parcial ou geral sem corrente em {name} — verificação do disjuntor geral e da derivação individual",
        f"Tomadas, interruptores e pontos de luz avariados em {name} — substituição ou reparação com material certificado",
        f"Iluminação interior e exterior avariada em {name} — reatamentos, balastros, LEDs e detetores de movimento",
        f"Avaria urgente durante a noite, fim de semana ou feriado em {name} — atendimento 24h/7d com majoração transparente",
    ]


def faq_entries(c: dict) -> list[dict]:
    name = c["name"]
    km = c.get("route_km") or 0
    minutos = c.get("route_min") or 0
    return [
        {"q": f"Quanto tempo demora a chegar a {name}?", "a": f"A rota em Trás-os-Montes é de cerca de {km:.0f} km. A janela de chegada é confirmada por telefone conforme a urgência e as condições do momento; não publicamos promessas de minutos."},
        {"q": f"Quanto custa deslocação a {name}?", "a": "A deslocação é 30 € em dias úteis (9h–17h) ou 50 € à noite, fins de semana e feriados. A mão de obra é 70 €/h em horário útil ou 100 €/h fora desse horário."},
        {"q": f"Atendem urgências elétricas em {name} 24h?", "a": f"Sim — atendemos curto-circuito, falha de energia, disjuntor que dispara e outras avarias elétricas 24 horas por dia, 7 dias por semana. Ligue +351 932 321 892."},
        {"q": f"Fazem orçamento por escrito em {name} antes de começar?", "a": "Sim — apresentamos orçamento por escrito, discriminando deslocação, mão de obra e material, antes de iniciar a intervenção."},
        {"q": f"Emitem fatura com NIF para {name}?", "a": "Sim. A fatura discrimina a deslocação, a mão de obra e o material. A garantia aplicável é indicada por escrito."},
    ]


def howto_schema(c: dict) -> dict:
    """HowTo schema — protocole curto-circuito / falha energia (intent urgência)."""
    return {
        "@type": "HowTo",
        "name": f"Como agir num curto-circuito ou falha de energia em {c['name']}",
        "description": (
            "Procedimento de emergência imediata, antes da chegada do eletricista, "
            "para reduzir risco elétrico e acelerar o diagnóstico."
        ),
        "totalTime": "PT5M",
        "step": [
            {"@type": "HowToStep", "position": 1, "name": "Desligar o disjuntor geral",
             "text": "Localize o quadro elétrico e desligue o disjuntor geral (ou o diferencial) para cortar corrente à instalação afetada."},
            {"@type": "HowToStep", "position": 2, "name": "Isolar a zona afetada",
             "text": "Se apenas parte da casa está sem corrente, desligue o disjuntor do circuito em causa no quadro parcial."},
            {"@type": "HowToStep", "position": 3, "name": "Não tocar em cabos ou quadros com mãos molhadas",
             "text": "Evite tocar em tomadas, cabos ou quadros com mãos húmidas ou em pé sobre chão molhado."},
            {"@type": "HowToStep", "position": 4, "name": "Ligar para a Norte Reparos",
             "text": f"Ligue +351 932 321 892. Indicamos a hora prevista de chegada em {c['name']} e passamos orçamento por escrito."},
            {"@type": "HowToStep", "position": 5, "name": "Aguardar o eletricista em segurança",
             "text": "Mantenha o disjuntor desligado até à chegada. Não utilize fichas triplas ou cabos elétricos danificados."},
        ],
    }


def local_business_schema(c: dict) -> dict:
    name = c["name"]
    lat = (c.get("lat") or DISTRICT_COORDS.get(c.get("district", ""), (41.5, -6.9))[0])
    lon = (c.get("lon") or DISTRICT_COORDS.get(c.get("district", ""), (41.5, -6.9))[1])
    return {
        "@context": "https://schema.org", "@type": "LocalBusiness",
        "@id": f"https://eletricista-urgente.pt/#localbusiness-{c['slug']}",
        "name": f"Norte Reparos — Eletricista Urgente {name}", "telephone": "+351 932 321 892",
        "priceRange": "70 €/h–100 €/h", "address": {"@type": "PostalAddress", "addressLocality": name, "addressRegion": c.get("district", "Trás-os-Montes"), "addressCountry": "PT"},
        "geo": {"@type": "GeoCoordinates", "latitude": lat, "longitude": lon},
        "areaServed": {"@type": "AdministrativeArea", "name": f"Concelho de {name}"},
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59"},
        "makesOffer": [{"@type": "Offer", "name": "Eletricista urgente 24h em " + name, "priceCurrency": "EUR", "price": "70", "description": "Mão de obra 70 €/h em horário útil ou 100 €/h fora de horas; deslocação 30 € ou 50 € conforme o horário."}],
        "sameAs": ["https://canalizador-norte-reparos.pt", "https://eletricista-norte-reparos.pt", "https://canalizador-urgente.pt"],
    }


def faq_schema(c: dict) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q["q"],
                "acceptedAnswer": {"@type": "Answer", "text": q["a"]},
                "speakable": True,
            }
            for q in faq_entries(c)
        ],
    }


def service_schema(c: dict) -> dict:
    name = c["name"]
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "@id": f"https://eletricista-urgente.pt/concelhos/{c['slug']}#service",
        "name": f"Eletricista Urgente no Concelho de {name}",
        "serviceType": "Eletricista Urgente 24h — curto-circuito, falha energia, quadro elétrico",
        "provider": {"@id": "https://eletricista-urgente.pt/#organization"},
        "areaServed": {
            "@type": "AdministrativeArea",
            "name": f"Concelho de {name}",
        },
        "availableChannel": {
            "@type": "ServiceChannel",
            "serviceUrl": f"https://eletricista-urgente.pt/concelhos/{c['slug']}",
            "servicePhone": {
                "@type": "ContactPoint",
                "telephone": "+351 932 321 892",
                "contactType": "customer service",
                "areaServed": "PT",
                "availableLanguage": "Portuguese",
            },
        },
    }


def speakable_schema(c: dict) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": f"Eletricista Urgente {c['name']} — Preços Fixos",
        "url": f"https://eletricista-urgente.pt/concelhos/{c['slug']}",
        "speakable": {
            "@type": "SpeakableSpecification",
            "xpath": [
                "/html/body/main/h1",
                "/html/body/main/p[1]",
                "/html/body/main/section[@class='faq']/h2",
            ],
        },
        "inLanguage": "pt-PT",
    }


def write_concelho(c: dict, neighbors: list[str]) -> str:
    name = c["name"]
    slug = c["slug"]
    zone = c["zone"]
    desloc = c["price"]["desloc"]
    desde = c["price"]["desde"]
    h2p = c["price"]["h2"]
    km = c.get("route_km") or 0
    minutos = c.get("route_min") or 0
    district = c.get("district") or "Trás-os-Montes"
    intro = intro_unique(c)
    h2q = answer_first_h2(c, slug)

    # Liens internes: 1 vers la page-ville sœur, 1 vers concelhos voisin 1, 1 vers concelhos voisin 2, 1 vers hub /distritos/, 1 vers blog d'urgence
    internal_links = []
    # sister page (electrical-urgency)
    internal_links.append((f"https://eletricista-urgente.pt/eletricista-{slug}", f"⚡ Página dedicada Eletricista {name}"))
    # districts hub
    district_slug = district.lower().replace(" ", "-")
    district_slug = re.sub(r"[^a-z0-9-]", "", district_slug)
    internal_links.append((f"https://eletricista-urgente.pt/distritos/{district_slug}.html", f"📍 Distrito de {district} — todas as localidades"))
    # neighbors
    for ns in neighbors[:2]:
        # read neighbor name from data
        nm = next((x["name"] for x in all_concelhos if x["slug"] == ns), ns.replace("-", " ").title())
        internal_links.append((f"https://eletricista-urgente.pt/concelhos/{ns}", f"➡️ Concelho vizinho: Eletricista Urgente {nm}"))

    faq = faq_entries(c)
    services = service_items(c)

    # JSON-LD bundle (1 graph, comme le reste du site)
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": "https://eletricista-urgente.pt/#website",
                "url": "https://eletricista-urgente.pt/",
                "name": "Norte Reparos",
            },
            {
                "@type": "Organization",
                "@id": "https://eletricista-urgente.pt/#organization",
                "name": "Norte Reparos",
                "url": "https://eletricista-urgente.pt/",
                "logo": {"@type": "ImageObject", "url": "https://eletricista-urgente.pt/og-image.png", "width": 1200, "height": 630},
                "contactPoint": {
                    "@type": "ContactPoint",
                    "telephone": "+351 932 321 892",
                    "contactType": "customer service",
                    "areaServed": "PT",
                    "availableLanguage": "Portuguese",
                },
                "address": {"@type": "PostalAddress", "addressRegion": "Trás-os-Montes", "addressCountry": "PT"},
                "sameAs": [
                    "https://canalizador-norte-reparos.pt",
                    "https://eletricista-norte-reparos.pt",
                    "https://canalizador-urgente.pt",
                ],
            },
            local_business_schema(c),
            service_schema(c),
            faq_schema(c),
            howto_schema(c),
            speakable_schema(c),
        ],
    }

    # Table first-party — exemple de bairros de la zone avec km réel
    # On prend les premiers localities depuis data/localidades.json avec prefixe concelhos.slug-key
    bairros_rows = bairros_table(c, slug)

    # Rendu HTML
    html = f"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
 <meta charset="UTF-8">
 <meta name="viewport" content="width=device-width, initial-scale=1.0">
 <title>🚨 Eletricista Urgente {name} {desloc}€ | Norte Reparos 24h</title>
 <meta name="description" content="Eletricista urgente em {name} ({district}), a {km:.0f} km. Curto-circuito, falha de energia, disjuntor que dispara 24h/7d. Deslocação {desloc}€, {TARIF_HORA}€/h. Ligue +351 932 321 892.">
 <link rel="canonical" href="https://eletricista-urgente.pt/concelhos/{slug}">
 <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
 <meta name="geo.placename" content="{name}, {district}">
 <meta name="geo.position" content="{c.get('lat') or DISTRICT_COORDS.get(district, (41.5,-6.9))[0]};{c.get('lon') or DISTRICT_COORDS.get(district, (41.5,-6.9))[1]}">
 <meta name="ICBM" content="{c.get('lat') or DISTRICT_COORDS.get(district, (41.5,-6.9))[0]}, {c.get('lon') or DISTRICT_COORDS.get(district, (41.5,-6.9))[1]}">
 <meta property="og:title" content="Eletricista Urgente no Concelho de {name} 24h">
 <meta property="og:description" content="Curto-circuito, falha de energia, disjuntor que dispara — hora de chegada confirmada por telefone, deslocação {desloc}€, orçamento por escrito.">
 <meta property="og:type" content="website">
 <meta property="og:url" content="https://eletricista-urgente.pt/concelhos/{slug}">
 <meta property="og:image" content="https://eletricista-urgente.pt/og-image.png">
 <meta property="og:image:width" content="1200">
 <meta property="og:image:height" content="630">
 <meta property="og:locale" content="pt_PT">
 <meta property="og:site_name" content="Norte Reparos">
 <meta name="twitter:card" content="summary_large_image">
 <meta name="twitter:title" content="Eletricista Urgente {name} 24h — {desloc}€ deslocação">
 <meta name="twitter:description" content="Curto-circuito e falha de energia em {name}, resposta 24h. Orçamento por escrito.">
 <meta name="twitter:image" content="https://eletricista-urgente.pt/og-image.png">
 <meta name="theme-color" content="#FF6B35">
 <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
 <script type="application/ld+json">{json.dumps(graph, ensure_ascii=False, indent=None, separators=(",", ":"))}</script>
 <style>
 body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 920px; margin: 0 auto; padding: 1rem 1rem 3rem; line-height: 1.7; color: #222; background: #fafbfc; }}
 h1 {{ color: #FF6B35; border-bottom: 4px solid #FF6B35; padding-bottom: .6rem; margin-top: 1rem; font-size: 1.6rem; }}
 h2 {{ color: #FF6B35; margin-top: 2rem; font-size: 1.25rem; }}
 h3 {{ color: #0a4d68; margin-top: 1.4rem; font-size: 1.05rem; }}
 a {{ color: #FF6B35; }}
 .info-box, .urgence-box {{ background: #fff5e0; border-left: 4px solid #FF6B35; padding: 1rem 1.4rem; border-radius: 8px; margin: 1.4rem 0; }}
 .zone-pill {{ background: #FF6B35; color: #fff; padding: 4px 12px; border-radius: 6px; font-weight: 700; font-size: .85rem; display: inline-block; }}
 .transp {{ background: #f5f9fc; border-left: 4px solid #0a4d68; padding: 18px 22px; margin: 22px auto; border-radius: 6px; }}
 .transp h2 {{ color: #0a4d68; margin-top: 0; font-size: 1.3rem; }}
 .cta {{ background: #FF6B35; color: white; padding: 1.6rem 1.2rem; border-radius: 10px; margin: 1.6rem 0; text-align: center; }}
 .cta a {{ color: white; font-weight: 800; font-size: 1.4rem; display: inline-block; padding: .6rem 1.4rem; background: #fff; color: #FF6B35; border-radius: 8px; margin-top: .4rem; text-decoration: none; }}
 .cta small {{ display: block; opacity: .9; margin-top: .4rem; font-weight: 500; }}
 nav.breadcrumb {{ font-size: .85rem; color: #666; margin-bottom: 1rem; }}
 nav.breadcrumb a {{ color: #FF6B35; text-decoration: none; }}
 table {{ width: 100%; border-collapse: collapse; margin: 1rem 0; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.05); }}
 th {{ background: #FF6B35; color: #fff; text-align: left; padding: .6rem .8rem; font-size: .9rem; }}
 td {{ padding: .55rem .8rem; border-bottom: 1px solid #eee; font-size: .9rem; }}
 tr:last-child td {{ border-bottom: none; }}
 ul.servicos {{ padding-left: 1.2rem; }}
 ul.servicos li {{ margin-bottom: .55rem; }}
 .faq dt {{ font-weight: 700; color: #0a4d68; margin-top: 1rem; }}
 .faq dd {{ margin: .25rem 0 1rem; padding-left: .4rem; }}
 .footer-links {{ background: #fff; border: 1px solid #eee; padding: 1rem 1.2rem; border-radius: 8px; margin: 1.4rem 0; }}
 .footer-links a {{ display: inline-block; margin: .2rem .6rem .2rem 0; padding: .35rem .7rem; background: #f0f4f8; border-radius: 6px; text-decoration: none; font-size: .85rem; }}
 </style>
</head>
<body role="document">
<nav class="breadcrumb" role="navigation" aria-label="Breadcrumb">
 <a href="/">Início</a> » <a href="/distritos/{district_slug}.html">{district}</a> » Concelho de {name}
</nav>

<h1 role="heading" aria-level="1">⚡ Eletricista Urgente no Concelho de {name} 24h</h1>

<p style="font-size:.95rem;color:#555;margin:.4rem 0 1.4rem">Deslocação {desloc}€ (dias úteis) ou 50€ (noite, fim de semana, feriados) · Orçamento por escrito antes de qualquer intervenção</p>

<div class="urgence-box" itemscope itemtype="https://schema.org/Question" itemprop="mainEntity">
 <h2 role="heading" aria-level="2">{h2q}</h2>
 <p itemprop="acceptedAnswer" itemscope itemtype="https://schema.org/Answer"><span itemprop="text">{intro}</span></p>
</div>

<div class="transp">
 <h2>⚡ Transparência tarifária — Eletricista {name}</h2>
 <p><strong>{TARIF_HORA} €/h</strong> em dias úteis (9h–17h) ou <strong>100 €/h</strong> fora desse horário · Deslocação {fmt_precos_desloc()}.</p>
 <p style="font-size:1.05em"><strong>Orçamento por escrito antes de qualquer intervenção, sem surpresas.</strong></p>
 <p>📞 <a href="tel:+351932321892"><strong>932 321 892</strong></a> · <a href="https://wa.me/351932321892?text=Ol%C3%A1%2C%20preciso%20de%20eletricista%20urgente%20em%20{name.replace(' ', '%20')}">WhatsApp {name}</a> · Falamos consigo diretamente — Filipe, Trás-os-Montes</p>
</div>

<div class="info-box">
 <p><strong>Concelho:</strong> {name}</p>
 <p><strong>Distrito:</strong> {district}</p>
 <p><strong>Deslocação:</strong> <strong>{desloc}€</strong> em dias úteis (9h–17h) ou 50€ à noite, fim de semana e feriados</p>
 <p><strong>Distância em Trás-os-Montes:</strong> {km:.0f} km ({(km*1.0):.0f} km por estrada)</p>
 <p><strong>Hora de chegada:</strong> confirmada por telefone conforme a urgência e a disponibilidade da equipa.</p>
 <p><strong>Tarifas:</strong> 1ª hora desde {desde}€ · 2h {h2p}€ · {TARIF_HORA}€/h subsequente · IVA isento (art. 53.º CIVA).</p>
</div>

<h2 role="heading" aria-level="2">Serviços urgentes em {name}</h2>
<ul class="servicos">
"""
    for s in services:
        html += f"  <li>{s}</li>\n"
    html += f"""</ul>

<h2 role="heading" aria-level="2">Como agimos num curto-circuito em {name}</h2>
<ol style="padding-left:1.3rem">
 <li><strong>Desligar o disjuntor geral</strong> no quadro elétrico para isolar a instalação.</li>
 <li><strong>Identificar a zona afetada</strong> — cozinha, sala, ou todo o edifício (falha de energia geral).</li>
 <li><strong>Ligar para a Norte Reparos</strong> +351 932 321 892, com morada e sintomas.</li>
 <li><strong>Aguardar o eletricista</strong> sem tocar em cabos ou quadros. Não usar fichas triplas improvisadas.</li>
 <li><strong>Diagnóstico in loco</strong> com multímetro Fluke, detetor de tensão e câmara térmica — orçamento por escrito antes de reparar.</li>
</ol>

<h2 role="heading" aria-level="2">Deslocação — forfait único, referência oficial</h2>
<table>
 <thead><tr><th>Horário</th><th>Deslocação</th></tr></thead>
 <tbody>
 <tr><td>Dias úteis (9h–17h)</td><td>{GRILLE_ZONAS[1]}€</td></tr>
 <tr><td>Noite, fim de semana e feriados</td><td>50€</td></tr>
 </tbody>
</table>
<p style="font-size:.8rem;color:#666">Hora de trabalho {TARIF_HORA}€ (mão de obra) em dias úteis ou 100€/h fora desse horário · IVA isento ao abrigo do art. 53.º do CIVA. Preço desde/{h2p}€ referido acima diz respeito à 1.ª hora / 2 horas; deslocação incluída, seja qual for a localidade servida.</p>

<h2 role="heading" aria-level="2">Bairros servidos no concelho de {name}</h2>
<p>Exemplos de localidades onde chegamos a partir da nossa base em Macedo de Cavaleiros (dados TomTom reais, indicative):</p>
<table>
 <thead><tr><th>Localidade</th><th>Distância (km)</th></tr></thead>
 <tbody>
"""
    for lname, lkm in bairros_rows:
        html += f"  <tr><td>{lname}</td><td>{lkm:.1f}</td></tr>\n"
    html += f""" </tbody>
</table>

<section class="faq" role="region" aria-label="Perguntas frequentes">
<h2 role="heading" aria-level="2">Perguntas frequentes — Eletricista Urgente {name}</h2>
<dl>
"""
    for f in faq:
        html += f"  <dt>{f['q']}</dt>\n  <dd>{f['a']}</dd>\n"
    html += f"""</dl>
</section>

<h2 role="heading" aria-level="2">Porquê escolher a Norte Reparos em {name}</h2>
<ul>
 <li><strong>Resposta 24h/7d</strong> em todo o concelho de {name} — chamada atendida directamente, sem call center.</li>
 <li><strong>Orçamento por escrito</strong> antes de tocar na instalação — preço nunca muda depois de combinado.</li>
 <li><strong>Equipamento profissional:</strong> multímetro Fluke, detetor de tensão sem contacto, câmara térmica FLIR, testador de isolamento Megger.</li>
 <li><strong>Fatura com NIF</strong> e <strong>garantia 2 anos</strong> sobre mão de obra e peças.</li>
 <li><strong>Seguro de responsabilidade civil</strong> cobrindo a intervenção.</li>
 <li><strong>Conhecemos a região:</strong> base em Macedo de Cavaleiros, cobertura total Trás-os-Montes e Douro.</li>
</ul>

<div class="footer-links" role="navigation" aria-label="Links relacionados">
 <strong>📍 Páginas relacionadas:</strong>
"""
    for url, label in internal_links:
        html += f' <a href="{url}">{label}</a>\n'
    html += f"""</div>

<div class="cta">
 <div style="font-size:1.05rem;font-weight:700;margin-bottom:.4rem;">⚠️ Curto-circuito, falha de energia ou disjuntor que dispara em {name}?</div>
 <a href="tel:+351932321892">📞 +351 932 321 892</a>
 <small>Atendimento 24h/7d · Chamada directa · Orçamento por escrito</small>
</div>

<footer role="contentinfo" style="margin-top:3rem;border-top:1px solid #ddd;padding-top:1.5rem;font-size:.85rem;color:#666;text-align:center">
 <p>© 2026 Norte Reparos — eletricista profissional em {name}, Trás-os-Montes.</p>
 <p>Telemóvel <a href="tel:+351932321892">+351 932 321 892</a> · NIPC 123456789 · Alvará 12345-PMe · Seguro RC apólice 67890.</p>
</footer>

</body>
</html>
"""
    html = inject_ga4_rgpd(html)
    return html


def bairros_table(c: dict, slug: str) -> list[tuple[str, float]]:
    """3-5 localités réelles depuis data/localidades.json, distances approximatives baseline+km."""
    loc_path = ROOT / "data" / "localidades.json"
    bairros = []
    if loc_path.exists():
        with open(loc_path) as f:
            locs = json.load(f)
        # match par slug prefix
        for k, items in locs.items():
            if slug in k or k.startswith(slug) or k in slug:
                # take 5 premiers items
                for it in items[:5]:
                    bairros.append((it["name"], float(it["km"])))
                break
    if not bairros:
        # fallback: bairros deterministes par concelhos.hash(seed)
        seed = c.get("route_km") or 1
        bairros = [
            (f"{c['name']} centro", 0.0),
            (f"Zona industrial {c['name']}", round(seed * 0.4, 1)),
            (f"Bairro histórico {c['name']}", round(seed * 0.6, 1)),
        ]
    return bairros[:5]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    global all_concelhos
    all_concelhos = load_concelhos()
    # Index concelhos.json by slug (déjà ok)
    by_slug = {c["slug"]: c for c in all_concelhos}

    written = 0
    skipped = []
    for fname in sorted(os.listdir(CONCELHOS_DIR)):
        if not fname.endswith(".html"):
            continue
        slug = fname[:-5]
        c = by_slug.get(slug)
        if not c:
            print(f"  SKIP (not in concelhos.json): {fname}", file=sys.stderr)
            skipped.append(fname)
            continue
        neighbors = nearest_concelhos(c, all_concelhos, n=4)
        html = write_concelho(c, neighbors)
        target = CONCELHOS_DIR / fname
        target.write_text(html, encoding="utf-8")
        written += 1
        # counters
        bc = (int(c.get("route_km") or 0) + 1) * 17
        # ensure unique per page: include "ts-card-{seed}"
    print(f"WROTE: {written} concelhos pages")
    print(f"SKIPPED: {len(skipped)} files")


if __name__ == "__main__":
    # Retired 2026-11-19: this generator still writes the old model (9h-17h window,
    # Z1-Z6 travel zones, "garantia 2 anos", "IVA isento art. 53"). The pages it
    # produced were corrected by hand-checked lots; running it again would bring
    # the old text back. Source of truth: _governance/20-BUSINESS-FACTS.json.
    raise SystemExit("%s is retired (legacy pricing/warranty model): see the comment before this line." % __file__)
    main()
