#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Monta o site. Precos, tempos, horario e endereco ficam so em dados.json. Mudou la? Rode: python3 _gera/gerar.py"""
import html, json, os, shutil
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
D = json.load(open(AQUI + "/dados.json", encoding="utf-8"))
S = {s["id"]: s for s in D["servicos"]}
e = html.escape
SITE = D["site"]
zap = lambda t: f"https://wa.me/{D['whatsapp']}?text=" + __import__("urllib.parse").parse.quote(t)
tempo = lambda m: (f"{m // 60}h" if m >= 60 else "") + (f"{m % 60:02d}" if m >= 60 and m % 60 else "") if m >= 60 else f"{m} min"
grupo = lambda g: [s for s in D["servicos"] if s["g"] == g]
menor = lambda g: min(s["preco"] for s in g)
ENDERECO = f"{D['rua']}, {D['bairro']}, {D['cidade']} - {D['uf']}, {D['cep']}"
DIAS = {"pt": ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"], "es": ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
        "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
INGLES = DIAS["en"]
PAGS = [("unhas-em-gel", "Unhas em gel"), ("alongamento-de-unhas", "Alongamento"), ("manicure-e-pedicure", "Manicure e pedicure"), ("spa-dos-pes", "Spa dos pés"), ("cilios", "Cílios"), ("sobrancelhas", "Sobrancelhas")]
U = {"pt": dict(pula="Pular para o conteúdo", menu="Serviços", ag="Agendar online", zap="Chamar no WhatsApp", oi="Oi, vim pelo site e queria marcar um horário", serv="Serviço", tp="Tempo", pr="Preço", hor="Horário", fech="Fechado", mapa="Abrir no Google Maps",
                end="Onde fica", rod="Atendimento só com hora marcada.", logo="Amira Nail Art, página inicial", nota="Preços no cartão, em reais. Atualizados em janeiro de 2027."),
     "es": dict(pula="Ir al contenido", menu="Servicios", ag="Reservar online", zap="Escribir por WhatsApp", oi="Hola, los vi en la web y quiero reservar un turno", serv="Servicio", tp="Tiempo", pr="Precio", hor="Horario", fech="Cerrado", mapa="Abrir en Google Maps",
                end="Dónde estamos", rod="Atendemos solo con turno.", logo="Amira Nail Art, inicio", nota="Precios con tarjeta, en reales (R$). Actualizados en enero de 2027."),
     "en": dict(pula="Skip to content", menu="Services", ag="Book online", zap="Message us on WhatsApp", oi="Hi, I found your website and would like to book", serv="Service", tp="Time", pr="Price", hor="Opening hours", fech="Closed", mapa="Open in Google Maps",
                end="Where to find us", rod="By appointment only.", logo="Amira Nail Art, home page", nota="Card prices in Brazilian reais (R$). Updated January 2027.")}


def salao():
    horas = [{"@type": "OpeningHoursSpecification", "dayOfWeek": INGLES[i], "opens": h[0], "closes": h[1]} for i, h in enumerate(D["horario"]) if h]
    p = [s["preco"] for s in D["servicos"]]
    return {"@type": "NailSalon", "@id": SITE + "/#salao", "name": D["nome"], "url": SITE + "/", "image": [f"{SITE}/media/{x}-{FOTOS[x][0]}.jpg" for x in ("salao-flores", "spa-dos-pes", "salao-entrada")],
            "logo": SITE + "/media/logo.svg", "telephone": "+" + D["whatsapp"], "email": D["email"],
            "address": {"@type": "PostalAddress", "streetAddress": f"{D['rua']}, {D['bairro']}", "addressLocality": D["cidade"], "addressRegion": D["uf"], "postalCode": D["cep"], "addressCountry": "BR"},
            "geo": {"@type": "GeoCoordinates", "latitude": D["lat"], "longitude": D["lon"]}, "hasMap": D["mapa"], "openingHoursSpecification": horas,
            "priceRange": f"R$ {min(p)} - R$ {max(p)}", "currenciesAccepted": "BRL", "sameAs": [D["instagram"], D["setmore"]],
            "potentialAction": {"@type": "ReserveAction", "target": D["setmore"]}}


def ofertas(l, lg="pt"):
    return [{"@type": "Offer", "price": s["preco"], "priceCurrency": "BRL", "url": D["setmore"], "itemOffered": {"@type": "Service", "name": s[lg], "provider": {"@id": SITE + "/#salao"}}} for s in l]


def foto(nome, alt, tam="(min-width:56rem) 30rem, 86vw", cedo=False, wh=None):
    w, h = wh or FOTOS[nome]
    return f'<picture><source type="image/webp" srcset="/media/{nome}-600.webp 600w, /media/{nome}-{w}.webp {w}w" sizes="{tam}"><img src="/media/{nome}-{w}.jpg" alt="{e(alt)}" width="{w}" height="{h}"' + (' fetchpriority="high"' if cedo else ' loading="lazy"') + "></picture>"


FOTOS = {"salao-flores": (696, 676), "spa-dos-pes": (1100, 1162), "salao-entrada": (1100, 981)}


def botoes(lg, oi=None):
    u = U[lg]
    return f'<div class="botoes"><a class="botao cheio" href="{D["setmore"]}">{u["ag"]}</a><a class="botao vazado" href="{e(zap(oi or u["oi"]))}">{u["zap"]}</a></div>'


def tabela(titulo, l, lg="pt"):
    u = U[lg]
    lin = "".join(f'<tr><th scope="row"><b>{e(s[lg])}</b>' + (f'<span>{e(s["d"])}</span>' if lg == "pt" and s["d"] else "") + f'</th><td>{tempo(s["min"])}</td><td>R$ {s["preco"]}</td></tr>' for s in l)
    return f'<table class="precos"><caption>{e(titulo)}</caption><thead><tr><th scope="col">{u["serv"]}</th><th scope="col">{u["tp"]}</th><th scope="col">{u["pr"]}</th></tr></thead><tbody>{lin}</tbody></table>'


def horas(lg):
    u = U[lg]
    f = lambda x: x.lstrip("0") if lg != "en" else f"{(int(x[:2]) - 1) % 12 + 1}{x[2:] if x[3:] != '00' else ''} {'am' if int(x[:2]) < 12 else 'pm'}"
    lig = {"pt": " às ", "es": " a ", "en": " to "}[lg]
    return f'<table class="horas"><caption>{u["hor"]}</caption><tbody>' + "".join(f'<tr><th scope="row">{DIAS[lg][i]}</th><td>{f(h[0]) + lig + f(h[1]) if h else u["fech"]}</td></tr>' for i, h in enumerate(D["horario"])) + "</tbody></table>"


def onde(lg, extra, marmore=True):
    u = U[lg]
    return f'''<section class="claro{" marmore" if marmore else ""}" id="onde"><div class="dentro duas"><div><h2>{u["end"]}</h2>
<address><p>{e(D["rua"])}<br>{e(D["bairro"])}, {e(D["cidade"])} - {D["uf"]}<br>CEP {D["cep"]}</p>
<p><a href="{D["mapa"]}">{u["mapa"]}</a></p>
<p>WhatsApp: <a href="{e(zap(u["oi"]))}">{D["telefone"]}</a><br>E-mail: <a href="mailto:{D["email"]}">{D["email"]}</a><br>Instagram: <a href="{D["instagram"]}">@amiranailart.bc</a></p></address>
<p>{extra}</p></div><div>{horas(lg)}</div></div></section>'''


def perguntas(titulo, l):
    return f'<section class="perguntas"><div class="dentro"><h2>{titulo}</h2>' + "".join(f"<details><summary>{q}</summary><p>{r}</p></details>" for q, r in l) + "</div></section>"


def pagina(rota, lg, titulo, desc, corpo, ld, aqui="", idioma=True, indexar=True):
    u, url = U[lg], SITE + rota
    alt = "".join(f'<link rel="alternate" hreflang="{a}" href="{SITE}{b}">\n' for a, b in (("pt-BR", "/"), ("es", "/es/"), ("en", "/en/"), ("x-default", "/"))) if rota in ("/", "/es/", "/en/") else ""
    nav = "".join(f'<a href="/{p}/"{" aria-current=page" if p == aqui else ""}>{n}</a>' for p, n in PAGS)
    lin = "".join(f"<span lang={c}>{n}</span>" if c == lg and rota in ("/", "/es/", "/en/") else f'<a href="{r}" lang="{c}" hreflang="{c}">{n}</a>' for c, n, r in (("pt", "PT", "/"), ("es", "ES", "/es/"), ("en", "EN", "/en/")))
    t = f'''<!DOCTYPE html>
<html lang="{"pt-BR" if lg == "pt" else lg}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
''' + (f'<link rel="canonical" href="{url}">\n{alt}' if indexar else '<meta name="robots" content="noindex">\n') + f'''<link rel="icon" href="/media/icone.svg" type="image/svg+xml">
<link rel="icon" href="/media/icone-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/media/icone-180.png">
<meta name="theme-color" content="#4B5054">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{D["nome"]}">
<meta property="og:locale" content="{dict(pt="pt_BR", es="es_AR", en="en_US")[lg]}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/media/amira-link.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/fontes/marcellus.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/estilo.css">
''' + (f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>\n' if ld else "") + f'''</head>
<body>
<a class="pula" href="#conteudo">{u["pula"]}</a>
<header class="topo escuro"><div class="dentro"><a class="marca" href="{"/" if lg == "pt" else f"/{lg}/"}"><img src="/media/logo-topo.svg" width="132" height="76" alt="{u["logo"]}"></a>
{f"<nav aria-label='{u['menu']}'>{nav}</nav>" if lg == "pt" else ""}<div class="linguas">{lin}</div></div>
{f'<details class="menu"><summary class="dentro">{u["menu"]}</summary><div class="dentro">{nav}</div></details>' if lg == "pt" else ""}</header>
<main id="conteudo">
{corpo}
</main>
<footer class="pe"><div class="dentro">{"<ul class=links>" + "".join(f'<li><a href="/{p}/">{n}</a></li>' for p, n in PAGS) + "</ul>" if lg == "pt" else ""}
<p>{D["nome"]}. {e(ENDERECO)}.</p><p>{u["rod"]}</p></div></footer>
<div class="barra"><a href="{D["setmore"]}">{u["ag"]}</a><a href="{e(zap(u["oi"]))}">WhatsApp</a></div>
</body>
</html>
'''
    arq = RAIZ + (rota if rota.endswith(".html") else rota + "index.html")
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    open(arq, "w", encoding="utf-8").write(t)


G = {k: grupo(k) for k in ("gel", "along", "mp", "spa", "cil", "sob", "rosto")}
principal = lambda g: [s for s in g if not s["id"].startswith(("rem", "m-", "man-", "quebrada"))]
de = lambda g: f'desde R$ {menor(principal(g))}'
P = lambda i: f'R$ {S[i]["preco"]}'
T = lambda i: tempo(S[i]["min"])

# ------------------------------------------------------------------ pagina inicial
LISTA = [("unhas-em-gel", "Unhas em gel", "Esmaltação em gel, banho de gel e blindagem, sem aumentar o comprimento.", G["gel"]),
         ("alongamento-de-unhas", "Alongamento de unhas", "Soft gel, gel no molde F1 ou fibra de vidro. E a manutenção.", G["along"]),
         ("manicure-e-pedicure", "Manicure e pedicure", "Com esmalte comum, a seco ou com água.", G["mp"]),
         ("spa-dos-pes", "Spa dos pés", "Em bacia de mármore com água quente, sozinha ou em dupla.", G["spa"]),
         ("cilios", "Cílios", "Fio a fio, volume brasileiro, egípcio, russo, fox eyes e lash lifting.", G["cil"]),
         ("sobrancelhas", "Sobrancelhas e rosto", "Design, henna, brow lamination e epilação de buço e rosto.", G["sob"] + G["rosto"])]
GERAIS = [("Precisa marcar horário?", "Sim, a gente só atende com hora marcada. Dá para escolher o serviço, a profissional e o horário na agenda online, ou pedir pelo WhatsApp."),
          ("Dá para fazer mão e pé ao mesmo tempo?", "Em muitos casos, sim: duas profissionais, uma nas mãos e outra nos pés. Depende dos serviços e da agenda do dia. Pede no WhatsApp que a gente monta."),
          ("Preciso pagar um sinal?", "Em algumas reservas, sim. Nesse caso o valor e o prazo chegam no seu WhatsApp, e o sinal é descontado do total no dia."),
          ("E se eu precisar cancelar?", "Avisa pelo WhatsApp com pelo menos 24 horas. Com menos que isso, o sinal não é devolvido."),
          ("Como vocês esterilizam os instrumentos?", "Em autoclave, entre uma cliente e outra."),
          ("Posso levar criança?", "Criança que vai fazer as unhas é bem-vinda, com um responsável. Só como acompanhante não dá, por causa dos produtos químicos, das cabines de luz e dos instrumentos cortantes."),
          ("Quais formas de pagamento vocês aceitam?", "Dinheiro, Pix e cartão."),
          ("Tem onde estacionar?", "Normalmente tem vaga na rua, bem em frente."),
          ("Vocês atendem em inglês e espanhol?", "Sim, a gente fala inglês e espanhol no salão.")]
corpo = f'''<div class="escuro"><div class="dentro abre"><div><h1>Salão de unhas em Balneário Camboriú</h1>
<p>Unhas, spa dos pés, cílios e sobrancelhas na Rua 3100, no Centro. Você escolhe a profissional e o horário, e a gente te espera.</p>{botoes("pt")}</div>
<div class="arco">{foto("salao-flores", "Salão Amira Nail Art, em Balneário Camboriú: spa dos pés com flores e mesas de mármore", cedo=True)}</div></div></div>
<section><div class="dentro"><h2>O que a gente faz</h2><ul class="cardapio">''' + "".join(f'<li><a href="/{r}/"><h3>{n}</h3><b>{de(g)}</b><p>{t}</p></a></li>' for r, n, t, g in LISTA) + f'''</ul><p class="nota">{U["pt"]["nota"]}</p></div></section>
<section class="marmore"><div class="dentro duas centro"><div class="foto">{foto("spa-dos-pes", "Spa dos pés da Amira: sofá, bacias de mármore e torneiras douradas")}</div>
<div><h2>Como é o salão</h2><p>As bacias do spa dos pés são de mármore, com água quente na torneira. Nas mesas, cada cliente tem a sua poltrona.</p><p>Os instrumentos passam pela autoclave entre uma cliente e outra, e seguimos as normas da Anvisa.</p><p>Tem bebida de cortesia enquanto você faz as unhas.</p></div></div></section>
<section><div class="dentro duas centro"><div><h2>A Amira em vídeo</h2><p>As unhas, o spa dos pés e o salão por dentro. Viu uma unha que você quer igual? Tira um print e manda no WhatsApp que a gente te diz o preço e o tempo.</p><p>Tem mais no Instagram, <a href="{D["instagram"]}">@amiranailart.bc</a>.</p></div>
<div class="video"><video controls muted loop playsinline preload="none" width="720" height="960" poster="/media/amira-salon-poster.jpg" aria-label="Vídeo do salão Amira Nail Art: unhas, spa dos pés e o espaço"><source src="/media/amira-salon.mp4" type="video/mp4"></video></div></div></section>
<div class="marmore">{perguntas("Antes de vir", GERAIS)}</div>
{onde("pt", "Normalmente dá para estacionar bem em frente.", False)}'''
pagina("/", "pt", "Amira Nail Art | Salão de unhas em Balneário Camboriú", f"Unhas em gel, alongamento, manicure, pedicure, spa dos pés, cílios e sobrancelhas no Centro de Balneário Camboriú. Veja preços e agende online.", corpo,
       [{**salao(), "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Serviços e preços", "itemListElement": ofertas(D["servicos"])}}, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": D["nome"], "inLanguage": "pt-BR", "publisher": {"@id": SITE + "/#salao"}}])


# ------------------------------------------------------------------ paginas de servico
def servico(rota, h1, titulo, desc, intro, tabelas, blocos, faq, fotos, tambem, oi):
    nome = dict(PAGS)[rota]
    img = f'<div class="arco">{foto(*fotos, cedo=True)}</div>'
    c = f'''<div class="escuro"><nav class="dentro caminho" aria-label="Você está em"><a href="/">Início</a> / {nome}</nav><div class="dentro abre"><div><h1>{h1}</h1>''' + "".join(f"<p>{x}</p>" for x in intro) + botoes("pt", oi) + f'''</div>{img}</div></div>
<section><div class="dentro">''' + '<div style="height:2.5rem"></div>'.join(tabela(t, l) for t, l in tabelas) + f'<p class="nota">{U["pt"]["nota"]}</p></div></section>' \
        + "".join(f'<section class="marmore"><div class="dentro"><h2>{t}</h2>{x}</div></section>' for t, x in blocos) + perguntas("Perguntas frequentes", faq) \
        + f'<section class="claro" style="padding-top:0"><div class="dentro"><h2>Veja também</h2><ul class="links">' + "".join(f'<li><a href="/{p}/">{t}</a></li>' for p, t in tambem) + "</ul></div></section>" + onde("pt", "Normalmente dá para estacionar bem em frente.")
    todos = [s for _, l in tabelas for s in l]
    pagina(f"/{rota}/", "pt", titulo, desc, c, [salao(), {"@type": "Service", "name": nome, "serviceType": nome, "url": f"{SITE}/{rota}/", "areaServed": {"@type": "City", "name": D["cidade"]}, "provider": {"@id": SITE + "/#salao"}, "offers": ofertas(todos)},
           {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": nome, "item": f"{SITE}/{rota}/"}]}], rota)


dl = lambda l: "".join(f"<p><strong>{a}</strong> {b}</p>" for a, b in l)
MESA = ("salao-flores", "Salão Amira Nail Art por dentro: mesas de mármore, spa dos pés e flores")
SPA = ("spa-dos-pes", "Bacias de mármore e torneiras douradas do spa dos pés da Amira")
ENTRADA = ("salao-entrada", "Interior do salão Amira Nail Art, com balcão, mesas e parede de esmaltes")
RETOQUE = ("E se descolar ou lascar?", "Em gel, blindagem, banho de gel e alongamento, se descolar ou lascar em até 7 dias a equipe avalia no salão e arruma sem custo. Batida, unha puxada e acetona não entram.")
REMOVER = ("Estou com gel de outro salão. Posso ir?", f"Pode. Avisa na hora de marcar, porque a remoção leva um tempo a mais. Remover esmaltação em gel custa {P('rem-gel')} e alongamento em gel, {P('rem-along')}.")

servico("unhas-em-gel", "Unhas em gel em Balneário Camboriú", "Unhas em gel em Balneário Camboriú: preços | Amira Nail Art",
        f"Esmaltação em gel a partir de {P('gel-maos')}, banho de gel e blindagem no Centro de Balneário Camboriú. Veja quanto custa, quanto dura e agende online.",
        [f"A esmaltação em gel nas mãos custa {P('gel-maos')}, leva cerca de {T('gel-maos')} e dura em média de 2 a 3 semanas.", "Se a sua unha é fina ou quebra fácil, veja o banho de gel e a blindagem."],
        [("Preços de unhas em gel", G["gel"])],
        [("Qual escolher?", dl([("Esmaltação em gel:", "para quem quer cor e brilho por mais tempo que o esmalte comum."), ("Blindagem:", "uma camada fina para reforçar a unha natural."), ("Banho de gel:", "camadas de gel para proteger mais a unha."), ("Quer mais comprimento?", 'Aí é <a href="/alongamento-de-unhas/">alongamento</a>.')]))],
        [("Quanto tempo dura a esmaltação em gel?", "Em média de 2 a 3 semanas."), REMOVER, RETOQUE, ("Dá para fazer francesinha ou desenho?", "Dá. É um valor a mais, que depende do desenho. Manda a foto no WhatsApp que a gente te passa.")],
        MESA, [("alongamento-de-unhas", "Alongamento de unhas"), ("manicure-e-pedicure", "Manicure e pedicure")], "Oi, queria marcar unhas em gel")
servico("alongamento-de-unhas", "Alongamento de unhas em Balneário Camboriú", "Alongamento de unhas em Balneário Camboriú | Amira Nail Art",
        f"Alongamento em soft gel por {P('soft')}, em gel (molde F1) ou fibra de vidro por {P('molde')}. No Centro de Balneário Camboriú, com agenda online.",
        [f"Fazemos três tipos: soft gel, por {P('soft')}, e gel no molde F1 ou fibra de vidro, por {P('molde')}.", f"A fibra leva cerca de {T('fibra')}. O soft gel e o molde F1, cerca de {T('soft')}."],
        [("Preços de alongamento", [s for s in G["along"] if s["id"] in ("soft", "molde", "fibra")]), ("Manutenção, reparo e remoção", [s for s in G["along"] if s["id"] not in ("soft", "molde", "fibra")])],
        [("Soft gel, molde F1 ou fibra?", dl([("Soft gel:", "leve e confortável, com acabamento natural."), ("Molde F1:", "o gel é moldado em cima da sua unha, para um formato bem simétrico."), ("Fibra de vidro:", "fios de fibra com gel. Boa opção para unha fraca ou roída."), ("Na dúvida,", "marca um deles e conversa com a profissional antes de começar.")]))],
        [("De quanto em quanto tempo faço a manutenção?", f"No alongamento em gel, a cada 15 a 21 dias. A manutenção custa {P('man-gel')}; a de soft gel, {P('man-soft')}."), ("Uma unha quebrou. Preciso refazer tudo?", f"Não. A reposição custa {P('quebrada')} por unha."), REMOVER, RETOQUE],
        ENTRADA, [("unhas-em-gel", "Unhas em gel"), ("spa-dos-pes", "Spa dos pés")], "Oi, queria marcar um alongamento de unhas")
servico("manicure-e-pedicure", "Manicure e pedicure em Balneário Camboriú", "Manicure e pedicure em Balneário Camboriú | Amira Nail Art",
        f"Manicure a partir de {P('mani-basic')} e pedicure a partir de {P('pedi-basic')} no Centro de Balneário Camboriú. Veja preços e agende online.",
        [f"Manicure ou pedicure com esmalte comum a partir de {P('mani-basic')}, em cerca de 1 hora."],
        [("Preços de manicure e pedicure", G["mp"])],
        [("Basic ou Premium?", dl([("Manicure Basic:", "cutícula com alicate e esmalte comum."), ("Manicure Premium:", "cutícula com brocas e alicate, com hidratação."), ("Pedicure Basic:", "a seco, sem água."), ("Pedicure Premium:", "com água, sais minerais e hidratação.")]))],
        [("Dá para fazer mão e pé juntos?", "Manicure tradicional com qualquer pedicure dá para fazer ao mesmo tempo, com duas profissionais, se a agenda do dia permitir. Pede no WhatsApp."), ("Quanto dura o esmalte comum?", f'De 5 a 7 dias em média. Para durar mais, veja as <a href="/unhas-em-gel/">unhas em gel</a>.'), ("E se o esmalte lascar?", "No esmalte comum, o retoque é grátis em até 48 horas.")],
        ENTRADA, [("unhas-em-gel", "Unhas em gel"), ("spa-dos-pes", "Spa dos pés")], "Oi, queria marcar manicure e pedicure")
servico("spa-dos-pes", "Spa dos pés em Balneário Camboriú", "Spa dos pés em Balneário Camboriú: preços | Amira Nail Art",
        f"Spa dos pés em bacia de mármore com água quente, a partir de {P('spa-especial')}. Opção para duas pessoas. No Centro de Balneário Camboriú.",
        [f"Quatro opções, de {P('spa-especial')} a {P('spa-amira')} por pessoa, e o Duo para duas pessoas por {P('spa-duo')}.", "Você senta no sofá, com os pés na bacia de mármore e água quente da torneira."],
        [("Preços do spa dos pés", G["spa"])],
        [("O que muda entre eles?", dl([("Especial:", f"{T('spa-especial')}, com esmalte comum."), ("Essencial:", f"{T('spa-essencial')}, com esmaltação em gel."), ("Amira:", f"{T('spa-amira')}, o mais completo, com massagem suave."), ("Duo:", "para fazer com a amiga, a mãe ou o par, ao mesmo tempo.")]) + '<p class="nota">A massagem do Spa Amira e do Duo é leve, só para relaxar. Não é massagem terapêutica, reflexologia nem podologia.</p>')],
        [("Dá para ir em casal?", f"Dá. O Spa Amira Duo é para duas pessoas ao mesmo tempo, por {P('spa-duo')} no total. A gente confirma a disponibilidade pelo WhatsApp."), ("A esmaltação está incluída?", "Sim. No Especial é esmalte comum, no Essencial é em gel, e no Amira você escolhe."), ("Dá para dar de presente?", "Dá. Chama no WhatsApp e diz o nome de quem vai ganhar.")],
        SPA, [("manicure-e-pedicure", "Manicure e pedicure"), ("unhas-em-gel", "Unhas em gel")], "Oi, queria marcar um spa dos pés")
servico("cilios", "Extensão de cílios em Balneário Camboriú", "Extensão de cílios em Balneário Camboriú | Amira Nail Art",
        f"Fio a fio, volume brasileiro, egípcio, russo e fox eyes a partir de {P('fio')}. Lash lifting por {P('lifting')}. No Centro de Balneário Camboriú.",
        [f"Extensão de cílios a partir de {P('fio')}, em cerca de 2 horas. Se você prefere os seus próprios cílios, o lash lifting custa {P('lifting')}."],
        [("Preços de aplicação", [s for s in G["cil"] if not s["id"].startswith(("m-", "rem"))]), ("Manutenção e remoção", [s for s in G["cil"] if s["id"].startswith(("m-", "rem"))])],
        [("Do mais discreto ao mais cheio", dl([("Fio a fio:", "um fio para cada cílio. Parece seu."), ("Volume brasileiro:", "fios em Y, mais cheio e ainda leve. Tem também em marrom."), ("Egípcio e fox eyes:", "efeito mais marcado. O fox eyes alonga o canto de fora."), ("Volume russo:", "o mais cheio de todos.")]))],
        [("De quanto em quanto tempo faço a manutenção?", "A cada 15 a 20 dias, em geral. Os preços de manutenção são para cílios feitos aqui."), ("Qual a diferença entre extensão e lash lifting?", "A extensão cola fios nos seus cílios. O lash lifting só curva e pinta os que você já tem."), ("Dá para fazer sobrancelha no mesmo dia?", f"Dá. O brow lamination com lash lifting, juntos, custa {P('combo')}.")],
        ENTRADA, [("sobrancelhas", "Sobrancelhas e rosto"), ("unhas-em-gel", "Unhas em gel")], "Oi, queria marcar cílios")
servico("sobrancelhas", "Design de sobrancelhas em Balneário Camboriú", "Design de sobrancelhas em Balneário Camboriú | Amira Nail Art",
        f"Design de sobrancelhas por {P('design')}, com henna por {P('henna')}, e brow lamination. Epilação de buço e rosto na linha ou na cera fria. Centro de Balneário Camboriú.",
        [f"O design de sobrancelhas custa {P('design')} e leva {T('design')}. Com henna ou tintura, {P('henna')}.", "Também fazemos epilação de buço e rosto."],
        [("Preços de sobrancelhas", G["sob"]), ("Buço, rosto e lábios", G["rosto"])],
        [("Henna, tintura ou brow lamination?", dl([("Henna ou tintura:", "dá cor e preenche as falhas."), ("Brow lamination:", "alinha os fios e deixa a sobrancelha com mais volume. Já vem com design e coloração.")]))],
        [("Vocês fazem buço?", f"Fazemos, na linha ou com cera fria, por {P('buco-linha')}."), ("Fazem depilação do corpo?", "Não, só buço e rosto."), ("Dá para fazer com os cílios no mesmo dia?", f"Dá. O brow lamination com lash lifting, juntos, custa {P('combo')}.")],
        MESA, [("cilios", "Cílios"), ("manicure-e-pedicure", "Manicure e pedicure")], "Oi, queria marcar sobrancelhas")

# ------------------------------------------------------------------ espanhol e ingles
TITULOS = {"es": [("gel", "Uñas en gel"), ("along", "Extensión de uñas"), ("mp", "Manicura y pedicura"), ("spa", "Spa de pies"), ("cil", "Pestañas"), ("sob", "Cejas"), ("rosto", "Rostro y labios")],
           "en": [("gel", "Gel nails"), ("along", "Nail extensions"), ("mp", "Manicure and pedicure"), ("spa", "Foot spa"), ("cil", "Lashes"), ("sob", "Brows"), ("rosto", "Face and lips")]}
TX = {"es": dict(t="Salón de uñas en Balneário Camboriú | Amira Nail Art", d="Uñas en gel, soft gel, manicura, pedicura, spa de pies, pestañas y cejas en el Centro de Balneário Camboriú. Hablamos español.",
                 h="Salón de uñas en Balneário Camboriú", p="Uñas, spa de pies, pestañas y cejas en la Rua 3100, en el Centro. En el salón hablamos español. Escribinos por WhatsApp y te ayudamos a elegir el servicio y el horario.",
                 lista="Servicios y precios", faqt="Antes de venir", onde="Normalmente se puede estacionar justo enfrente.", alt="Salón Amira Nail Art por dentro: spa de pies con flores y mesas de mármol",
                 faq=[("¿Hablan español en el salón?", "Sí, hablamos español, inglés y portugués."),
                      ("¿Puedo reservar en español?", "Sí. Escribinos en español por WhatsApp y te respondemos en español. La agenda online también sirve, está en portugués."),
                      ("¿Necesito turno?", "Sí, atendemos solo con turno."), ("¿Tengo que pagar una seña?", "Si tenés un número de Brasil, puede que sí: te llegan el valor y el plazo por WhatsApp, y se descuenta del total. Si tu número es de otro país, te avisamos por WhatsApp."),
                      ("¿Cómo puedo pagar?", "En efectivo (reales), con tarjeta o con Pix."), ("¿Y si tengo que cancelar?", "Avisanos por WhatsApp con 24 horas de anticipación."),
                      ("¿Puedo ir con niños?", "Si se van a hacer las uñas, son bienvenidos, con un adulto. Solo como acompañantes no, por los productos químicos y los instrumentos cortantes."),
                      ("¿Cómo esterilizan los instrumentos?", "En autoclave, entre una clienta y otra.")]),
      "en": dict(t="Nail salon in Balneário Camboriú, Brazil | Amira Nail Art", d="Gel nails, extensions, manicure, pedicure, foot spa, lashes and brows in central Balneário Camboriú. See prices and book. We speak English.",
                 h="Nail salon in Balneário Camboriú", p="Nails, foot spa, lashes and brows on Rua 3100, in the centre. We speak English at the salon. Message us on WhatsApp and we'll help you pick a service and a time.",
                 lista="Services and prices", faqt="Before you come", onde="You can usually park right outside.", alt="Inside Amira Nail Art: foot spa with flowers and marble tables",
                 faq=[("Do you speak English at the salon?", "Yes, we speak English, Spanish and Portuguese."),
                      ("Can I book in English?", "Yes. Message us in English on WhatsApp and we'll answer in English. Online booking works too, in Portuguese."),
                      ("Do I need an appointment?", "Yes, we work by appointment only."), ("Do I need to pay a deposit?", "With a Brazilian number, sometimes: the amount and deadline arrive on WhatsApp, and it comes off your total. If your number is from another country, we'll tell you on WhatsApp."),
                      ("How can I pay?", "Cash (reais), card or Pix."), ("What if I need to cancel?", "Let us know on WhatsApp at least 24 hours ahead."),
                      ("Can I bring children?", "Children having their nails done are welcome, with an adult. They can't come along just to wait, because of the chemicals and sharp tools."),
                      ("How do you sterilise your tools?", "In an autoclave, between clients.")])}
for lg, x in TX.items():
    meio = '<div style="height:2.5rem"></div>'.join(tabela(t, G[g], lg) for g, t in TITULOS[lg])
    c = f'''<div class="escuro"><div class="dentro abre"><div><h1>{x["h"]}</h1><p>{x["p"]}</p>{botoes(lg)}</div><div class="arco">{foto("salao-flores", x["alt"], cedo=True)}</div></div></div>
<section><div class="dentro"><h2>{x["lista"]}</h2>{meio}<p class="nota">{U[lg]["nota"]}</p></div></section>{perguntas(x["faqt"], x["faq"])}{onde(lg, x["onde"])}'''
    pagina(f"/{lg}/", lg, x["t"], x["d"], c, [{**salao(), "hasOfferCatalog": {"@type": "OfferCatalog", "name": x["lista"], "itemListElement": ofertas(D["servicos"], lg)}}])

pagina("/404.html", "pt", "Página não encontrada | Amira Nail Art", "Página não encontrada.",
       f'<div class="escuro"><div class="dentro abre" style="grid-template-columns:1fr"><div><h1>Essa página não existe</h1><p>O endereço pode ter mudado. Os serviços e preços estão na <a href="/">página inicial</a>.</p>{botoes("pt")}</div></div></div>', None, indexar=False)

# ------------------------------------------------------------------ o resto
shutil.copy(AQUI + "/estilo.css", RAIZ + "/estilo.css")
rotas = ["/"] + [f"/{p}/" for p, _ in PAGS] + ["/es/", "/en/"]
open(RAIZ + "/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f'<url><loc>{SITE}{r}</loc><lastmod>{D["atualizado"]}</lastmod></url>\n' for r in rotas) + "</urlset>\n")
open(RAIZ + "/robots.txt", "w").write("# Busca e respostas de IA: liberado\n" + "".join(f"User-agent: {b}\n" for b in ("Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "*")) + "Allow: /\nDisallow: /_gera/\n\n"
     "# So para treinar modelos: bloqueado\n" + "".join(f"User-agent: {b}\n" for b in ("GPTBot", "ClaudeBot", "CCBot", "Applebot-Extended", "Bytespider", "meta-externalagent")) + f"Disallow: /\n\nSitemap: {SITE}/sitemap.xml\n")
open(RAIZ + "/_headers", "w").write("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/media/*
  Cache-Control: public, max-age=604800
/fontes/*
  Cache-Control: public, max-age=31536000, immutable
https://:projeto.pages.dev/*
  X-Robots-Tag: noindex
https://:versao.:projeto.pages.dev/*
  X-Robots-Tag: noindex
""")
open(RAIZ + "/_redirects", "w").write("/_gera/* / 302\n/unhas/ /unhas-em-gel/ 301\n/alongamento/ /alongamento-de-unhas/ 301\n/spa/ /spa-dos-pes/ 301\n")
print("SITE MONTADO:", len(rotas), "paginas")
