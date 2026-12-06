#!/usr/bin/env python3
"""Gerador da animação de xadrez automático do README de perfil (Sampaio12).

Substitui a cobrinha de contribuições no README: em vez de uma cobra comendo
quadradinhos, o perfil mostra uma partida COMPLETA de xadrez, jogada por duas
IAs (minimax com poda alfa-beta, depth 3), do lance inicial até o xeque-mate
(ou empate), como um SVG animado (SMIL) que funciona como imagem no README.

Reutiliza o motor testado do projeto chess-auto-battle (chess.py + ai.py,
copiados para este mesmo diretório — nada de reescrever regras).

O que o SVG mostra:
  - tabuleiro visto de cima, com coordenadas a-h / 1-8 e casas de madeira;
  - peças em glifos ♔♕♖♗♘♙ bem identificáveis (brancas com contorno preto,
    pretas sólidas com contorno claro) + legenda no rodapé;
  - destaque amarelo no último lance e destaque vermelho no rei em xeque;
  - legenda do lance atual ("12. Nf3") e resumo das capturas;
  - no fim, a posição final fica parada por alguns quadros com o banner do
    resultado ("Xeque-mate — Brancas vencem em N lances" ou "Empate ...").

Cada rodada do workflow joga uma partida DIFERENTE: a seed vem da data +
faixa de 6h (UTC), então a animação muda a cada 6 horas.

Uso no GitHub Actions (workflow github-chess-workflow.yml):
    python3 .github/scripts/generate_chess_profile.py \\
        --variant dark --output dist/github-chess-profile-dark.svg

Uso local (seed fixa, para testar):
    python3 generate_chess_profile.py --seed 42 --variant dark \\
        --output /tmp/chess-dark.svg

Regras de falha (nunca gerar animação falsa):
  - se a partida não terminar dentro de --max-plies lances: erro, saída != 0.
  - se o motor levantar qualquer exceção: erro, saída != 0.
  - o SVG final é validado internamente: nº de quadros == nº de lances + 1
    (posição inicial) + quadros de espera, e a posição final do SVG é
    comparada com o tabuleiro do motor.

Só stdlib. Nada de dependências.
"""

import argparse
import datetime
import os
import random
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai import best_move  # noqa: E402
from chess import BLACK, Game, WHITE  # noqa: E402

# ------------------------------------------------------------------- layout
SQ = 52                    # lado de cada casa do tabuleiro
MARGIN_X = 30              # margem lateral (rótulos de fileira)
TITLE_Y = 26               # altura da barra de título
BOARD_Y = 40               # topo do tabuleiro
BOARD_PX = 8 * SQ          # 416
CAP_Y = BOARD_Y + BOARD_PX + 30   # linha da legenda do lance
LEGEND_Y = CAP_Y + 24      # linha da legenda das peças
WIDTH = MARGIN_X * 2 + BOARD_PX
HEIGHT = LEGEND_Y + 14

HOLD_FRAMES = 12           # quadros finais parados com o banner de resultado
TARGET_SECONDS = 45.0      # duração alvo da animação completa
MIN_STEP = 0.12            # passo mínimo por lance (não acelerar demais)
MAX_STEP = 0.6             # passo máximo por lance (não arrastar demais)

GLYPHS = {'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
          'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'}
NAMES = {'K': 'Rei', 'Q': 'Dama', 'R': 'Torre', 'B': 'Bispo',
         'N': 'Cavalo', 'P': 'Peão'}

PALETTES = {
    "dark": {
        "bg": "#0d1117", "light_sq": "#f0d9b5", "dark_sq": "#b58863",
        "text": "#c9d1d9", "muted": "#7d8590", "accent": "#3fb950",
        "title": "#e6edf3", "banner_bg": "#161b22", "banner_text": "#f0d9b5",
    },
    "light": {
        "bg": "#ffffff", "light_sq": "#f0d9b5", "dark_sq": "#b58863",
        "text": "#24292f", "muted": "#57606a", "accent": "#1a7f37",
        "title": "#24292f", "banner_bg": "#f6f8fa", "banner_text": "#24292f",
    },
}


def die(msg):
    print(f"ERRO: {msg}", file=sys.stderr)
    raise SystemExit(1)


