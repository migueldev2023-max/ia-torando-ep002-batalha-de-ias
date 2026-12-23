# Véspera Oca

RPG de ação e aventura em fantasia sombria. Jogo, estúdio e informações são fictícios.

## Como abrir

Sirva esta pasta com qualquer servidor HTTP estático e abra o `index.html`. Exemplo: `python -m http.server 8080 --bind 127.0.0.1`. Não há build, backend nem requisição externa.

## O jogo

No reino de Orvalma a noite dura sete anos, desde que o rei Aldemar trocou o amanhecer pela vida da filha. Ilca, uma sineira que perdeu a própria sombra e ouve as últimas palavras dos mortos, busca os três sinos que selaram o céu.

- Estúdio: Lanterna Torta
- Lançamento: 3º trimestre de 2028
- Plataformas: PC, PlayStation 5, Xbox Series X|S
- Classificação: 16 anos
- Edições: Padrão e Colecionador

## As três seções

1. `#apresentacao`: título, tagline, botões, previsão e sinopse sobre a cena 3D. O cursor é uma lanterna que reilumina o cenário; o sino toca ao clique.
2. `#universo`: o reino e quatro características, cada uma com uma demonstração (reacender faróis, aparar golpes, decidir o que fazer com um segredo, montar o tema com três sinos).
3. `#lista-de-desejos`: formulário fictício e informações de lançamento. Enviar o formulário faz o sol nascer no site. Nenhum dado é enviado ou guardado.

## Arquivos

- `index.html`, `styles.css`
- `js/cena.js`: cenário em WebGL2 (camadas de luz, normal, albedo e profundidade); sem WebGL ficam as imagens estáticas
- `js/som.js`: sinos e tema sintetizados com Web Audio
- `js/site.js`: navegação e interações
- `assets/cena/`: imagens próprias renderizadas no Blender
- `assets/fontes/`: Grenze Gotisch e Piazzolla (licença SIL OFL, textos incluídos)
- `fonte/`: scripts que geraram a arte e `verifica.mjs`, o teste automático (`node fonte/verifica.mjs`, requer Node 22+ e Chrome)

## Refazer a arte (opcional)

Requer Blender 4.5 com GPU OptiX e Python com numpy, scipy e Pillow. Coloque `GrenzeGotisch.ttf` e `Piazzolla.ttf` (Google Fonts) em `_trabalho/` e rode, na ordem: `cena_sino.py` (`largo`, `alto`), `cenas_universo.py` (`alagados`, `candeal`, `bosque`, `vila`, `sinos`, `lanterna`), `cena_oco.py`, `exr_para_npy.py`, todos com `blender -b -P`, e por fim `python fonte/empacota.py`.

## Objetivo comercial

Gerar interesse pelo lançamento e captar inscrições (fictícias) na lista de desejos.
