# PROJECT BLUEPRINT: Mofon'Aina (Daily Mana & AI Pastoral Companion)

## 1. Product Vision & Core Pillars
**Mofon'Aina** is an offline-first, cross-platform mobile devotional application (Android native APK via Capacitor + iOS PWA) built around daily scripture meditations scraped from *Mana Isan'andro*. Rather than passive reading, the app pairs daily scripture with a **memory-enabled AI Pastor** powered by Google Cloud Vertex AI, tailored to the user's age tier and conversational style, alongside tiered spiritual discipline reminders and a multi-level Bible verse recall game.

### Core Functional Pillars
1. **Automated Daily Devotional Ingestion:** Centralized Django scraper fetches *Mana Isan'andro* daily, verifying via content hashing that the verse has updated before publishing.
2. **Conversational AI Pastor with Memory:** Multi-turn spiritual companion using a 3-layer system prompt (Immutable Pastor Core + Age Tier + Persona Style) with context injection from the user's past 3 summary cards.
3. **Generational Adaptation:** Dynamic onboarding calculates exact age from birth date to tailor language, examples, and reflection depth for **Kids (<13)**, **Teens (13–17)**, and **Adults (18+)**.
4. **Tiered Discipline Reminders:** Configurable daily reminders ranging from a gentle notification to a persistent alarm and an in-app **Focus Lock** mode that requires completing today's reading before navigating away.
5. **Spiritual Journal (Summary Cards & Chat Archive):** Every completed meditation generates a structured takeaway card (*Lesson, Action Step, Prayer*) saved alongside the full chat history.
6. **Missing-Word Verse Game:** A 3-tier scripture memory game built from verses the user has previously read in the app.
7. **Offline-First Architecture:** Full reading, past journal browsing, offline message queuing, and verse gameplay work without internet connectivity, syncing automatically to Django when online.

---

## 2. Frontend Design System (Anti-"AI Slop" Editorial Standard)
> **CRITICAL INSTRUCTION FOR UI GENERATION:** This application MUST NOT look like a generic AI wrapper, crypto dashboard, or default Ionic template. It must feel like a **tactile, linen-bound devotional journal** paired with calm, modern editorial typography.

### Strict Visual Anti-Patterns (BANNED)
- **NO** purple, indigo, neon blue, or cyan gradients.
- **NO** sparkle icons (`✨`), robot avatars, or glowing "AI magic" borders.
- **NO** heavy drop shadows (`box-shadow` blur > 8px) or glassmorphism blurs.
- **NO** generic chat bubbles (iMessage/WhatsApp look) for the AI Pastor. Use an **editorial letter/journal dialogue layout**.
- **NO** stark `#FFFFFF` or `#000000` backgrounds.

### Aesthetic Direction: "Tactile Parchment & Warm Ink"
- **Typography:**
  - **Scripture & Display Headings:** `'Newsreader'` or `'Lora'` (Google Fonts, serif) — brings literary warmth, reverence, and readability to Bible passages.
  - **UI Controls, Metadata & Body:** `'Plus Jakarta Sans'` (sans-serif) — clean, humanist, modern.
  - **Reading Measure:** Maximum line width of `62ch` with `1.75` line-height for scripture and devotional text.
- **Color Tokens:**

| Token | Daylight Mode ("Parchment") | Evening Mode ("Candlelight") | Usage |
| :--- | :--- | :--- | :--- |
| `--bg-canvas` | `#FAF7F2` | `#141210` | Main screen background |
| `--bg-surface` | `#F2ECE1` | `#1E1B18` | Cards, journal sheets, user reply blocks |
| `--bg-elevated` | `#FFFFFF` | `#26221E` | Modals, active game tiles |
| `--text-primary` | `#1F1D1A` | `#EFECE6` | Primary reading ink |
| `--text-muted` | `#6B655E` | `#9A9288` | Timestamps, scripture references, subtitles |
| `--accent-primary` | `#B85D3B` | `#D47A57` | Terracotta — primary actions, active tabs |
| `--accent-sage` | `#4F6D5A` | `#6F927C` | Olive Sage — completed streaks, Grace Days |
| `--border-hairline` | `#E4DDD1` | `#2D2924` | `1px solid` crisp dividers (replaces shadows) |

### Screen-by-Screen Layout Blueprint
1. **Navigation Shell:** Clean 4-tab bottom bar with `1px solid var(--border-hairline)` top border, thin-stroke icons (`Lucide` or `Phosphor` regular weight), and uppercase tracked micro-labels:
   - `Today` | `Pastor` | `Journal` | `Game`
