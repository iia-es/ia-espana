# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

**Primary: journalists.** Reporters and radio and television producers in Spain who cover AI, work and the economy. They come for a figure they can cite, the method behind it, data to download and someone to contact. When their needs and the general reader's pull in different directions, the journalist's decide. (Confirmed by the maintainer, 14 December 2026.)

**Secondary: people who work in Spain.** Non-technical readers who look up their own occupation, often on a phone and from a shared link. The job search ("Busca tu profesión") is the hook that brings both audiences in, so it has to make sense to this reader within seconds. The step the site offers them next is the daily newsletter 1 Minuto de IA.

## Product Purpose

"El futuro del trabajo y la IA en España" is a static, Spanish-language data-journalism site from the Instituto de Inteligencia Artificial (IIA). For every occupation in the official Spanish classification it shows an estimate of exposure to generative AI, from 0 to 10, next to official figures on employment, salary, education and hiring.

It exists to make the IIA a source that media cite on AI and work in Spain: a citable analysis, not an interesting tool.

Success, in order (confirmed 14 December 2026):

1. Media cite it and people share it.
2. Visitors subscribe to 1 Minuto de IA.

## Positioning

- Official statistics from INE and SEPE and an AI-exposure estimate on the same page, for all 502 occupations and 62 groups of CNO-11, with the method, the prompt, the code and the data public.
- The estimate is the median of three models from three different companies, and each occupation shows the three scores and which model wrote the explanation (since 13 December 2026).
- Exposure is not replacement. The site measures how much of an occupation's tasks can change, and makes no forecast about jobs.

## Operating Context

- A journalist reads the five findings, copies the suggested citation, downloads the data (`ocupaciones.csv` for the 62 groups, `ocupaciones-detalle.csv` for the 502 occupations), checks the method section and writes to prensa@iia.es. The site says spokespeople are available for radio, television and print.
- A reader searches an occupation and gets its score, the explanation, the official tasks and the SEPE hiring figures. Six professions have their own page and URL: abogado, administrativo, médico, periodista, profesor, programador.
- Sharing happens by URL (each occupation has a deep link) and through the social card.
- The newsletter forms post to the live Substack of 1 Minuto de IA (`1minuto.iia.es`).
- The site is published by GitHub Pages from `site/` on every push to `main`, today at `https://iia-es.github.io/ia-espana/`.
- The data changes when INE or SEPE publish new editions, or when the occupations are scored again. Both are manual steps run by the maintainers; scoring costs money.

## Capabilities and Constraints

- Plain HTML, CSS and vanilla JavaScript, with a Python standard-library data pipeline. No framework, build step or package manager without the maintainer's approval.
- The unit of analysis is CNO-11. The 62 two-digit groups ("grupos") carry employment, salary and education. The 502 four-digit occupations ("ocupaciones") carry SEPE demand figures, official tasks and the AI score. The six profession pages are "fichas".
- Every figure traces to a file in `data/` and names its source and reference year. The quality labels (`official`, `official_proxy`, `official_but_old`, `derived`, `llm`) travel with the data and are shown to the reader.
- The word is "exposición", in three bands: alta (6 or more), media, baja (2 or less). The band totals move a lot with small score changes, so they are never presented as precise.
- The scores are model output with no case-by-case human review, and the site says so. Claims about the method must match what the code does.
- Salaries are from 2022, the latest edition of the survey, and are labelled as old.
- The site has no analytics.

Open, not decided in this document:

- The move to `trabajo.iia.es`. `PLAN.md` and `AGENTS.md` name it as the intended home; it has not been made, and the canonical and Open Graph URLs point to GitHub Pages.
- Whether the later phases of `PLAN.md` still stand: more fichas, a monthly barometer, a regional cut, a profession comparator, embeddable widgets.
- Whether "Explicable" is still named next to 1 Minuto de IA. `PLAN.md` uses both; the site names only 1 Minuto de IA.

## Brand Commitments

- Name: "El futuro del trabajo y la IA en España", by the Instituto de Inteligencia Artificial (IIA).
- Logo and mark: `site/logo_iia_text_black.svg` (the logo as iia.es draws it, lettering as outlines) and `site/favicon.svg` (the mark alone).
- Newsletter: 1 Minuto de IA.
- Voice: Spanish from Spain, written for a non-technical reader, calm and plain.
- Calm everywhere (confirmed 14 December 2026): no risk or job-loss wording anywhere, page titles and search snippets included. Titles talk about how tasks change. This overrides the fear-search titles that `PLAN.md` proposes in sections 2.3 and 6.1.
- Text typeface: IBM Plex Sans, the one iia.es uses (maintainer's choice, December 2026).

## Evidence on Hand

- Data: `data/` (pipeline outputs), `site/ocupaciones.csv` and `site/ocupaciones-detalle.csv` (the public downloads), `raw/` (cached official downloads).
- The three models' individual scores and their comparison: `data/ai_scores_compare/`.
- Method: the method section of the homepage, `docs/ai_exposure_prompt_4d.md`, and the public repository `iia-es/ia-espana`.
- Editorial copy of the six fichas: `PAGE_CONFIGS` in `site/ficha.js`, presented as an editorial synthesis.
- Social card: `site/og-cover.svg` and its render `site/og-cover.png` (the one PNG kept, because social networks do not accept SVG cards).
- Design reviews of 13 December 2026: `.impeccable/critique/` and `.impeccable/audit/`.

Not on hand, so never to be invented: press mentions or media logos, testimonials, subscriber or traffic numbers, names, photos or biographies of spokespeople, a press release, downloadable chart images, and any human review of the scores. `PLAN.md` quotes IIA credentials from iia.es as of spring 2026 ("desde 2019", "+1200 alumnos", "+40 ponentes"); confirm them before using them.

## Product Principles

1. **Citable first.** A journalist can lift any figure with its source, year and method in one step.
2. **Exposure is not replacement.** Describe how tasks change, never what will happen to jobs, in calm words everywhere.
3. **Nothing invented.** Estimates and model output are labelled as such and kept apart from official statistics.
4. **The method stays in view** and says what the code does.
5. **Clarity beats features.** A reader understands the page in five seconds; when a feature and editorial clarity conflict, clarity wins.

## Accessibility & Inclusion

- WCAG AA contrast, keyboard-reachable controls and visible focus.
- Mobile first.
- Motion respects `prefers-reduced-motion`.
- Without JavaScript the pages point to the CSV download and the fichas.
