---
version: alpha
name: Agendador de Reels — Design System
description: Design system baseado na análise Apple Design (DESIGN.md) para o aplicativo de agendamento de Reels do Instagram. Cores, tipografia, componentes e layout seguem a política da Apple: fotografia primeiro, UI recedida, cores preto/branco/cinza, Action Blue como única cor de interação, tipografia SF Pro, UI chrome mínimo.
---

# DESIGN.md — Design System do Agendador de Reels

## Cores

### Cores Principais e de Destaque

| Token | Valor | Uso |
|-------|-------|-----|
| `--cor-primary` | `#0066cc` | Action Blue — única cor de interação: links, pill CTAs, focus states |
| `--cor-primary-focus` | `#0071e3` | Focus ring em botões (2px solid outline) |
| `--cor-primary-on-dark` | `#2997ff` | Sky Link Blue — links em superfícies escuras onde Action Blue desapareceria |
| `--cor-on-primary` | `#ffffff` | Texto sobre Action Blue |
| `--cor-on-dark` | `#ffffff` | Texto sobre superfícies escuras |

### Cores de Superfície

| Token | Valor | Uso |
|-------|-------|-----|
| `--cor-canvas` | `#ffffff` | Fundo dominante: conteúdo, utilitários, store tiles, configurador |
| `--cor-canvas-parchment` | `#f5f5f7` | Off-white assinatura Apple: tiles alternados, footer, fundo padrão em seções utilitárias |
| `--cor-surface-pearl` | `#fafafc` | Botão secundário "ghost" — leve cinza claro para distinguir contra parchment |
| `--cor-surface-tile-1` | `#272729` | Tile escuro principal no grid de produtos |
| `--cor-surface-tile-2` | `#2a2a2c` | Micro-claro: tile escuro acima/abaixo do Tile 1 para separação mínima |
| `--cor-surface-tile-3` | `#252527` | Micro-escuro: base do stack e frames de vídeo |
| `--cor-surface-black` | `#000000` | Void verdadeiro: reprodutor de vídeo, overlays fotográficos, global nav |
| `--cor-surface-chip-translucent` | `#d2d2d7` | Chip translúcido sobre fotografia (controles circulares) |

### Texto

| Token | Valor | Uso |
|-------|-------|-----|
| `--cor-ink` / `--cor-body` | `#1d1d1f` | Texto principal: títulos, corpo, texto do botão escuro |
| `--cor-body-on-dark` | `#ffffff` | Todo texto em tiles escuros e nav global |
| `--cor-body-muted` | `#cccccc` | Cópia secundária em telas escuras |
| `--cor-ink-muted-80` | `#333333` | Texto no corpo do botão Pearl — ligeiramente suave |
| `--cor-ink-muted-48` | `#7a7a7a` | Botões desabilitados, legal fine-print |

### Linhas e Bordas

| Token | Valor | Uso |
|-------|-------|-----|
| `--cor-divider-soft` | `#f0f0f0` | "Borda" de botão secundário — funciona como ring shadow |
| `--cor-hairline` | `#e0e0e0` | Linha de 1px em cartões utilitários e chips configurador |

---

## Tipografia

### Família de Fontes

| Contexto | Fonte | Fallback |
|----------|-------|----------|
| Headings | SF Pro Display | system-ui, -apple-system, sans-serif |
| Body / UI | SF Pro Text | system-ui, -apple-system, sans-serif |
| Notas | Aplica `font-variant-numeric: numerator` em links numéricos (preços, especificações) |

### Hierarquia de Tipografia