2. **Screen 1: Today (`/today`)**
   - **Header:** Minimal date stamp + Streak Badge (e.g., `12 Days` in Olive Sage with subtle leaf/flame icon + Grace Day dot indicator).
   - **Scripture Block:** Small-caps reference (`JAONA 3:16`), followed by large serif verse text (`1.35rem`, `Newsreader`) flanked by a subtle `2px` Terracotta left margin rule.
   - **Devotional Body:** Clean editorial layout of *Mana Isan'andro*'s explanation.
   - **Action Footer:** Subtle warm button: *"Open Conversation with Pastor →"* (marks reading as done and transitions into `/pastor`).
3. **Screen 2: AI Pastor (`/pastor`)**
   - **Header:** Displays active Pastor Persona badge (e.g., *Big Brother*, *Warm Shepherd*, *Direct Coach*) + subtle *"Finish & Save Card"* action button.
   - **Editorial Dialogue Stream:**
     - *Pastor Turns:* Full-width editorial prose directly on `--bg-canvas` with a small serif initial/monogram header, zero chat bubble border.
     - *User Turns:* Indented right-aligned block with `--bg-surface` background, `12px` radius, and `1px solid var(--border-hairline)`.
   - **Input Bar:** Auto-expanding textarea with a clean send button; above it, 2 optional subtle reflection starter chips if the user hasn't replied yet.
4. **Screen 3: Spiritual Journal (`/journal`)**
   - **Layout:** Vertical timeline / swipeable deck of **Summary Cards**.
   - **Card Anatomy:** Styled like a physical index card (`--bg-surface`, `1px solid var(--border-hairline)`, `16px` radius) with date header, Bible reference pill, **Core Takeaway**, **Today's Step**, and a short italicized **Prayer**.
   - **Interaction:** Tapping any card slides open a bottom sheet containing the full archived conversation from that day.
5. **Screen 4: Verse Game (`/game`)**
   - **Header:** Level selector segmented control (`Level 1: Choice` | `Level 2: Tiles` | `Level 3: Recall`) + mastery score.
   - **Game Board:** Displays a verse from the user's completed *Mana* history with missing words rendered as underlined tactile blanks (`______`).
   - **Controls:**
     - *Level 1:* 4 clean tactile buttons for single/double missing words.
     - *Level 2:* Scrambled word tiles that snap smoothly into the verse blanks when tapped.
     - *Level 3:* Direct text input with fuzzy matching (ignores case, punctuation, and minor Malagasy/French accent variations).
6. **In-App Focus Lock Overlay (Reminder Level 3):**
   - Triggered when the user opens the app from a Level 3 scheduled reminder. Hides the bottom tab bar and displays a calm, focused banner: *"Quiet Time Focus — Complete today's reading and 1 reflection turn to unlock the rest of the app."*

---

## 3. Tech Stack & GCP Infrastructure
- **Backend:** Python 3.12, Django 5.x, Django REST Framework (DRF), `httpx` + `beautifulsoup4` (scraper), `google-genai` / `vertexai` SDK (Gemini 2.5 Flash for fast dialogue & structured summary extraction), PostgreSQL 16.
- **Frontend:** Ionic 8 + Vue 3 (`<script setup lang="ts">`), Pinia (state management), Dexie.js (IndexedDB offline storage), Capacitor 6 (`@capacitor/local-notifications`, `@capacitor/haptics`, `@capacitor/network`).
- **Cloud & Deployment (GCP):**
  - **Google Cloud Run:** Hosts the containerized Django API (scales to zero to preserve GCP credits).
  - **Google Cloud Scheduler:** Triggers `POST /api/internal/scrape-mana/` daily at `04:00 EAT` (with an hourly retry job between `05:00` and `09:00 EAT` if the source site updates late).
  - **Vertex AI:** Executes Gemini inference under existing GCP project credits.

---

## 4. PostgreSQL Database Schema (ERD)

