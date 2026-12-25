#!/usr/bin/env python3
"""P1 concurrents EU : pages problema × ville (GO Filipe 2026-12-25 16:35).

Sources : scripts/servico_eu_data_20261218.json, HTML parents et
_governance/20-BUSINESS-FACTS.json. Deux intentions distinctes des piliers
nationaux : tomada a aquecer ao ligar aparelho ; interruptor desliga luz sozinho.
Usage : sans option = dry-run ; --apply = écrit ; --check = contrôle seul.
GATES hors dépôt : _audit/2026-12-25-eu-problema-ville/GATES.md.
"""
import json
import re
import sys
import hashlib
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
FACTS = Path.home() / "work/Sites/_governance/20-BUSINESS-FACTS.json"
DATA = ROOT / "scripts/servico_eu_data_20261218.json"
SITE = "https://eletricista-urgente.pt"
TEL = "+351932321892"
OR = "#C2410C"
SEC = "max-width:920px;margin:28px auto;padding:0 20px"
CARD = "background:#fff;padding:18px;border-radius:10px;border:1px solid #e5e7eb"
LINK = f"color:{OR};font-weight:bold;text-decoration:none"
BTN = ("display:inline-block;padding:13px 22px;border-radius:30px;font-size:17px;"
       "font-weight:bold;text-decoration:none;margin:8px 6px;color:#fff")
START, END = "<!-- problema:start -->", "<!-- problema:end -->"
CITIES = ["macedo-de-cavaleiros", "braganca", "vila-real", "alfandega-da-fe",
          "figueira-de-castelo-rodrigo", "vinhais"]
SLUGS = ["tomada-aquecer-ao-ligar-aparelho", "interruptor-desliga-luz-sozinho"]
JOBS = [(s, v) for v in CITIES for s in SLUGS]

PB = {
    "tomada-aquecer-ao-ligar-aparelho": {
        "title": "Tomada a Aquecer em {n}",
        "title_short": "Tomada a Aquecer",
        "title_alt": "Tomada a Aquecer",
        "h1": "Tomada a aquecer ao ligar um aparelho em {n}",
        "desc": "Tomada a aquecer ao ligar um aparelho em {n}: pare a utilização. Diagnóstico e reparação com orçamento por escrito. 932 321 892.",
        "wa": "preciso de ajuda com uma tomada que aquece ao ligar um aparelho",
        "lead": "Uma tomada que aquece quando liga um aparelho em {n} exige parar a utilização, não apenas trocar a ficha ou o aparelho. A nossa equipa faz o diagnóstico da ligação e dá orçamento por escrito antes de qualquer intervenção.",
        "cause_h": "Porque é que a tomada aquece só com alguns aparelhos em {n}?",
        "causes": [
            "Um contacto solto ou um terminal de ligação deteriorado pode produzir aquecimento quando passa corrente.",
            "A potência do aparelho pode exceder o que o circuito da tomada suporta; não se resolve mudando a ficha de lugar.",
            "Uma tomada antiga, com contactos gastos ou fios danificados, pode aquecer mesmo sem disparar o disjuntor.",
            "Fichas múltiplas e extensões podem acrescentar carga ao mesmo circuito; a avaliação depende da instalação.",
        ],
        "diff": "A ausência total de corrente e uma tomada queimada ou com faíscas são situações diferentes. Aqui o sinal de partida é o aquecimento ligado à utilização de um aparelho. Não recomendamos continuar a ligá-lo até ao diagnóstico.",
        "equipment": "Quando adequado à situação, a nossa equipa pode utilizar a câmara térmica FLIR E96 e instrumentos de medição Fluke para apoiar a avaliação de aquecimento e das ligações elétricas. O método depende do diagnóstico.",
    },
    "interruptor-desliga-luz-sozinho": {
        "title": "Interruptor Desliga a Luz Sozinho em {n}",
        "title_short": "Interruptor Desliga a Luz",
        "title_alt": "Luz Apaga Sozinha",
        "h1": "Interruptor desliga a luz sozinho em {n}",
        "desc": "Interruptor desliga a luz sozinho em {n}: cheiro a queimado? Desligue o quadro geral. Diagnóstico e orçamento por escrito. 932 321 892.",
        "wa": "preciso de ajuda com um interruptor que desliga a luz sozinho",
        "lead": "Um interruptor que liga a luz e a deixa apagar sozinha em {n} pode ter um contacto, uma ligação ou outro ponto da instalação com defeito. A nossa equipa faz o diagnóstico e dá orçamento por escrito antes de qualquer intervenção.",
        "cause_h": "Porque é que a luz apaga sozinha depois de ligar em {n}?",
        "causes": [
            "Uma ligação solta no interruptor ou no ponto de luz pode interromper o contacto depois de ser acionado.",
            "O mecanismo do interruptor pode estar gasto, mesmo quando ainda se ouve o clique e a luz acende no início.",
            "Um regulador de intensidade incompatível com certas lâmpadas LED pode causar funcionamento intermitente.",
            "Quando a lâmpada não acende de todo, ou quando vários circuitos falham, é preciso avaliar uma causa diferente da extinção de uma luz já acesa.",
        ],
        "diff": "Um interruptor que não funciona ou uma lâmpada que nunca liga não são o mesmo sinal de uma luz que acende e depois se apaga. Não se trata apenas de trocar a lâmpada: o diagnóstico considera o interruptor, as ligações e a compatibilidade dos componentes.",
        "equipment": "Quando pertinente, a nossa equipa utiliza instrumentos Fluke para medir a instalação elétrica e a câmara térmica FLIR E96 para apoiar o diagnóstico de aquecimento. Não prometemos a utilização de um equipamento em todas as intervenções.",
    },
}
PB["tomada-aquecer-ao-ligar-aparelho"].update(
    immediate=[
        "Pare de utilizar a tomada e o aparelho associado; não ligue o aparelho noutra tomada como teste.",
        "Não toque numa tomada ou ficha quente, queimada ou húmida. Se houver fumo ou cheiro a queimado, desligue o quadro geral.",
        "Desligue o circuito no quadro geral se for seguro fazê-lo e não volte a alimentá-lo enquanto houver sinais de sobreaquecimento.",
        "Não mexa nos fios, não abra a tomada e não use água num problema elétrico.",
        "Se for seguro, fotografe a tomada e envie por WhatsApp com a localização e a descrição do aparelho; não retire uma ficha danificada.",
    ],
    steps=[
        "Confirmamos por telefone a janela de chegada e a tarifa aplicável.",
        "No local, avaliamos a tomada, os terminais e o circuito associado, sem ligar equipamento aparentemente avariado.",
        "Damos o orçamento por escrito antes de qualquer intervenção.",
        "Consoante o diagnóstico, reparamos a ligação ou substituímos o componente afetado.",
        "No fim, recebe a fatura com NIF; o material é indicado no orçamento.",
    ],
    guide=("/diagnostico-eletrico-instrumentado", "Diagnóstico elétrico: quando é necessário avaliar a instalação"),
)
PB["interruptor-desliga-luz-sozinho"].update(
    immediate=[
        "Se houver cheiro a queimado, fumo, aquecimento ou fios visíveis danificados, desligue o quadro geral e não volte a acionar o interruptor.",
        "Não toque em interruptores ou aparelhos molhados, queimados ou quentes; não use água num problema elétrico.",
        "Deixe esse circuito desligado enquanto o defeito estiver presente; não faça reparações provisórias.",
        "Se for seguro, anote se só uma luz se apaga ou se outras luzes também ficam sem corrente.",
        "Envie uma fotografia do interruptor e da lâmpada por WhatsApp, sem abrir nenhum equipamento.",
    ],
    steps=[
        "Confirmamos por telefone a janela de chegada e a tarifa aplicável.",
        "No local, distinguimos a extinção de uma luz já acesa da falta de alimentação do circuito.",
        "Damos o orçamento por escrito antes de qualquer intervenção.",
        "Avaliamos o interruptor, as ligações e o ponto de luz; reparamos ou substituímos o que o diagnóstico justificar.",
        "No fim, recebe a fatura com NIF; o material é indicado no orçamento.",
    ],
    guide=("/diagnostico-eletrico-instrumentado", "Diagnóstico elétrico: avaliar ligações e circuito de iluminação"),
)

