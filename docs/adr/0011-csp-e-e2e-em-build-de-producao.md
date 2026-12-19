# ADR-011 — CSP com nonce e E2E contra build de produção

- **Status:** aceito (T01)
- **Contexto:** o E2E encontrou 38 violações de `style-src` no servidor de desenvolvimento, porque o overlay do Next usa estilos inline. Com três navegadores em paralelo, a VM Docker (cerca de 4 GiB) estourava timeouts do axe.
- **Decisão:**
  - Produção: `script-src 'self' 'nonce-…' 'strict-dynamic'`, `style-src 'self' 'nonce-…'`, `frame-ancestors 'none'`, `object-src 'none'`, sem `unsafe-inline` nem `unsafe-eval`.
  - Desenvolvimento: `'unsafe-eval'` (exigido pelo React) e `style-src 'unsafe-inline'` sem nonce, porque com nonce o navegador ignoraria o `unsafe-inline`.
  - Sem `upgrade-insecure-requests`: o site é servido só por HTTPS com HSTS e todos os recursos são same-origin.
  - O E2E (`make test-e2e`) roda contra o build de produção do frontend, num projeto Compose isolado e descartável (`compose.e2e.yaml`), com `workers: 1`.
- **Consequências:** todas as páginas são renderizadas dinamicamente, o que é exigência do nonce. Reavaliar o número de workers quando a suíte crescer ou a CI tiver mais recursos.
