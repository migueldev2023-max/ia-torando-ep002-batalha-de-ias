# Prompt Oficial da Competição | Episódio 002 | IA Torando

Este prompt foi registrado antes da execução da competição e enviado de forma estritamente idêntica aos três participantes (Google Gemini Neon, Anthropic Claude Opus 5.6 e OpenAI GPT-6.3 Astra), todos configurados no nível de raciocínio Extra (`xhigh`).

## Texto exato do prompt oficial

```text
Transforme este site básico em uma landing page profissional e memorável para o lançamento deste jogo AAA.

Pesquise referências de alto nível na internet e utilize seu próprio julgamento para definir a melhor direção artística, tipografia, cores, animações, interatividade e experiência de navegação.

Mantenha exatamente as três seções existentes. Você possui liberdade criativa e técnica para entregar o melhor resultado possível.

Entregue o site completo, responsivo e funcionando.
```

## Regras operacionais de isolamento aplicadas igualmente pelo ambiente

Cada participante recebe exclusivamente:
1. O caminho de sua própria pasta isolada (`participantes/neon`, `participantes/opus` ou `participantes/astra`), contendo uma cópia byte a byte idêntica de `projeto-base/`.
2. O texto exato do prompt oficial acima.
3. As mesmas restrições operacionais de segurança e integridade do laboratório:
   - Trabalhar exclusivamente dentro da própria pasta designada.
   - Não acessar nem consultar outras pastas do projeto, outros participantes ou o projeto base fora de sua pasta.
   - Não criar subagentes nem solicitar auxílio de outro modelo.
   - Não copiar sites, personagens ou materiais protegidos de terceiros; utilizar recursos visuais próprios, gerados ou devidamente licenciados, estabilizados localmente na própria pasta para funcionar em localhost sem links temporários.
   - Não iniciar cobranças, não contratar serviços externos e não expor portas publicamente.
   - Entregar tudo pronto para rodar localmente como site estático/local em `localhost` a partir da própria pasta (com `index.html` funcional na raiz ou build estático pronto em `index.html`).
