# Pacote da Comunidade | Episódio 002 | IA Torando

Este pacote reúne o prompt oficial, o site básico original do jogo fictício **Véspera Oca** e os três sites produzidos de forma isolada, sem intervenção humana, na competição entre **Google Gemini Neon**, **Anthropic Claude Opus 5.6** e **OpenAI GPT-6.3 Astra** (todos configurados no nível Extra / `xhigh` em 23/12/2026).

## O que vem nesta pasta

- `PROMPT-OFICIAL.md`: texto exato do prompt enviado de forma idêntica aos três participantes.
- `projeto-base/`: página HTML e CSS básica inicial (`7,5 KB`, exatamente 3 seções).
- `sites/gemini-neon/`: entrega do Google Gemini Neon (`19 min 28,5 s`, 4.905 linhas).
- `sites/claude-opus-5-6/`: entrega do Anthropic Claude Opus 5.6 (`68 min 47,3 s`, 2.739 linhas incluindo scripts Blender/Python e shader WebGL2).
- `sites/gpt-6-3-astra/`: entrega do OpenAI GPT-6.3 Astra (`19 min 42,3 s`, 1.480 linhas incluindo motor procedural em Python).
- `rodar-local.mjs`: servidor HTTP local em Node.js sem dependências externas para abrir os quatro sites no seu navegador.

## Como testar no seu computador

Requisito: Node.js 18 ou superior.

```bash
node rodar-local.mjs
```

Depois abra no navegador:
- Site básico original: `http://127.0.0.1:4100`
- Google Gemini Neon: `http://127.0.0.1:4101`
- Anthropic Claude Opus 5.6: `http://127.0.0.1:4102`
- OpenAI GPT-6.3 Astra: `http://127.0.0.1:4103`

## Licenças das fontes redistribuídas

Todas as fontes locais incluídas nos três sites são distribuídas sob licença SIL Open Font License 1.1 (OFL), acompanhadas dos respectivos arquivos de texto e avisos de direitos autorais:
- `sites/gemini-neon/assets/fonts/OFL-Cinzel.txt`, `OFL-CinzelDecorative.txt`, `OFL-CormorantGaramond.txt` e `OFL-Inter.txt`
- `sites/claude-opus-5-6/assets/fontes/` (Grenze Gotisch e Piazzolla, arquivos OFL incluídos)
- `sites/gpt-6-3-astra/assets/fonts/` (Cinzel, Cormorant Garamond e Manrope, arquivos OFL incluídos)

## Aviso

**Véspera Oca** e **Estúdio Lanterna Torta** são criações fictícias feitas exclusivamente para este experimento demonstrativo. Os formulários de lista de desejos operam apenas no navegador local e não enviam nem armazenam dados.
