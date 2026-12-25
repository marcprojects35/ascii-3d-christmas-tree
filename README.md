# Árvore de Natal 3D em ASCII

Você já viu uma árvore de Natal girando em 3D feita só de caracteres?
Aqui você roda a sua no terminal, com Python e NumPy.

Não é desenho pronto nem animação gravada: são mais de 12 mil pontos
em 3D projetados numa grade de texto a cada quadro. Você gira a nuvem,
projeta, e o brilho de cada ponto escolhe o caractere. É o mesmo
princípio de um motor 3D, só que a sua tela é o terminal.

## Como você roda

```bash
pip install numpy
python arvore_ascii_3d.py
```

A árvore gira até você apertar `Ctrl+C`. Quer um quadro só, pra
conferir ou capturar?

```bash
python arvore_ascii_3d.py --frames 1
```

## Como funciona, em 4 passos

1. **A copa é um cone.** Você sorteia milhares de pontos com altura
   `y` e raio que diminui conforme sobe. Uma ondulação em seno dá o
   volume dos galhos.
2. **A projeção gira e achata.** Você rotaciona os pontos no eixo Y,
   aplica perspectiva simples e converte cada ponto numa célula da
   grade. Um z-buffer manual garante que o ponto da frente vença a
   célula e o de trás suma.
3. **O brilho vira caractere.** Ponto perto e iluminado vira `@` ou
   `%`; ponto longe e escuro vira `.` ou `:`. É essa rampa que cria a
   sensação de volume sem nenhum pixel de imagem.
4. **Os detalhes são geometria.** A guirlanda é uma espiral dourada
   descendo a copa, enfeites e luzinhas moram na superfície do cone e
   a estrela são dois planos cruzados, pra aparecer de todo ângulo.

## Decisões e trade-offs

- **NumPy vetorizado, sem loop por ponto.** Projetar 12 mil pontos em
  Python puro travaria a animação; com arrays, cada quadro é meia
  dúzia de operações vetoriais.
- **Cor ANSI 256, sem biblioteca gráfica.** Você ganha cor no terminal
  sem depender de janela, fonte ou driver. O preço é depender de um
  terminal que entenda ANSI, que hoje é praticamente todos.
- **A célula do terminal não é quadrada.** Ela é cerca de duas vezes
  mais alta que larga, então o eixo Y é compensado na projeção.
  Sem isso, a sua árvore sairia esticada.

## Teste

```bash
python -m pytest test_arvore_ascii_3d.py
```

---

Feito pelo [@marc4code](https://www.instagram.com/marc4code): ferramenta
real, todo dia, com código aberto. Feliz Natal! 🎄
