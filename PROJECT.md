# Jarvis — Project Foundation

This document is the base for Jarvis. It captures the product intent, the real requirements, architecture ideas, main components, and technology options. It is not a phased specification, a backlog, or a locked implementation plan.

Suggestions from the original notes and from similar systems are included as options. They can change as the project is built.

Prices and free-tier limits below were checked in late December 2026. They are planning figures, not a contract. Recheck vendor pages before committing.

---

## 1. What Jarvis is

Jarvis is a personal assistant and **second brain**, designed for daily use on a phone.

The user speaks or types in natural language. Jarvis can:

- save events, reminders, facts, and notes
- answer questions about anything that was recorded
- reply in **text and voice**
- respond quickly, even when heavier work continues in the background

The core loop is simple: **capture easily, retrieve reliably, and look up what is due when asked**.

Jarvis is a conversational agent with tools. The user does not manage folders, forms, or query syntax. They talk to the assistant the way they would talk to a person who keeps their notes.

Memory is the reason Jarvis exists. Conversation is how it should feel. Saving and retrieving information must not turn Jarvis into a command shell for a database. The assistant should follow the thread, react like a person, ask a short question when something is unclear, and use memory as part of a natural exchange.

---

## 2. Requirements vs implementation ideas

The original notes mix product needs with one possible way to build them. This section separates the two.

### 2.1 Requirements

These are the product goals. They should stay true even if the stack changes.

**Capture**

- Accept natural language, by voice or text.
- Store future events and dates: appointments, deadlines, schedules.
- Store reminders with a time: tomorrow, next week, or a specific date and hour.
- Retrieve due items on request, for example “tem alguma coisa pra essa semana?”. Proactive push notifications are not required in the first version.
- Store facts and things that happened, including later updates when a fact changes.
- Store general notes: recipes, lists, ideas, references.
- Treat capture as explicit enough to be safe, without requiring a command every time:
  - ordinary talk such as “tô cansado hoje” stays conversation; Jarvis may reply, and does not save it as a note
  - important unsolicited information such as “semana que vem tenho consulta marcada no médico” is a capture candidate
  - if it is clearly worth storing, save it and say so
  - if it is not clear, ask “quer que eu anote?” instead of guessing

**Retrieval**

- Find information by meaning, not only by exact words.
- Find information by time period, for example “what happened last week?”.
- List everything in a category, for example all recipes, without depending only on a semantic top-K search.
- Answer questions from stored memory, with enough context to be useful.

**Conversation and audio**

- Understand spoken input through speech-to-text.
- Reply with natural speech through text-to-speech.
- Keep text as a visual companion to audio.
- Default replies are spoken. Text remains available as support.
- Default language is Portuguese. Default timezone is Brazil.
- Feel like a real conversation: follow-ups, clarifications, acknowledgements, and ordinary talk, not only save/retrieve commands.

**Experience**

- Be usable every day from a phone.
- Feel immediate: the user should get a reply soon after sending a message, even if indexing or conflict checks are still running.
- Stay inexpensive to run for personal use. Monthly paid services should stay low.
- Local computer runs are only for development. The project is complete only when Jarvis answers from the phone with the computer off, on an always-on host.
- Accept only the owner’s Telegram account in the first client.
- Prepare the backend for a later phone client that does not require opening Telegram.
- Keep backend and client security strong. The codebase will be public on GitHub.

**Memory quality**

- Keep the original user content.
- Support updates, corrections, and deactivation of outdated facts.
- Prefer current facts when answering “what is true now?”, while still being able to recover history when asked.
- Permanently deleting a record from the database always requires explicit confirmation. Other actions do not.

### 2.2 Implementation ideas, not requirements

These appeared in the original notes or are common in similar products. They are reasonable options, not fixed decisions.

| Idea from the notes | Why it is only an idea |
| --- | --- |
| LangGraph as the agent orchestrator | The requirement is an agent that can use tools. Jarvis will use Pydantic AI. |
| Telegram or WhatsApp as the first interface | The first client is Telegram. Later surfaces can still change. |
| Whisper via Groq or OpenAI | The first STT choice is Groq `whisper-large-v3-turbo`, with a possible later move to Groq `whisper-large-v3`. |
| OpenAI TTS or ElevenLabs | The first TTS choice is Google Cloud TTS, with Cartesia as the fallback. |
| Hot path / cold path split | This is a strong architecture pattern for low perceived latency, not a product requirement in itself. |
| PostgreSQL + pgvector, possibly on Supabase | The storage choice is PostgreSQL + pgvector on Supabase Free. |
| A specific table shape (`category`, `event_date`, `reminder_at`, `is_active`, `embedding`) | These fields match the product, but the schema can be designed later. |
| Cron polling `reminder_at` | Only needed if reminders later become proactive push messages. In the first version, reminders are retrieved when the user asks. |
| Google Calendar sync | Out of the first version. Jarvis keeps its own events and reminders. |
| The initial tool list (`enqueue_note`, `create_reminder`, `search_notes`, `list_by_category`, `delete_or_update`) | The agent needs write, read, update, and reminder capabilities. Tool names and boundaries can change. |
| PWA, React Native, Flutter, iOS Shortcuts, Android Tasker | These are later interface options. |

---

## 3. Product goals

Jarvis should make it easy to get information out of the user’s head and back again later, while still feeling like someone you can talk to.