| Token | Tamanho | Peso | Linha | Letter-spacing | Uso |
|-------|---------|------|-------|----------------|-----|
| hero-display | 56px | 600 | 1.07 | -0.28px | Hero headline; rastreio "Apple tight" |
| display-lg | 40px | 600 | 1.10 | 0 | Título de tile em cada tile de produto |
| display-md | 34px | 600 | 1.47 | -0.374px | Seções (SF Pro Text em proporções de display) |
| lead | 28px | 400 | 1.14 | 0.196px | Subcópias de produto em tiles |
| lead-airy | 24px | 300 | 1.5 | 0 | Parágrafos da página ambiente (peso 300 raro) |
| tagline | 21px | 600 | 1.19 | 0.231px | Sub-título de tile; nome de sub-nav |
| body-strong | 17px | 600 | 1.24 | -0.374px | Ênfase em negrito inline |
| body | 17px | 400 | 1.47 | -0.374px | Parágrafo padrão |
| dense-link | 17px | 400 | 2.41 | 0 | Links de rodapé / lista utilitária da loja |
| caption | 14px | 400 | 1.43 | -0.224px | Legendas secundárias, texto de botão |
| caption-strong | 14px | 600 | 1.29 | -0.224px | Legendas com ênfase |
| button-large | 18px | 300 | 1.0 | 0 | CTAs de hero da loja (peso 300 raro) |
| button-utility | 14px | 400 | 1.29 | -0.224px | Rótulos de botão utilitário/nav |
| fine-print | 12px | 400 | 1.0 | -0.12px | Fine-print, rodapé |
| micro-legal | 10px | 400 | 1.3 | -0.08px | Disclaimers micro-legais |
| nav-link | 12px | 400 | 1.0 | -0.12px | Itens do menu global |

### Princípios de Tipografia

- **Letter-spacing negativo em tamanhos de display:** Todos os títulos em 17px+ carregam rastreio apertado (-0.12 → -0.374px), produzindo o icônico cadence "Apple tight". Nunca aplicado em 12px ou abaixo.
- **Corpo em 17px, não 16px:** A Apple quebra a convenção SaaS e roda parágrafos em 17px, dando à página um ritmo de "leitura, não escaneamento".
- **Peso 300 é real e raro:** Usado deliberadamente em poucos tamanhos grandes (button-large em 18px/300 e lead-airy em 24px/300). Não é acidente — é uma pista de atmosfera leve para momentos onde o conteúdo deve parecer arejado.
- **Peso 600 para headlines:** Os títulos da Apple ficam em peso 600. Peso 700 é usado esparadamente em tagline (21px) quando uma afirmação maior é necessária.
- **Line-height é contextual:** Display usa 1.07–1.19 (justo). Corpo usa 1.47. Listas de links utilitários no rodapé/loja usam um relaxado 2.41 (dense-link) para que as colunas densas do rodapé respirem.
- **Peso 500 está deliberadamente ausente:** A escada é 300 / 400 / 600 / 700. Leituras de peso médio sempre usam 600.

---

## Layout

### Sistema de Espaçamento

| Token | Valor | Uso |
|-------|-------|-----|
| xxs | 4px | Ajustes tipográficos apertados |
| xs | 8px | Espaçamentos mínimos |
| sm | 12px | Espaçamentos pequenos |
| md | 17px | Espaçamentos estruturais |
| lg | 24px | Preenchimento de cards utilitários |
| xl | 32px | Espaçamentos maiores |
| xxl | 48px | Espaçamentos grandes |
| section | 80px | Preenchimento vertical de produto tiles |

- Preenchimento vertical de tile: `{spacing.section}` (80px) dentro de um produto tile; tiles se empilham edge-to-edge com 0 gap (a mudança de cor fornece a quebra).
- Preenchimento de card: `{spacing.lg}` (24px) dentro de cards utilitários.
- Preenchimento de botão: 8–11px vertical, 15–22px horizontal.

### Grid e Container

- Largura máxima do conteúdo: ~1440px em telas grandes, ~1100px em telas médias
- Colunas: 3 a 5 colunas em grid de utilitários (store, acessórios); 2 colunas lado a lado em tiles ocasionais da homepage; pilha única centralizada em telas de hero de produto
- Gutters: 20–24px entre cards em grid utilitário

### Filosofia de Espaço em Branco