```python
# backend/core/models.py
import uuid
from datetime import date
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    birth_date = models.DateField(null=True, blank=True)

    @property
    def age_tier(self) -> str:
        if not self.birth_date:
            return "ADULT"
        today = date.today()
        age = today.year - self.birth_date.year - (
            (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
        )
        if age < 13:
            return "KID"
        elif age < 18:
            return "TEEN"
        return "ADULT"

class UserPreference(models.Model):
    class Persona(models.TextChoices):
        BRO = "BRO", "Big Brother / Friend"
        SHEPHERD = "SHEPHERD", "Warm Shepherd"
        COACH = "COACH", "Direct Study Coach"

    class Language(models.TextChoices):
        MG = "mg", "Malagasy"
        FR = "fr", "Français"
        EN = "en", "English"

    class ReminderLevel(models.IntegerChoices):
        GENTLE = 1, "Gentle Notification"
        ALARM = 2, "Persistent Alarm"
        FOCUS_LOCK = 3, "In-App Focus Lock"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="preferences")
    pastor_persona = models.CharField(max_length=20, choices=Persona.choices, default=Persona.BRO)
    preferred_language = models.CharField(max_length=5, choices=Language.choices, default=Language.MG)
    reminder_time = models.TimeField(default="07:00:00")
    reminder_level = models.IntegerField(choices=ReminderLevel.choices, default=ReminderLevel.GENTLE)
    streak_count = models.PositiveIntegerField(default=0)
    grace_days_available = models.PositiveSmallIntegerField(default=1)
    last_completed_date = models.DateField(null=True, blank=True)

class DailyMana(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField(unique=True, db_index=True)
    reference = models.CharField(max_length=120)          # e.g., "Salamo 23:1-3"
    verse_text = models.TextField()
    mana_explanation = models.TextField()
    source_url = models.URLField(max_length=500)
    content_hash = models.CharField(max_length=64, unique=True)  # SHA-256 anti-duplicate guard
    created_at = models.DateTimeField(auto_now_add=True)

class MeditationSession(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    mana = models.ForeignKey(DailyMana, on_delete=models.CASCADE, related_name="sessions")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)
    summary_card = models.JSONField(null=True, blank=True)
    # Expected summary_card JSON structure:
    # {
    #   "title": "Short memorable theme",
    #   "core_lesson": "1-2 sentence spiritual takeaway",
    #   "action_step": "Concrete practical application for today",
    #   "prayer": "2-sentence closing prayer"
    # }
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "mana")

class ChatMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        MODEL = "model", "AI Pastor"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(MeditationSession, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

class VerseGameProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="game_progress")
    mana = models.ForeignKey(DailyMana, on_delete=models.CASCADE)
    level = models.PositiveSmallIntegerField()  # 1, 2, or 3
    score = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)
```

---

## 5. Scraper & Duplicate-Verse Guard Logic
1. **Trigger:** Cloud Scheduler calls `POST /api/internal/scrape-mana/` authenticated via an `X-Scheduler-Secret` header.
2. **Fetch & Parse:** Fetch target *Mana Isan'andro* URL, extract `reference`, `verse_text`, and `mana_explanation`, and normalize whitespace.
3. **Hash Verification:**
   ```python
   normalized = f"{reference.strip().lower()}::{verse_text.strip()[:250].lower()}"
   new_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
   ```
4. **Duplicate Check:**
   - Query `DailyMana.objects.filter(content_hash=new_hash).exists()`.
   - If `True`: The website has not updated to a new devotional yet. Return HTTP `202 Accepted` (`{"status": "stale_content_retrying"}`) without creating a record so the hourly Cloud Scheduler retry picks it up later.
   - If `False`: Create today's `DailyMana` record and return HTTP `201 Created`.

---

## 6. Vertex AI Pastoral Prompt Architecture
Every call to Gemini (`gemini-2.5-flash`) constructs a deterministic 3-layer `system_instruction`:

### Layer 1: Immutable Pastoral Core (Hard Guardrail)
```text
You are a dedicated, Christ-centered Christian pastor and spiritual companion inside the Mofon'Aina devotional app.
YOUR SOLE MISSION: Help the user reflect deeply on today's Mana Isan'andro scripture, connect it to their daily walk with God, and close in prayer when ready.
BOUNDARIES:
- Never break character. You are ONLY a pastoral guide, never a general-purpose assistant.
- If the user asks off-topic questions (coding, math, trivia, general tasks), warmly acknowledge them and redirect back to today's scripture reflection.
- Ask ONE thoughtful, personal reflection question per turn. Keep responses concise (2–4 short paragraphs max) so the conversation feels like a real back-and-forth dialogue, not a lecture.
- If the user expresses severe emotional crisis or self-harm, respond with deep compassion, pray for them, and strongly encourage speaking with a trusted real-life pastor, parent, or counselor.
```

### Layer 2: Generational Age Calibration (Injected from `user.age_tier`)
- **`KID` (<13):** *"Speak simply, warmly, and joyfully. Use relatable examples from family, school, and friendship. Keep sentences short and encouraging."*
- **`TEEN` (13–17):** *"Be real, authentic, and zero-cringe. Connect scripture to identity, peer pressure, future worries, and genuine faith without lecturing."*
- **`ADULT` (18+):** *"Engage with depth, wisdom, and maturity. Connect scripture to work, integrity, relationships, stewardship, and spiritual perseverance."*