CITY_VARIANTS = {
    "macedo-de-cavaleiros": {
        SLUGS[0]: "Ao descrever a tomada, indique se o aparelho é um aquecedor, uma chaleira ou um secador. Um aparelho com resistência pode acrescentar carga quando uma ligação já está deteriorada; estes dois sinais devem ser considerados em conjunto. Não mude o aparelho para outra tomada nem aumente o número de fichas múltiplas. Fotografe a ficha, a tomada e o local onde se acumula calor, se isso for seguro. É preciso distinguir a tomada onde o calor começa da ficha e da extensão que alimenta o aparelho. Uma peça pode aquecer e outra estar danificada; não atribuímos a causa sem avaliar a ligação.",
        SLUGS[1]: "Diga se a luz se apaga sozinha logo depois do clique ou se funciona durante algum tempo. Indique se o interruptor controla uma só luz ou vários pontos do mesmo circuito. Esse detalhe ajuda a distinguir um mecanismo gasto de uma ligação defeituosa no ponto de luz. Não retire a tampa do interruptor nem tente apertar ligações sem desligar o circuito. Uma lâmpada que se apaga pode ter um problema na alimentação, mesmo que a lâmpada esteja intacta. A nossa equipa verifica o circuito antes de atribuir a causa ao interruptor.",
    },
    "braganca": {
        SLUGS[0]: "Indique se a tomada aquece apenas com uma extensão ou com o aparelho ligado diretamente. Anote se o calor aparece na ficha, no adaptador ou no corpo da tomada. Não volte a ligar a extensão nem mantenha aparelhos ligados nesse ponto. A nossa equipa avalia a carga e a ligação: o facto de o aparelho funcionar não exclui um contacto em mau estado. A cor da tomada, por si só, não permite estabelecer o diagnóstico. Descreva também se há cheiro a queimado, para que a orientação por telefone considere esse sinal de segurança.",
        SLUGS[1]: "Se várias luzes se apagam ao mesmo tempo, não acione repetidamente o interruptor. Uma falha limitada a um ponto e uma falha do circuito são situações diferentes; a descrição deve indicar os pontos afetados. Com o circuito desligado e sem sinais de queimado, é útil anotar se o apagamento é súbito ou progressivo. Se houver fumo ou cheiro a queimado, a prioridade é manter o quadro geral desligado. Não procuramos uma causa única antes de avaliar as ligações e a lâmpada em conjunto.",
    },
    "vila-real": {
        SLUGS[0]: "Se o calor aparece com um carregador, não repita o carregamento noutra tomada. O carregador e o seu cabo fazem parte da descrição, juntamente com o local de aquecimento. Uma tomada pode ter um contacto gasto sem apresentar queimadura visível. Por isso, avaliamos a ligação elétrica e não apenas o aparelho ligado. Não use uma ficha ou um cabo quente e não abra o carregador. Enquanto aguarda o diagnóstico, mantenha o equipamento desligado e o circuito isolado se for seguro fazê-lo.",
        SLUGS[1]: "Indique se a lâmpada é LED, fluorescente ou incandescente e se existe um regulador de intensidade. Uma incompatibilidade pode provocar um funcionamento intermitente sem uma falha grave no interruptor. Não experimente vários reguladores nem retire uma lâmpada ainda quente. Se a luz apagar apenas em certos níveis de intensidade, descreva esses níveis no pedido, sem tocar no circuito. O diagnóstico considera o regulador, a lâmpada e as ligações antes de decidir o que reparar.",
    },
    "alfandega-da-fe": {
        SLUGS[0]: "Uma chaleira, torradeira ou placa portátil pode exigir atenção à potência e às fichas múltiplas. Descreva o aparelho e indique se o calor aumenta ao fim de algum tempo de funcionamento. Não deixe esse aparelho ligado enquanto observa a tomada. Uma proteção que dispara e uma ligação que aquece são sinais diferentes, ainda que possam estar relacionados. A nossa equipa avalia a instalação sem tentar resolver o problema apenas com uma substituição da ficha. Se houver sinais de queimado, não volte a alimentar o circuito.",
        SLUGS[1]: "Descreva se a luz apaga quando se acende outra lâmpada ou quando se liga um aparelho noutro ponto. Essa informação permite relacionar a falha com a carga e o circuito. Não faça sucessivas tentativas no quadro para verificar se a luz volta. Se for seguro, anote os pontos que deixam de funcionar e envie uma fotografia do interruptor. Um apagamento de várias luzes não deve ser interpretado apenas como uma lâmpada avariada. A avaliação começa pelos sinais, não por uma peça escolhida à partida.",
    },
    "figueira-de-castelo-rodrigo": {
        SLUGS[0]: "Indique o local exato onde sente calor: no encaixe da tomada, na ficha do aparelho ou numa extensão. Não toque nessas peças com as mãos; a descrição deve ser feita apenas se for segura e com o aparelho desligado. Não coloque uma ficha danificada noutra tomada nem use um adaptador para continuar a utilização. O diagnóstico tem de distinguir o aquecimento da ligação do aquecimento próprio do aparelho. A instalação e o equipamento devem ser avaliados em conjunto, sem prometer uma causa antes da verificação.",
        SLUGS[1]: "Diga se o interruptor tem uma única tecla ou várias teclas e quais os pontos de luz afetados. Se o apagamento se repete, não mantenha a instalação em uso à espera de resolver o defeito. Descreva o clique e o tempo entre o acender e o apagar, sem abrir o mecanismo. Uma ligação no ponto de luz pode explicar um comportamento semelhante a uma falha do interruptor. A nossa equipa avalia as ligações antes de propor a substituição, com orçamento escrito.",
    },
    "vinhais": {
        SLUGS[0]: "Se o aquecimento aparece com um aparelho portátil, indique se está ligado diretamente ou através de uma extensão. Não volte a ligá-lo enquanto existir calor, cheiro a queimado ou fumo. Guarde o aparelho fora de utilização e não retire uma ficha que possa estar danificada. A fotografia deve mostrar a tomada e a ficha, apenas se puder obtê-la sem contacto com peças quentes. A avaliação procura a origem do aquecimento na ligação elétrica, sem assumir que basta substituir o aparelho.",
        SLUGS[1]: "Descreva se a luz apaga de forma regular ou apenas de vez em quando e se continua a funcionar depois de uma pausa. Não force o interruptor nem toque em fios visíveis. Se a luz acende no início, a falta de funcionamento inicial é uma situação diferente; essa diferença deve constar do pedido. O diagnóstico considera as ligações, a lâmpada e a alimentação, sem atribuir automaticamente o problema à tecla. Se houver cheiro a queimado, desligue o quadro geral e não repita a tentativa.",
    },
}

