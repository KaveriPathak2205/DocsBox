# DocsBox

**A unified documentation browser with a per-doc AI assistant.**

Browse curated developer docs in one place — search, favorite, pick up where you left off, and ask questions scoped to the page you're reading. DocsBox retrieves relevant sections from the current doc and answers in plain language, with jump-to-source links back to the original content.

**Live demo:** [docs-box-one.vercel.app](https://docs-box-one.vercel.app)

---

## Features

- **Auth** — Email/password sign up and login with JWT sessions
- **Dashboard** — Fuzzy search, category filters, doc cards, recently viewed, and favorites
- **Doc viewer** — Markdown rendering, table of contents, syntax-highlighted code blocks with copy-to-clipboard
- **AI chat (RAG)** — Ask questions scoped to the open doc; answers include jump-to-source links to the exact section used
- **Dark / light mode** — High-contrast, distraction-free UI with persistent theme preference
- **Cross-platform** — Next.js web app + Expo mobile app sharing the same FastAPI backend

---

## Tech stack

| Layer   | Technology                                                             |
| ------- | ---------------------------------------------------------------------- |
| Web     | Next.js 15, React 19, Tailwind CSS 4, TypeScript                       |
| Mobile  | Expo 54, React Native, Expo Router                                     |
| Backend | FastAPI, MongoDB (Motor), JWT auth, bcrypt                             |
| AI      | Claude (via emergentintegrations) with keyword-based section retrieval |

---

## Project structure

```
DocsBox/
├── web/          # Next.js web app → deploy to Vercel (Root Directory: web)
├── frontend/     # Expo mobile app (iOS / Android / web via Metro)
├── backend/      # FastAPI API server → deploy separately (Railway, Render, etc.)
│   ├── server.py
│   └── docs_data.py   # 15 seeded docs (JS, Python, React, Next.js, Docker, …)
└── design_guidelines.json
```

---

## Documentation catalog (v1)

15 docs across seven categories:

| Category       | Docs                                          |
| -------------- | --------------------------------------------- |
| Languages      | JavaScript, Python, TypeScript                |
| Frameworks     | React, Next.js, Node.js, Tailwind CSS, Django |
| Databases      | MongoDB, PostgreSQL                           |
| Cloud & DevOps | Docker, AWS basics, Git                       |
| APIs           | REST APIs, GraphQL                            |

Content is paraphrased and chunked for search and RAG — not a verbatim copy of upstream sources.

---

## Getting started

### Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.10+
- **MongoDB** (local or Atlas)

### 1. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Create `backend/.env`:

```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=docsbox
JWT_SECRET=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=10080
EMERGENT_LLM_KEY=          # optional — enables AI chat
```

Run the API:

```bash
uvicorn server:app --reload --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Web app

```bash
cd web
npm install
cp .env.example .env.local
```

Set in `web/.env.local`:

```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### 3. Mobile app (optional)

```bash
cd frontend
npm install
```

Set `EXPO_PUBLIC_BACKEND_URL` in your Expo env config, then:

```bash
npx expo start
```

---

## Deployment

### Web → Vercel

1. Push this repo to GitHub
2. Import on [vercel.com](https://vercel.com)
3. **Settings → Build and Deployment → Root Directory** → set to `web`
4. Add environment variable:
   ```
   NEXT_PUBLIC_BACKEND_URL=https://your-api.example.com
   ```
5. Deploy

### Backend → Railway / Render / Fly.io

Deploy the `backend/` folder as a Python web service. Required env vars:

| Variable           | Description                         |
| ------------------ | ----------------------------------- |
| `MONGO_URL`        | MongoDB connection string           |
| `DB_NAME`          | Database name                       |
| `JWT_SECRET`       | Secret for signing JWT tokens       |
| `EMERGENT_LLM_KEY` | Optional — powers AI chat responses |

CORS is configured to allow all origins. Tighten this in production if needed.

---

## API overview

All routes are prefixed with `/api`.

| Method   | Route               | Description                   |
| -------- | ------------------- | ----------------------------- |
| `POST`   | `/auth/signup`      | Create account                |
| `POST`   | `/auth/login`       | Log in, receive JWT           |
| `GET`    | `/auth/me`          | Current user (auth required)  |
| `GET`    | `/docs`             | List all doc cards            |
| `GET`    | `/docs/{slug}`      | Full doc with sections        |
| `GET`    | `/recent`           | Recently viewed docs          |
| `GET`    | `/favorites`        | Favorited docs                |
| `POST`   | `/favorites`        | Add favorite                  |
| `DELETE` | `/favorites/{slug}` | Remove favorite               |
| `POST`   | `/docs/{slug}/chat` | Send message to doc-scoped AI |

---

## Design

DocsBox uses a **brutalist, dark-first** developer aesthetic:

- Background `#10131c`, brand accent `#ffcb3c`
- **Docs[Box]** wordmark with a rotated yellow highlight on “Box”
- Space Grotesk (headings), Inter (body), JetBrains Mono (code)
- Flat surfaces, thin borders, no glassmorphism

See `design_guidelines.json` for full tokens and screen specs.

---

## Environment variables (summary)

### Backend (`backend/.env`)

```
MONGO_URL, DB_NAME, JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES, EMERGENT_LLM_KEY
```

### Web (`web/.env.local`)

```
NEXT_PUBLIC_BACKEND_URL
```

### Mobile (`frontend`)

```
EXPO_PUBLIC_BACKEND_URL
```

---

## Scripts

| Location    | Command                       | Description              |
| ----------- | ----------------------------- | ------------------------ |
| `web/`      | `npm run dev`                 | Start Next.js dev server |
| `web/`      | `npm run build`               | Production build         |
| `backend/`  | `uvicorn server:app --reload` | Start API server         |
| `backend/`  | `pytest`                      | Run API tests            |
| `frontend/` | `npx expo start`              | Start Expo dev server    |

---

## License

MIT — use freely for learning and personal projects.