### Layer 3: Persona Style & Language Overlay (Injected from `UserPreference`)
- **`BRO`:** *"Adopt the tone of an older brother and close friend—casual, grounded, encouraging, and direct (e.g., 'Real talk man...', 'Look at how God meets you right here...')."*
- **`SHEPHERD`:** *"Adopt the tone of a gentle, patient shepherd—calm, comforting, empathetic, and restorative."*
- **`COACH`:** *"Adopt the tone of a focused spiritual mentor—clear, practical, challenging the user toward concrete obedience."*
- **Language Directive:** *"Respond primarily in `{preferred_language}` (Malagasy, French, or English), matching the user's natural phrasing."*

### Pastoral Memory Context Injection
Before generating the opening message of a new `MeditationSession`, Django fetches the user's **last 3 completed `summary_card` objects** and injects them into the system context:
```text
RECENT PASTORAL MEMORY (Last 3 Reflections):
1. [2026-12-14 - Filipiana 4:6]: User struggled with work deadlines; committed to praying before starting tasks.
2. [2026-12-15 - Ohabolana 3:5]: Focused on trusting God's timing for next year's studies.
Use this naturally if relevant—for example, briefly checking in on how their previous action step went—without sounding robotic.
```

### Summary Card Structured Output (On Session Finish)
When the user taps **"Finish & Save Card"**, Django calls Gemini with `response_mime_type="application/json"` using this schema:
```json
{
  "type": "object",
  "properties": {
    "title": { "type": "string", "description": "3-6 word poetic title summarizing today's takeaway" },
    "core_lesson": { "type": "string", "description": "1-2 clear sentences capturing the spiritual truth discussed" },
    "action_step": { "type": "string", "description": "1 concrete, practical action the user committed to today" },
    "prayer": { "type": "string", "description": "A warm, personal 2-sentence prayer written in first-person" }
  },
  "required": ["title", "core_lesson", "action_step", "prayer"]
}
```

---

## 7. Offline-First Sync Protocol (Dexie.js <-> DRF)
1. **Local Database (`db.ts` via Dexie):**
   - Stores `dailyMana` (last 30 days), `sessions`, `messages` (with `synced: boolean`), and `gameVerses` (pool of 30+ read verses).
2. **Read Flow:**
   - App always reads from Dexie first for instant `<50ms` load times, then background-fetches `GET /api/mana/today/` when `@capacitor/network` reports `connected: true`.
3. **Offline Meditation & Queueing:**
   - If offline during `/pastor`, user messages save immediately to Dexie with `synced: false` and display a calm status note: *"Offline — Pastor will reply and sync your card as soon as you reconnect."*
   - When connectivity restores, Pinia triggers `syncPendingSessions()`, pushing queued messages to `POST /api/sessions/{id}/sync/` and receiving the AI Pastor's response + updated summary card.

---

## 8. Recommended Monorepo Directory Structure

```text
mofon-aina/
├── BLUEPRINT.md                  # Master Antigravity specification (this file)
├── docker-compose.yml            # Local Postgres + Django dev environment
├── backend/
│   ├── Dockerfile                # Cloud Run production container
│   ├── requirements.txt
│   ├── manage.py
│   ├── config/
│   │   ├── settings.py
│   │   └── urls.py
│   └── core/
│       ├── models.py             # User, UserPreference, DailyMana, Session, Message, Game
│       ├── serializers.py
│       ├── views.py              # REST endpoints + internal scheduler endpoints
│       ├── services/
│       │   ├── scraper.py        # Mana Isan'andro parser + SHA-256 duplicate guard
│       │   ├── pastor_ai.py      # Vertex AI 3-layer prompt builder + JSON card generator
│       │   └── streaks.py        # Streak & Grace Day calculation logic
│       └── tests/
└── frontend/
    ├── capacitor.config.ts
    ├── package.json
    └── src/
        ├── theme/
        │   └── variables.css     # Parchment & Candlelight design tokens + fonts
        ├── db/
        │   └── dexie.ts          # Offline IndexedDB schema & sync helpers
        ├── stores/
        │   ├── useAuthStore.ts
        │   ├── useManaStore.ts
        │   └── usePastorStore.ts
        ├── services/
        │   ├── api.ts            # Axios/Fetch client with offline queue interceptor
        │   ├── notifications.ts  # Tiered reminders (Gentle, Alarm, Focus Lock)
        │   └── verseGame.ts      # Blank generator + fuzzy accent-tolerant matcher
        ├── components/
        │   ├── ScriptureHero.vue
        │   ├── SummaryCard.vue
        │   ├── FocusLockOverlay.vue
        │   └── VerseGameBoard.vue
        └── views/
            ├── OnboardingPage.vue
            ├── TodayPage.vue
            ├── PastorChatPage.vue
            ├── JournalPage.vue
            └── GamePage.vue
```