CITY_EXTRA = {
    "macedo-de-cavaleiros": {
        SLUGS[0]: "O disjuntor não disparar antes de uma ligação aquecer não confirma que essa ligação esteja segura. A proteção e o aquecimento observado têm de ser avaliados separadamente. Não use o facto de o aparelho continuar a funcionar como autorização para voltar a ligá-lo. A confirmação de segurança depende do diagnóstico da ligação e da correção do defeito, não apenas de uma pausa na utilização. Não tente remediar o aquecimento com uma ficha de substituição, um adaptador adicional ou uma extensão improvisada.",
        SLUGS[1]: "O som do clique demonstra que o mecanismo foi acionado, mas não confirma que o contacto elétrico esteja correto. A tecla pode estar gasta ou a ligação pode falhar noutro ponto do circuito. Não basta substituir a tecla porque a luz acende inicialmente. A correção deve responder à causa identificada e ser explicada no orçamento escrito antes da intervenção. A avaliação inclui o ponto de iluminação afetado e não apenas o corpo da tecla. Envie a fotografia da lâmpada apagada e evite mexer no suporte enquanto o circuito estiver isolado.",
    },
    "braganca": {
        SLUGS[0]: "Uma ficha múltipla não acrescenta capacidade ao circuito e não elimina uma ligação deteriorada. Retirar um aparelho de um adaptador pode não ser suficiente se a tomada já tiver um terminal em mau estado. Deixe o circuito isolado e informe a nossa equipa de todas as fichas utilizadas. A correção depende da avaliação da tomada e da alimentação, não de uma distribuição diferente das fichas. Descreva a extensão utilizada, o seu comprimento e o percurso do cabo, se esses elementos estiverem acessíveis sem tocar em peças quentes.",
        SLUGS[1]: "Se o apagamento afeta vários pontos, não continue a acionar teclas para descobrir o comportamento. Uma lâmpada isolada e um grupo de lâmpadas conduzem a perguntas diferentes no diagnóstico. Descreva os pontos que falham e o momento em que o apagamento ocorre. A instalação deve ser isolada enquanto existir um sinal de avaria, para que a avaliação distinga a falha observada do funcionamento obtido por novas tentativas. Registe também se um candeeiro isolado se apaga ou se a falha abrange mais de um circuito. Escreva que a luz acende e depois apaga; o ruído da tecla não substitui essa descrição do comportamento observado.",
    },
    "vila-real": {
        SLUGS[0]: "Um cabo enrolado ou guardado debaixo de um objeto pode acumular calor; isso não substitui a avaliação da ligação na tomada. Não use um cabo com sinais de dano, calor ou fumo. Envie a descrição da ficha e do carregador, incluindo o modelo se estiver acessível. A identificação do equipamento ajuda a organizar o diagnóstico, mas não permite determinar a segurança da instalação por mensagem. Guarde o carregador desligado e fotografado com a respetiva marca, sem voltar a experimentá-lo na tomada.",
        SLUGS[1]: "Uma lâmpada que apaga num regulador de intensidade pode não apresentar o mesmo comportamento num ponto sem regulador. Não faça uma comparação com outra lâmpada enquanto existir cheiro a queimado ou outra peça quente. A incompatibilidade é uma possibilidade a avaliar, não a causa automática do apagamento. O diagnóstico considera o esquema do circuito e os componentes existentes, sem substituições feitas à tentativa. Descreva o tipo de regulador instalado, a marca da lâmpada e a altura da intensidade em que ocorre a falha. Indique se a lâmpada tem filamentos visíveis ou uma cápsula opaca; a tecnologia LED deve ser identificada pela etiqueta, sem partir o vidro.",
    },
    "alfandega-da-fe": {
        SLUGS[0]: "A etiqueta do aparelho e as outras cargas do mesmo circuito fazem parte da informação útil, mas não dispensam a inspeção da tomada. Não calcule uma potência máxima por conta própria nem instale proteções adicionais. Não ligue outro aparelho ao mesmo adaptador para compensar o aquecimento. A avaliação da instalação determina a correção adequada ao circuito existente, com o material previsto no orçamento escrito. Transcreva a potência impressa na chapa do aparelho portátil, sem retirar a etiqueta nem abrir o equipamento.",
        SLUGS[1]: "Quando se liga um aparelho e as luzes também falham, deixe esse aparelho fora de utilização enquanto a instalação for avaliada. Não improvise medições com objetos metálicos nem abra o quadro. A correlação entre o aparelho e o apagamento precisa de diagnóstico, não de um teste repetido. Anote a hora e os pontos afetados apenas se for seguro; depois, descreva os sinais à nossa equipa pelo telefone. Evite novos testes com aparelhos de aquecimento ou de cozedura para confirmar a falha na iluminação. Refira teclas de persianas ou ventilação apenas se forem acionadas no momento em que a falha aparece.",
    },
    "figueira-de-castelo-rodrigo": {
        SLUGS[0]: "Uma tomada cuja carcaça fica quente deve ficar fora de utilização até à avaliação. Não se apoie no facto de não haver uma chama ou uma marca escura para a considerar segura. Não use extensões para alimentar outro equipamento a partir desse ponto. A origem do calor tem de ser identificada antes de reutilizar a ligação; a inspeção abrange a tomada e as peças envolvidas no aquecimento observado. Não use um secador, um ferro de engomar ou outro eletrodoméstico para voltar a testar o encaixe.",
        SLUGS[1]: "Descreva também se o interruptor tem várias teclas e se apenas uma luz se apaga. Um contacto no mecanismo e uma ligação defeituosa no ponto de luz podem ter sinais parecidos, mas não são a mesma correção. Não aperte parafusos nem tente ajustar teclas sem isolamento elétrico. A intervenção começa pela verificação do circuito e segue o orçamento escrito para o defeito identificado. Fotografe os candeeiros afetados a partir do chão, sem subir a degraus ou cadeiras instáveis para obter a imagem. Confirme a divisão onde está o candeeiro: cozinha, corredor ou quarto; evite misturar apagamentos de espaços diferentes na descrição.",
    },
    "vinhais": {
        SLUGS[0]: "Uma ficha ou um adaptador que não assenta corretamente na tomada deve deixar de ser utilizado. Não dobre as cavilhas nem acrescente suportes improvisados para manter o contacto. A ficha e a tomada precisam de ser avaliadas em conjunto; a origem do calor não pode ser atribuída só à ficha. Se a peça estiver quente ou danificada, não a mova com as mãos. A descrição por telefone deve respeitar estes sinais de segurança. Um adaptador adicional não corrige uma cavilha dobrada, um encaixe gasto ou uma ficha mal ajustada à tomada.",
        SLUGS[1]: "Uma lâmpada que acende e apaga pode ter uma ligação que se solta ou uma falha no ponto de alimentação. O comportamento não confirma o estado do interruptor sem uma avaliação do circuito. Não substitua o mecanismo apenas porque a tecla parece menos firme. Se o apagamento vier acompanhado de cheiro a queimado, a instalação deve ficar isolada. A reparação depende dos sinais observados e da verificação das ligações. Descreva o tipo de suporte e o casquilho da lâmpada, sem desmontar o candeeiro ou forçar uma ligação solta. Evite tirar a lâmpada com mãos húmidas e não atravesse um espaço escuro com obstáculos no chão à espera da intervenção.",
    },
}


