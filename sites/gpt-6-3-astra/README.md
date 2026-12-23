# Véspera Oca

RPG de ação e aventura em fantasia sombria. Jogo, estúdio e informações são fictícios.

## O jogo

No reino de Orvalma a noite dura sete anos, desde que o rei Aldemar trocou o amanhecer pela vida da filha. Ilca, uma sineira que perdeu a própria sombra e ouve as últimas palavras dos mortos, busca os três sinos que selaram o céu.

- Estúdio: Lanterna Torta
- Lançamento: 3º trimestre de 2028
- Plataformas: PC, PlayStation 5, Xbox Series X|S
- Classificação: 16 anos
- Edições: Padrão e Colecionador

## As três seções

1. `#apresentacao`: título, tagline, sinopse, aviso de lançamento e botões para o universo e a lista de desejos.
2. `#universo`: o reino e quatro características (mundo, combate, escolhas e narrativa, trilha e progressão).
3. `#lista-de-desejos`: informações de lançamento e formulário de inscrição fictícia, com confirmação local e sem envio de dados.

## Objetivo comercial

Gerar interesse pelo lançamento e captar inscrições (fictícias) na lista de desejos.

## Site estático

Sirva a raiz desta pasta por HTTP local. A entrada é `index.html`, com `styles.css`, `site.js` e a pasta `assets/`. Não há etapa de compilação, dependências de execução externas, cookies ou cadastro real. O formulário exige JavaScript. A confirmação desaparece ao recarregar a página.

As setas da apresentação trocam a paisagem. Também é possível deslizar a tela ou usar as setas do teclado com um dos controles em foco. O som ambiente é opcional. O botão do sino alterna entre Vigília, Brasa e Murmúrio. A síntese usa a Web Audio API. A preferência do sistema por movimento reduzido desliga as animações.

## Arte e tipografia

Os cenários, Ilca, o sino, a textura tipográfica e os símbolos foram desenhados para Véspera Oca. A composição usa camadas de relevo, ruído procedural, silhuetas e luzes. O arquivo `arte/gerar.py` preserva as matrizes das imagens WebP. Para recriar uma imagem à parte, use por exemplo `python arte/gerar.py scene0`. O script grava em `arte/renders/` e aceita também `scene1`, `scene2`, `sino`, `ocaso` e `folha`. A geração original usou Python 3.12, NumPy, OpenCV e Pillow. Esses pacotes são opcionais para a arte e dispensáveis para o site.

[Cinzel](https://fonts.google.com/specimen/Cinzel), [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) e [Manrope](https://fonts.google.com/specimen/Manrope) estão em WOFF2 com as respectivas licenças SIL Open Font License em `assets/fonts/`.

## Referências de navegação

Pesquisei a apresentação das mecânicas em [Elden Ring](https://en.bandainamcoent.eu/elden-ring/elden-ring), a passagem da premissa à exploração em [Hollow Knight Silksong](https://hollowknightsilksong.com/) e o destaque para a lista de desejos em [Clair Obscur Expedition 33](https://www.expedition33.com/). Os links servem para consulta. A página não carrega arquivos dessas referências.