O espaço em branco da Apple é o pedestal do produto. Cada tile começa com pelo menos 64px de espaço acima do título e 48–64px abaixo. Renderizações de produto nunca são empilhadas; o conteúdo mais próximo de uma imagem de produto está a pelo menos 40px de distância. O rodapé é a única área que quebra isso — lá, a Apple fica deliberadamente densa para tornar toda a arquitetura de informação visível de relance.

---

## Elevação e Profundidade

| Nível | Tratamento | Uso |
|-------|-----------|-----|
| Flat | Sem sombra, sem borda | Tiles full-bleed, global nav, footer, seções de corpo |
| Linha fina | 1px `rgba(0, 0, 0, 0.08)` | Cartões utilitários, separador do sub-nav frosted |
| Backdrop blur | `backdrop-filter: blur(N)` em Parchment 80% | Sub-nav e floating sticky bar |
| Sombra de produto | `rgba(0, 0, 0, 0.22) 3px 5px 30px 0` | Renderizações de produto descansando em superfície (a única "sombra" do sistema) |

**Filosofia da sombra:** A Apple usa **exatamente uma** drop-shadow, aplicada a imagens de produtos — nunca a cartões, nunca a botões, nunca a texto. Elevação na UI vem de (a) mudança de superfície (tile claro ↔ tile escuro) e (b) backdrop-blur em barras fixas. A sombra é para dar peso ao produto, não para hierarquia de UI.

### Profundidade Decorativa

- Imagens atmosféricas na página ambiente (vista de montanha ao amanhecer) fornecem clima; nenhum gradiente CSS envolvido.
- Alternância de tiles edge-to-edge cria ritmo sem bordas ou sombras — a mudança de cor é o divisor.
- Backdrop-filter blur em `{component.sub-nav-frosted}` e `{component.floating-sticky-bar}` cria um efeito de "flutuando sobre o conteúdo" que é funcional, não decorativo.

---

## Formas

### Escala de Raio de Borda

| Token | Valor | Uso |
|-------|-------|-----|
| rounded.none | 0px | Tiles de produto full-bleed (sem arredondamento) |
| rounded.xs | 5px | Links inline como chips sutis (raro) |
| rounded.sm | 8px | Botões utilitários escuros (Entrar, Sacola), imagem inline de cartão |
| rounded.md | 11px | Círculos brancas Pearl Button |
| rounded.lg | 18px | Cartões da loja, cartões de acessórios |
| rounded.pill | 9999px | CTAs primários azuis em pílula, botão do sub-nav, chips do configurador, input de busca — a pílula assinatura da Apple |
| rounded.full | 9999px / 50% | Controles circulares flutuando sobre fotografia |

### Geometria de Fotografia

- **Hero imagery**: full-bleed, 21:9 ou mais alto na homepage; 16:9 em páginas ambiente e loja. Renderizações de produto são fotorealistas, frequentemente descansando em uma superfície colorida que se torna o fundo do tile.
- **Product renders**: PNG/WebP com transparência; descansam em uma superfície tile e pegam a sombra do sistema.
- **Grade de acessórios**: cortes quadrados 1:1 em raio `{rounded.lg}` (18px), fundos neutros claros, produto centralizado com 20–40px de preenchimento interno.
- **Sem imagens arredondadas em tiles hero**: imagens são retangulares full-bleef. Arredondamento (`rounded.sm`, `rounded.lg`) aparece apenas em imagens de cartão inline.
- Lazy loading via `srcset` e `sizes` responsivos em todos os breakpoints; CDN otimizado WebP.

---

## Componentes

### Top Navigation

**global-nav** — Barra global persistente, ultra-fina, presa ao topo de cada página. Fundo `{colors.surface-black}`, altura 44px, texto `{colors.on-dark}` em `{typography.nav-link}` (12px / 400 / -0.12px tracking). Links são silenciosos, espaçados ~20px, correndo edge-to-edge no topo. Cluster alinhado à direita: Busca, Sacola — sempre visíveis. Em celular, colapsa para hamburger em ~834px e o logo da Apple centraliza.

