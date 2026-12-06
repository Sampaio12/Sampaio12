#!/usr/bin/env python3
"""Gerador próprio da cobrinha evolutiva do README de perfil (Sampaio12).

Substitui o Platane/snk: o snk só desenha uma cobra verde fixa. Este gerador
busca as contribuições REAIS do usuário na API do GitHub (GraphQL,
contributionCalendar) e gera um SVG animado (SMIL) em que a cobrinha percorre
o quadro de contribuições comendo os quadradinhos — e a cada 5 mordidas ela
EVOLUI de bicho:

    0-4 mordidas ...... MINHOCA   (verde-limão)
    5-9 mordidas ...... LAGARTA   (verde claro)
    10-14 mordidas .... LAGARTO   (verde-água)
    15-19 mordidas .... SERPENTE  (verde escuro)
    20+ mordidas ...... DRAGÃO    (laranja de fogo, com asas)

Tema: verde-terminal / fundo escuro, com variante clara e escura.

Uso no GitHub Actions (workflow github-snake-workflow-v3.yml):
    python3 .github/scripts/generate_snake.py --user Sampaio12 \\
        --variant dark --output dist/github-contribution-grid-snake-dark.svg

Uso local com dados de exemplo (sem rede):
    python3 generate_snake.py --from-json contributions-sample.json \\
        --variant dark --output /tmp/snake-dark.svg

Regras de falha (nunca gerar cobra falsa):
  - sem GITHUB_TOKEN e sem --from-json: erro visível, saída != 0.
  - API fora do ar, resposta inválida ou sem semanas: erro visível, saída != 0.
  - zero dias com contribuição: erro visível, saída != 0 (não há o que comer).
  - se o usuário tiver menos de 20 dias com contribuição, o dragão
    simplesmente não aparece — o script avisa no log, sem inventar nada.

Só stdlib. Nada de dependências.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

GRAPHQL_URL = "https://api.github.com/graphql"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

# ---------------------------------------------------------------- geometria
CELL = 10          # lado do quadradinho
GAP = 3            # espaço entre quadradinhos
PAD = 10           # margem do SVG
BODY_LEN = 8       # segmentos do corpo da cobra
STEP_SECONDS = 0.1  # segundos por passo da animação
HIDDEN = "M-20 -20"  # path degenerado (fora da tela) p/ quadros sem cobra

STAGES = [
    {"name": "MINHOCA",  "label": "minhoca",  "color": "#a3e635", "width": 7,  "min": 0},
    {"name": "LAGARTA",  "label": "lagarta",  "color": "#4ade80", "width": 8,  "min": 5},
    {"name": "LAGARTO",  "label": "lagarto",  "color": "#2dd4bf", "width": 9,  "min": 10},
    {"name": "SERPENTE", "label": "serpente", "color": "#22c55e", "width": 10, "min": 15},
    {"name": "DRAGÃO",   "label": "dragão",   "color": "#f97316", "width": 12, "min": 20},
]

PALETTES = {
    "dark": {
        "bg": "#0d1117", "empty": "#161b22",
        "levels": ["#0e4429", "#006d32", "#26a641", "#39d353"],
        "text": "#7d8590", "caption": "#3fb950",
    },
    "light": {
        "bg": "#ffffff", "empty": "#ebedf0",
        "levels": ["#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "text": "#57606a", "caption": "#1a7f37",
    },
}


def die(msg):
    print(f"ERRO: {msg}", file=sys.stderr)
    raise SystemExit(1)


# ------------------------------------------------------------------- dados
def fetch_weeks(user, token):
    """Busca o calendário de contribuições via GraphQL. Falha visível."""
    if not token:
        die("GITHUB_TOKEN não definido — sem token não dá para buscar as "
            "contribuições reais. Defina GITHUB_TOKEN ou use --from-json.")
    payload = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        GRAPHQL_URL, data=payload,
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": "profile-snake-generator/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        die(f"GitHub API devolveu HTTP {e.code} ao buscar contribuições.")
    except urllib.error.URLError as e:
        die(f"não consegui falar com a API do GitHub: {e.reason}")
    except (ValueError, OSError) as e:
        die(f"resposta inválida da API do GitHub: {e}")

    if data.get("errors"):
        die(f"GraphQL devolveu erro: {data['errors'][0].get('message')}")
    try:
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        weeks = cal["weeks"]
        total = cal["totalContributions"]
    except (KeyError, TypeError):
        die("resposta da API sem o calendário de contribuições esperado.")
    if not weeks:
        die("API devolveu zero semanas de contribuição.")
    print(f"{user}: {total} contribuições no último ano.")
    return [
        [{"date": d.get("date", ""), "count": int(d.get("contributionCount", 0))}
         for d in w.get("contributionDays", [])]
        for w in weeks
    ]


def load_weeks_from_json(path):
    """Carrega semanas de um JSON local (modo teste). Formato:
    {"user": "Sampaio12", "weeks": [[{"date": "2026-01-01", "count": 3}, ...], ...]}
    Cada semana tem até 7 dias; semanas curtas são completadas com zeros.
    """
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        die(f"não consegui ler {path}: {e}")
    weeks = data.get("weeks")
    if not isinstance(weeks, list) or not weeks:
        die(f"{path} não tem uma lista 'weeks' válida.")
    out = []
    for w in weeks:
        days = [{"date": d.get("date", ""), "count": int(d.get("count", 0))}
                for d in w]
        out.append(days)
    return out


def normalize_weeks(weeks):
    """Completa cada semana para 7 dias e remove semanas vazias das pontas."""
    norm = []
    for w in weeks:
        days = list(w)[:7]
        while len(days) < 7:
            days.append({"date": "", "count": 0})
        norm.append(days)
    while norm and all(d["count"] == 0 for d in norm[0]):
        norm.pop(0)
    while norm and all(d["count"] == 0 for d in norm[-1]):
        norm.pop()
    return norm


# ------------------------------------------------------------------ lógica
def stage_for(eaten):
    """Índice do estágio para N mordidas (0=minhoca ... 4=dragão)."""
    idx = 0
    for i, s in enumerate(STAGES):
        if eaten >= s["min"]:
            idx = i
    return idx


def level_color(count, palette):
    if count <= 0:
        return palette["empty"]
    if count == 1:
        return palette["levels"][0]
    if count <= 3:
        return palette["levels"][1]
    if count <= 6:
        return palette["levels"][2]
    return palette["levels"][3]


def build_frames(weeks):
    """Caminho serpenteante coluna a coluna (vai e volta) por todo o quadro.
    Retorna (positions, eaten_per_frame): positions é a lista de (col, row,
    count) na ordem percorrida; eaten_per_frame[i] = mordidas acumuladas
    ao chegar no passo i."""
    cols = len(weeks)
    positions = []
    for c in range(cols):
        rows = range(7) if c % 2 == 0 else range(6, -1, -1)
        for r in rows:
            positions.append((c, r, weeks[c][r]["count"]))
    eaten = []
    total = 0
    for _, _, count in positions:
        if count > 0:
            total += 1
        eaten.append(total)
    return positions, eaten


def fmt(n):
    """Número curto p/ coordenadas (inteiro quando possível)."""
    return str(int(n)) if float(n) == int(n) else f"{n:.1f}"


def key_times(n):
    """n keyTimes uniformes de 0 a 1 (6 casas decimais)."""
    if n <= 1:
        return "0"
    return ";".join(f"{i / (n - 1):.6f}" for i in range(n))


def render_svg(weeks, user, variant):
    palette = PALETTES[variant]
    cols = len(weeks)
    positions, eaten = build_frames(weeks)
    n = len(positions)
    total_eaten = eaten[-1] if eaten else 0
    if total_eaten == 0:
        die("zero dias com contribuição — não há nada para a cobra comer.")
    duration = n * STEP_SECONDS

    grid_w = cols * (CELL + GAP) - GAP
    grid_h = 7 * (CELL + GAP) - GAP
    width = PAD * 2 + grid_w
    height = PAD + grid_h + 8 + 18 + PAD

    def cx(c):
        return PAD + c * (CELL + GAP) + CELL / 2
    def cy(r):
        return PAD + r * (CELL + GAP) + CELL / 2

    # índice do quadro em que cada célula é comida (primeira visita)
    eat_frame = {}
    for i, (c, r, count) in enumerate(positions):
        if count > 0 and (c, r) not in eat_frame:
            eat_frame[(c, r)] = i

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Cobra evolutiva comendo as contribuições de {user} no GitHub">'
    )
    parts.append(f"<title>Cobra evolutiva — contribuições de {user}</title>")
    parts.append("<defs><filter id=\"glow\" x=\"-40%\" y=\"-40%\" width=\"180%\" height=\"180%\">"
                 "<feGaussianBlur stdDeviation=\"1.6\" result=\"blur\"/>"
                 "<feMerge><feMergeNode in=\"blur\"/>"
                 "<feMergeNode in=\"SourceGraphic\"/></feMerge></filter></defs>")
    parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" rx="8" fill="{palette["bg"]}"/>')

    # ---- quadradinhos do quadro (somem / apagam quando comidos) ----
    for c in range(cols):
        for r in range(7):
            count = weeks[c][r]["count"]
            color = level_color(count, palette)
            x = PAD + c * (CELL + GAP)
            y = PAD + r * (CELL + GAP)
            rect = (f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" '
                    f'fill="{color}">')
            if (c, r) in eat_frame:
                k = eat_frame[(c, r)] / (n - 1)
                if k <= 0:
                    k = 0.001
                rect += (f'<animate attributeName="fill" dur="{duration:.1f}s" '
                         f'repeatCount="indefinite" calcMode="discrete" '
                         f'values="{color};{palette["empty"]}" '
                         f'keyTimes="0;{k:.6f}"/>')
            parts.append(rect + "</rect>")

    # ---- cobra: um path + uma cabeça por estágio, visíveis só na sua janela ----
    kts = key_times(n)
    for s_idx, stage in enumerate(STAGES):
        frames = [i for i in range(n) if stage_for(eaten[i]) == s_idx]
        if not frames:
            continue  # estágio nunca alcançado (ex.: dragão sem 20 mordidas)
        # path do corpo por quadro (degenerado fora da janela do estágio)
        d_values = []
        cx_values = []
        cy_values = []
        op_values = []
        for i in range(n):
            if stage_for(eaten[i]) == s_idx:
                start = max(0, i - BODY_LEN + 1)
                pts = positions[start:i + 1]
                d = "M" + " L".join(f"{fmt(cx(c))} {fmt(cy(r))}" for c, r, _ in pts)
                d_values.append(d)
                cx_values.append(fmt(cx(positions[i][0])))
                cy_values.append(fmt(cy(positions[i][1])))
                op_values.append("1")
            else:
                d_values.append(HIDDEN)
                cx_values.append("-20")
                cy_values.append("-20")
                op_values.append("0")
        color = stage["color"]
        w = stage["width"]
        head_r = w / 2 + 1
        parts.append(
            f'<path d="{HIDDEN}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0" filter="url(#glow)">'
            f'<animate attributeName="d" dur="{duration:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(d_values)}" keyTimes="{kts}"/>'
            f'<animate attributeName="opacity" dur="{duration:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(op_values)}" keyTimes="{kts}"/>'
            f"</path>"
        )
        # cabeça: círculo + olhos; dragão ganha asas
        head = [f'<g opacity="0">']
        head.append(
            f'<animate attributeName="opacity" dur="{duration:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(op_values)}" keyTimes="{kts}"/>')
        if s_idx == 4:  # asas do dragão
            for tr in ("translate(-6,-7) rotate(-30)", "translate(-6,7) rotate(30)"):
                head.append(
                    f'<ellipse rx="7" ry="3.5" fill="#c2410c" transform="{tr}">'
                    f'<animate attributeName="cx" dur="{duration:.1f}s" repeatCount="indefinite" '
                    f'calcMode="discrete" values="{";".join(cx_values)}" keyTimes="{kts}"/>'
                    f'<animate attributeName="cy" dur="{duration:.1f}s" repeatCount="indefinite" '
                    f'calcMode="discrete" values="{";".join(cy_values)}" keyTimes="{kts}"/>'
                    f"</ellipse>")
        head.append(
            f'<circle r="{head_r}" fill="{color}" stroke="#052e16" stroke-width="0.5">'
            f'<animate attributeName="cx" dur="{duration:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(cx_values)}" keyTimes="{kts}"/>'
            f'<animate attributeName="cy" dur="{duration:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(cy_values)}" keyTimes="{kts}"/>'
            f"</circle>")
        for dx, dy in ((2.5, -2.5), (2.5, 2.5)):  # olhos (lado da frente)
            head.append(
                f'<circle r="1.6" fill="#052e16" transform="translate({dx},{dy})">'
                f'<animate attributeName="cx" dur="{duration:.1f}s" repeatCount="indefinite" '
                f'calcMode="discrete" values="{";".join(cx_values)}" keyTimes="{kts}"/>'
                f'<animate attributeName="cy" dur="{duration:.1f}s" repeatCount="indefinite" '
                f'calcMode="discrete" values="{";".join(cy_values)}" keyTimes="{kts}"/>'
                f"</circle>")
        head.append("</g>")
        parts.append("".join(head))

    # ---- legenda fixa + indicador do estágio atual (canto inferior) ----
    cap_y = height - 8
    parts.append(
        f'<text x="{PAD}" y="{cap_y}" font-family="monospace" font-size="9" '
        f'fill="{palette["caption"]}">a cada 5 mordidas, uma nova forma</text>')
    for s_idx, stage in enumerate(STAGES):
        frames = [i for i in range(n) if stage_for(eaten[i]) == s_idx]
        if not frames:
            continue
        op_values = ["1" if stage_for(eaten[i]) == s_idx else "0" for i in range(n)]
        label = f"{stage['name']} · {stage['min']}+"
        parts.append(
            f'<text x="{width - PAD}" y="{cap_y}" text-anchor="end" font-family="monospace" '
            f'font-size="9" font-weight="bold" fill="{stage["color"]}" opacity="0">{label}'
            f'<animate attributeName="opacity" dur="{duration:.1f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(op_values)}" keyTimes="{kts}"/>'
            f"</text>")

    parts.append("</svg>")
    svg = "\n".join(parts)

    max_stage = stage_for(total_eaten)
    print(f"variante {variant}: {cols} semanas, {total_eaten} dias com contribuição, "
          f"{n} passos, {duration:.1f}s por volta, estágio máximo: "
          f"{STAGES[max_stage]['name']}.")
    if total_eaten < 20:
        print(f"AVISO: só {total_eaten} mordidas — o DRAGÃO (20+) não aparece "
              f"neste quadro. Contribua em mais dias para invocá-lo.")
    return svg


# ---------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera o SVG da cobrinha evolutiva.")
    ap.add_argument("--user", default="Sampaio12")
    ap.add_argument("--variant", choices=["light", "dark"], default="dark")
    ap.add_argument("--output", required=True)
    ap.add_argument("--from-json", help="JSON local com semanas (modo teste, sem rede)")
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    args = ap.parse_args(argv)

    if args.from_json:
        weeks = load_weeks_from_json(args.from_json)
    else:
        weeks = fetch_weeks(args.user, args.token)
    weeks = normalize_weeks(weeks)
    if not weeks:
        die("nenhuma semana com contribuição encontrada.")
    svg = render_svg(weeks, args.user, args.variant)

    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"SVG escrito em {args.output} ({len(svg)} bytes).")
    return 0


if __name__ == "__main__":
    main()