1. **Capture without friction.** One spoken or typed message should be enough to save something.
2. **Understand intent.** The assistant should tell a reminder from a fact, a note, a question, or ordinary conversation. Important unsolicited facts should be saved or confirmed, not ignored.
3. **Remember over time.** Stored information should remain findable weeks or months later.
4. **Retrieve in more than one way.** Semantic search, time filters, and complete category lists should all work.
5. **Stay current.** If a fact changes, the new version should become the active one without erasing history.
6. **Reply quickly.** Confirmation and answers should arrive with low perceived delay.
7. **Speak and listen.** Voice is the default output. Text is always available as support.
8. **Talk naturally.** Follow-ups, small talk, and clarifying questions belong in the same conversation as memory actions.
9. **Answer what is due.** Reminders and events should be easy to retrieve by day, week, or date, using Brazil time.
10. **Stay personal and affordable.** This is a private memory system for one person. Running cost should stay low.
11. **Stay available from the phone.** Development can happen on a computer. Daily use cannot depend on that computer being on.
12. **Stay private even if the code is public.** Only the owner can use Jarvis. Secrets never live in the repository.

---

## 4. Similar systems and what they teach

Jarvis sits in a crowded space. The useful lesson is not to copy one product, but to notice recurring patterns.

### 4.1 Commercial second-brain and capture apps