def seed_for_now(now=None):
    """Seed por data + faixa de 6h (UTC): um jogo diferente a cada rodada."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    slot = now.hour // 6
    return int(now.strftime("%Y%m%d")) * 4 + slot


# --------------------------------------------------------------------- jogo
def play_game_frames(depth=2, seed=None, max_plies=400):
    """Joga IA vs IA até o fim. Retorna (frames, game).

    frames[0] é a posição inicial; frames[i] (i>=1) é a posição após o
    lance i. Cada frame: {"board", "san", "move", "check_king"} onde "move"
    é a tupla (fr, fc, tr, tc, promo) e "check_king" é (r, c) do rei em
    xeque (lado a mover) ou None.
    """
    rng = random.Random(seed) if seed is not None else random
    game = Game()
    frames = [{"board": [row[:] for row in game.board], "san": None,
               "move": None, "check_king": None}]
    while not game.is_game_over():
        if len(game.move_history) >= max_plies:
            die(f"partida não terminou em {max_plies} lances — "
                "não vou gerar uma animação sem resultado.")
        move = best_move(game, depth=depth, rng=rng)
        if move is None:
            die("IA não devolveu lance com a partida em andamento.")
        san = game.make_move(move)
        king = None
        if game.is_in_check(game.turn):
            king = game.find_king(game.turn)
        frames.append({"board": [row[:] for row in game.board], "san": san,
                       "move": move, "check_king": king})
    return frames, game


def result_text(game):
    """Texto do resultado, em português, a partir do estado do motor."""
    state, winner = game.status()
    n_plies = len(game.move_history)
    fullmoves = (n_plies + 1) // 2
    if state == "checkmate":
        side = "Brancas" if winner == WHITE else "Pretas"
        return f"Xeque-mate! {side} vencem em {fullmoves} lances"
    reasons = {
        "stalemate": "Empate por afogamento",
        "draw_50": "Empate — 50 lances sem captura nem peão",
        "draw_repetition": "Empate por repetição de posição",
        "draw_material": "Empate — material insuficiente",
    }
    return reasons.get(state, f"Empate ({state})")


def captured_strings(board):
    """(perdidas_pelas_brancas, perdidas_pelas_pretas) como glifos."""
    start = {'P': 8, 'N': 2, 'B': 2, 'R': 2, 'Q': 1}
    counts = {'w': dict(start), 'b': dict(start)}
    for row in board:
        for p in row:
            if p and p.upper() != 'K':
                counts['w' if p.isupper() else 'b'][p.upper()] -= 1
    white_lost = "".join(GLYPHS[k] * n for k, n in counts['w'].items() if n > 0)
    black_lost = "".join(GLYPHS[k.lower()] * n for k, n in counts['b'].items() if n > 0)
    return white_lost, black_lost


# --------------------------------------------------------------- tokens
def _manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def build_tokens(frames):
    """Um token persistente por peça, com x/y/opacidade por quadro.

    O token de uma peça acompanha a peça quando ela se move; some quando é
    capturada; nasce quando há promoção. A associação usa: mesma letra na
    mesma casa (preferência), senão a peça da mesma letra cuja casa anterior
    ficou vazia e está mais perto — isso resolve roque, en passant e
    promoções sem trocar as peças.
    Retorna lista de tokens: {"char", "xs", "ys", "ops"} (um valor por quadro).
    """
    n = len(frames)
    tokens = []          # cada um: {"char", "square", "xs", "ys", "ops"}
    board0 = frames[0]["board"]
    for r in range(8):
        for c in range(8):
            p = board0[r][c]
            if p:
                tokens.append({"char": p, "square": (r, c),
                               "xs": [c], "ys": [r], "ops": [1]})
    for f in range(1, n):
        board = frames[f]["board"]
        occupied = {(r, c): board[r][c]
                    for r in range(8) for c in range(8) if board[r][c]}
        used = set()
        for (r, c), p in sorted(occupied.items()):
            # 1) token da mesma peça parado na mesma casa
            same = [t for t in tokens if t["char"] == p
                    and t["square"] == (r, c) and id(t) not in used]
            if same:
                tok = same[0]
            else:
                # 2) mesma peça cuja casa anterior ficou vazia, a mais perto
                cands = [t for t in tokens if t["char"] == p
                         and t["square"] is not None
                         and t["square"] not in occupied
                         and id(t) not in used]
                if cands:
                    idx_of = {id(t): i for i, t in enumerate(tokens)}
                    tok = min(cands, key=lambda t: (_manhattan(t["square"], (r, c)),
                                                    idx_of[id(t)]))
                else:
                    tok = None
            if tok is None:  # peça nova (promoção)
                tok = {"char": p, "square": (r, c),
                       "xs": [c] * f, "ys": [r] * f, "ops": [0] * f}
                tokens.append(tok)
            used.add(id(tok))
            tok["square"] = (r, c)
            tok["xs"].append(c)
            tok["ys"].append(r)
            tok["ops"].append(1)
        for tok in tokens:
            if id(tok) not in used:
                # capturada (ou ainda não nascida): some, fica na última casa
                last_r, last_c = tok["square"] if tok["square"] else (0, 0)
                tok["xs"].append(last_c)
                tok["ys"].append(last_r)
                tok["ops"].append(0)
                if tok["ops"][-2] == 1:
                    tok["square"] = None  # foi capturada neste quadro
    for tok in tokens:
        assert len(tok["xs"]) == len(tok["ys"]) == len(tok["ops"]) == n, \
            f"token {tok['char']} com {len(tok['xs'])} valores para {n} quadros"
    return tokens


# -------------------------------------------------------------------- svg
def fmt(n):
    return str(int(n)) if float(n) == int(n) else f"{n:.1f}"


def key_times(n):
    if n <= 1:
        return "0"
    return ";".join(f"{i / (n - 1):.6f}" for i in range(n))


def sq_x(c):
    return MARGIN_X + c * SQ + SQ / 2


def sq_y(r):
    return BOARD_Y + r * SQ + SQ / 2


def render_svg(frames, tokens, game, variant, seed, target_seconds=TARGET_SECONDS):
    palette = PALETTES[variant]
    n_plies = len(game.move_history)
    # quadros = posição inicial + um por lance + espera no fim
    n = len(frames) + HOLD_FRAMES
    step = min(MAX_STEP, max(MIN_STEP, target_seconds / n))
    duration = n * step
    result = result_text(game)
    kts = key_times(n)
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y")

    def ext(values, fill_last):
        """Estende uma lista por quadro com o último valor (quadros de espera)."""
        return values + [fill_last] * HOLD_FRAMES

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
        f'aria-label="Partida de xadrez automática: duas IAs jogando até o fim">')
    parts.append(f"<title>Chess Auto Battle — AI vs AI ({today})</title>")
    parts.append(f'<rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="10" fill="{palette["bg"]}"/>')

    # ---- título ----
    parts.append(
        f'<text x="{MARGIN_X}" y="24" font-family="DejaVu Sans, Arial, sans-serif" '
        f'font-size="15" font-weight="bold" fill="{palette["title"]}">'
        f'♟ Chess Auto Battle — duas IAs jogando · {escape(today)}</text>')

    # ---- tabuleiro + coordenadas ----
    for r in range(8):
        for c in range(8):
            color = palette["light_sq"] if (r + c) % 2 == 0 else palette["dark_sq"]
            parts.append(
                f'<rect x="{MARGIN_X + c * SQ}" y="{BOARD_Y + r * SQ}" width="{SQ}" '
                f'height="{SQ}" fill="{color}"/>')
    for c in range(8):
        parts.append(
            f'<text x="{sq_x(c)}" y="{BOARD_Y + BOARD_PX + 15}" text-anchor="middle" '
            f'font-family="DejaVu Sans, Arial, sans-serif" font-size="11" '
            f'fill="{palette["muted"]}">{chr(ord("a") + c)}</text>')
    for r in range(8):
        parts.append(
            f'<text x="{MARGIN_X - 10}" y="{sq_y(r) + 4}" text-anchor="middle" '
            f'font-family="DejaVu Sans, Arial, sans-serif" font-size="11" '
            f'fill="{palette["muted"]}">{8 - r}</text>')

    # ---- destaque do último lance (amarelo) e do rei em xeque (vermelho) ----
    for name, color, op in (("from", "#f6e05e", "0.45"), ("to", "#f6e05e", "0.45")):
        xs, ys, ops = [], [], []
        for f, fr in enumerate(frames):
            if fr["move"] is None:
                xs.append(-100); ys.append(-100); ops.append("0")
            else:
                fr_, fc_, tr_, tc_, _ = fr["move"]
                r, c = (fr_, fc_) if name == "from" else (tr_, tc_)
                xs.append(MARGIN_X + c * SQ); ys.append(BOARD_Y + r * SQ); ops.append(op)
        xs = ext(xs, xs[-1]); ys = ext(ys, ys[-1]); ops = ext(ops, ops[-1])
        parts.append(
            f'<rect x="-100" y="-100" width="{SQ}" height="{SQ}" fill="{color}" opacity="0">'
            f'<animate attributeName="x" dur="{duration:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(fmt(v) for v in xs)}" keyTimes="{kts}"/>'
            f'<animate attributeName="y" dur="{duration:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(fmt(v) for v in ys)}" keyTimes="{kts}"/>'
            f'<animate attributeName="opacity" dur="{duration:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(ops)}" keyTimes="{kts}"/>'
            f"</rect>")
    xs, ys, ops = [], [], []
    for fr in frames:
        king = fr["check_king"]
        if king is None:
            xs.append(-100); ys.append(-100); ops.append("0")
        else:
            xs.append(MARGIN_X + king[1] * SQ)
            ys.append(BOARD_Y + king[0] * SQ)
            ops.append("0.55")
    xs = ext(xs, xs[-1]); ys = ext(ys, ys[-1]); ops = ext(ops, ops[-1])
    parts.append(
        f'<rect x="-100" y="-100" width="{SQ}" height="{SQ}" fill="#e53e3e" opacity="0">'
        f'<animate attributeName="x" dur="{duration:.2f}s" repeatCount="indefinite" '
        f'calcMode="discrete" values="{";".join(fmt(v) for v in xs)}" keyTimes="{kts}"/>'
        f'<animate attributeName="y" dur="{duration:.2f}s" repeatCount="indefinite" '
        f'calcMode="discrete" values="{";".join(fmt(v) for v in ys)}" keyTimes="{kts}"/>'
        f'<animate attributeName="opacity" dur="{duration:.2f}s" repeatCount="indefinite" '
        f'calcMode="discrete" values="{";".join(ops)}" keyTimes="{kts}"/>'
        f"</rect>")

    # ---- peças (tokens persistentes) ----
    for tok in tokens:
        ch = tok["char"]
        glyph = GLYPHS[ch]
        if ch.isupper():
            fill, stroke, sw = "#f8f8f8", "#111111", "1.5"
        else:
            fill, stroke, sw = "#161616", "#8a8a8a", "1.2"
        xs = ext([sq_x(c) for c in tok["xs"]], sq_x(tok["xs"][-1]))
        ys = ext([sq_y(r) + 14 for r in tok["ys"]], sq_y(tok["ys"][-1]) + 14)
        ops = ext([str(o) for o in tok["ops"]], str(tok["ops"][-1]))
        parts.append(
            f'<text x="{fmt(xs[0])}" y="{fmt(ys[0])}" text-anchor="middle" '
            f'font-family="DejaVu Sans, Arial, sans-serif" font-size="38" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'opacity="{ops[0]}">{glyph}'
            f'<animate attributeName="x" dur="{duration:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(fmt(v) for v in xs)}" keyTimes="{kts}"/>'
            f'<animate attributeName="y" dur="{duration:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(fmt(v) for v in ys)}" keyTimes="{kts}"/>'
            f'<animate attributeName="opacity" dur="{duration:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{";".join(ops)}" keyTimes="{kts}"/>'
            f"</text>")

    # ---- legenda do lance atual (tira deslizante) ----
    captions = ["♟ Brancas jogam — partida automática"]
    for i, fr in enumerate(frames[1:], start=1):
        fullmove = (i + 1) // 2
        prefix = f"{fullmove}." if i % 2 == 1 else f"{fullmove}..."
        white_lost, black_lost = captured_strings(fr["board"])
        cap = ""
        if white_lost or black_lost:
            cap = f"  ·  capturadas ♔{white_lost} ♚{black_lost}"
        captions.append(f"{prefix} {fr['san']}{cap}")
    captions += [result] * HOLD_FRAMES
    assert len(captions) == n, f"{len(captions)} legendas para {n} quadros"
    clip_id = f"capclip-{variant}"
    parts.append(
        f'<defs><clipPath id="{clip_id}">'
        f'<rect x="{MARGIN_X}" y="{CAP_Y - 14}" width="{BOARD_PX}" height="18"/>'
        f"</clipPath></defs>")
    strip = "".join(
        f'<text x="{i * BOARD_PX}" y="{CAP_Y}" font-family="DejaVu Sans, Arial, sans-serif" '
        f'font-size="13" fill="{palette["text"]}">{escape(txt)}</text>'
        for i, txt in enumerate(captions))
    shifts = ";".join(f"{-i * BOARD_PX} 0" for i in range(n))
    parts.append(
        f'<g clip-path="url(#{clip_id})" transform="translate(0,0)">{strip}'
        f'<animateTransform attributeName="transform" type="translate" '
        f'dur="{duration:.2f}s" repeatCount="indefinite" calcMode="discrete" '
        f'values="{shifts}" keyTimes="{kts}"/></g>')

    # ---- legenda das peças ----
    legend = "   ".join(f"{GLYPHS[k]} {NAMES[k]}" for k in "KQRBNP")
    parts.append(
        f'<text x="{MARGIN_X}" y="{LEGEND_Y}" font-family="DejaVu Sans, Arial, sans-serif" '
        f'font-size="12" fill="{palette["muted"]}">{legend}   ·   visto de cima</text>')

    # ---- banner do resultado (só nos quadros finais) ----
    banner_ops = ["0"] * (n - HOLD_FRAMES) + ["1"] * HOLD_FRAMES
    bw, bh = 380, 34
    bx, by = (WIDTH - bw) / 2, BOARD_Y + BOARD_PX / 2 - bh / 2
    parts.append(
        f'<g opacity="0">'
        f'<animate attributeName="opacity" dur="{duration:.2f}s" repeatCount="indefinite" '
        f'calcMode="discrete" values="{";".join(banner_ops)}" keyTimes="{kts}"/>'
        f'<rect x="{fmt(bx)}" y="{fmt(by)}" width="{bw}" height="{bh}" rx="8" '
        f'fill="{palette["banner_bg"]}" stroke="{palette["accent"]}" stroke-width="1.5" opacity="0.94"/>'
        f'<text x="{WIDTH / 2}" y="{fmt(by + 22)}" text-anchor="middle" '
        f'font-family="DejaVu Sans, Arial, sans-serif" font-size="14" font-weight="bold" '
        f'fill="{palette["banner_text"]}">{escape(result)}</text>'
        f"</g>")

    parts.append("</svg>")
    svg = "\n".join(parts)
    print(f"variante {variant}: {n_plies} lances ({n} quadros), "
          f"{duration:.1f}s por volta, resultado: {result}.")
    return svg


# ---------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera o SVG do xadrez automático do perfil.")
    ap.add_argument("--variant", choices=["light", "dark"], default="dark")
    ap.add_argument("--output", required=True)
    ap.add_argument("--depth", type=int, default=3,
                    help="profundidade do minimax (padrão 3)")
    ap.add_argument("--seed", type=int, default=None,
                    help="seed do jogo (padrão: data + faixa de 6h UTC)")
    ap.add_argument("--max-plies", type=int, default=400)
    ap.add_argument("--target-seconds", type=float, default=TARGET_SECONDS)
    args = ap.parse_args(argv)

    seed = args.seed if args.seed is not None else seed_for_now()
    print(f"jogando partida IA vs IA (depth {args.depth}, seed {seed})...")
    frames, game = play_game_frames(depth=args.depth, seed=seed,
                                    max_plies=args.max_plies)
    tokens = build_tokens(frames)

    # validação interna: a posição final reconstruída dos tokens == motor
    final_board = frames[-1]["board"]
    recon = [["" for _ in range(8)] for _ in range(8)]
    for tok in tokens:
        if tok["ops"][-1] == 1:
            r, c = tok["ys"][-1], tok["xs"][-1]
            if recon[r][c]:
                die(f"validação interna: dois tokens na casa {(r, c)}.")
            recon[r][c] = tok["char"]
    if recon != final_board:
        die("validação interna: posição final dos tokens difere do motor.")
    print(f"validação interna OK: {len(tokens)} tokens, "
          f"posição final confere com o motor.")

    svg = render_svg(frames, tokens, game, args.variant, seed,
                     target_seconds=args.target_seconds)
    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"SVG escrito em {args.output} ({len(svg)} bytes).")
    return 0


if __name__ == "__main__":
    main()