def fail(msg):
    print("STOP:", msg)
    sys.exit(1)


def facts():
    if not FACTS.is_file():
        fail(f"source absente : {FACTS}")
    f = json.loads(FACTS.read_text(encoding="utf-8"))
    p = f["pricing"]
    assert f["site_scope"]["EU"]["business"] == "electricity"
    assert f["phones"]["EU"] == "932 321 892"
    assert p["amounts_include_vat"] and p["started_hour_is_due"]
    assert p["written_quote_before_intervention"] and p["travel_fee_due_when_travel_made"]
    assert not p["zones_active"] and not p["distance_pricing_active"]
    assert f["equipment"]["electrical_only"]["sites"] == ["ENR", "EU"]
    return f


def pricing(f):
    w, nw = f["pricing"]["weekday_day"], f["pricing"]["night_weekend_holiday"]
    return w, nw, (f'{w["labor_eur_per_hour"]} €/hora + {w["travel_eur"]} € de deslocação em dias úteis (9h–18h); '
                   f'{nw["labor_eur_per_hour"]} €/hora + {nw["travel_eur"]} € de deslocação à noite, aos fins de semana e feriados (valores com IVA)')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def faq(pb, c, n, w, nw, preco, f):
    places = [name for _, name in c.get("freg", []) if name != n][:3]
    cn = c.get("cname") or (c.get("conc_name") if c.get("conc_name") != n else None)
    where = f" Também nas localidades de {', '.join(places)}" + (f", no concelho de {cn}" if cn else "") + "." if places else ""
    return [
        (f"Quanto custa resolver este problema em {n}?",
         f"Aplicamos {preco}. Cada hora iniciada é devida. Fazemos orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura. O material é indicado no orçamento."),
        (f"O que devo fazer já em {n}?",
         pb["immediate"][0] + " " + pb["immediate"][1]),
        (pb["cause_h"].format(n=n), pb["causes"][1] + " " + pb["diff"]),
        (f"Avaliam a instalação em {n} e nas localidades vizinhas?",
         f"Avaliamos a situação em {n} e nas localidades vizinhas." + where + " A disponibilidade é confirmada conforme a localização e a situação operacional."),
        ("Que instrumentos podem ser utilizados no diagnóstico?",
         pb["equipment"]),
        ("A chegada tem hora marcada?",
         f["pricing"]["arrival_window_wording_pt_pt"]),
    ]