| System | What it does | Relevant lesson for Jarvis |
| --- | --- | --- |
| [Mem](https://get.mem.ai/) | AI notes with hybrid search and chat over personal knowledge | Retrieval works best when keyword search, semantic search, and deterministic lookup are combined. |
| [Khoj](https://github.com/ai-khoj/khoj) | Open-source second brain with semantic search, chat, and multiple clients | A backend can serve several interfaces. Search quality improves with embedding retrieval plus reranking. |
| [Saner.AI](https://www.saner.ai/) | Turns thoughts into notes, tasks, reminders, and calendar events | Capture and organization can happen in one conversational pass. |
| [SecondBrain](https://secondbrainmemory.com/) | Voice-first capture that files notes and creates events/reminders | Phone-first voice capture is a real usage pattern, especially away from a desk. |
| [Saydo](https://www.usesaydo.com/), [RYX](https://ryxapp.com/), [Yobu](https://www.getyobu.in/) | Voice planners with reminders and calendar sync | Spoken plans often contain several items. Confirmation, undo, and calendar sync matter. |
| [NoteTalker](https://talkwithyournotes.com/) | Local-first notes with RAG, voice, reminders, and tools | Hybrid search and an agent with tools can live in one personal system. |
| [Limitless / Rewind](https://www.limitless.ai/) | Passive capture of screen and audio, then RAG over that history | Always-on recording is a different product. Jarvis is explicit capture: the user chooses what to save. |

### 4.2 Open-source personal assistants

Several self-hosted projects already combine a chat interface, memory, and reminders:

- [evva-ai](https://github.com/lacasoft/evva-ai): Telegram/WhatsApp assistant with pgvector memory, Groq Whisper, BullMQ reminders, and a gateway/worker split.
- [bark-personal](https://github.com/tsurbs/bark-personal): Telegram agent with Postgres + pgvector and scheduled reminders.
- [Motivi-Ai](https://github.com/Timur-marii8st/Motivi-Ai): Telegram assistant with layered memory, calendar, and voice transcription.
- [Edda](https://github.com/knoxgraeme/edda): LangGraph assistant with typed pgvector memory and cron reminders.
- [agent-second-brain](https://github.com/smixs/agent-second-brain) and [iva-agent](https://github.com/smixs/iva-agent): Telegram capture into a long-term personal vault, with voice notes and scheduled routines.

The recurring stack in this family is:

- a messaging bot as the phone interface
- an LLM agent with tools
- PostgreSQL + pgvector for memory
- a queue or scheduler for background work and reminders
- a fast STT API for voice notes

### 4.3 Agent memory systems

Dedicated memory layers are useful references even if Jarvis stores memory itself.

- [Mem0](https://docs.mem0.ai/core-concepts/how-it-works) extracts durable facts, deduplicates them, embeds them, and retrieves with semantic, keyword, entity, and temporal signals.
- [Zep / Graphiti](https://arxiv.org/html/2501.13956) treats memory as a temporal knowledge graph. New facts can invalidate older ones instead of deleting history.

Jarvis needs a simpler version of the same idea: keep source text, extract useful structure, mark outdated facts inactive, and retrieve with more than one signal.

### 4.4 Patterns that show up again and again

1. **Hybrid retrieval beats vector search alone.** Semantic search finds paraphrases. Keyword search finds names and exact phrases. SQL filters answer “all recipes” and “last week”.
2. **Write fast, enrich later.** Confirming a capture does not need embeddings, tags, or conflict checks to finish first.
3. **Facts have time.** “I live in Recife” can become false later. Current answers should prefer active facts.
4. **Reminders can be pull or push.** Many assistants fire a notification at the due time. Jarvis can also store the due time and answer when asked, which is enough for the first version.
5. **Phone access often starts in a messenger.** Telegram is especially common because bots are free, voice messages are native, and later proactive messages are possible after the user starts the chat.
6. **Voice on a messenger is usually turn-based.** The user sends a complete voice note, the system transcribes it, then replies. Live streaming voice is more relevant for a later dedicated app.
7. **The best assistants still converse.** Capture tools sit behind a chat that can continue, clarify, and react. A memory system that only confirms writes feels like a form, not an assistant.

---

## 5. Architecture ideas

### 5.1 Overall shape

A practical architecture for Jarvis is a small backend with four responsibilities:

1. receive messages from Telegram
2. understand intent and call tools when needed
3. store and retrieve memory
4. run slow enrichment work outside the reply path

```text
Telegram (text / voice note)
        |
        v
   Telegram gateway
   (owner user id only)
        |
        +--> STT if the input is audio
        |
        v
   Pydantic AI agent
        |
        +--> conversation, with or without tools
        |
        +--> fast tools: search, list due items, create reminder, confirm write
        |
        +--> enqueue slow work: embed, tag, conflict check
        |
        v
   Reply in text + default TTS voice
        |
        v
   Background worker
        |
        v
   Supabase Postgres + pgvector
```

### 5.2 Fast path and background path

The original notes describe a **hot path** and a **cold path**. This is a good default for Jarvis.

**Fast path**

- receive text or a finished voice note
- transcribe audio if needed
- let the agent decide whether this is conversation, a memory action, or both
- for a write: persist the raw item quickly and confirm
- for a read: search and answer
- synthesize speech by default

**Background path**

- generate embeddings
- extract tags, category refinements, and structured metadata
- detect whether a new fact updates an older one

This split is common in voice-agent and personal-assistant systems: the user-facing loop should not wait on work that can finish a moment later.

A useful rule:

- if the user needs the result in order to hear a correct answer, the work stays on the fast path
- if the user only needs a confirmation, the heavy work can move to the background

Search is usually on the fast path. Embedding a newly saved note is usually on the background path. Creating a reminder is usually on the fast path, because the due time must be stored before the confirmation is trustworthy.

Ordinary conversation with no memory action should stay on the fast path and skip storage work.

### 5.3 Agent and tools

The agent is the decision layer. It receives the current message, recent conversation, and tool results, then either answers or calls a tool.

Jarvis will use **Pydantic AI** in **Python**. That is enough for one conversational agent with a small tool set, typed inputs, and message history across turns.

A starting capability set, independent of exact tool names:

| Capability | Purpose | Typical timing |
| --- | --- | --- |
| Save memory | Store a note, fact, or event from natural language | Fast persist, background enrichment |
| Create reminder | Resolve “amanhã às 9” into a due timestamp in Brazil time and store it | Fast |
| Search memory | Hybrid lookup by meaning, keywords, date, and category | Fast |
| List by category or period | Deterministic listing that does not depend on top-K retrieval, including “o que tem essa semana?” | Fast |
| Update or deactivate | Correct a note, move a date, or mark an old fact inactive | Fast or background, depending on complexity |
| Permanently delete | Remove a record from the database only after explicit confirmation | Fast, gated |
| Schedule follow-up work | Hand enrichment to a worker | Fast enqueue |

Tools should stay quiet unless they help. Many turns need no tool at all: a greeting, a follow-up, a joke, a clarification, or “what did you mean?”.

### 5.4 Conversation, not only commands

Jarvis is a second brain, and it is also a conversation.

The user should be able to talk the way they would talk to a person:

- “anota que troquei o filtro hoje” is a capture
- “quando foi isso mesmo?” is a follow-up that depends on the previous turn
- “valeu, e o que eu tenho essa semana?” continues the same thread and looks up due items
- “não, era o filtro do ar, não o da água” is a correction in context
- “tô cansado hoje” is ordinary talk: Jarvis may reply, and does not file it
- “semana que vem tenho consulta marcada no médico” is important even without “anota”: save it, or ask “quer que eu anote?” if unsure

Design implications:

- Keep recent conversation history and pass it back to the agent on every turn.
- Resolve pronouns and references from that history before searching memory.
- Do not force every message through a save or search tool.
- Spoken replies should sound like speech: short, direct, and in Portuguese.
- If capture intent is unclear, ask “quer que eu anote?” instead of guessing a write.
- If capture intent is clear, save and confirm, even when the user did not say “anota”.
- Memory actions can happen inside a conversation without announcing internal tool names or database language.

Pydantic AI already supports this shape: the agent can answer directly, call tools when needed, and continue from stored message history.

### 5.5 Memory model

Jarvis should store more than chat transcripts.

A useful memory item has:

- the original text
- a type or category: event, reminder, fact, note
- timestamps: created at, occurred at, event date, reminder due at
- validity: active or superseded
- optional tags and structured metadata
- an embedding for semantic search
- a link back to the conversation turn that created it

Two layers are worth keeping distinct:

- **source records**: what the user actually said or wrote
- **derived memory**: summaries, tags, embeddings, and extracted facts

If extraction is wrong, the source record is still there.

When a fact changes, the older record can be marked inactive and linked to the new one. That supports both “where do I live now?” and “where did I live before?”.

Deactivation is not deletion. Permanent removal from the database is a separate action and always asks for confirmation first.

### 5.6 Retrieval

Jarvis should not rely on one retrieval method.

| Question type | Better retrieval method |
| --- | --- |
| “Qual era aquela receita com coco?” | Semantic + keyword search |
| “Quando eu troquei o filtro da água?” | Semantic search plus date metadata |
| “O que aconteceu semana passada?” | Time-range query |
| “Tem alguma coisa pra essa semana?” | Time-range query over reminders and events |
| “Lista todas as minhas receitas” | Direct category listing |
| “Qual é meu endereço atual?” | Active facts first, then semantic search |

A strong default is hybrid search in one database:

- vector similarity for meaning
- full-text search for exact terms
- SQL filters for category, dates, and active status

Pinned or always-relevant personal facts can also be injected into the prompt without waiting for retrieval, if they are small and stable.

### 5.7 Voice pipeline

On Telegram, the usual flow is:

1. user sends a voice note
2. gateway downloads the audio
3. Groq Whisper returns text, with Portuguese as the expected language
4. the agent runs on that text
5. the reply text is shown
6. Google Cloud TTS produces audio, because voice is the default reply

For this turn-based flow, batch STT is enough. Streaming STT matters more if a later app listens live.

Latency comes from the sum of STT, model/tool time, and TTS. Fast providers help, but the architecture still needs to avoid putting embeddings on that path.

Spoken replies should stay short. Long lists are easier to read as text, with audio used for the summary.

Telegram voice notes are typically OGG/Opus. TTS output usually needs conversion to a Telegram-friendly voice format before `sendVoice`.

### 5.8 Reminders as stored items, retrieved on request

In the first version, a reminder is a stored item with a due time. Jarvis does not need to wake up and message the user at that time.

The user asks, and Jarvis looks it up:

- “tem alguma coisa pra essa semana?”
- “o que eu tenho amanhã?”
- “me lembra o que ficou pra sexta”

The important product behavior is:

- resolve relative times against Brazil time when the reminder is saved
- retrieve due items by day, week, or date when asked
- allow later changes: reschedule, cancel, mark done

This keeps reminders inside the same retrieval path as events and notes. A scheduler, poller, or delayed job queue is only needed later if Jarvis should push a message at the due time.

Google Calendar is out of the first version. Events and reminders live in Jarvis itself.

### 5.9 Interface

The first client is a **Telegram bot**. It already lives on the phone and supports text, voice notes, and notifications. Only the owner’s Telegram user id is accepted.

The backend should still not be glued to Telegram internals. The gateway translates Telegram messages into a common internal request: user, text or audio, timestamp, and reply preferences. After Telegram works, a phone client that opens with one or two taps can reuse the same backend, with its own authentication.

---

## 6. Main components

| Component | Role |
| --- | --- |
| **Telegram gateway** | Receives text and voice notes from the owner only, sends text and voice replies. |
| **Speech-to-text** | Groq Whisper turns voice notes into Portuguese text. Starts with `whisper-large-v3-turbo`. |
| **Pydantic AI agent** | Holds the conversation, interprets intent, and calls tools only when needed. |
| **Tool layer** | The only path for reads and writes against memory and reminders. |
| **Memory store** | Supabase Free PostgreSQL + pgvector: notes, facts, events, reminders, metadata, and embeddings. |
| **Retrieval service** | Hybrid search, time filters, and complete listings. |
| **Background worker** | Embeddings, enrichment, and conflict checks. |
| **Text-to-speech** | Google Cloud TTS turns reply text into Portuguese audio. Cartesia is the fallback. |

Conversation history is also a component. The agent needs recent turns to resolve “isso”, “o mesmo de ontem”, and follow-up corrections.

---

## 7. Decided stack and remaining options

### 7.1 Decided

| Decision | Choice |
| --- | --- |
| First client | Telegram |
| Backend language | Python |
| Agent runtime | Pydantic AI |
| Default reply mode | Voice, with text as support |
| Default language | Portuguese |
| Default timezone | Brazil |
| Google Calendar | Not in the first version |
| Reminders | Stored with a due time and retrieved when asked. No proactive push in the first version. |
| Permanent delete | Always requires explicit confirmation |
| Other actions | No extra confirmation required |
| STT | Start with Groq `whisper-large-v3-turbo`. Move to Groq `whisper-large-v3` if Portuguese accuracy is not good enough. |
| TTS | Test Google Cloud TTS first. Keep Cartesia as the fallback. |
| Database | Supabase Free: PostgreSQL + pgvector, preferably in São Paulo (`sa-east-1`) |
| Bot runtime | Develop on a local computer. Done means always-on hosting, usable from the phone with the computer off. |
| Model access | Provider-agnostic. Pydantic AI can call direct APIs or a router such as OpenRouter. No model is locked yet. |
| Capture policy | Conversation stays conversation. Important unsolicited facts are saved, or confirmed with “quer que eu anote?” when unclear. |
| Access | First client: owner Telegram user id only. Later clients need their own auth. |
| Code | Public on GitHub. Secrets stay out of the repository. |
| Cost posture | Personal use; keep monthly paid services low |

Brazil has more than one timezone. The practical default is `America/Sao_Paulo` unless a later setting says otherwise.

### 7.2 Data store

Jarvis will use **Supabase Free**: hosted PostgreSQL with pgvector. That keeps relational records, SQL listings, full-text search, and vectors in one place, at $0/month for personal use.

Official [Supabase pricing](https://supabase.com/pricing) and [free-project pausing docs](https://supabase.com/docs/guides/platform/free-project-pausing), checked in late December 2026:

| Free-plan item | Limit / behavior |
| --- | --- |
| Price | $0 / month |
| Database | Dedicated Postgres, 500 MB database size |
| Compute | Shared CPU, 500 MB RAM |
| pgvector | Available as the `vector` extension |
| Active projects | 2 |
| Pausing | After 1 week of inactivity |
| Automatic backups | Not included |
| Point-in-time recovery | Not included |
| Egress | 5 GB |

A small personal corpus fits in 500 MB. Thousands of notes plus embeddings are well below that. Vector data counts against the same 500 MB.

Daily Jarvis use should keep the project awake. Supabase says a few database requests a day over the previous week is usually enough. If the project sits unused for a week, it pauses. Data is kept, and the project can be restored from the dashboard.

Because Free has no automatic backups, Jarvis should keep its own periodic dump of the memory store.

The Telegram bot still needs a host that can receive messages. Supabase is the database, not the bot runtime. Prefer the São Paulo region (`sa-east-1`) when creating the project.

Supabase Pro at about $25/month is not needed unless the free limits become a real constraint.

### 7.3 Queue and scheduling

| Option | Fit |
| --- | --- |
| Redis + a job queue such as RQ or Celery | Clear split between API and workers |
| Postgres-backed queue | Fewer moving parts for a small personal system |
| In-process background tasks | Fine for an early prototype, weaker once retries matter |

In the first version, the queue is only for background enrichment. Reminder delivery does not need a scheduler. Redis is optional.

### 7.4 Speech-to-text

Telegram sends a finished voice note, so batch transcription is the right mode. Jarvis will start with **Groq Whisper**.

Official Groq prices, checked on the [Speech to Text docs](https://console.groq.com/docs/speech-to-text) and model pages:

| Model | Price | Per minute | Per second | 10-second minimum charge |
| --- | --- | --- | --- | --- |
| `whisper-large-v3-turbo` | **$0.04 / hour** | $0.000667 | $0.00001111 | $0.000111 |
| `whisper-large-v3` | **$0.111 / hour** | $0.00185 | $0.00003083 | $0.000308 |

The audio does **not** need to be longer than 10 seconds. Groq accepts files as short as 0.01 seconds. The 10-second rule is only a **billing minimum**: a 4-second voice note is transcribed normally and charged as 10 seconds. Audio above 10 seconds is billed by actual duration.

Personal estimate: 20 voice notes a day, 20 seconds each, 30 days = 12,000 seconds = **3.333 hours/month**.

| Model | Monthly STT cost at that volume |
| --- | --- |
| `whisper-large-v3-turbo` | 3.333 × $0.04 = **$0.13** |
| `whisper-large-v3` | 3.333 × $0.111 = **$0.37** |

Even if every note were billed only at the 10-second minimum, 600 requests/month would be 6,000 billed seconds = 1.667 hours: **$0.07** on turbo and **$0.19** on large-v3. Real notes are often longer than 10 seconds, so the 3.333-hour estimate is the more useful one.

Plan:

- Start with `whisper-large-v3-turbo`. It is faster and costs $0.04/hour.
- If Brazilian Portuguese, names, or informal speech come out wrong too often, switch the same Groq endpoint to `whisper-large-v3` at $0.111/hour.
- Pass `language=pt`.
- Keep the STT client behind a small interface so the model name can change without rewriting the bot.

Groq’s free tier is limited, around 100 requests/day and 2 hours of audio/day as of late December 2026. Paid usage is still only cents per month at personal volume.

### 7.5 Text-to-speech

Voice is the default reply, so TTS cost and Portuguese naturalness matter more than STT. Jarvis will **test Google Cloud TTS first** and keep **Cartesia as the fallback**.

Personal estimate: 30 spoken replies a day, about 150 characters each, 30 days = **135,000 characters/month**.

#### Google Cloud TTS

Official [Google Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing). Billing must be enabled even to use the free monthly quota. `pt-BR` voices exist for Chirp 3 HD, Neural2, WaveNet, and Standard.

| Voice family | Free characters / month | Price after free quota | Cost at 135,000 chars/month |
| --- | --- | --- | --- |
| Chirp 3 HD | 1,000,000 | $0.00003 / character = **$30 / 1 million** | **$0** |
| Neural2 | 1,000,000 | $0.000016 / character = **$16 / 1 million** | **$0** |
| WaveNet | 4,000,000 | $0.000004 / character = **$4 / 1 million** | **$0** |
| Standard | 4,000,000 | $0.000004 / character = **$4 / 1 million** | **$0** |

Chirp 3 HD is the Google family to test first: it is the most natural, supports `pt-BR`, and the 1 million free characters cover personal volume with a wide margin. If replies grew to 1.2 million characters in a month, the extra 200,000 would cost 200,000 × $0.00003 = **$6**.

WaveNet is the cheaper Google fallback inside the same API if Chirp is unnecessary. Neural2 sits between them.

#### Cartesia, fallback

Official [Cartesia pricing](https://www.cartesia.ai/pricing). Sonic TTS costs **1 credit per character**, about 750–800 credits per minute of audio. Brazilian Portuguese voices are available.

| Plan | Monthly price | Included credits | Approx. TTS minutes | Fit for 135,000 chars/month |
| --- | --- | --- | --- | --- |
| Free | $0 | 20,000 | ~27 min | Not enough if every reply is spoken |
| Pro | $5 | 100,000 | ~133 min | Slightly short of 135,000 characters |
| Startup | $49 | 1,250,000 | ~1,667 min | Far more than personal use needs |

If Pro overages are enabled, extra usage is **$65 per 1 million credits**. Covering 135,000 characters on Pro would mean 35,000 extra credits × $0.000065 = **$2.28**, for a total of about **$7.28/month**. Unused paid credits can roll over up to 2× the monthly allowance.

Cartesia is the backup if Google’s Portuguese voices do not sound natural enough. It is faster and often more conversational, but it is no longer free at Jarvis’s default voice volume.

Plan:

- Test Google Cloud TTS with `pt-BR` Chirp 3 HD voices.
- Keep replies short. TTS cost and latency both grow with spoken length.
- If Google is not good enough, switch the TTS adapter to Cartesia.
- Hide TTS behind a small interface, same as STT.

### 7.6 Models

Jarvis needs two model roles:

1. **Conversation / tools.** Understand Portuguese, keep a natural thread, decide when to save or ask, call tools, and write a short spoken reply.
2. **Embeddings.** Turn notes and queries into vectors for semantic search in pgvector.

No conversation model or embedding model is locked. The useful requirement is the ability to switch models without rewriting the agent.

#### Where models can be connected

[Pydantic AI is model-agnostic](https://pydantic.dev/docs/ai/models/overview/). The agent can change provider by changing a model string such as `google:...`, `openai:...`, `anthropic:...`, `groq:...`, `openrouter:...`, or `gateway/openai:...`.

| Access path | What it gives | Trade-off |
| --- | --- | --- |
| Direct provider APIs | Lowest hop count, native features, pay the provider | One account and key per vendor. Switching still usually means one config change in Pydantic AI. |
| [OpenRouter](https://openrouter.ai/pricing) | One API key, 800+ models, pin a model or provider | Extra party in the request path. Standard card top-ups add **5.5%**, with a **$0.80 minimum**. A $5 top-up therefore costs $5.80. Inference itself is billed at provider list price. |
| [Pydantic AI Gateway](https://pydantic.dev/ai-gateway) | One gateway key, spend limits, model strings such as `gateway/anthropic:...` | Built-in providers add a **5%** markup on Personal/Team. Bring-your-own-key routing has no markup. Another party sees the prompts. |
| LiteLLM | Self-hosted or library gateway across many providers | More control, more ops. Less useful while Jarvis is one personal backend. |
| Local models via Ollama | No per-token bill, data stays on the host | Needs more RAM than a cheap always-on box. Tool use and Portuguese conversation still need a real test. |

The practical setup is: keep Pydantic AI as the switch, and compare the shortlist below on the same Portuguese conversations. Direct keys avoid a router fee. OpenRouter or the Pydantic gateway are useful if switching among many vendors matters more than the extra hop.

Changing the conversation model does not require rebuilding memory. Changing the embedding model does: the stored vectors have to be regenerated.

A stronger model can be used later for background extraction. The conversation path should stay on a fast, inexpensive model that still handles tools and Portuguese well.

#### Conversation model options

Prices below are official list prices per 1 million tokens, checked in late December 2026. They are a shortlist for testing, not a ranking.

| Model | Provider | Input / output | Why it is on the list | Watch-outs |
| --- | --- | --- | --- | --- |
| [GPT-6 Luna](https://developers.openai.com/api/docs/pricing) | OpenAI | **$0.10 / $0.50** | Lowest-cost current OpenAI chat model on the list | Portuguese conversation and tool use still need a side-by-side test. |
| [Claude Haiku 5.5](https://www.anthropic.com/pricing) | Anthropic | **$0.10 / $0.50** | Same price band as Luna | Compare natural Portuguese and tool calls on the same prompts. |
| [Gemini 3.1 Flash-Lite](https://ai.google.dev/gemini-api/docs/pricing) | Google | **$0.25 / $1.50** | Low-cost Google model; free tier exists | Free-tier prompts may be used to improve Google products. Prefer the paid tier for personal memory. Thinking tokens, if enabled, bill as output. |
| [Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/pricing) | Google | **$0.30 / $2.50** | Newer Flash-Lite | Output is more expensive than 3.1 Flash-Lite. Same free-tier and thinking-token caveats. |
| [Gemini 3.8 Flash](https://ai.google.dev/gemini-api/docs/pricing) | Google | **$0.75 / $3.75** through 31 Dec 2026, then **$1.50 / $7.50** from 1 Jan 2027 | Higher-capability Flash model | Plan with the January price. Thinking tokens bill as output and can raise the real bill. |
| [gpt-oss-20b](https://console.groq.com/docs/models) | Groq | **$0.17 / $0.36** | Fast open model, same vendor as the STT choice | Tool-call reliability needs a real test. |
| [gpt-oss-120b](https://console.groq.com/docs/models) | Groq | **$0.33 / $0.71** | Larger Groq open model | Same tool-use test needed. |

This table is a test shortlist, not a ranking. A cheaper model is only better if it actually understands the conversation and calls tools correctly.

Larger models such as GPT-6 Terra / Sol or Claude Sonnet cost more. They are optional later upgrades if the shortlist fails a real task, not the starting assumption.

What to test, in Portuguese:

- follow a multi-turn conversation, including small talk
- distinguish ordinary talk from a capture candidate
- call a small tool set without inventing arguments
- resolve “amanhã”, “semana que vem”, and “sexta” against Brazil time
- write a short reply that sounds speakable

Pick the model that passes those checks at an acceptable monthly cost. If two models pass, price, latency, and data-use terms can decide.

#### Embedding options

Embeddings are cheap at personal volume. Quality in Portuguese matters more than the token price. Changing the embedding model later means re-embedding the corpus, so the first choice should be tested on real notes.

| Model | Price | Dimensions | Notes |
| --- | --- | --- | --- |
| [OpenAI `text-embedding-3-small`](https://developers.openai.com/api/docs/models/text-embedding-3-small) | **$0.02 / 1M tokens** | 1,536 default | Cheap and widely used. OpenAI reports improved multilingual retrieval versus `ada-002`. Still test Brazilian Portuguese notes. |
| [OpenAI `text-embedding-3-large`](https://developers.openai.com/api/docs/models/text-embedding-3-large) | **$0.13 / 1M tokens** | 3,072 default, can be shortened | OpenAI describes it as the more capable model for English and non-English tasks. Full 3,072 dims need pgvector `halfvec` or a reduced dimension. |
| [Voyage `voyage-4-lite`](https://docs.voyageai.com/docs/embeddings) | **$0.02 / 1M**, first **200 million tokens free** | 256 / 512 / 1,024 default / 2,048 | Low price, optimized for latency and cost. Check Jarvis notes before locking it. |
| [Voyage `voyage-4`](https://docs.voyageai.com/docs/embeddings) | **$0.06 / 1M**, first 200 million tokens free | same dimension options | Voyage describes this one as optimized for general-purpose and multilingual retrieval. |
| [Google `gemini-embedding-001`](https://ai.google.dev/gemini-api/docs/embeddings) | **$0.15 / 1M** paid; free tier exists | 128–3,072, recommend 768 / 1,536 / 3,072 | Text-only Gemini embedding. Free tier may use data to improve products. Prefer paid for personal memory. Non-3,072 vectors need manual normalization. |
| [Google `gemini-embedding-2`](https://ai.google.dev/gemini-api/docs/pricing) | **$0.20 / 1M** text tokens paid; free tier exists | 128–3,072, recommend 768 / 1,536 / 3,072 | Newer Gemini embedding, documented for 100+ languages. Text queries need the recommended task prefix. Not compatible with `001` vectors. |
| Local models such as EmbeddingGemma or Qwen embeddings | $0 API | often 768 | No token bill. Need RAM on the always-on host. Useful if privacy outweighs ops. |

For Supabase Free and a 500 MB database, 768 or 1,536 dimensions are the comfortable range. Do not choose an embedding model from price alone.

### 7.7 Hosting

Development can run on a local computer. That is not the finished system. Jarvis is done only when the phone can reach it with the computer off, on an always-on host.

The database stays on Supabase Free. Prefer the São Paulo region (`sa-east-1`) so memory stays close to the user. The bot process is a separate host: it receives Telegram updates, calls STT/LLM/TTS, and talks to Supabase.

No cheap host honestly offers 100% availability. The requirement is practical always-on: the process stays up, restarts after reboot, and does not sleep between messages. A sleeping free tier fails that bar, even if it is cheap.

Telegram can use long polling or a webhook. Long polling works without a public inbound URL, but the process still has to stay running. A later phone client will need HTTPS on that same host.

#### Options and costs

Prices checked in late December 2026. Recheck before buying. Brazilian cards also add IOF and FX spread on USD invoices.

| Option | Always-on? | Typical monthly cost | Fit for Jarvis |
| --- | --- | --- | --- |
| Local computer | Only while the PC is on | $0 | Development and testing only. |
| [DigitalOcean](https://www.digitalocean.com/pricing/droplets) 512 MiB / 1 GiB droplet | Yes | **$4 / $6** | Simple VPS. No Brazil region; closest is US East. Fine for a Telegram bot. |
| [Fly.io](https://docs.fly.io/about/pricing) shared-cpu-1x | Yes, if auto-stop is disabled | **$3.69** for 512 MB or **$6.70** for 1 GB in Ashburn | Cheap container host. São Paulo (`gru`) closes in 2027; remaining workloads move to San Jose. |
| [Railway Hobby](https://railway.com/pricing) | Yes on Hobby | **$5** minimum. RAM is about **$10 / GB / month**, so 1 GB always-on is likely above $5 | Easy deploys. Free plan sleeps, so it is not the done state. |
| [Render](https://render.com/pricing) paid compute | Yes | **$7** for 512 MB | Simple. Free web services sleep after 15 minutes without inbound traffic. |
| [Hetzner CX23](https://www.hetzner.com/cloud/cost-optimized) | Yes | **€5.99/month** excl. VAT, 2 vCPU / 4 GB | Good RAM per euro, EU only. On 28 Dec 2026 the official page marked CX23 **not available**. |
| [Hostinger KVM 1](https://www.hostinger.com/vps/servers/brazil) in São Paulo | Yes | USD page: **$6.49/month** prepaid promo, **$19.49** list. Brazil page: **R$29.99/month** for 24 months, renewing at **R$59.99/month** | Better Brazil latency and local payment. Budget the renewal, not only the promo. |
| Oracle Cloud Always Free | Intended always-on | **$0** | Up to 2 OCPU / 12 GB. Official docs warn of “out of host capacity” and idle reclaim after 7 low-usage days. Weak bet for “must answer from the phone”. |
| Sleeping free tiers: Railway Free, Render Free, some Fly defaults | No | $0 | Useful for a demo. Not acceptable for the finished phone assistant. |

**Practical reading**

- Use the local computer until the Telegram loop works.
- Move to a paid always-on host before calling the first version done. A 1 GB box is about **$6–$7/month** on DigitalOcean or Fly.io. A São Paulo VPS can cost more after the promo.
- Prefer at least **1 GB RAM**. 512 MB can run a small Python bot, but it is tight once STT, TTS conversion, and a worker share the process.
- A São Paulo VPS is nicer for latency. It is not required for Telegram, because Telegram’s servers sit between the phone and Jarvis.
- Keep the host, Supabase, and API keys independent so the later phone client can reuse the same backend.

### 7.8 Access, security, and open source

The first client accepts only the owner’s numeric Telegram user id. Usernames can change. Any other account is ignored.

The codebase will be public on GitHub. Security therefore cannot depend on hiding the source. It has to depend on secrets, identity, and least privilege.

Prepare now, even before the later phone client exists:

- keep API keys, bot tokens, and database URLs in environment variables or a secret store, never in git
- add `.env` to `.gitignore`, enable GitHub secret scanning, and rotate any key that lands in git
- give the backend the Supabase service role only on the server; never ship that key to a client
- turn on Row Level Security before any client talks to Supabase directly
- verify Telegram webhook secrets if webhooks are used
- treat the later phone client as untrusted: it authenticates a user, then calls the backend; it does not hold provider keys
- use HTTPS everywhere outside local development
- keep personal memory out of logs, or redact it
- restrict the bot and later API with rate limits, even for one user
- review third-party model and speech providers: personal notes will leave the machine

The later phone client should be able to open Jarvis in one or two taps. That client is a new front door, not a reason to weaken the backend. Telegram allowlisting does not carry over automatically; the new client needs its own login.

---

## 8. Design principles

1. **Natural language in, structured memory out.** The user speaks freely. The system stores something it can query later.
2. **Conversation first, tools when needed.** Jarvis should be able to talk without turning every message into a database operation.
3. **Confirm quickly, finish thoroughly.** Perceived speed matters more than doing every enrichment step before the first reply.
4. **Keep the source.** Derived tags and summaries should never replace the original note.
5. **Use the right lookup for the question.** Semantic search, filters, and full listings are complementary.
6. **Prefer current truth, keep history.** Updates should deactivate old facts, not silently destroy them.
7. **Hard delete is explicit.** Permanent removal always asks for confirmation. Saving, updating, and deactivating do not.
8. **Tools own side effects.** The model proposes; tools validate dates, write records, and look up what is due.
9. **Voice by default, text as support.** Spoken Portuguese replies are the normal path.
10. **Personal data stays constrained.** Access, storage, and third-party APIs should be chosen with privacy in mind.
11. **Keep the monthly bill small.** Prefer free or usage-based services that stay cheap at one-person volume.
12. **Start with a small tool surface.** Capture, retrieve, update, look up due items, and talk are the core.
13. **Ask before saving when unsure.** Clear important facts can be stored. Ambiguous ones get “quer que eu anote?”.
14. **Public code, private secrets.** GitHub can show the system. It must not show keys, tokens, or memory.
15. **Done means reachable from the phone.** A local demo is progress, not completion.

---

## 9. Decisions and remaining opens

### 9.1 Decided

- First client: Telegram
- Backend language: Python
- Agent runtime: Pydantic AI
- Google Calendar: not in the first version
- Reminders: stored and retrieved on request, for example “tem alguma coisa pra essa semana?”
- Default replies: voice
- Default language: Portuguese
- Default timezone: Brazil (`America/Sao_Paulo` unless configured otherwise)
- Permanent database deletion: always confirm
- Other actions: no confirmation gate
- Product feel: natural conversation, not only a manual memory interface
- STT: start with Groq `whisper-large-v3-turbo` at $0.04/hour; migrate to `whisper-large-v3` at $0.111/hour if needed
- TTS: test Google Cloud TTS first; Cartesia is the fallback
- Database: Supabase Free, PostgreSQL + pgvector
- Capture: ordinary talk is not stored; important unsolicited facts are saved or confirmed
- Access: only the owner Telegram user id in the first client
- Runtime: local computer for development; always-on host before the project is considered done
- Code: public on GitHub, with secrets kept out of the repository
- Cost: personal use, avoid expensive monthly services

### 9.2 Still open

- exact Google `pt-BR` voice after listening tests
- conversation model, after a side-by-side test of the shortlist in section 7.6
- embedding model, after a Portuguese retrieval test on real notes
- always-on host vendor, among the options in section 7.7
- queue: Postgres-backed, Redis, or in-process for the first build

---

## 10. What this document is not

This foundation does not define:

- implementation phases or milestones
- a final schema
- API contracts
- prompt text
- UI layouts
- a locked Google voice or Cartesia voice
- a locked conversation / extraction LLM
- a locked embedding model
- a locked always-on host vendor

Those can be written later, against the goals and architecture ideas above.

---

## 11. Monthly cost estimate

These are planning figures for one personal user, in USD, before Brazilian card IOF and FX. Recheck vendor pages before paying.

### 11.1 Usage assumed

| Item | Light month | Regular month |
| --- | --- | --- |
| Agent turns | 40/day = 1,200 | 80/day = 2,400 |
| Model calls per turn | 1.5 average, including tool follow-ups | 1.5 |
| Tokens per call | 3,000 in / 200 out | 4,000 in / 250 out |
| Monthly tokens | 5.4M in / 0.36M out | 14.4M in / 0.90M out |
| Voice notes | 20/day, 20 seconds | 40/day, 20 seconds |
| Spoken replies | 30/day, ~150 characters = 135,000 chars | 60/day, ~150 characters = 270,000 chars |
| Embedding tokens | well under 1M | well under 1M |

### 11.2 Line items

| Line | Light month | Regular month | Notes |
| --- | --- | --- | --- |
| Supabase Free | **$0** | **$0** | 500 MB is enough for a personal corpus. |
| Telegram Bot API | **$0** | **$0** | Personal bot use. |
| Groq Whisper turbo STT | **$0.13** | **$0.27** | $0.04/hour. large-v3 would be $0.37 / $0.74. |
| Google Cloud TTS Chirp 3 HD | **$0** | **$0** | Both volumes sit inside the 1 million free characters. |
| Embeddings | **~$0.00–$0.02** | **~$0.00–$0.03** | OpenAI small or Voyage lite are cents. Voyage’s 200M free tokens likely cover personal use. Gemini paid would still be cents. |
| Always-on host | **$6–$7** | **$6–$7** | About 1 GB RAM: DigitalOcean **$6**, Fly.io 1 GB **$6.70** in Ashburn. Railway 1 GB is closer to **$10** because RAM is billed around $10/GB/month. A São Paulo Hostinger VPS is **$6.49** on the prepaid promo and higher at renewal. Local development is $0 and does not count as done. |
| Conversation model | see below | see below | This is the variable line. |

Conversation-model cost at the token volumes above:

| Model | Light month | Regular month |
| --- | --- | --- |
| GPT-6 Luna or Claude Haiku 5.5, $0.10 / $0.50 | **$0.72** | **$1.89** |
| Groq gpt-oss-20b, $0.17 / $0.36 | **$1.05** | **$2.77** |
| Gemini 3.1 Flash-Lite, $0.25 / $1.50 | **$1.89** | **$4.95** |
| Groq gpt-oss-120b, $0.33 / $0.71 | **$2.04** | **$5.39** |
| Gemini 3.5 Flash-Lite, $0.30 / $2.50 | **$2.52** | **$6.57** |
| Gemini 3.8 Flash after 1 Jan 2027, $1.50 / $7.50 | **$10.80** | **$28.35** |

These figures assume ordinary input/output tokens. If a Gemini model emits thinking tokens, those bill as output and the real cost can be higher.

If OpenRouter is used, card top-ups add 5.5% with a $0.80 minimum. If the Pydantic gateway uses built-in providers, add 5% on Personal/Team.

### 11.3 Likely totals

| Setup | Light month | Regular month |
| --- | --- | --- |
| 1 GB always-on host + Luna/Haiku + Groq turbo + Google TTS + cheap embeddings | **about $7–$9** | **about $8–$11** |
| Same stack with Gemini 3.1 Flash-Lite | **about $8–$10** | **about $11–$13** |
| Same stack with Gemini 3.8 Flash after the January 2027 price | **about $17–$19** | **about $35–$37** |
| Local computer only, no always-on host | API costs only, often **under $3** | API costs only, often **under $8** |

The local-only row is cheaper and incomplete. The finished system should budget the host.

A practical planning number for the finished phone assistant is **about $8–$13/month** if the conversation model stays in the cheap shortlist, Google TTS stays free, and the host is about 1 GB. A São Paulo VPS can push that higher after renewal.

The estimate assumes Google TTS stays inside the free quota, Supabase stays on Free, and replies stay short. If Google voices are not good enough, Cartesia would add about **$7** in the light month and about **$16** in the regular month at the 270,000-character volume. Supabase Pro at $25 is not part of this estimate. Brazilian card IOF and FX come on top of USD invoices.