**sub-nav-frosted** — Nav específico da superfície que gruda abaixo da global nav. Fundo `{colors.canvas-parchment}` em 80% opacidade com backdrop-filter blur, criando efeito vidro fosco. Altura 52px. Conteúdo à esquerda: nome da categoria do produto ("Instagram", "Loja", "Acessórios") em `{typography.tagline}` (21px / 600). Conteúdo à direita: links inline em `{typography.button-utility}` (14px), terminando em um `{component.button-primary}` ("Publicar") persistente ou um link utilitário.

### Botões

**button-primary** — A ação assinatura da Apple. Fundo `{colors.primary}` (Action Blue #0066cc), texto `{colors.on-primary}` em `{typography.body}` (SF Pro Text 17px / 400), arredondado `{rounded.pill}` (pílula completa — cápsula), padding 11px × 22px. O raio de pílula completo É o sinal da ação.
- Estado ativo: `{component.button-primary-active}` — `transform: scale(0.95)` (a micro-interação do sistema).
- Estado foco: `{component.button-primary-focus}` — 2px solid `{colors.primary-focus}` outline.

**button-secondary-pill** — Usado como segundo CTA quando duas pílulas azuis aparecem juntas ("Saiba mais" / "Publicar"). Fundo transparente, texto `{colors.primary}`, borda 1px solid `{colors.primary}`, arredondado `{rounded.pill}`, padding 11px × 22px. Lê como uma "pílula fantasma".

**button-dark-utility** — Ações da nav global (Entrar, Sacola, seletor de idioma). Fundo `{colors.ink}` (#1d1d1f), texto `{colors.on-dark}` em `{typography.button-utility}` (14px / 400 / -0.224px tracking), arredondado `{rounded.sm}` (8px), padding 8px × 15px. Estado ativo encolhe via `transform: scale(0.95)`.

**button-pearl-capsule** — Botão secundário de card de produto. Fundo `{colors.surface-pearl}` (#fafafc), texto `{colors.ink-muted-80}` em `{typography.caption}` (14px), 3px solid `{colors.divider-soft}` (funciona como um anel suave em vez de linha visível), arredondado `{rounded.md}` (11px), padding 8px × 14px.

**button-store-hero** — Um CTA primário maior usado em superfícies hero da loja. Mesmo Action Blue + Papel Branco que `{component.button-primary}`, mas com `{typography.button-large}` (18px / 300 — observe o raro peso 300) e um pouco mais de padding (14px × 28px). Usado esparadamente na landing da loja.

**button-icon-circular** — Flutua sobre fotografia. 44 × 44px, fundo `{colors.surface-chip-translucent}` em ~64% opacidade, ícone em `{colors.ink}`, arredondado `{rounded.full}`. Usado para controles de carrossel, botões de fechar e controles em imagem (miniaturas de produto na página de compra do iPhone).

**text-link** — Links internos de corpo em `{colors.primary}` (Action Blue). Sublinhado ou não conforme contexto.

**text-link-on-dark** — Links internos de corpo em telas escuras em `{colors.primary-on-dark}` (Sky Link Blue #2997ff) — Action Blue desapareceria contra `{colors.surface-tile-1}`.

### Cartões e Containers

**product-tile-light** — Tile full-bleed claro. Fundo `{colors.canvas}` (branco), texto `{colors.ink}`, arredondado `{rounded.none}` (0 — tiles tocam as bordas), preenchimento vertical `{spacing.section}` (80px). Stack centralizado: nome do produto em `{typography.display-lg}` (40px / 600) → tagline de uma linha em `{typography.lead}` (28px / 400) → duas `{component.button-primary}` CTAs ("Saiba mais" / "Publicar") → renderização do produto descansando na superfície com a sombra do sistema.

**product-tile-parchment** — Mesmo que `{component.product-tile-light}` mas em `{colors.canvas-parchment}` (#f5f5f7). Usado para quebrar dois tiles brancos consecutivos.

**product-tile-dark** — Tile full-bleed escuro. Fundo `{colors.surface-tile-1}` (#272729), texto `{colors.on-dark}`, arredondado `{rounded.none}`, preenchimento vertical `{spacing.section}` (80px). Mesmo stack de conteúdo do tile claro mas com `{component.text-link-on-dark}` para cópia inline e `{component.button-primary}` (Action Blue ainda funciona em superfície escura). Usado no grid de produtos da homepage como a faixa escura alternada.

**product-tile-dark-2** — Variante em `{colors.surface-tile-2}` (#2a2a2c). Usado onde um tile escuro fica diretamente acima ou abaixo de `{component.product-tile-dark}` para criar a mais tênue separação através de mudança microscópica de claridade.

**product-tile-dark-3** — Variante em `{colors.surface-tile-3}` (#252527). Usado no fundo do stack e em frames de player de vídeo.

**store-utility-card** — Usado em grid da loja e grade de acessórios. Fundo `{colors.canvas}` (branco), 1px solid `{colors.hairline}` border, arredondado `{rounded.lg}` (18px), padding `{spacing.lg}` (24px). Topo: imagem do produto (corte 1:1 com raio `{rounded.sm}` (8px) interno da imagem). Abaixo: nome do produto em `{typography.body-strong}` (17px / 600), preço em `{typography.body}` (17px / 400), e um `{component.text-link}` ("Publicar" ou "Saiba mais"). Sem sombra por padrão; a renderização do produto carrega a sombra do sistema.

**configurator-option-chip** — Pílula clicável usada na página de compra do iPhone 17 Pro. Fundo `{colors.canvas}`, texto `{colors.ink}` em `{typography.caption}`, arredondado `{rounded.pill}`, padding 12px × 16px. Contém uma miniatura pequena do produto + rótulo + delta de preço. Arranjada em grid de 4–5 opções por linha.

**configurator-option-chip-selected** — Estado selecionado. Borda aumenta para 2px solid `{colors.primary-focus}`. Mesma forma, mesmo conteúdo.

**environment-quote-card** — Um cartão de citação hero específico da página ambiente. Pano de fundo fotográfico escuro (vista de montanha ao amanhecer) com `{colors.surface-tile-1}` como fundo de fallback, título centralizado branco em `{typography.display-lg}` (40px), pequeno logotipo pictográfico verde "Apple 2030" acima do título, único `{component.button-primary}` abaixo. Padding `{spacing.section}` (80px).

**floating-sticky-bar** — Flutua no fundo da viewport durante o scroll na página de compra do iPhone 17 Pro. Fundo `{colors.canvas-parchment}` em 80% opacidade com `backdrop-filter: blur(N)`, altura 64px, padding 12px × 32px. Esquerda: total de preço em execução em `{typography.body}`. Direita: `{component.button-primary}` ("Adicionar à Sacola").

### Inputs e Formulários

**search-input** — O input de busca de acessórios. Fundo `{colors.canvas}`, texto `{colors.ink}` em `{typography.body}` (17px), 1px solid `rgba(0, 0, 0, 0.08)` borda, arredondado `{rounded.pill}` (pílula completa — busca também é pílula, correspondendo à gramática de CTA), padding 12px × 20px, altura 44px. Ícone líder: ícone de busca em 14px, tom abafado.

Estados de erro e validação não foram exibidos nas páginas analisadas.

### Rodapé

**footer** — Fundo `{colors.canvas-parchment}` (#f5f5f7), texto `{colors.ink-muted-80}`. Colunas de links em `{typography.dense-link}` (17px / 400 / 2.41 line-height — o leading relaxado é o que torna as colunas densas escaneáveis). Cabeçalhos de coluna em `{typography.caption-strong}` (14px / 600). Linha legal no rodapé em `{typography.fine-print}` (12px / 400) com `{colors.ink-muted-48}` texto. Preenchimento vertical 64px.

---

## Não Faça / Faça

### Faça

- Use `{colors.primary}` (Action Blue #0066cc) para cada elemento interativo — links, CTAs em pílula, sinais de foco — e nada mais. O único acento é não negociável.
- Defina títulos em `{typography.hero-display}` ou `{typography.display-lg}` com letter-spacing negativo (-0.28 → -0.374px) para obter o cadence "Apple tight" característico.
- Rode cópia do corpo em `{typography.body}` (17px / 400 / 1.47 / -0.374px) — não 16px. O pixel extra define o ritmo de leitura da marca.
- Alterne `{component.product-tile-light}` (ou parchment) e `{component.product-tile-dark}` para tiles full-bleed. A mudança de cor É o divisor.
- Reserve `{rounded.pill}` para o CTA primário azul e qualquer outro elemento que deve ler como uma "ação" (chips do configurador, input de busca, botão do sticky bar).
- Aplique a única sombra de produto (`rgba(0, 0, 0, 0.22) 3px 5px 30px`) apenas a renderizações de produto descansando em uma superfície — nunca em cartões, botões ou texto.
- Use `transform: scale(0.95)` como estado ativo/pressionado em todo botão — é a micro-interação do sistema.
- Mantenha a nav global `{colors.surface-black}` (preto verdadeiro) — é o único lugar onde preto puro aparece na maioria das páginas.

### Não Faça

- Não introduza uma segunda cor de acento; cada sinal de "clique aqui" é `{colors.primary}` (Action Blue).
- Não adicione sombras a cartões, botões ou texto — sombra é reservada para imagens de produtos.
- Não use gradientes como fundo decorativo; a atmosfera vem da fotografia.
- Não defina cópia do corpo em peso 500 — a escada da Apple é 300 / 400 / 600 / 700, com 500 deliberadamente ausente. Corpo é sempre 400; ênfase inline é 600; display é 600.
- Não arredonde tiles full-bleed — tiles são retangulares e edge-to-edge; a mudança de cor é o divisor.
- Não aperte line-height abaixo de 1.47 para cópia do corpo — o leading editorial faz parte da marca.
- Não misture gramáticas de raio — use `{rounded.sm}` para utilitário compacto, `{rounded.lg}` para cartões utilitários, `{rounded.pill}` para pílulas, e nada entre eles (exceto o raro `{rounded.md}` Pearl Button).
- Não use `{colors.primary-on-dark}` (Sky Link Blue) em superfícies claras — é a variante apenas para telas escuras. Action Blue é para superfícies claras.

---

## Comportamento Responsivo

### Breakpoints

| Nome | Largura | Mudanças principais |
|------|---------|---------------------|
| Pequeno celular | ≤ 419px | Coluna única de tiles; sub-nav colapsa para categoria + CTA principal; tipografia hero cai para 28px |
| Celular | 420–640px | Pilha de coluna única; renderizações de produto escalam para 80% da largura do tile; hero h1 cai para 34px |
| Celular grande | 641–735px | Tiles transicionam para preenchimento mais apertado (48px vertical vs 80px); fine-print envolve |
| Tablet retrato | 736–833px | Global nav colapsa para hambúrguer; sub-nav esconde chips de categoria, mantém CTA principal |
| Tablet paisagem | 834–1023px | Global nav retorna totalmente expandido; grids de 3 colunas de utilitários tornam-se 2-coluna |
| Desktop pequeno | 1024–1068px | Tiles de produto usam 2/3 de largura com margens de espaçamento; hero h1 permanece em 40px |
| Desktop | 1069–1440px | Layout completo; grids de 4–5 colunas da loja; conteúdo máximo 1440px |
| Desktop largo | ≥ 1441px | Conteúdo trava em 1440px, margens absorvem largura extra |

Os breakpoints estruturais que importam para agentes: 1440px (conteúdo trava), 1068px (desktop pequeno), 833px (troca de tablet paisagem), 734px (tablet retrato), 640px (celular), 480px (celular pequeno).

### Alvos de Toque

- Mínimo 44 × 44px. `{component.button-primary}` fica em ~44 × 100px (com o raio de pílula completo tornando a área de toque visível mais generosa que o rótulo sugere).
- `{component.button-icon-circular}` é exatamente 44 × 44px.
- Links utilitários da nav global são menores (~32 × 80px) — eles deliberadamente ficam em um alvo menor porque são ações precisas de desktop, e o hambúrguer mobile os substitui em ≤ 833px.

### Estratégia de Colapso

- **Nav global**: linha horizontal completa de links no desktop → colapsa para logo da Apple + hambúrguer + ícone de sacola em 834px e abaixo.
- **Sub-nav**: nome da categoria + links inline + CTA principal → nome da categoria + CTA principal apenas em mobile; links inline se movem para uma bandeja do hambúrguer.
- **Tiles de produto**: empilham de 2-coluna para 1-coluna em 834px; preenchimento vertical aperta de 80px → 48px em celular pequeno.
- **Grids utilitários** (loja, acessórios): 5-col → 4-col (1440px) → 3-col (1068px) → 2-col (834px) → 1-col (640px).
- **Tipografia hero**: `{typography.hero-display}` (56px) → `{typography.display-lg}` (40px) em 1068px → 34px em 640px → 28px em 419px.

### Comportamento de Imagem

- Toda imagem de produto usa `srcset` responsivo com recortes correspondentes a breakpoint.
- Fotografia hero pode trocar direção artística em celular (ex: a vista do entorno na página ambiente corta para uma proporção mais alta em celular, enquadrando o assunto diferente).
- Renderizações de produto mantêm suas proporções 1:1 ou 4:3 entre breakpoints; apenas escala muda.
- Carregamento preguiçoso é padrão; o hero acima da dobra carrega ansiosamente.

---

## Guia de Iteração

1. Foque em **UM componente de cada vez**. Referencie sua chave YAML diretamente (`{component.product-tile-dark}`, `{component.search-input}`).
2. Variantes de um componente existente (`-active`, `-focus`, `-2`, `-3`) vivem como entradas separadas em `components:`.
3. Use `{token.refs}` em todos os lugares — nunca insira hexadecimais manualmente.
4. Nunca documente hover. Apenas estados Padrão e Ativo/Pressão.
5. Títulos de display permanecem SF Pro Display 600 com letter-spacing negativo. Corpo permanece SF Pro Text 400 em 17px. A fronteira é inquebrável.
6. A única drop-shadow (`rgba(0, 0, 0, 0.22) 3px 5px 30px`) é reservada para fotografia de produto apenas.
7. Em caso de dúvida sobre ênfase: alterne superfície (claro → escuro tile) antes de adicionar chrome.

---

## Lacunas Conhecidas

- Formulários de validação e estados de erro não foram exibidos nas páginas analisadas; apenas o input de busca neutro está documentado.
- O frame de player de vídeo da homepage usa `{colors.surface-black}`; controles internos do player não estão documentados (são um widget de plataforma, não um token de web design).
- Alguma imagem de componente é dinâmica (rodo de hero) e sua cópia específica varia por superfície — as especificações de componente nomeiam a estrutura, não o conteúdo rotativo.
- Contrapartes escuras para cartões utilitários da loja e acessórios não foram exibidas nas páginas analisadas; o sistema documentado é a variante diurna/em luz padrão que a Apple envia por padrão.
- Fotografia atmosférica (vista de montanha da página ambiente) é um ativo de conteúdo, não um token de design; o `{component.environment-quote-card}` documentado descreve apenas a estrutura estrutural.
- O raio exato de backdrop-filter em `{component.sub-nav-frosted}` e `{component.floating-sticky-bar}` é dependente da plataforma; CSS de produção usa `saturate(180%) blur(20px)` como um baseline típico mas o valor não está formalizado como um token.

---

## Estado Atual do Projeto

Este arquivo documenta o design system existente implementado em `static/style.css` e aplicado nos templates:

- `templates/agendar.html` — Novo vídeo (formulário)
- `templates/lista.html` — Início (lista de agendamentos)
- `templates/painel.html` — Gráficos e estatísticas
- `templates/calendario.html` — Calendário mensal
- `templates/biblioteca.html` — Grade de vídeos

Todos os componentes usam o sistema de tokens CSS definido em `static/style.css` com prefixo `--cor-` para cores e valores inteiros para espaçamento e tipografia.