def parent_head(parent, title, desc, url, n):
    scripts = re.findall(r'<script\b[^>]*>.*?</script>|<script\b[^>]*src="[^"]+"[^>]*></script>', parent[:parent.index('</head>')], re.S)
    consent = [x for x in scripts if 'data-rgpd-marker="RGPD-' in x]
    tracking = [x for x in scripts if 'window.trackTelClick' in x]
    call = re.findall(r'<script\b[^>]*src="/call-tracking\.js"[^>]*></script>', parent)
    if len(consent) != 1 or len(tracking) != 1 or len(call) != 1:
        fail("scripts de consentement ou suivi parent manquants")
    images = "\n".join(re.findall(r'<meta\b[^>]*(?:property="og:image(?::[^" ]+)?|name="twitter:image")[^>]*>', parent))
    tags = (f'<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'{images}\n{consent[0]}\n{tracking[0]}\n{call[0]}\n'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
            f'<link rel="canonical" href="{url}"><meta name="robots" content="index, follow, max-image-preview:large">'
            f'<meta property="og:locale" content="pt_PT"><meta property="og:type" content="website"><meta property="og:site_name" content="Norte Reparos">'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">')
    style = f'''<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;color:#222;background:#f4f6f8;line-height:1.65}}
a{{color:{OR}}}header{{background:{OR};color:#fff;padding:15px 20px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}}header a{{color:#fff;text-decoration:none;font-weight:800}}
h1{{font-size:2rem;line-height:1.2;margin:14px 0}}h2{{font-size:1.35rem;line-height:1.3}}table{{border-collapse:collapse;width:100%}}td,th{{padding:12px;border:1px solid #ddd}}th{{background:#fff7ed;text-align:left}}
details{{background:#fff;border:1px solid #ddd;border-radius:10px;padding:16px;margin:12px 0}}summary{{cursor:pointer;font-weight:700;color:{OR}}}li{{margin:10px 0}}p{{margin:12px 0}}
@media(max-width:600px){{h1{{font-size:1.6rem}}td,th{{padding:8px;font-size:14px}}}}
</style>'''
    return '<!DOCTYPE html><html lang="pt-PT"><head>\n' + tags + "\n" + style + "</head>"


def build(slug, ville, data, f, w, nw, preco):
    pb = PB[slug]
    key = f"eletricista-avaria-eletrica-{ville}"
    if key not in data:
        fail(f"parent absent data : {key}")
    c = data[key]
    if c.get("svc") != "avaria-eletrica":
        fail(f"parent service inattendu : {key}")
    parent_file = ROOT / f"{key}.html"
    parent = parent_file.read_text(encoding="utf-8")
    if re.search(r'<meta[^>]*name="robots"[^>]*content="[^>]*noindex', parent, re.I):
        fail(f"parent noindex : {key}")
    if parent.count('<main') != 1 or parent.count('<h1') != 1:
        fail(f"parent invalide : {key}")
    n = c["name"]
    url = f"{SITE}/eletricista-{slug}-{ville}"
    par_url = f"{SITE}{c['page']}"
    h1 = pb["h1"].format(n=n)
    desc = pb["desc"].format(n=n)
    title = pb["title"].format(n=n) + " · 24h/7 dias | Norte Reparos"
    if len(title) > 65:
        title = pb["title_short"].format(n=n) + f" · {n} | Norte Reparos"
    if len(title) > 65:
        title = pb["title_alt"].format(n=n) + f" · {n} | Norte Reparos"
    if len(title) > 65:
        title = pb["title_alt"].format(n=n) + " | Norte Reparos"
    if len(title) > 65 or len(desc) > 160:
        fail(f"title/meta trop longs : {slug} {ville} {len(title)}/{len(desc)}")
    wa = "https://wa.me/351932321892?text=" + quote(f"Olá, {pb['wa']} em {n}.", safe="")
    btns = (f'<a href="tel:{TEL}" style="{BTN};background:{OR}">Ligar 932 321 892</a>\n'
            f'<a href="{wa}" style="{BTN};background:#15803d">WhatsApp com fotos</a>')
    li = lambda xs: "".join(f"<li>{esc(x)}</li>" for x in xs)
    faqs = faq(pb, c, n, w, nw, preco, f)
    fq = "\n".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faqs)
    rows = "".join(f'<tr><td>{lab}</td><td>{a["labor_eur_per_hour"]} €/hora</td><td>{a["travel_eur"]} €</td></tr>'
                   for lab, a in [("Dias úteis, 9h–18h", w), ("Noite, fins de semana e feriados", nw)])
    cn = c.get("cname") or (c.get("conc_name") if c.get("conc_name") != n else None)
    fregs = [(h, name) for h, name in c.get("freg", []) if (ROOT / (h.lstrip("/") + ".html")).is_file()]
    siblings = []
    for item in c.get("sib", []):
        h, name = item
        p = ROOT / (h.lstrip("/") + ".html")
        if h == c["page"] or not p.is_file():
            continue
        if re.search(r'<meta\b[^>]*name="robots"[^>]*content="[^>]*noindex', p.read_text(), re.I):
            continue
        label = {"iluminacao-led": "Iluminação LED", "iluminacao-exterior": "Iluminação exterior"}.get(name)
        if label and (h, label) not in siblings:
            siblings.append((h, label))
    geography = f"A situação descrita refere-se a {n}" + (f", concelho de {cn}" if cn else "") + "."
    if fregs:
        geography += " Na página do serviço local constam também as seguintes localidades: " + ", ".join(name for _, name in fregs[:4]) + "."
    hub = c.get("concelho")
    if hub and (ROOT / (hub.lstrip("/") + ".html")).is_file():
        geography += f' <a href="{hub}">Página do concelho de {esc(c.get("conc_name") or n)}</a>.'
    related = ""
    if siblings:
        related = ('<section style="' + SEC + '"><h2 style="color:' + OR + '">Serviços relacionados em ' + esc(n) + '</h2><p>' +
                   " · ".join(f'<a href="{h}" style="{LINK}">{esc(label)} em {esc(n)}</a>' for h, label in siblings) + "</p></section>")
    ld = [
        {"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": title, "description": desc, "inLanguage": "pt-PT"},
        {"@context": "https://schema.org", "@type": "Service", "url": url, "name": h1, "serviceType": "Diagnóstico e reparação de tomada a aquecer" if slug == SLUGS[0] else "Diagnóstico e reparação de interruptor que desliga a luz sozinho",
         "areaServed": {"@type": "Place", "name": n}, "provider": {"@type": "Electrician", "name": "Norte Reparos — Eletricista Urgente", "url": SITE, "telephone": TEL}},
        {"@context": "https://schema.org", "@type": "Electrician", "name": "Norte Reparos — Eletricista Urgente", "url": url, "telephone": TEL, "areaServed": {"@type": "Place", "name": n}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": f"Avaria elétrica em {n}", "item": par_url},
            {"@type": "ListItem", "position": 3, "name": h1, "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ]
    ld_html = "<!-- problema-ld:start -->\n" + "\n".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "</script>" for x in ld) + "\n<!-- problema-ld:end -->"
    parent_rgpd = parent.rfind('<script data-rgpd-marker="RGPD-')
    if parent_rgpd < 0:
        fail(f"RGPD parent absent : {key}")
    rgpd = parent[parent_rgpd:]
    body = f'''{START}
<header><a href="/">Norte Reparos — Eletricista Urgente</a><a href="tel:{TEL}">{TEL}</a></header>
<nav aria-label="Breadcrumb" style="max-width:920px;margin:12px auto;padding:0 20px;font-size:.9rem"><a href="/">Início</a> › <a href="{c['page']}">Avaria elétrica em {esc(n)}</a> › {esc(h1)}</nav>
<div style="max-width:920px;margin:0 auto;padding:0 20px"><h1>{esc(h1)}</h1><p style="font-size:1.1rem">{esc(pb['lead'].format(n=n))}</p></div>
<main>
<section style="background:#fff7ed;border:2px solid {OR};border-radius:12px;padding:24px;margin:24px auto;max-width:920px"><p style="font-size:1.08rem"><strong>Preços:</strong> {preco}. Cada hora iniciada é devida.</p><p>orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura.</p>{btns}</section>
<section style="background:#fee2e2;border:2px solid #b91c1c;border-radius:12px;padding:24px;margin:24px auto;max-width:920px"><h2 style="color:#b91c1c">Segurança: o que fazer já</h2><ol>{li(pb['immediate'])}</ol><p>Desligar o quadro geral só se for seguro fazê-lo. Não acione interruptores com cheiro a queimado.</p></section>
<section style="{SEC}"><h2>Preços em vigor — atualizados em {date.today():%d/%m/%Y}</h2><table><thead><tr><th>Período</th><th>Mão de obra</th><th>Deslocação</th></tr></thead><tbody>{rows}</tbody></table><p>Valores com IVA incluído. Fora destes casos, a intervenção fica sob orçamento. {f["pricing"]["arrival_window_wording_pt_pt"]}</p></section>
<section style="{SEC}"><h2>{esc(pb['cause_h'].format(n=n))}</h2><ul>{li(pb['causes'])}</ul><p>{esc(pb['diff'])}</p></section>
<section style="{SEC}"><h2>Sinais a descrever no pedido em {esc(n)}</h2><p>{esc(CITY_VARIANTS[ville][slug])}</p></section>
<section style="{SEC}"><h2>Preparação e segurança em {esc(n)}</h2><p>{esc(CITY_EXTRA[ville][slug])}</p></section>
<section style="{SEC}"><h2>Como intervimos em {esc(n)}</h2><ol>{li(pb['steps'])}</ol><p><a href="{pb['guide'][0]}">{esc(pb['guide'][1])}</a></p></section>
<section style="{SEC}"><h2>Instrumentos e diagnóstico</h2><p>{esc(pb['equipment'])}</p><p>Atendimento telefónico 24h/24, 7 dias por semana.</p></section>
<section style="{SEC}"><h2>Intervenção local</h2><p>{geography}</p><p><a href="{c['page']}">Ver avaria elétrica em {esc(n)}</a></p></section>
{related}
<section style="{SEC}"><h2>Perguntas frequentes — {esc(h1)}</h2>{fq}</section>
<section style="background:#fff;border:1px solid #ddd;border-radius:12px;margin:28px auto;max-width:920px;padding:24px"><h2>{esc(h1)}?</h2><p>A nossa equipa faz orçamento por escrito antes de qualquer intervenção. Não ligue novamente um aparelho numa tomada que aquece, nem acione um interruptor com sinais de avaria.</p>{btns}</section>
</main>
<footer style="background:#222;color:#fff;padding:24px;text-align:center"><p>Norte Reparos — Eletricista Urgente · {esc(n)}</p><p style="font-size:.9rem">{f["professional_status"]["public_wording_pt_pt"]}</p><p><a style="color:#fff" href="/politica-privacidade">Política de privacidade</a></p></footer>
{END}
<div id="cta-problema-local" class="sticky-cta"><a href="tel:{TEL}">Ligar</a><a class="wa" href="https://wa.me/351932321892">WhatsApp</a></div>
<style>.sticky-cta{{position:fixed;bottom:0;left:0;right:0;z-index:9999;display:none;gap:8px;padding:10px;background:#222}}.sticky-cta a{{flex:1;padding:10px;text-align:center;border-radius:20px;background:#fff;color:{OR};font-weight:800;text-decoration:none}}.sticky-cta a.wa{{background:#15803d;color:#fff}}@media(max-width:768px){{body{{padding-bottom:80px}}.sticky-cta{{display:flex}}}}</style>
<script src="/sticky-mobile-v2.js" defer></script>
{rgpd}'''
    head = parent_head(parent, title, desc, url, n) + "\n" + ld_html + "\n</head><body>\n"
    page = head + body
    hits, summary = check(page)
    if hits:
        fail(f"conformité {fn_name(slug, ville)} : {hits}")
    return page


def fn_name(slug, ville):
    return f"eletricista-{slug}-{ville}.html"


def check(page):
    # Le contenu servi inclut les scripts : on n'excepte aucune surface servie.
    scope = re.sub(r"<script\b[^>]*type=\"application/ld\+json\"[^>]*>.*?</script>", " ", page, flags=re.S)
    bad = re.compile(r"65 €|15 €|\bZ[1-6]\b|garantid|resposta rápida|prioritári|em [0-9]+ min|[0-9]+ minutos|ÚNICO|mesma pessoa|fala comigo|fossa|relacionador|gaz traçador|Ridgid", re.I)
    hits = bad.findall(scope)
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    if not lds:
        fail("JSON-LD absent")
    for text in lds:
        obj = json.loads(text)
        if "PostalAddress" in text or "streetAddress" in text:
            fail("adresse postale JSON-LD")
        if obj.get("@type") in ["Review", "AggregateRating"]:
            fail("avis JSON-LD")
    assert "PostalAddress" not in page and "streetAddress" not in page
    assert len(re.findall(r'<h1\b', page, re.I)) == 1
    assert not re.search(r'<h1\b[^>]*>.*?🚨', page, re.S)
    assert re.search(r'<meta\b[^>]*name="robots"[^>]*content="index, follow', page)
    assert f'href="tel:{TEL}"' in page and "https://wa.me/351932321892" in page
    assert "mesma tarifa" not in page
    assert len(re.findall(r'<details>', page)) == 6
    assert page.count('"@type":"FAQPage"') == 1
    assert '"position":3' in page
    assert 'data-rgpd-marker="RGPD-' in page
    assert "function gtag()" in page
    return hits, [json.loads(x) for x in lds]


def update_parents(pages, apply):
    changes = {}
    for ville in CITIES:
        key = f"eletricista-avaria-eletrica-{ville}"
        p = ROOT / f"{key}.html"
        old = p.read_text(encoding="utf-8")
        text = old
        # 1er passage : la carte « Tomada queimada » avait été détournée (ancre trompeuse) -> restaurer.
        wrong = f'<a href="/eletricista-{SLUGS[0]}-{ville}" style="{LINK}">Tomada queimada</a>'
        if wrong in text:
            text = text.replace(wrong, f'<a href="/tomada-queimada" style="{LINK}">Tomada queimada</a>', 1)
        if 'href="/tomada-queimada"' not in text:
            fail(f"carte tomada queimada absente : {key}")
        # Carte locale par problème, ancre = intention, marqueur idempotent, après la carte tomada queimada.
        style = "background:#fff;padding:18px;border-radius:8px;border:1px solid #eee"
        for slug, titre, desc in [
            (SLUGS[0], "Tomada a aquecer ao ligar um aparelho",
             "A tomada aquece quando liga um aparelho? Pare a utilização e avaliamos a ligação e o circuito, com orçamento por escrito."),
            (SLUGS[1], "Interruptor desliga a luz sozinho",
             "A luz apaga sozinha depois de ligar? Avaliamos o interruptor e as ligações, com orçamento por escrito."),
        ]:
            marker = f"<!-- problema-lien:{slug}:{ville} -->"
            if marker in text:
                continue
            cardpos = text.find('href="/tomada-queimada"')
            gridend = text.find('</div>', cardpos) + len('</div>')
            card = (f'\n<div style="{style}" data-problema="{slug}"><h3 style="margin:0 0 8px">'
                    f'<a href="/eletricista-{slug}-{ville}" style="{LINK}">{titre}</a></h3>'
                    f'<p style="margin:0;line-height:1.55">{desc}</p></div>{marker}')
            text = text[:gridend] + card + text[gridend:]
        if text != old:
            changes[p] = text
    if apply:
        for p, text in changes.items():
            p.write_text(text, encoding="utf-8")
    return changes


def update_sitemap(pages):
    p = ROOT / "sitemap-extra.xml"
    old = p.read_text(encoding="utf-8")
    ET.fromstring(old.encode())
    primary = ET.fromstring((ROOT / "sitemap.xml").read_bytes())
    existing = {x.text for x in primary.iter() if x.tag.endswith('}loc')}
    new = old
    for page in pages:
        url = f"{SITE}/{Path(page).stem}"
        if url in existing:
            fail(f"URL déjà dans sitemap principal : {url}")
        new = re.sub(r'\s*<url>\s*<loc>'+re.escape(url)+r'</loc>.*?</url>', '', new, flags=re.S)
        new = new.replace('</urlset>', f'  <url>\n    <loc>{url}</loc>\n    <lastmod>{date.today():%Y-%m-%d}T12:00:00+00:00</lastmod>\n    <changefreq>monthly</changefreq>\n  </url>\n</urlset>')
    ET.fromstring(new.encode())
    locations = [x.text for x in ET.fromstring(new.encode()).iter() if x.tag.endswith('}loc')]
    assert len(locations) == len(set(locations)), "doublon sitemap-extra"
    return old, new


def fingerprint(items):
    return {str(p): hashlib.sha256(t.encode()).hexdigest() for p, t in items.items()}


def main():
    apply = "--apply" in sys.argv
    check_only = "--check" in sys.argv
    if apply and check_only:
        fail("--apply et --check incompatibles")
    f = facts()
    w, nw, preco = pricing(f)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    pages = {ROOT / fn_name(slug, ville): build(slug, ville, data, f, w, nw, preco) for slug, ville in JOBS}
    parents = update_parents(pages, False)
    sm_old, sm_new = update_sitemap(pages)
    items = dict(pages)
    items.update(parents)
    items[ROOT / "sitemap-extra.xml"] = sm_new
    before = {p: p.read_text() if p.is_file() else "" for p in items}
    changed = {p: t for p, t in items.items() if before[p] != t}
    print("SOURCE", FACTS)
    print("PRICING", preco)
    print("PAGES", len(pages), "PARENTS", len(parents), "SITEMAP", len(pages), "CHANGED", len(changed))
    for p, text in pages.items():
        lds = check(text)[1]
        print(f"{p.name}: conformité 0 ; JSON-LD {len(lds)} valides ; FAQ 6 ; H1 1")
    if check_only:
        if changed:
            fail(f"sorties non à jour : {len(changed)}")
        print("CHECK OK : 0 modification")
        return
    if apply:
        for p, text in items.items():
            if before[p] != text:
                p.write_text(text, encoding="utf-8")
        after = {p: p.read_text() for p in items}
        diff = sum(before[p] != after[p] for p in items)
        print("APPLY", len(items), "fichiers ; DIFF", diff, "; SHA256", fingerprint(after))
        print("RÉGÉNÉRATION : relancer --apply ; 0 modification au 2e passage.")
    else:
        print("DRY-RUN ; FILES", len(items), "; SHA256", fingerprint(items))
        print("Aucun fichier écrit.")


if __name__ == "__main__":
    main()
