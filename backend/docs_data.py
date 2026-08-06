"""Seed documentation content for DocsBox.

Content is written by the DocsBox team, based on and cross-checked against
the official documentation pages linked in each doc's `source_url` and each
section's `source_url`. It is intentionally paraphrased and re-organised —
not a verbatim copy — so the retrieval / RAG pipeline can chunk it cleanly
and so the app stays within the licenses of every upstream source.

Structure per doc:
- slug, name, category*, tab_*, logo_url, description, tag, source_url
- sections: [{ id, title, content, source_url }]

Section `content` is markdown. Each section is designed to be a well-formed
RAG chunk — a single focused topic in ~150–350 words with 0–2 short code
snippets. Titles are used for retrieval boosting on the backend.
"""
from typing import List, Dict

DOCS: List[Dict] = [
    # =================================================================
    # LANGUAGES
    # =================================================================
    {
        "slug": "javascript",
        "name": "JavaScript",
        "category": "lang",
        "category_label": "Languages",
        "tab_label": "LANG",
        "tab_color": "#d4886b",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/javascript/javascript-original.svg",
        "description": "The scripting language of the web — core syntax, types, and runtime model.",
        "tag": "ES2024",
        "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
        "sections": [
            {
                "id": "overview",
                "title": "What JavaScript is",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Introduction",
                "content": "JavaScript is a cross-platform, dynamically-typed, prototype-based scripting language. In the browser it manipulates the DOM to make pages interactive; on the server (Node.js, Deno, Bun) it drives HTTP servers, CLIs, and tooling.\n\nThe language is standardised as **ECMAScript** (ECMA-262, also ISO/IEC 16262). Vendors ship engines that implement the spec: V8 (Chrome, Node.js), SpiderMonkey (Firefox), JavaScriptCore (Safari). The DOM and Web APIs are separate specs from the W3C/WHATWG, not part of ECMAScript itself.\n\nJavaScript vs Java: they share a name and a little C-style syntax, and nothing else. Java is class-based and statically typed; JavaScript is prototype-based and dynamically typed."
            },
            {
                "id": "variables",
                "title": "Variables and scope",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Grammar_and_types",
                "content": "Modern JavaScript uses `let` and `const` for variable declarations. Both are block-scoped and are hoisted but not initialised until the declaration is executed (the **temporal dead zone**).\n\n- `const` cannot be **rebound**, but the value it points to can still mutate: `const u = { name: 'Ada' }; u.name = 'Grace'` is legal.\n- `let` is mutable and block-scoped.\n- `var` is function-scoped and hoisted with an initial value of `undefined`. Avoid it in new code.\n\n```js\nfor (let i = 0; i < 3; i++) {\n  setTimeout(() => console.log(i), 0); // 0, 1, 2\n}\n```\n\nBecause `let` creates a fresh binding per iteration, the timeouts capture different `i`s. With `var`, they'd all log `3`."
            },
            {
                "id": "types",
                "title": "Primitive types and objects",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Data_structures",
                "content": "JavaScript has seven primitive types: `string`, `number`, `bigint`, `boolean`, `undefined`, `null`, and `symbol`. Everything else is an object (including arrays and functions).\n\n- `number` is IEEE-754 double precision — one type for integers and floats. Use `bigint` (with the `n` suffix, e.g. `9007199254740993n`) for integers larger than `Number.MAX_SAFE_INTEGER`.\n- `null` is an explicit \"no value\"; `undefined` is \"not assigned yet\". `typeof null` returns `'object'` for historical reasons.\n- Primitives are compared by value, objects by reference:\n\n```js\n'abc' === 'abc'       // true\n{ a: 1 } === { a: 1 } // false (different references)\n```"
            },
            {
                "id": "async",
                "title": "Async, promises, and the event loop",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Event_loop",
                "content": "JavaScript executes on a single thread. Long-running work is deferred to callbacks, promises, or `async` functions, which the **event loop** dispatches from a task queue and a microtask queue.\n\n`async` functions always return a Promise. `await` pauses the async function until the promise settles, without blocking the thread.\n\n```js\nasync function fetchUser(id) {\n  const res = await fetch(`/users/${id}`);\n  if (!res.ok) throw new Error(`HTTP ${res.status}`);\n  return res.json();\n}\n```\n\nMicrotasks (Promise `.then`, `queueMicrotask`) always drain before the next macrotask (`setTimeout`, I/O). That's why `Promise.resolve().then(fn)` fires before `setTimeout(fn, 0)`.\n\nRun independent promises concurrently with `Promise.all([...])`; use `Promise.allSettled` when you need every result regardless of failures."
            },
            {
                "id": "modules",
                "title": "ES Modules",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules",
                "content": "ES Modules (ESM) are the standard module system. They're strict-mode by default, load asynchronously, and support static analysis (tree shaking).\n\n```js\n// math.js\nexport const add = (a, b) => a + b;\nexport default function multiply(a, b) { return a * b; }\n\n// app.js\nimport multiply, { add } from './math.js';\n```\n\nIn browsers, load a module with `<script type=\"module\" src=\"app.js\"></script>`. In Node.js, either name the file `.mjs` or set `\"type\": \"module\"` in the nearest `package.json`. `import`/`export` statements must appear at the top level; use dynamic `import()` (which returns a Promise) inside functions."
            },
            {
                "id": "arrays-iteration",
                "title": "Arrays and iteration",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array",
                "content": "Arrays are ordered, mutable, and heterogeneous. The core iteration methods return new arrays (immutable style) and are the idiomatic replacement for `for` loops:\n\n```js\nconst users = [{ age: 20 }, { age: 15 }, { age: 34 }];\nusers.filter(u => u.age >= 18)   // [{age:20}, {age:34}]\n     .map(u => u.age)             // [20, 34]\n     .reduce((sum, a) => sum + a, 0); // 54\n```\n\n- `map` transforms each element, `filter` keeps only those passing a predicate, `reduce` collapses into a single value.\n- `find` / `findIndex` return the first match. `some` / `every` return booleans.\n- `forEach` runs a side effect and returns `undefined` — use it only when you don't need a result.\n- Copy with `[...arr]` or `arr.slice()`; concat with `[...a, ...b]`."
            }
        ]
    },

    {
        "slug": "typescript",
        "name": "TypeScript",
        "category": "lang",
        "category_label": "Languages",
        "tab_label": "LANG",
        "tab_color": "#d4886b",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/typescript/typescript-original.svg",
        "description": "Static types for JavaScript — inference, generics, and structural typing.",
        "tag": "5.6",
        "source_url": "https://www.typescriptlang.org/docs/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://www.typescriptlang.org/docs/handbook/2/basic-types.html",
                "content": "TypeScript is a strict typed superset of JavaScript that compiles to plain JS — the runtime is exactly the JavaScript engine, so there's no perf penalty at runtime.\n\nThe compiler (`tsc`) checks types at build time and can emit modern or older JS. Modern build tools (Vite, esbuild, swc) usually strip types with no type-check for speed and delegate checking to `tsc --noEmit` in CI.\n\nTypeScript is **structurally typed**: two types are compatible if their shapes match, not if they share a name."
            },
            {
                "id": "primitives",
                "title": "Primitives and annotations",
                "source_url": "https://www.typescriptlang.org/docs/handbook/2/everyday-types.html",
                "content": "The core primitive types are `string`, `number`, `boolean`, `bigint`, `symbol`, `null`, `undefined`. Prefer the lowercase names — `String`, `Number`, and `Boolean` refer to boxed types and almost never belong in your code.\n\n```ts\nlet name: string = 'Ada';\nconst tags: string[] = ['ts', 'lang'];  // or Array<string>\n```\n\nAnnotations go **after** the identifier (`name: string`). You usually don't need them for locals because TypeScript infers types from initialisers. Annotate at boundaries: function parameters, exported function return types, and public types.\n\n`any` disables type checking for a value — treat it as an escape hatch. `unknown` is the safe alternative: you must narrow it before using it."
            },
            {
                "id": "objects-interfaces",
                "title": "Object types, interfaces, and type aliases",
                "source_url": "https://www.typescriptlang.org/docs/handbook/2/objects.html",
                "content": "Object shapes can be described with an object type literal, a `type` alias, or an `interface`:\n\n```ts\ntype Point = { x: number; y: number };\ninterface User { id: string; email: string; }\n```\n\n- Both support generics and optional properties (`last?: string`).\n- `interface` supports **declaration merging** (re-opening) and `extends` inheritance. `type` supports unions, intersections, and mapped/conditional forms.\n- Use `interface` for object shapes you might extend later (public API); use `type` when you need unions, primitives, or advanced type-level operations.\n\nRead-only properties: `readonly id: string`. Index signatures: `[key: string]: number`."
            },
            {
                "id": "unions-literals",
                "title": "Union types and literal narrowing",
                "source_url": "https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#union-types",
                "content": "Union types combine multiple possibilities: `string | number`. Literal types name specific values, so a union of literals is a closed set:\n\n```ts\ntype Method = 'GET' | 'POST' | 'PUT' | 'DELETE';\nfunction request(m: Method, url: string) { /* ... */ }\nrequest('PATCH', '/'); // Error: 'PATCH' not in the union\n```\n\nInside a function you can only call operations valid for **every** member of the union. Use **narrowing** to unlock member-specific methods:\n\n```ts\nfunction pad(id: string | number) {\n  if (typeof id === 'string') return id.padStart(6, '0');\n  return String(id).padStart(6, '0');\n}\n```\n\nOther narrowing tools: `Array.isArray`, `in` checks, `instanceof`, and discriminated unions (a shared literal-typed field like `type: 'success' | 'error'`)."
            },
            {
                "id": "generics",
                "title": "Generics",
                "source_url": "https://www.typescriptlang.org/docs/handbook/2/generics.html",
                "content": "Generics parameterise types so a single function or type serves many concrete types safely.\n\n```ts\nfunction first<T>(arr: T[]): T | undefined {\n  return arr[0];\n}\nconst n = first([1, 2, 3]); // number | undefined\nconst s = first(['a']);      // string | undefined\n```\n\nConstrain a generic with `extends` when the body needs to know something about the type:\n\n```ts\nfunction pick<T, K extends keyof T>(obj: T, key: K): T[K] {\n  return obj[key];\n}\n```\n\nDefault type parameters (`<T = string>`) fill in when the caller omits them. Prefer inference to explicit type arguments — annotate them only when the compiler can't figure them out."
            },
            {
                "id": "strictness",
                "title": "Strictness options",
                "source_url": "https://www.typescriptlang.org/tsconfig/",
                "content": "Enable `\"strict\": true` in `tsconfig.json` on every new project. It turns on the recommended safety flags together:\n\n- `strictNullChecks` — `null`/`undefined` are only assignable to types that include them explicitly.\n- `noImplicitAny` — flag values whose type couldn't be inferred.\n- `strictFunctionTypes` — safer variance for function parameters.\n- `alwaysStrict` — emit `'use strict'` in every file.\n- `strictBindCallApply` — type-check `bind`, `call`, `apply` arguments.\n\nAdditional worth-it flags: `noUncheckedIndexedAccess` (indexing an array returns `T | undefined`), `noImplicitOverride`, `exactOptionalPropertyTypes`. Together they catch a large class of runtime errors at compile time."
            }
        ]
    },

    {
        "slug": "python",
        "name": "Python",
        "category": "lang",
        "category_label": "Languages",
        "tab_label": "LANG",
        "tab_color": "#d4886b",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg",
        "description": "Batteries-included, dynamically typed language for scripting, web, and data.",
        "tag": "3.13",
        "source_url": "https://docs.python.org/3/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://docs.python.org/3/tutorial/index.html",
                "content": "Python is a high-level, interpreted, dynamically-typed language with a strong readability culture (PEP 8, PEP 20). It has a huge standard library and a first-class C API, which is why it powers so much scientific and ML tooling.\n\nThe reference implementation is **CPython**, distributed by the Python Software Foundation. Alternatives include PyPy (JIT-compiled, faster), MicroPython (microcontrollers), and Pyodide (WebAssembly).\n\nRun a script with `python file.py`, drop into a REPL with `python`, or run a module with `python -m module`. Comments start with `#`; indentation (usually 4 spaces) defines blocks — not braces."
            },
            {
                "id": "numbers-strings",
                "title": "Numbers and strings",
                "source_url": "https://docs.python.org/3/tutorial/introduction.html",
                "content": "Numeric types are `int` (arbitrary precision), `float` (IEEE-754 double), and `complex`. Division `/` always returns a float; use `//` for floor division and `%` for remainder. `**` is exponent.\n\n```python\n>>> 17 // 3, 17 % 3\n(5, 2)\n>>> 2 ** 10\n1024\n```\n\nStrings are immutable Unicode sequences. Use single or double quotes; triple quotes span lines. Prefer **f-strings** for interpolation:\n\n```python\nname, age = 'Ada', 36\nprint(f'{name} is {age}')  # 'Ada is 36'\nprint(f'{3.14159:.2f}')     # '3.14'\n```\n\nStrings support slicing (`s[1:4]`), concatenation with `+`, and methods like `.split()`, `.strip()`, `.replace()`."
            },
            {
                "id": "containers",
                "title": "Lists, tuples, dicts, sets",
                "source_url": "https://docs.python.org/3/tutorial/datastructures.html",
                "content": "The four built-in containers:\n\n- **list**: ordered, mutable — `[1, 2, 3]`. Methods: `.append`, `.extend`, `.pop`, `.sort`.\n- **tuple**: ordered, immutable — `(1, 2)` or `1, 2`. Often used as fixed-size records.\n- **dict**: key-value, ordered (insertion order since 3.7) — `{'ada': 36}`.\n- **set**: unordered, unique — `{1, 2, 3}`. Supports set algebra: `a & b`, `a | b`, `a - b`.\n\nAll four support comprehensions:\n\n```python\nsquares = [x * x for x in range(10)]\nby_id   = {u['id']: u for u in users}\nunique  = {word.lower() for word in words}\n```\n\nUse `collections.defaultdict` when you want missing keys to auto-initialise, and `collections.Counter` for frequency counts."
            },
            {
                "id": "functions",
                "title": "Functions and typing",
                "source_url": "https://docs.python.org/3/tutorial/controlflow.html#defining-functions",
                "content": "Functions are defined with `def`. Positional, keyword, default, `*args`, and `**kwargs` parameters are all supported.\n\n```python\ndef greet(name: str, *, greeting: str = 'Hello') -> str:\n    return f'{greeting}, {name}!'\n\ngreet('Ada')                    # 'Hello, Ada!'\ngreet('Ada', greeting='Hi')     # keyword-only after *\n```\n\nType hints are annotations only — they aren't enforced at runtime, but tools like `mypy`, `pyright`, and `ruff` check them. Use `list[int]`, `dict[str, int]`, `T | None` (3.10+), and `typing.Protocol` for structural interfaces."
            },
            {
                "id": "async",
                "title": "async / await",
                "source_url": "https://docs.python.org/3/library/asyncio.html",
                "content": "Python's `asyncio` module provides cooperative concurrency for I/O-bound code. Mark a function with `async def` and use `await` to yield control while awaiting a coroutine or future.\n\n```python\nimport asyncio, httpx\n\nasync def fetch(url):\n    async with httpx.AsyncClient() as client:\n        r = await client.get(url)\n        return r.json()\n\nasync def main():\n    results = await asyncio.gather(*(fetch(u) for u in urls))\n\nasyncio.run(main())\n```\n\nCPU-bound work stays on threads or processes (`concurrent.futures`) — `asyncio` doesn't parallelise computation, it multiplexes I/O."
            },
            {
                "id": "packaging",
                "title": "Environments and packaging",
                "source_url": "https://packaging.python.org/en/latest/",
                "content": "Always work inside a virtual environment so project dependencies don't collide:\n\n```bash\npython -m venv .venv\nsource .venv/bin/activate    # Windows: .venv\\Scripts\\activate\npip install -r requirements.txt\n```\n\nModern projects declare metadata and dependencies in **`pyproject.toml`** (PEP 621). Build a distribution with `python -m build`, publish with `twine upload`.\n\nPopular workflow tools: `pip` + `venv` (baseline), `pip-tools` (lockfiles), `poetry` (deps + build + publish), `uv` (very fast Rust-based resolver), `pipx` (install CLI apps in isolated envs)."
            }
        ]
    },

    # =================================================================
    # FRAMEWORKS
    # =================================================================
    {
        "slug": "react",
        "name": "React",
        "category": "frame",
        "category_label": "Frameworks",
        "tab_label": "FRAME",
        "tab_color": "#6bb6ff",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/react/react-original.svg",
        "description": "Library for building user interfaces from components and hooks.",
        "tag": "19",
        "source_url": "https://react.dev",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://react.dev/learn",
                "content": "React is a library for building UIs from **components** — functions that return JSX. Data flows down through **props**; components hold local **state** and re-render when it changes.\n\nReact does not prescribe routing, data fetching, or bundling. Frameworks like **Next.js**, **Remix**, and **Expo Router** provide those. For plain SPAs, `create-react-app` is deprecated — prefer Vite + React or a framework.\n\nModern React (16.8+) is **hooks-first**: class components are legal but no new APIs target them. React 18 added concurrent rendering; React 19 added Server Components and Actions."
            },
            {
                "id": "components",
                "title": "Components, props, and JSX",
                "source_url": "https://react.dev/learn/passing-props-to-a-component",
                "content": "A component is a JavaScript function whose name starts with a capital letter and returns JSX:\n\n```jsx\nfunction Greeting({ name }) {\n  return <h1>Hello, {name}!</h1>;\n}\n\n<Greeting name=\"Ada\" />\n```\n\nJSX is a syntax sugar for `React.createElement(...)`. Curly braces embed any JavaScript expression. Attributes use camelCase (`className`, `onClick`).\n\n**Props are read-only.** Never mutate them. To update state, pass a callback from parent to child. Sibling components can't talk directly — lift state to the closest common ancestor."
            },
            {
                "id": "usestate",
                "title": "useState",
                "source_url": "https://react.dev/reference/react/useState",
                "content": "`useState(initial)` returns a `[value, setValue]` pair. Calling the setter schedules a re-render.\n\n```jsx\nconst [count, setCount] = useState(0);\n<button onClick={() => setCount(c => c + 1)}>+</button>\n```\n\nUse the **functional updater** (`c => c + 1`) whenever the next state depends on the previous one — the arrow captures the latest value, avoiding stale-closure bugs when multiple updates batch.\n\nDeriving values from props/state? Don't store them in state — compute during render. Only store what's genuinely independent."
            },
            {
                "id": "useeffect",
                "title": "useEffect",
                "source_url": "https://react.dev/reference/react/useEffect",
                "content": "`useEffect(setup, deps?)` runs the setup function after the browser has painted, letting a component synchronise with something **outside** React (subscriptions, timers, DOM APIs).\n\n```jsx\nuseEffect(() => {\n  const conn = createConnection(roomId);\n  conn.connect();\n  return () => conn.disconnect();  // cleanup\n}, [roomId]);\n```\n\n- Empty deps `[]` → run once on mount, cleanup on unmount.\n- Deps `[a, b]` → run on mount and any time `a` or `b` change (compared with `Object.is`).\n- No deps at all → run after every render (usually a bug).\n\nIn Strict Mode, React deliberately runs setup → cleanup → setup on mount to surface effects that don't clean up properly. That's why an effect may appear to fire twice in development.\n\nBefore reaching for `useEffect`, ask: am I synchronising with an external system? If not, you likely don't need one — many effect uses are better as event handlers or derived values."
            },
            {
                "id": "context",
                "title": "Context",
                "source_url": "https://react.dev/reference/react/useContext",
                "content": "Context passes a value through the tree without prop-drilling. Create a context, wrap the subtree in a `<Provider value={…}>`, and read with `useContext`.\n\n```jsx\nconst ThemeContext = createContext('light');\n\nfunction App() {\n  return (\n    <ThemeContext.Provider value=\"dark\">\n      <Toolbar />\n    </ThemeContext.Provider>\n  );\n}\n\nfunction Button() {\n  const theme = useContext(ThemeContext);\n}\n```\n\nEvery consumer re-renders when the value changes, so split contexts by concern (e.g. `AuthContext` and `ThemeContext`) instead of one giant object. For heavy read-mostly state, reach for a state library (Zustand, Redux Toolkit) instead."
            },
            {
                "id": "server-components",
                "title": "Server Components (React 19)",
                "source_url": "https://react.dev/reference/rsc/server-components",
                "content": "**React Server Components (RSC)** render on the server only. They can `await` data directly, keep secrets on the server, and ship zero client JavaScript for their own logic — only the resulting UI is streamed to the client.\n\nA Client Component opts in with `'use client'` at the top of the file. It's the only kind that can use `useState`, `useEffect`, browser APIs, or event handlers.\n\n```tsx\n// server component (default in the app router)\nexport default async function Page() {\n  const posts = await db.posts.findAll();\n  return <PostList posts={posts} />;\n}\n```\n\nServer Components require framework support — Next.js App Router and other RSC-aware frameworks. They don't work in a plain SPA."
            }
        ]
    },

    {
        "slug": "nextjs",
        "name": "Next.js",
        "category": "frame",
        "category_label": "Frameworks",
        "tab_label": "FRAME",
        "tab_color": "#6bb6ff",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/nextjs/nextjs-original.svg",
        "description": "React framework with file-based routing, server components, and streaming.",
        "tag": "15",
        "source_url": "https://nextjs.org/docs",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://nextjs.org/docs",
                "content": "Next.js is a full-stack React framework from Vercel. It handles routing, server rendering, streaming, caching, image and font optimisation, and API endpoints — so you focus on components.\n\nTwo routers coexist:\n- **App Router** (`app/`) — the modern, recommended router. Server Components by default, layouts, streaming, Server Actions.\n- **Pages Router** (`pages/`) — the classic router. Still supported, but new features land in the App Router first."
            },
            {
                "id": "routing",
                "title": "App Router file conventions",
                "source_url": "https://nextjs.org/docs/app/getting-started/project-structure",
                "content": "Every folder under `app/` maps to a URL segment. Special files inside each folder define behaviour:\n\n- `page.tsx` — makes the segment publicly routable (renders the UI).\n- `layout.tsx` — persistent shell that wraps children (doesn't remount on navigation).\n- `loading.tsx` — Suspense fallback while `page.tsx` streams.\n- `error.tsx` — error boundary for this segment.\n- `route.ts` — HTTP route handlers (GET/POST/…) instead of a UI page.\n- `not-found.tsx`, `template.tsx`, `default.tsx` — special-case UI.\n\n```\napp/\n  layout.tsx           # root shell\n  page.tsx             # -> /\n  blog/[slug]/page.tsx # -> /blog/:slug\n```"
            },
            {
                "id": "dynamic-routes",
                "title": "Dynamic and parallel routes",
                "source_url": "https://nextjs.org/docs/app/api-reference/file-conventions/dynamic-routes",
                "content": "Bracketed folder names parameterise segments:\n\n- `[slug]` — one segment, e.g. `/blog/hello`.\n- `[...slug]` — catch-all: matches any number of segments.\n- `[[...slug]]` — optional catch-all: matches zero or more.\n\nAccess params via the `params` prop passed to `page.tsx`.\n\nRoute groups `(marketing)` organise files without appearing in the URL, and can host their own `layout.tsx`. Named slots (`@modal`) enable parallel routing — two panes rendered by the same layout — often used to render modals over the underlying page."
            },
            {
                "id": "server-components",
                "title": "Server vs Client Components",
                "source_url": "https://nextjs.org/docs/app/getting-started/server-and-client-components",
                "content": "In the App Router, components are **Server Components by default**. They run on the server, can `await` data, and ship no JS to the client for their own logic.\n\nAdd `'use client'` at the top of a file to opt into a Client Component — required for `useState`, `useEffect`, browser APIs, or event handlers.\n\n```tsx\n// server component\nexport default async function Page() {\n  const posts = await fetch('https://api.example.com/posts').then(r => r.json());\n  return <PostList posts={posts} />;\n}\n\n// client component\n'use client';\nexport function LikeButton() {\n  const [n, set] = useState(0);\n  return <button onClick={() => set(n + 1)}>{n}</button>;\n}\n```\n\nServer Components can render Client Components as children, but not the other way around directly — pass server components in as children/props to keep the tree valid."
            },
            {
                "id": "data-fetching",
                "title": "Data fetching and caching",
                "source_url": "https://nextjs.org/docs/app/getting-started/fetching-data",
                "content": "In server components you can `await fetch()` directly. Next.js extends the standard `fetch` with caching hints:\n\n```tsx\n// dynamic — never cache\nfetch(url, { cache: 'no-store' });\n\n// ISR — cache, revalidate every 60s\nfetch(url, { next: { revalidate: 60 } });\n\n// tag-based revalidation\nfetch(url, { next: { tags: ['posts'] } });\n// then, from a Server Action:\nrevalidateTag('posts');\n```\n\nFor client-side reads, use React's `useEffect` sparingly and prefer libraries like SWR or React Query, or lift the fetch into a server component."
            },
            {
                "id": "server-actions",
                "title": "Server Actions",
                "source_url": "https://nextjs.org/docs/app/getting-started/updating-data",
                "content": "Server Actions let you mutate data without writing a separate API route. Mark a function with `'use server'` and call it from a form or event handler:\n\n```tsx\n// app/todos/actions.ts\n'use server';\nexport async function addTodo(formData: FormData) {\n  const title = formData.get('title') as string;\n  await db.todos.insert({ title });\n  revalidatePath('/todos');\n}\n\n// app/todos/page.tsx\nimport { addTodo } from './actions';\nexport default function Page() {\n  return (\n    <form action={addTodo}>\n      <input name=\"title\" />\n      <button type=\"submit\">Add</button>\n    </form>\n  );\n}\n```\n\nActions run only on the server, are progressively enhanced (work without JS), and can be invoked from client components too."
            }
        ]
    },

    {
        "slug": "nodejs",
        "name": "Node.js",
        "category": "frame",
        "category_label": "Frameworks",
        "tab_label": "FRAME",
        "tab_color": "#6bb6ff",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/nodejs/nodejs-original.svg",
        "description": "The JavaScript runtime for servers, CLIs, and tooling.",
        "tag": "22 LTS",
        "source_url": "https://nodejs.org/docs/latest/api/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://nodejs.org/en/about",
                "content": "Node.js is a JavaScript runtime built on V8, using a non-blocking, event-driven I/O model. A single thread runs your JS code; system calls happen through libuv's thread pool, so the event loop stays responsive even under heavy I/O.\n\nLTS versions are supported for ~30 months (currently Node 22). Odd-numbered releases (21, 23) are short-lived. Install via `nvm` (Unix), `fnm`, or the official installer; avoid the system package manager on production servers so you can pin versions."
            },
            {
                "id": "modules",
                "title": "ESM and CommonJS",
                "source_url": "https://nodejs.org/api/esm.html",
                "content": "Node supports two module systems:\n\n- **ESM** (`import` / `export`) — set `\"type\": \"module\"` in `package.json`, or use the `.mjs` extension. This is the future.\n- **CommonJS** (`require` / `module.exports`) — the historical default, still what most tooling ships as. Files use `.cjs` to force CJS regardless of `package.json`.\n\nInterop: CJS can be `import`-ed from ESM, but the whole module is one default export. Top-level `await` works only in ESM."
            },
            {
                "id": "http",
                "title": "Built-in HTTP server",
                "source_url": "https://nodejs.org/api/http.html",
                "content": "The core `node:http` module ships with everything needed to run a server:\n\n```js\nimport http from 'node:http';\n\nconst server = http.createServer((req, res) => {\n  res.writeHead(200, { 'Content-Type': 'application/json' });\n  res.end(JSON.stringify({ ok: true }));\n});\nserver.listen(3000);\n```\n\nFor real apps you'll want middleware, routing, and body parsing — reach for **Express**, **Fastify**, or **Hono**. Node 18+ also ships `fetch`, `FormData`, and `Blob` globally, so you no longer need `node-fetch`."
            },
            {
                "id": "streams",
                "title": "Streams",
                "source_url": "https://nodejs.org/api/stream.html",
                "content": "Streams process data piece by piece instead of buffering it in memory. Four flavours: Readable, Writable, Duplex, and Transform.\n\nUse `pipeline()` to chain streams safely — it forwards errors and cleans up on failure:\n\n```js\nimport { pipeline } from 'node:stream/promises';\nimport fs from 'node:fs';\nimport zlib from 'node:zlib';\n\nawait pipeline(\n  fs.createReadStream('input.txt'),\n  zlib.createGzip(),\n  fs.createWriteStream('input.txt.gz')\n);\n```\n\nWeb streams (`ReadableStream`, `WritableStream`) are also available and interop with Node streams via `Readable.fromWeb` / `.toWeb`."
            },
            {
                "id": "package-manager",
                "title": "npm and package.json",
                "source_url": "https://docs.npmjs.com/",
                "content": "`package.json` declares project metadata, dependencies, and scripts. Common commands:\n\n- `npm install` — install everything in `dependencies` and `devDependencies`.\n- `npm install <pkg>` — add a dep. `-D` for devDependency, `-g` for global (usually avoid).\n- `npm run <script>` — run a script defined in `\"scripts\"`.\n- `npx <cmd>` — run a package binary without installing.\n\nAlternatives: **pnpm** (fast, content-addressable store), **Yarn**, **Bun**. All three read `package.json` and produce their own lockfile."
            },
            {
                "id": "testing",
                "title": "Built-in test runner",
                "source_url": "https://nodejs.org/api/test.html",
                "content": "Node 20+ ships a built-in test runner (`node:test`) and assertion library (`node:assert`) — no extra deps required for basic testing:\n\n```js\nimport { test } from 'node:test';\nimport assert from 'node:assert/strict';\n\ntest('adds numbers', () => {\n  assert.equal(1 + 2, 3);\n});\n```\n\nRun with `node --test`. Supports `--test-concurrency`, `--test-name-pattern`, snapshot testing, and TAP/JUnit reporters. For larger suites you may still prefer Vitest or Jest for their DX, mocks, and browser-mode features."
            }
        ]
    },

    {
        "slug": "tailwind",
        "name": "Tailwind CSS",
        "category": "frame",
        "category_label": "Frameworks",
        "tab_label": "FRAME",
        "tab_color": "#6bb6ff",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/tailwindcss/tailwindcss-original.svg",
        "description": "Utility-first CSS framework with a design-token system.",
        "tag": "4.0",
        "source_url": "https://tailwindcss.com/docs",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://tailwindcss.com/docs/utility-first",
                "content": "Tailwind is a **utility-first** CSS framework. Instead of writing custom class names and CSS, you compose UIs from small, single-purpose utilities directly in markup. The compiler scans your source and emits only the CSS for utilities you actually use, keeping the shipped stylesheet tiny.\n\nTailwind 4 (2024) is a rewrite: no more `tailwind.config.js` by default, faster engine (~10× rebuilds), first-class CSS variables for every token, and configuration expressed with the `@theme` directive inside CSS."
            },
            {
                "id": "layout",
                "title": "Layout and spacing",
                "source_url": "https://tailwindcss.com/docs/padding",
                "content": "Spacing utilities use a 4px scale by default: `p-1` = 4px, `p-4` = 16px, `p-8` = 32px. Directional variants: `px-`, `py-`, `pt-`, `pr-`, `pb-`, `pl-`, and `space-x-*` for gaps between siblings.\n\n```html\n<div class=\"flex items-center justify-between gap-4 p-4\">\n  <span>Left</span>\n  <span>Right</span>\n</div>\n```\n\nUse `flex`, `grid`, `inline-flex`, or `inline-grid` to switch display mode. Alignment shortcuts: `items-center` (cross axis), `justify-between` (main axis), `place-content-center` for grids."
            },
            {
                "id": "responsive",
                "title": "Responsive design",
                "source_url": "https://tailwindcss.com/docs/responsive-design",
                "content": "Prefix any utility with a breakpoint to apply it from that width up: `sm:` (640px), `md:` (768px), `lg:` (1024px), `xl:` (1280px), `2xl:` (1536px). Tailwind is **mobile-first** — unprefixed utilities apply to all screens.\n\n```html\n<div class=\"grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4\">\n```\n\nOther conditional prefixes: `hover:`, `focus:`, `active:`, `disabled:`, `dark:`, `motion-reduce:`, `[&>li]:` (arbitrary selector), and any custom variant you register."
            },
            {
                "id": "colors",
                "title": "Colors and theming",
                "source_url": "https://tailwindcss.com/docs/colors",
                "content": "Colors use `<utility>-<name>-<shade>` — `bg-slate-900`, `text-red-500`, `border-emerald-200`. Shades run 50 → 950 in 50/100 steps. Named palettes: slate, gray, zinc, neutral, red, orange, amber, yellow, lime, green, emerald, teal, cyan, sky, blue, indigo, violet, purple, fuchsia, pink, rose.\n\nArbitrary values in square brackets when the palette isn't enough: `bg-[#ffcb3c]`, `text-[color:var(--brand)]`. Enable opacity with a `/`: `bg-blue-500/20` for 20% opacity."
            },
            {
                "id": "dark-mode",
                "title": "Dark mode",
                "source_url": "https://tailwindcss.com/docs/dark-mode",
                "content": "Two dark-mode strategies:\n\n- **Media**: follows the OS preference (`prefers-color-scheme`). Default in older versions.\n- **Class**: toggled by adding a `dark` class to `<html>` (or any ancestor). Best when you want a user-controlled toggle.\n\nIn Tailwind 4 pick a strategy in CSS:\n\n```css\n@import 'tailwindcss';\n@custom-variant dark (&:where(.dark, .dark *));\n```\n\nThen prefix any utility with `dark:` — `bg-white dark:bg-slate-900`. Persist the user's choice in localStorage and toggle the class at boot to avoid a flash of the wrong theme."
            },
            {
                "id": "customization",
                "title": "Theming with @theme",
                "source_url": "https://tailwindcss.com/docs/theme",
                "content": "Tailwind 4 uses CSS-native theming via the `@theme` directive. Every token you declare becomes both a CSS variable and a class:\n\n```css\n@import 'tailwindcss';\n@theme {\n  --color-brand: #ffcb3c;\n  --color-ink: #10131c;\n  --font-display: 'Space Grotesk', sans-serif;\n  --breakpoint-3xl: 120rem;\n}\n```\n\nNow `bg-brand`, `text-ink`, `font-display`, and the `3xl:` prefix all work. You can also namespace: `--color-*`, `--spacing-*`, `--font-*`, `--radius-*`."
            }
        ]
    },

    {
        "slug": "django",
        "name": "Django",
        "category": "frame",
        "category_label": "Frameworks",
        "tab_label": "FRAME",
        "tab_color": "#6bb6ff",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/django/django-plain.svg",
        "description": "Batteries-included Python web framework — ORM, admin, auth, forms.",
        "tag": "5.1",
        "source_url": "https://docs.djangoproject.com/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://docs.djangoproject.com/en/5.1/intro/overview/",
                "content": "Django is a high-level Python web framework that includes an ORM, admin panel, auth system, forms, migrations, templating, caching, i18n, and hardened security defaults out of the box. It's opinionated toward productivity — the \"batteries included\" philosophy.\n\nStart a project with `django-admin startproject site` and an app with `python manage.py startapp blog`. A **project** is the deployable unit; **apps** are reusable pieces of functionality (a blog, a store, an auth backend)."
            },
            {
                "id": "models",
                "title": "Models and migrations",
                "source_url": "https://docs.djangoproject.com/en/5.1/topics/db/models/",
                "content": "Models declare the database schema in Python. Django introspects them to generate SQL and migrations.\n\n```python\nfrom django.db import models\n\nclass Post(models.Model):\n    title = models.CharField(max_length=200)\n    body = models.TextField()\n    author = models.ForeignKey('auth.User', on_delete=models.CASCADE)\n    created_at = models.DateTimeField(auto_now_add=True)\n\n    class Meta:\n        ordering = ['-created_at']\n```\n\nCreate a migration with `python manage.py makemigrations`, apply with `migrate`. Migrations are versioned Python files — commit them to git."
            },
            {
                "id": "views-urls",
                "title": "Views and URL routing",
                "source_url": "https://docs.djangoproject.com/en/5.1/topics/http/urls/",
                "content": "A view takes a `HttpRequest` and returns a `HttpResponse`. URLs are declared in `urls.py`:\n\n```python\n# blog/views.py\nfrom django.shortcuts import render\ndef post_list(request):\n    posts = Post.objects.filter(published=True)\n    return render(request, 'blog/list.html', {'posts': posts})\n\n# blog/urls.py\nfrom django.urls import path\nurlpatterns = [\n    path('', post_list, name='post-list'),\n    path('<int:pk>/', post_detail, name='post-detail'),\n]\n```\n\nClass-based views (`ListView`, `DetailView`, `CreateView`) cut boilerplate for standard CRUD. For JSON APIs, add **Django REST Framework** or **django-ninja**."
            },
            {
                "id": "orm",
                "title": "The ORM",
                "source_url": "https://docs.djangoproject.com/en/5.1/topics/db/queries/",
                "content": "QuerySets are lazy, chainable, and cacheable. They don't hit the DB until you iterate them, slice with an index, or `len()` them.\n\n```python\nPost.objects.filter(published=True).order_by('-created_at')[:10]\nPost.objects.filter(title__icontains='python').count()\n```\n\nWatch out for **N+1** queries — accessing `.author` on 100 posts fires 100 extra queries. Fix with:\n- `select_related('author')` — SQL JOIN for one-to-one and forward foreign keys.\n- `prefetch_related('tags')` — second query for many-to-many and reverse relations, no N+1.\n\nAggregate with `.annotate(...)` and `.aggregate(...)`. For raw SQL, use `.raw()` or `connection.cursor()`."
            },
            {
                "id": "admin",
                "title": "The admin site",
                "source_url": "https://docs.djangoproject.com/en/5.1/ref/contrib/admin/",
                "content": "Register a model to get a full CRUD UI with search, filters, and inline editing:\n\n```python\nfrom django.contrib import admin\nfrom .models import Post\n\n@admin.register(Post)\nclass PostAdmin(admin.ModelAdmin):\n    list_display = ('title', 'author', 'created_at', 'published')\n    list_filter = ('published', 'author')\n    search_fields = ('title', 'body')\n    date_hierarchy = 'created_at'\n```\n\nCreate a superuser with `python manage.py createsuperuser`. The admin is meant for staff — don't expose it to end users; put it behind auth and consider changing the default `/admin/` URL."
            },
            {
                "id": "forms-security",
                "title": "Forms and security",
                "source_url": "https://docs.djangoproject.com/en/5.1/topics/forms/",
                "content": "Django Forms validate incoming data and render HTML controls. `ModelForm` derives fields from a model automatically.\n\n```python\nfrom django import forms\nfrom .models import Post\nclass PostForm(forms.ModelForm):\n    class Meta:\n        model = Post\n        fields = ['title', 'body']\n```\n\nSecurity defaults you get for free: CSRF middleware on every POST, XSS-safe template autoescaping, SQL injection protection via the ORM, clickjacking protection via `X-Frame-Options`, and PBKDF2 password hashing. Serve behind HTTPS in production and set `SECURE_HSTS_SECONDS`, `SECURE_SSL_REDIRECT`, `CSRF_COOKIE_SECURE`, and `SESSION_COOKIE_SECURE`."
            }
        ]
    },

    # =================================================================
    # DATABASES
    # =================================================================
    {
        "slug": "mongodb",
        "name": "MongoDB",
        "category": "db",
        "category_label": "Databases",
        "tab_label": "DB",
        "tab_color": "#7fd4a8",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/mongodb/mongodb-original.svg",
        "description": "Document database with a flexible schema and rich aggregation.",
        "tag": "7.0",
        "source_url": "https://www.mongodb.com/docs/manual/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://www.mongodb.com/docs/manual/introduction/",
                "content": "MongoDB is a general-purpose document database. Data is stored as **BSON** documents (a superset of JSON with binary types and dates) inside **collections**, which live inside **databases**.\n\nDocuments are self-describing — no fixed schema — but you can enforce validation rules and unique indexes. Replica sets provide HA; sharded clusters provide horizontal scale. Most managed usage runs on **MongoDB Atlas**."
            },
            {
                "id": "crud",
                "title": "CRUD operations",
                "source_url": "https://www.mongodb.com/docs/manual/crud/",
                "content": "The Node.js driver mirrors the mongo shell:\n\n```js\n// insert\nawait db.collection('users').insertOne({ email: 'ada@x.com', age: 36 });\n\n// read\nconst adults = await db.collection('users')\n  .find({ age: { $gte: 18 } })\n  .sort({ age: -1 }).limit(10).toArray();\n\n// update\nawait db.collection('users').updateOne(\n  { email: 'ada@x.com' },\n  { $set: { age: 37 }, $inc: { logins: 1 } }\n);\n\n// delete\nawait db.collection('users').deleteMany({ status: 'archived' });\n```\n\nAll writes go through the query language operators (`$set`, `$inc`, `$push`, `$pull`, `$addToSet`). Bulk writes (`bulkWrite`) batch many operations into one round-trip."
            },
            {
                "id": "aggregation",
                "title": "Aggregation pipeline",
                "source_url": "https://www.mongodb.com/docs/manual/aggregation/",
                "content": "The aggregation pipeline transforms documents through ordered stages. Common stages: `$match` (filter), `$group`, `$project` (reshape), `$sort`, `$limit`, `$lookup` (join), `$unwind`.\n\n```js\ndb.orders.aggregate([\n  { $match: { status: 'paid', createdAt: { $gte: last30d } } },\n  { $group: { _id: '$customerId', total: { $sum: '$amount' }, n: { $sum: 1 } } },\n  { $sort: { total: -1 } },\n  { $limit: 100 }\n]);\n```\n\nStages that filter/sort should come **first** so subsequent stages process fewer documents and can use indexes."
            },
            {
                "id": "indexes",
                "title": "Indexes",
                "source_url": "https://www.mongodb.com/docs/manual/indexes/",
                "content": "Indexes trade write cost and disk space for read speed. Single-field, compound, multikey (arrays), text, geospatial, and TTL indexes are supported.\n\nCompound indexes follow the **ESR rule** — put fields used for **E**quality first, then **S**ort, then **R**ange. So for the query\n\n```js\ndb.orders.find({ status: 'paid' }).sort({ createdAt: -1 })\n```\n\nthe right index is `{ status: 1, createdAt: -1 }`.\n\nUse `db.collection.explain('executionStats').find(...)` to confirm the query used the index (`IXSCAN`, not `COLLSCAN`)."
            },
            {
                "id": "schema-design",
                "title": "Schema design",
                "source_url": "https://www.mongodb.com/docs/manual/data-modeling/",
                "content": "Model your data based on how you **access** it, not on normalisation rules from SQL.\n\n- **Embed** when data is accessed together, updated together, and bounded in size (e.g. a user's shipping address).\n- **Reference** when data is shared, unbounded, or updated independently (e.g. authors and their posts).\n- Denormalise deliberately — copying frequently-read fields into related documents is normal and fast.\n\nAvoid unbounded arrays inside a document — they hit BSON's 16 MB document limit and slow updates. When in doubt, extract them into their own collection with a foreign key."
            },
            {
                "id": "transactions",
                "title": "Transactions",
                "source_url": "https://www.mongodb.com/docs/manual/core/transactions/",
                "content": "Single-document writes are always atomic. Multi-document ACID transactions are supported on replica sets (4.0+) and sharded clusters (4.2+):\n\n```js\nconst session = client.startSession();\ntry {\n  await session.withTransaction(async () => {\n    await accounts.updateOne({ _id: a }, { $inc: { bal: -100 } }, { session });\n    await accounts.updateOne({ _id: b }, { $inc: { bal:  100 } }, { session });\n  });\n} finally {\n  await session.endSession();\n}\n```\n\nKeep transactions short — long-running ones hold locks and hurt throughput. When your workload needs many multi-doc transactions, revisit the schema."
            }
        ]
    },

    {
        "slug": "postgresql",
        "name": "PostgreSQL",
        "category": "db",
        "category_label": "Databases",
        "tab_label": "DB",
        "tab_color": "#7fd4a8",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/postgresql/postgresql-original.svg",
        "description": "Feature-rich relational database with strong ACID guarantees.",
        "tag": "16",
        "source_url": "https://www.postgresql.org/docs/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://www.postgresql.org/docs/current/intro-whatis.html",
                "content": "PostgreSQL is a mature, open-source, object-relational database. It supports full ACID transactions, MVCC (readers don't block writers), stored procedures in multiple languages, JSONB, full-text search, arrays, ranges, and a huge ecosystem of extensions (PostGIS for geospatial, pgvector for embeddings, TimescaleDB for time series, pg_partman for partitioning).\n\nRun locally via Docker: `docker run -e POSTGRES_PASSWORD=dev -p 5432:5432 postgres:16`. Popular managed offerings: Amazon RDS/Aurora, Google Cloud SQL, Supabase, Neon, Crunchy Bridge."
            },
            {
                "id": "queries",
                "title": "Everyday SQL",
                "source_url": "https://www.postgresql.org/docs/current/sql.html",
                "content": "```sql\nSELECT id, email\nFROM users\nWHERE created_at > now() - interval '7 days'\nORDER BY created_at DESC\nLIMIT 20;\n\nINSERT INTO posts (title, body) VALUES ('Hi', '…') RETURNING id, created_at;\n\nUPDATE users SET verified = true WHERE id = 1 RETURNING *;\n\nDELETE FROM sessions WHERE expires_at < now();\n```\n\n`RETURNING` gives you the affected rows in the same round-trip — very handy when you'd otherwise need a second `SELECT`. Use CTEs (`WITH foo AS (…)`) to keep complex queries readable."
            },
            {
                "id": "joins",
                "title": "Joins",
                "source_url": "https://www.postgresql.org/docs/current/tutorial-join.html",
                "content": "- `INNER JOIN` — rows matching in both tables (drops non-matches).\n- `LEFT JOIN` — all rows from the left, matching rows from the right (or NULLs).\n- `FULL JOIN` — all rows from both sides.\n- `LATERAL` — the right side can reference columns from the left; great for per-row subqueries.\n\n```sql\nSELECT u.email, count(o.id) AS orders\nFROM users u\nLEFT JOIN orders o ON o.user_id = u.id\nGROUP BY u.email;\n```\n\nAlways join on indexed columns — join keys without indexes force sequential scans."
            },
            {
                "id": "indexes",
                "title": "Indexes and EXPLAIN",
                "source_url": "https://www.postgresql.org/docs/current/indexes-types.html",
                "content": "Index types:\n- **B-tree** — default; equality and range comparisons.\n- **GIN** — arrays, `jsonb`, and full-text search.\n- **GiST** — geometric/geospatial data and range types.\n- **BRIN** — huge, naturally-ordered tables (append-only time series) at a fraction of the size.\n- **Hash** — equality-only (rarely needed).\n\nUse `EXPLAIN ANALYZE` to see the **actual** plan and per-node timings. A `Seq Scan` on a big table is a red flag — probably a missing index or non-sargable predicate. Partial indexes (`WHERE deleted_at IS NULL`) shrink the index and speed up hot queries."
            },
            {
                "id": "jsonb",
                "title": "JSONB",
                "source_url": "https://www.postgresql.org/docs/current/datatype-json.html",
                "content": "`jsonb` stores JSON in a decomposed binary format — slightly slower to write than `json`, much faster to read/query. Prefer `jsonb` unless you specifically need to preserve key order and whitespace.\n\n```sql\nCREATE TABLE events (id bigserial PRIMARY KEY, data jsonb);\nCREATE INDEX events_data_gin ON events USING GIN (data);\n\n-- get a field as JSON: ->  and as text: ->>\nSELECT data->>'user_id' FROM events;\n\n-- containment (uses the GIN index): @>\nSELECT * FROM events WHERE data @> '{\"type\":\"signup\"}';\n```\n\nUse jsonb for semi-structured payloads (event logs, webhook bodies). Frequently-queried fields deserve real columns — the type system helps you."
            },
            {
                "id": "transactions",
                "title": "Transactions and isolation",
                "source_url": "https://www.postgresql.org/docs/current/transaction-iso.html",
                "content": "Every statement runs inside a transaction; wrap multiple statements in `BEGIN … COMMIT` (or `ROLLBACK`) to make them atomic.\n\nIsolation levels: `READ COMMITTED` (default), `REPEATABLE READ`, and `SERIALIZABLE`. Under `REPEATABLE READ` you see a consistent snapshot for the entire transaction; under `SERIALIZABLE` concurrent transactions look as if they ran one after another, and Postgres may retry-abort with a serialization error.\n\nUse `SELECT … FOR UPDATE` to lock rows you're about to modify. Use `ON CONFLICT (…) DO UPDATE` for atomic upserts."
            }
        ]
    },

    # =================================================================
    # CLOUD & DEVOPS
    # =================================================================
    {
        "slug": "docker",
        "name": "Docker",
        "category": "cloud",
        "category_label": "Cloud & DevOps",
        "tab_label": "CLOUD",
        "tab_color": "#c99bf0",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/docker/docker-original.svg",
        "description": "Container platform for building, shipping, and running applications.",
        "tag": "27",
        "source_url": "https://docs.docker.com/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://docs.docker.com/get-started/docker-overview/",
                "content": "Docker packages an app together with its OS-level dependencies into a **container**. Containers are lightweight (they share the host kernel), start in milliseconds, and run identically on your laptop, CI, and production.\n\nCore concepts:\n- **Image** — a read-only template built from a `Dockerfile`.\n- **Container** — a running instance of an image.\n- **Registry** — a place to store and share images (Docker Hub, GHCR, ECR)."
            },
            {
                "id": "dockerfile",
                "title": "Dockerfile basics",
                "source_url": "https://docs.docker.com/reference/dockerfile/",
                "content": "A `Dockerfile` is a script of layer-producing instructions:\n\n```dockerfile\nFROM node:22-alpine\nWORKDIR /app\nCOPY package*.json ./\nRUN npm ci --omit=dev\nCOPY . .\nEXPOSE 3000\nCMD [\"node\", \"server.js\"]\n```\n\nOrder from **least-changing to most-changing** so the build cache reuses layers on rebuild — copying `package*.json` and installing deps before copying source is the classic pattern. Use a `.dockerignore` to keep `node_modules`, `.git`, and secrets out of the image."
            },
            {
                "id": "commands",
                "title": "Everyday commands",
                "source_url": "https://docs.docker.com/reference/cli/docker/",
                "content": "- `docker build -t myapp .` — build image from the current directory.\n- `docker run -p 3000:3000 --name web myapp` — start a container, map port 3000.\n- `docker run -it --rm alpine sh` — one-shot shell in an ephemeral container.\n- `docker ps` — list running; `docker ps -a` — include stopped.\n- `docker logs -f <id>` — tail container logs.\n- `docker exec -it <id> sh` — shell into a running container.\n- `docker image prune -a` — reclaim disk from unused images."
            },
            {
                "id": "compose",
                "title": "Docker Compose",
                "source_url": "https://docs.docker.com/compose/",
                "content": "Compose defines multi-container apps in `compose.yaml`:\n\n```yaml\nservices:\n  web:\n    build: .\n    ports: [\"3000:3000\"]\n    environment:\n      DATABASE_URL: postgres://dev:dev@db:5432/app\n    depends_on: [db]\n  db:\n    image: postgres:16\n    environment: { POSTGRES_PASSWORD: dev }\n    volumes: [pgdata:/var/lib/postgresql/data]\n\nvolumes:\n  pgdata:\n```\n\n`docker compose up -d` starts everything in the background; `docker compose logs -f`, `docker compose down` stop and clean up. Services can reach each other by service name (`db` here) on the internal network."
            },
            {
                "id": "multi-stage",
                "title": "Multi-stage builds",
                "source_url": "https://docs.docker.com/build/building/multi-stage/",
                "content": "Use multiple `FROM` stages to keep the runtime image small — build with a full toolchain, copy only artifacts into a slim runtime.\n\n```dockerfile\nFROM node:22 AS build\nWORKDIR /app\nCOPY . .\nRUN npm ci && npm run build\n\nFROM node:22-alpine\nWORKDIR /app\nCOPY --from=build /app/dist ./dist\nCOPY --from=build /app/package.json ./\nRUN npm ci --omit=dev\nCMD [\"node\", \"dist/server.js\"]\n```\n\nThe final image doesn't contain source, dev dependencies, or the build cache — often 5–20× smaller."
            },
            {
                "id": "networking-volumes",
                "title": "Networking and volumes",
                "source_url": "https://docs.docker.com/engine/network/",
                "content": "Containers on the same **network** can reach each other by service name. Compose creates a default bridge network per project.\n\nPublish a port to the host with `-p HOST:CONTAINER` (`-p 8080:80`). Bind-mount a host directory with `-v /host/path:/container/path`; use named volumes (`-v pgdata:/var/lib/postgresql/data`) for durable state that Docker manages.\n\nSecrets (API keys, DB passwords) belong in environment variables via a `.env` file, not baked into images."
            }
        ]
    },

    {
        "slug": "aws",
        "name": "AWS Basics",
        "category": "cloud",
        "category_label": "Cloud & DevOps",
        "tab_label": "CLOUD",
        "tab_color": "#c99bf0",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/amazonwebservices/amazonwebservices-plain-wordmark.svg",
        "description": "Cloud platform — start with a small set of core services.",
        "tag": "core",
        "source_url": "https://docs.aws.amazon.com/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html",
                "content": "AWS is Amazon's cloud platform — hundreds of services covering compute, storage, database, networking, ML, and more. Everything is grouped into **Regions** (geographic areas like `us-east-1`) and **Availability Zones** (isolated data centres inside a region).\n\nStart small — a handful of services covers most workloads. Learn IAM before anything else, then EC2 or Lambda for compute, S3 for storage, RDS or DynamoDB for data. Bill surprises come from forgotten NAT gateways, idle load balancers, and cross-AZ traffic — set a budget alert in Cost Explorer on day one."
            },
            {
                "id": "iam",
                "title": "IAM — identity and access",
                "source_url": "https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html",
                "content": "IAM controls **who** can do **what** on **which resources**. Core concepts:\n- **User** — a human or service with long-lived credentials.\n- **Group** — a set of users sharing permissions.\n- **Role** — an identity assumed temporarily (by an EC2 instance, Lambda, or a federated identity).\n- **Policy** — a JSON document granting or denying permissions.\n\nFollow **least privilege**: grant only the actions required. Prefer Roles over long-lived access keys — instance profiles for EC2, execution roles for Lambda, OIDC for GitHub Actions. Enable MFA on the root account and never use its credentials for day-to-day work."
            },
            {
                "id": "ec2",
                "title": "EC2 — compute",
                "source_url": "https://docs.aws.amazon.com/ec2/",
                "content": "EC2 provides virtual machines (\"instances\"). You choose:\n- An **AMI** (Amazon Machine Image) — the OS + preinstalled software.\n- An **instance type** — CPU/RAM/network (e.g. `t3.small`, `m6i.large`, `c7g.xlarge`).\n- A **VPC** and subnet.\n- A **security group** — the instance-level firewall.\n\nStart with T-series (burstable, cheap) for dev and M/C/R families for production. Use **Auto Scaling Groups** behind an **Application Load Balancer** for horizontally-scaled fleets, and **Spot Instances** for fault-tolerant batch work at up to 90% off."
            },
            {
                "id": "s3",
                "title": "S3 — object storage",
                "source_url": "https://docs.aws.amazon.com/s3/",
                "content": "S3 stores files (\"objects\") in **buckets**. Bucket names are globally unique across all of AWS. Objects are addressed by key (a path-like string). Practically unlimited storage; **11 nines** of durability.\n\n```bash\naws s3 cp ./file.txt s3://my-bucket/path/file.txt\naws s3 sync ./dist s3://my-bucket/ --delete\n```\n\nStorage classes reduce cost for cold data: Standard-IA, Glacier Instant Retrieval, Glacier Deep Archive. Enable Versioning and Object Lock for compliance. **Never** make a bucket public unless it's genuinely a public asset host — use CloudFront with an Origin Access Identity for static sites."
            },
            {
                "id": "lambda",
                "title": "Lambda — serverless functions",
                "source_url": "https://docs.aws.amazon.com/lambda/",
                "content": "Lambda runs functions on demand, no servers to manage. You pay per invocation and GB-second of runtime — free tier: 1M invocations + 400k GB-s per month.\n\nTypical triggers: API Gateway (HTTP), S3 (object created), EventBridge (cron/events), SQS (queue), DynamoDB streams.\n\n```js\nexport const handler = async (event) => {\n  return { statusCode: 200, body: JSON.stringify({ ok: true }) };\n};\n```\n\nKeep functions single-purpose and stateless — persist state in DynamoDB or S3. Cold-start latency depends on runtime (Node/Python fastest; Java/.NET slowest); provisioned concurrency removes it at extra cost."
            },
            {
                "id": "databases-networking",
                "title": "Databases and networking",
                "source_url": "https://docs.aws.amazon.com/rds/",
                "content": "- **RDS** — managed relational (PostgreSQL, MySQL, MariaDB, Oracle, SQL Server). **Aurora** is AWS's own MySQL/Postgres-compatible engine with faster storage.\n- **DynamoDB** — managed NoSQL key-value/document store. Serverless mode scales to zero and back automatically.\n- **ElastiCache** — Redis/Memcached.\n\nNetworking basics: every account gets a default **VPC** in each region. Subnets are AZ-scoped. **Route tables** connect subnets to the internet gateway (public) or a NAT gateway (private). Cross-region traffic is expensive — colocate services in a single region unless you have a real HA requirement."
            }
        ]
    },

    # =================================================================
    # APIs & PROTOCOLS
    # =================================================================
    {
        "slug": "rest-apis",
        "name": "REST APIs",
        "category": "api",
        "category_label": "APIs & Protocols",
        "tab_label": "API",
        "tab_color": "#f0a3c9",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/swagger/swagger-original.svg",
        "description": "Resource-oriented HTTP API design — methods, status codes, versioning.",
        "tag": "guide",
        "source_url": "https://developer.mozilla.org/en-US/docs/Glossary/REST",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://developer.mozilla.org/en-US/docs/Glossary/REST",
                "content": "REST (Representational State Transfer) is an architectural style for networked APIs, defined by Roy Fielding's 2000 dissertation. Clients act on **resources** — nouns identified by URIs — using standard HTTP verbs. REST doesn't require JSON specifically, but almost all modern REST APIs use it.\n\nKey constraints: client-server separation, statelessness (each request contains everything needed to process it), cacheability, and a uniform interface. Real-world APIs relax some of these — HATEOAS in particular is rarely fully implemented."
            },
            {
                "id": "verbs",
                "title": "HTTP methods",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods",
                "content": "- `GET /users` — list, `GET /users/123` — read one. **Safe** (no side effects) and **idempotent**.\n- `POST /users` — create a resource. **Not** idempotent — a retry may create a duplicate. Use idempotency keys for critical endpoints.\n- `PUT /users/123` — replace the entire resource. **Idempotent**.\n- `PATCH /users/123` — partial update. Usually a JSON body of changed fields (or JSON Patch, RFC 6902).\n- `DELETE /users/123` — remove. **Idempotent** — deleting an already-deleted resource returns 204 or 404.\n\nUse the right verb — proxies, caches, and clients treat safe/idempotent methods differently."
            },
            {
                "id": "status-codes",
                "title": "Status codes",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status",
                "content": "- **2xx** success: 200 OK (body), 201 Created (include `Location: /new/resource`), 202 Accepted (async), 204 No Content.\n- **3xx** redirect: 301 permanent, 302/307 temporary, 304 Not Modified (conditional GET).\n- **4xx** client error: 400 Bad Request, 401 Unauthorized (no/invalid auth), 403 Forbidden (auth OK, permission denied), 404 Not Found, 405 Method Not Allowed, 409 Conflict, 422 Unprocessable Entity (validation), 429 Too Many Requests.\n- **5xx** server error: 500 Internal Server Error, 502/503/504 gateway/service issues.\n\nNever return 200 with `{ \"error\": \"...\" }` — clients can't tell success from failure without parsing the body."
            },
            {
                "id": "design",
                "title": "Resource design",
                "source_url": "https://developer.mozilla.org/en-US/docs/Glossary/REST",
                "content": "Model URIs around **nouns**, not verbs. Use plural collection names. Keep nesting shallow — one level is usually enough:\n\n```\nGET    /orders\nPOST   /orders\nGET    /orders/{id}\nPATCH  /orders/{id}\nPOST   /orders/{id}/refunds     # good\nPOST   /createOrderRefund       # bad — verb in URI\n```\n\nReturn the full created/updated resource in `POST`/`PATCH` responses so clients don't need a follow-up `GET`. Use consistent pagination (`?limit=20&cursor=…`), consistent error shapes (RFC 7807 `application/problem+json` is a good pick), and document with OpenAPI so tooling can generate SDKs and mocks."
            },
            {
                "id": "versioning-auth",
                "title": "Versioning and auth",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Authentication",
                "content": "**Versioning** — pick a strategy on day one and stick with it. Common approaches:\n- URI (`/v1/users`) — simplest, most visible.\n- Media type (`Accept: application/vnd.acme.v1+json`) — cleaner but harder to test in a browser.\n- Header (`X-Api-Version: 1`) — pragmatic middle ground.\n\n**Auth** for REST APIs:\n- `Authorization: Bearer <jwt>` — most common; JWT or opaque token issued by your auth server.\n- `Authorization: Basic <base64(user:pass)>` — only over HTTPS, only for machine-to-machine.\n- API keys via header (`X-Api-Key`) — for server-side integrations.\n\nRotate secrets, rate-limit auth endpoints, and log denied requests."
            },
            {
                "id": "caching",
                "title": "Caching",
                "source_url": "https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching",
                "content": "HTTP caching is the fastest optimisation you can make. Two mechanisms:\n\n- **Freshness** — `Cache-Control: max-age=60, public` says \"reuse this response for 60 seconds without asking\". `s-maxage` targets shared caches (CDN). `private` marks a response as user-specific.\n- **Validation** — `ETag: \"abc123\"` (opaque) and `Last-Modified` let a client revalidate with `If-None-Match` / `If-Modified-Since` and receive `304 Not Modified` if unchanged.\n\nSet `Vary: Accept, Accept-Encoding, Authorization` so caches don't mix responses for different clients. For rapidly-changing user data, prefer short TTLs + ETags to no caching."
            }
        ]
    },

    {
        "slug": "graphql",
        "name": "GraphQL",
        "category": "api",
        "category_label": "APIs & Protocols",
        "tab_label": "API",
        "tab_color": "#f0a3c9",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/graphql/graphql-plain.svg",
        "description": "Query language and runtime for APIs — ask for exactly what you need.",
        "tag": "spec",
        "source_url": "https://graphql.org/learn/",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://graphql.org/learn/",
                "content": "GraphQL is a query language for APIs plus a runtime for fulfilling those queries with your data. Clients send a single request specifying exactly which fields they want; the server returns exactly that shape — no over-fetching, no under-fetching.\n\nOne endpoint, POST-based (`/graphql`), responses always `{ data, errors }`. GraphQL is transport-agnostic in principle but HTTP is dominant. The spec is stewarded by the GraphQL Foundation; the reference JavaScript implementation is `graphql-js`, and Apollo Server and GraphQL Yoga are the most-used Node servers."
            },
            {
                "id": "schema",
                "title": "Schema and types",
                "source_url": "https://graphql.org/learn/schema/",
                "content": "The schema is a contract between client and server. It declares object types, fields, and the entry points `Query`, `Mutation`, and `Subscription`.\n\n```graphql\ntype User {\n  id: ID!\n  email: String!\n  posts: [Post!]!\n}\n\ntype Query {\n  me: User\n  user(id: ID!): User\n}\n\ntype Mutation {\n  createPost(title: String!, body: String!): Post!\n}\n```\n\n`!` marks non-null. `[Post!]!` means \"a non-null list of non-null Post values\". Scalars: `Int`, `Float`, `String`, `Boolean`, `ID`. Add your own with custom scalars for dates, JSON, etc."
            },
            {
                "id": "queries-mutations",
                "title": "Queries and mutations",
                "source_url": "https://graphql.org/learn/queries/",
                "content": "Clients send a document describing the fields they want:\n\n```graphql\nquery UserWithPosts($id: ID!) {\n  user(id: $id) {\n    email\n    posts(first: 5) {\n      id\n      title\n    }\n  }\n}\n```\n\nVariables (`$id`) are passed alongside the query. Use fragments to share selection sets:\n\n```graphql\nfragment PostSummary on Post { id title createdAt }\nquery { posts { ...PostSummary } }\n```\n\nMutations look the same but under the `mutation` operation type and typically return the affected resource."
            },
            {
                "id": "resolvers",
                "title": "Resolvers",
                "source_url": "https://graphql.org/learn/execution/",
                "content": "Every field on every type has a **resolver** — a function `(parent, args, context, info) => value`. Missing resolvers fall back to `parent[fieldName]`.\n\n```js\nconst resolvers = {\n  Query: {\n    user: (_, { id }, ctx) => ctx.db.users.findById(id),\n  },\n  User: {\n    posts: (user, _, ctx) => ctx.db.posts.findByUser(user.id),\n  },\n};\n```\n\nBeware the **N+1** problem: for a list of N users, `User.posts` runs N queries. Fix with **DataLoader**, which batches identical requests in the same tick and caches per-request."
            },
            {
                "id": "subscriptions",
                "title": "Subscriptions",
                "source_url": "https://graphql.org/learn/subscriptions/",
                "content": "Subscriptions push updates to clients over a persistent connection — WebSocket (usually via the `graphql-ws` protocol) or Server-Sent Events. Ideal for chat, live counters, and notifications.\n\n```graphql\nsubscription {\n  messageAdded(roomId: \"42\") {\n    id\n    text\n    author { name }\n  }\n}\n```\n\nBackends fan out messages via a pub/sub layer (Redis pub/sub, PostgreSQL LISTEN/NOTIFY, or Kafka). Keep subscriptions focused on real-time deltas — big initial loads should still use queries."
            },
            {
                "id": "advantages-tradeoffs",
                "title": "Advantages and trade-offs",
                "source_url": "https://graphql.org/learn/thinking-in-graphs/",
                "content": "**Wins**: exactly-what-you-need shapes, strong typing, one round-trip for multi-resource views, self-documenting via introspection, great tooling (GraphiQL, Codegen, TypeGraphQL).\n\n**Trade-offs**:\n- Caching is harder than REST — the URL doesn't identify the response. Solutions: persisted queries, HTTP GET for queries, or per-field caching in the client (Apollo, urql, Relay).\n- File uploads need a spec extension (`graphql-multipart-request-spec`).\n- Query complexity attacks are real — deploy depth/complexity limits and rate limiting.\n- REST is often simpler for public, CDN-cacheable, cache-first APIs.\n\nMany modern stacks mix both — REST for public/CDN-heavy endpoints, GraphQL for internal complex reads."
            }
        ]
    },

    # =================================================================
    # TOOLS
    # =================================================================
    {
        "slug": "git",
        "name": "Git",
        "category": "tool",
        "category_label": "Tools",
        "tab_label": "TOOL",
        "tab_color": "#9aa6c9",
        "logo_url": "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/git/git-original.svg",
        "description": "Distributed version control — branching, merging, everyday commands.",
        "tag": "2.46",
        "source_url": "https://git-scm.com/doc",
        "sections": [
            {
                "id": "overview",
                "title": "Overview",
                "source_url": "https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control",
                "content": "Git is a distributed version control system. Every clone is a full repository with complete history — no central server is needed for most operations, so commits, branches, diffs, and blame all work offline.\n\nGit stores content as **snapshots**, not diffs, addressed by SHA-1 (SHA-256 in newer repos). Configure your identity once per machine:\n\n```bash\ngit config --global user.name  \"Your Name\"\ngit config --global user.email \"you@example.com\"\ngit config --global init.defaultBranch main\n```"
            },
            {
                "id": "everyday",
                "title": "Everyday commands",
                "source_url": "https://git-scm.com/docs",
                "content": "```\ngit status                # what changed, what's staged\ngit add <file>            # stage changes\ngit add -p                # stage hunks interactively\ngit commit -m 'msg'       # snapshot with a message\ngit log --oneline --graph # readable history\ngit diff                  # unstaged changes\ngit diff --staged         # staged changes\ngit push                  # send commits to remote\ngit pull --rebase         # get new commits, replay yours on top\ngit fetch                 # download without merging\n```\n\nCommit small, focused units. Write imperative-mood subjects (\"Add login\", not \"Added login\") and use the body to explain *why*."
            },
            {
                "id": "branching",
                "title": "Branching and merging",
                "source_url": "https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell",
                "content": "Branches in Git are just movable pointers to commits — cheap to create, cheap to delete.\n\n```\ngit switch -c feature/x    # create + switch\ngit switch main            # switch\ngit merge feature/x        # merge feature/x into current branch\ngit branch -d feature/x    # delete a merged branch\ngit branch -D feature/x    # force-delete\n```\n\n`git switch` and `git restore` (2.23+) replaced the two very different modes of `git checkout` — prefer them for clarity."
            },
            {
                "id": "rebase-merge",
                "title": "Rebase vs merge",
                "source_url": "https://git-scm.com/docs/git-rebase",
                "content": "- `git merge` keeps history intact and creates a merge commit.\n- `git rebase` replays your commits on top of another branch, producing a linear history.\n\nRule of thumb: **rebase your local, unpushed work; merge shared branches.** Never rebase a branch someone else may have based work on — you rewrite the SHAs and force them to fix up.\n\nInteractive rebase (`git rebase -i main`) lets you squash, reorder, edit, drop, and reword commits before pushing — great for cleaning up a PR before review."
            },
            {
                "id": "undo",
                "title": "Undoing things",
                "source_url": "https://git-scm.com/book/en/v2/Git-Basics-Undoing-Things",
                "content": "- `git restore <file>` — discard unstaged changes in the working tree.\n- `git restore --staged <file>` — unstage (opposite of `git add`).\n- `git commit --amend` — rewrite the last commit (message and/or contents).\n- `git revert <sha>` — create a **new** commit that undoes another. Safe on shared branches.\n- `git reset --soft <sha>` — move HEAD, keep changes staged.\n- `git reset --hard <sha>` — move HEAD **and** discard everything. Destructive.\n- `git reflog` — history of where HEAD has been. Your safety net when a reset goes wrong."
            },
            {
                "id": "collaboration",
                "title": "Remotes and collaboration",
                "source_url": "https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes",
                "content": "```\ngit remote -v                              # list remotes\ngit remote add origin git@github.com:...   # add a remote\ngit push -u origin main                    # push and set upstream\ngit clone <url>                            # copy a repo\n```\n\nWork in feature branches, open a **pull request** (or merge request) for review. Use `git stash` to shelve unfinished work when you need to switch branches. Tags mark releases (`git tag -a v1.0 -m 'release'; git push --tags`)."
            }
        ]
    }
]
