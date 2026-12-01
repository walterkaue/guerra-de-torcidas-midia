"""Linhas de pistas do Time do Dia para o cartão "tdd", com a mesma regra do jogo (src/jogo/timeDoDia.ts).
Uso: python3 gravacao/cartoes/tdd.py <secreto> <chute1> [<chute2> ...]   (ids de dados/clubes-do-dia.csv do jogo)
Imprime o JSON da lista "linhas" para colar no cartoes.json. O secreto vem da tabela dia_sorteio (conector do
Supabase, só leitura) e só se usa depois da 0h do dia seguinte (o card mostra o time de ontem).
"""
import csv, json, os, sys

JOGO = os.environ.get('JOGO', '/home/claude/jogo')
C = {r['id']: r for r in csv.DictReader(open(f'{JOGO}/dados/clubes-do-dia.csv'))}
REGIAO = {}
for r in C.values():
    REGIAO[r['uf']] = r['regiao']
DIV = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
HEX = {'branco': '#ffffff', 'preto': '#111111', 'vermelho': '#d32f2f', 'verde': '#1b8a3a', 'amarelo': '#f2c500',
       'azul': '#1f4fbf', 'grená': '#7a1530', 'celeste': '#6cb4e4', 'laranja': '#f07c1e', 'vinho': '#6d1a2c',
       'cinza': '#8a8a8a', 'marrom': '#6b3f1d', 'rosa': '#e0609a', 'roxo': '#5b2a86', 'dourado': '#c9a227'}


def num(ch, se, perto):
    if ch == se:
        return 'v', str(ch)
    seta = '↑' if se > ch else '↓'
    return ('a' if abs(ch - se) <= perto else 'c'), f'{ch}{seta}'


def linha(chute, secreto):
    a, b = C[chute], C[secreto]
    est = 'v' if a['uf'] == b['uf'] else ('a' if a['regiao'] == b['regiao'] else 'c')
    fc, ft = num(int(a['fundacao']), int(b['fundacao']), 10)
    tc, tt = num(int(a['titulos_brasileirao']), int(b['titulos_brasileirao']), 2)
    d = abs(DIV[a['divisao_2026']] - DIV[b['divisao_2026']])
    dc = 'v' if d == 0 else 'a' if d == 1 else 'c'
    iguais = len({a['cor1'], a['cor2']} & {b['cor1'], b['cor2']})
    cc = 'v' if iguais >= 2 else 'a' if iguais == 1 else 'c'
    bola = lambda c: f'<span style="display:inline-block;width:34px;height:34px;border-radius:50%;background:{HEX.get(c, "#999")};border:3px solid #0a130e;margin:0 3px"></span>'
    cap = 'v' if a['capital'] == b['capital'] else 'c'
    return {'clube': a['nome'], 'celulas': [[a['uf'], est], [ft, fc], [tt, tc], [a['divisao_2026'], dc],
                                           [bola(a['cor1']) + bola(a['cor2']), cc], [a['capital'].capitalize(), cap]]}


if __name__ == '__main__':
    sec, *chutes = sys.argv[1:]
    print(json.dumps([linha(c, sec) for c in chutes], ensure_ascii=False, indent=1))
