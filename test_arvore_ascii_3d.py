"""Teste básico: a projeção gera uma grade do tamanho pedido e com árvore nela."""
import re

from arvore_ascii_3d import build_points, render


def test_grade_tem_tamanho_e_conteudo():
    points, kinds = build_points()
    lines = render(points, kinds, angle=0.4, cols=80, rows=30)
    assert len(lines) == 30
    texto = re.sub(r"\033\[[0-9;]*m", "", "\n".join(lines))
    # tem caractere de árvore desenhado, não é só espaço
    assert sum(ch != " " for ch in texto) > 200
    # a estrela aparece na parte de cima
    topo = re.sub(r"\033\[[0-9;]*m", "", "\n".join(lines[:6]))
    assert "@" in topo or "%" in topo
