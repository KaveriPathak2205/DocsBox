# DocsBox — Product Requirements

## Overview
DocsBox is a mobile Expo app that gives developers a unified documentation browser with a per-doc AI assistant. Users search across 15 curated developer docs (JavaScript, TypeScript, Python, React, Next.js, Node.js, Tailwind CSS, MongoDB, PostgreSQL, Docker, Git, REST APIs, GraphQL, Django, AWS basics) and can ask a Claude-powered chatbot questions scoped to the currently open doc.

## Tech Stack
- **Frontend**: Expo SDK 54 + Expo Router (file-based navigation), React Native, TypeScript
  - `@gorhom/bottom-sheet` for the AI chat + TOC sheets
  - `react-native-markdown-display` for markdown rendering
  - `react-native-keyboard-controller` for keyboard experience
  - `expo-clipboard` for copy-to-clipboard on code blocks
- **Backend**: FastAPI + Motor (MongoDB async driver)
- **AI**: Claude Sonnet 4.5 (`claude-sonnet-4-5-20250929`) via `emergentintegrations`
- **Auth**: JWT (bcrypt password hashing, HS256, 7-day expiry)

## Core Features
1. **Auth** — Email/password signup + login. Session persists via `expo-secure-store`.
2. **Dashboard**
   - Fuzzy search across doc name, description, tag, category
   - Single-line horizontal category pills (all/lang/frame/db/cloud/api/tool)
   - "Recently viewed" horizontal scroll (server-tracked on each doc open)
   - "Favorites" horizontal scroll (server-persisted per user)
   - Doc grid with color-coded category tabs and star (favorite) toggle
3. **Doc Viewer**
   - Full-screen markdown rendering with h2 section headings
   - Code blocks in JetBrains Mono with per-block copy button
   - TOC bottom sheet (opened via list icon in header) — tap section → smooth scroll + yellow highlight flash
   - Floating "Ask AI" FAB opens the chat bottom sheet
4. **AI Chatbot (RAG)**
   - Chat is scoped to the currently open doc
   - Keyword-based retrieval ranks the doc's sections against the user question; top 3 are passed to Claude
   - Claude answers using ONLY the provided excerpts and refuses/downgrades gracefully when the excerpts don't cover the question
   - Every assistant reply attaches a "Jump to <section>" chip; tapping scrolls the doc to that section and flashes it with a yellow highlight
   - Multi-turn conversation history stored per (user, doc, session) in MongoDB
5. **Dark / Light theme toggle** — persisted per user in AsyncStorage.

## Design
Follows the brutalist / dark-first developer-tool aesthetic in `design_guidelines.json`:
- Yellow marker `#ffcb3c` accent, dark `#10131c` surface (light theme also supported)
- Space Grotesk (display), Inter (body), JetBrains Mono (code + metadata)
- Rotated yellow "sticker" highlight on the `[Box]` half of the wordmark
- Color-coded category tabs on cards (LANG / FRAME / DB / CLOUD / API / TOOL)

## Backend API (prefix `/api`)
- `POST /auth/signup`, `POST /auth/login` → `{ token, user }`
- `GET  /auth/me` (auth)
- `GET  /docs` — public list of all doc cards
- `GET  /docs/:slug` (auth) — full doc + sections; also records "recently viewed"
- `GET  /recent` (auth) — user's recently viewed docs
- `GET  /favorites` / `GET /favorites/slugs` (auth)
- `POST /favorites` / `DELETE /favorites/:slug` (auth)
- `POST /docs/:slug/chat` (auth) — send message, returns Claude reply with `source` section
- `GET  /docs/:slug/chat?session_id=…` (auth) — chat history

## Environment
- `EMERGENT_LLM_KEY` — Universal LLM key (Anthropic route) for Claude Sonnet 4.5
- `JWT_SECRET`, `JWT_ALGORITHM`, `JWT_EXPIRE_MINUTES`
- `MONGO_URL`, `DB_NAME`

## Out of Scope (v1)
- Real-time scraping of official docs (docs are hand-curated in `backend/docs_data.py`)
- Vector DB / semantic embeddings (keyword retrieval is sufficient for the small curated set)
- OAuth / social login
