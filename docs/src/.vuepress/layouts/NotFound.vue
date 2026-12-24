<!--
  Adapted from Agenticstiger/forge_docs (Apache-2.0).
  Industry Models — branded 404 page
  ============================================================
  VuePress 2 default-theme exposes the NotFound component via the
  `notFound` layout slot. Registering this file as a custom layout
  named "NotFound" overrides the stock "There's nothing here." page
  with a branded one that:
    - uses the brand hero gradient
    - tells noindex crawlers to skip indexing the page
    - lists the most-likely destinations the visitor wanted
    - links to GitHub issues for true broken-link reports
  ============================================================
-->

<template>
  <main class="im-404">
    <div class="im-404__hero">
      <div class="im-404__sigil">404</div>
      <h1 class="im-404__title">This page took a wrong turn.</h1>
      <p class="im-404__lede">
        The link you followed might be stale, the page may have moved,
        or the URL might just be a typo. These are the places most visitors want:
      </p>
    </div>

    <nav class="im-404__cards" aria-label="Suggested destinations">
      <a class="im-404__card" href="/industry-models/">
        <span class="im-404__card-eyebrow">Start here</span>
        <strong>Home</strong>
        <span class="im-404__card-detail">What Industry Models is, in one minute.</span>
      </a>
      <a class="im-404__card" href="/industry-models/get-started/">
        <span class="im-404__card-eyebrow">Install and first contract</span>
        <strong>Quickstart</strong>
        <span class="im-404__card-detail">Validate a contract and browse a pack.</span>
      </a>
      <a class="im-404__card" href="/industry-models/packs/">
        <span class="im-404__card-eyebrow">The content</span>
        <strong>Industry packs</strong>
        <span class="im-404__card-detail">All 11 packs with their products and use cases.</span>
      </a>
      <a class="im-404__card" href="/industry-models/concepts/">
        <span class="im-404__card-eyebrow">Understand</span>
        <strong>Concepts</strong>
        <span class="im-404__card-detail">Layers, use cases, standards alignment and governance.</span>
      </a>
    </nav>

    <p class="im-404__report">
      Found a broken link? Please
      <a href="https://github.com/Agenticstiger/industry-models/issues/new/choose"
         rel="noopener">open an issue</a>
      so it does not trip the next visitor.
    </p>
  </main>
</template>

<script setup lang="ts">
import { useRouteLocale, useSiteData } from 'vuepress/client'

// Tell crawlers not to index 404s. We add the meta tag at runtime
// because VuePress 2's default theme doesn't expose a per-layout
// `head` slot on the NotFound layout.
import { onMounted } from 'vue'
onMounted(() => {
  if (typeof document === 'undefined') return
  const existing = document.querySelector('meta[name="robots"]')
  if (existing) {
    existing.setAttribute('content', 'noindex,follow')
  } else {
    const meta = document.createElement('meta')
    meta.name = 'robots'
    meta.content = 'noindex,follow'
    document.head.appendChild(meta)
  }
})
</script>

<style lang="scss" scoped>
.im-404 {
  max-width: 760px;
  margin: 0 auto;
  padding: 64px 24px 96px;

  &__hero {
    background: var(--im-hero-gradient-soft);
    border-radius: 16px;
    padding: 56px 32px 48px;
    text-align: center;
    margin-bottom: 32px;
  }

  &__sigil {
    font-family: var(--im-font-mono);
    font-size: 6rem;
    font-weight: 700;
    line-height: 1;
    background: var(--im-hero-gradient);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    color: transparent;
    letter-spacing: -0.04em;
    margin-bottom: 16px;
  }

  &__title {
    font-size: 1.75rem;
    font-weight: 600;
    margin: 0 0 12px;
    color: var(--vp-c-text);
    border: 0;          // stomp default-theme h1 underline on the layout
    padding: 0;
  }

  &__lede {
    font-size: 1rem;
    line-height: 1.6;
    color: var(--vp-c-text-mute);
    max-width: 520px;
    margin: 0 auto;
  }

  &__cards {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;

    @media (max-width: 600px) {
      grid-template-columns: 1fr;
    }
  }

  &__card {
    display: flex;
    flex-direction: column;
    gap: 4px;
    padding: 18px 20px;
    background: var(--vp-c-bg-alt);
    border: 1px solid var(--vp-c-border);
    border-radius: 10px;
    text-decoration: none;
    color: var(--vp-c-text);
    transition: border-color 120ms ease, transform 120ms ease, box-shadow 120ms ease;

    &:hover {
      border-color: var(--vp-c-accent);
      transform: translateY(-1px);
      box-shadow: 0 6px 18px -10px rgba(37, 99, 235, 0.4);
      text-decoration: none;
    }

    strong {
      font-size: 1.1rem;
      color: var(--vp-c-text);
    }
  }

  &__card-eyebrow {
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--vp-c-accent);
  }

  &__card-detail {
    font-size: 0.875rem;
    color: var(--vp-c-text-mute);
    line-height: 1.4;
  }

  &__report {
    text-align: center;
    margin-top: 32px;
    color: var(--vp-c-text-subtle);
    font-size: 0.9rem;

    a {
      color: var(--vp-c-accent);
      font-weight: 500;
    }
  }
}
</style>
