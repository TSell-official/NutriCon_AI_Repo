# NutriCon AI — Database Schema Documentation

This document describes the complete database schema, table relationships, indexing strategy, and migration system used by NutriCon AI.

---

## Overview

NutriCon AI uses **SQLite** as its primary database. The schema is managed through a migration system in `database/migrations.py` that runs automatically on application startup.

- **Engine:** SQLite 3 (via `aiosqlite` for async access)
- **Connection:** `sqlite:///./nutricon.db` (configurable via `DATABASE_URL`)
- **Pattern:** Repository pattern for all data access

---

## Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--|| PROFILES : has
    USERS ||--o{ PREFERENCES : has
    USERS ||--o{ MEMORIES : has
    USERS ||--o{ GOALS : sets
    USERS ||--o{ PLANS : generates
    USERS ||--o{ RECOMMENDATIONS : receives
    USERS ||--o{ ANALYTICS : tracks
    USERS ||--o{ SESSIONS : opens
    SESSIONS ||--o{ MESSAGES : contains
    PLANS ||--o{ PLAN_ITEMS : contains
    GOALS }o--o{ PLANS : "drives"

    USERS {
        text id PK "UUID"
        text email UK "unique"
        text name
        text password_hash
        text created_at
        text updated_at
    }

    PROFILES {
        text id PK "UUID"
        text user_id FK "→ users.id"
        integer age
        real height_cm
        real weight_kg
        text gender
        text activity_level
        real bmr
        real tdee
        text dietary_type
        text created_at
        text updated_at
    }

    PREFERENCES {
        text id PK "UUID"
        text user_id FK "→ users.id"
        text category
        text key
        text value
        real importance
        text created_at
    }

    MEMORIES {
        text id PK "UUID"
        text user_id FK "→ users.id"
        text content
        text memory_type
        text category
        real importance
        text metadata
        text created_at
        text expires_at
    }

    GOALS {
        text id PK "UUID"
        text user_id FK "→ users.id"
        text goal_type
        text title
        text description
        real target_value
        real current_value
        text unit
        text status
        text deadline
        text created_at
        text updated_at
    }

    PLANS {
        text id PK "UUID"
        text user_id FK "→ users.id"
        text plan_type
        text title
        text date_start
        text date_end
        real total_calories
        text status
        text metadata
        text created_at
        text updated_at
    }

    PLAN_ITEMS {
        text id PK
        text plan_id FK "→ plans.id"
        text meal_type
        text food_name
        real quantity
        text unit
        real calories
        real protein_g
        real carbs_g
        real fat_g
        real fiber_g
        integer sort_order
    }

    RECOMMENDATIONS {
        text id PK "UUID"
        text user_id FK "→ users.id"
        text recommendation_type
        text title
        text description
        text reasoning
        real score
        text status
        text metadata
        text created_at
    }

    ANALYTICS {
        text id PK "UUID"
        text user_id FK "→ users.id"
        text metric_type
        text metric_name
        real metric_value
        text period
        text recorded_at
        text metadata
    }

    SESSIONS {
        text id PK "UUID"
        text user_id FK "→ users.id"
        text started_at
        text ended_at
        text status
    }

    MESSAGES {
        text id PK "UUID"
        text session_id FK "→ sessions.id"
        text user_id FK "→ users.id"
        text role
        text content
        text intent
        text metadata
        text created_at
    }
```

---

## Table Specifications

### `users`

The root entity for all user data. Every other table references back to a user.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4, generated on creation |
| `email` | TEXT | UNIQUE, NOT NULL | User's email address |
| `name` | TEXT | NOT NULL | Display name |
| `password_hash` | TEXT | NOT NULL | bcrypt-hashed password |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |
| `updated_at` | TEXT | NOT NULL | ISO 8601 timestamp, auto-updated |

**Indexes:**
- `idx_users_email` — UNIQUE index on `email` for login lookups

---

### `profiles`

Extended user profile with physical characteristics and dietary information. One-to-one with `users`.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id, UNIQUE | Owning user |
| `age` | INTEGER | | User's age in years |
| `height_cm` | REAL | | Height in centimeters |
| `weight_kg` | REAL | | Weight in kilograms |
| `gender` | TEXT | | `male`, `female`, `other` |
| `activity_level` | TEXT | | `sedentary`, `light`, `moderate`, `active`, `very_active` |
| `bmr` | REAL | | Basal Metabolic Rate (calculated) |
| `tdee` | REAL | | Total Daily Energy Expenditure (calculated) |
| `dietary_type` | TEXT | | `omnivore`, `vegetarian`, `vegan`, `keto`, `paleo`, etc. |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |
| `updated_at` | TEXT | NOT NULL | ISO 8601 timestamp |

**Indexes:**
- `idx_profiles_user_id` — UNIQUE index on `user_id`

**Calculated Fields:**
- `bmr` is calculated using the Mifflin-St Jeor equation
- `tdee` = `bmr` × activity multiplier

---

### `preferences`

Key-value store for user dietary preferences and restrictions. Supports arbitrary categories and importance weighting.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id | Owning user |
| `category` | TEXT | NOT NULL | Category: `allergy`, `dislike`, `cuisine`, `budget`, etc. |
| `key` | TEXT | NOT NULL | Preference key (e.g., `peanuts`, `italian`) |
| `value` | TEXT | | Preference value (e.g., `severe`, `love`) |
| `importance` | REAL | DEFAULT 0.5 | 0.0–1.0 importance weight |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |

**Indexes:**
- `idx_preferences_user_id` — on `user_id`
- `idx_preferences_category` — on `(user_id, category)` for filtered lookups

**Example Records:**
```
("uuid1", "user1", "allergy", "peanuts", "severe", 1.0, "2026-01-15T...")
("uuid2", "user1", "dislike", "cilantro", "strong", 0.8, "2026-01-15T...")
("uuid3", "user1", "cuisine", "italian", "love", 0.7, "2026-01-15T...")
```

---

### `memories`

Persistent memory store for the AI agent. Stores extracted information from conversations, user statements, and auto-generated summaries.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id | Owning user |
| `content` | TEXT | NOT NULL | Memory content (natural language) |
| `memory_type` | TEXT | NOT NULL | `fact`, `preference`, `interaction`, `summary` |
| `category` | TEXT | | Optional category for filtering |
| `importance` | REAL | DEFAULT 0.5 | 0.0–1.0 importance score |
| `metadata` | TEXT | | JSON string for extra data |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |
| `expires_at` | TEXT | | Optional expiration timestamp |

**Indexes:**
- `idx_memories_user_id` — on `user_id` for user-scoped queries
- `idx_memories_type` — on `(user_id, memory_type)` for type-filtered retrieval
- `idx_memories_importance` — on `(user_id, importance DESC)` for top-k queries
- `idx_memories_created` — on `(user_id, created_at DESC)` for recency queries

**Memory Types:**
| Type | Description | Example |
|------|-------------|---------|
| `fact` | Stated facts about the user | "I'm lactose intolerant" |
| `preference` | Expressed preferences | "I prefer Mediterranean cuisine" |
| `interaction` | Conversation summaries | "Discussed high-protein breakfast options" |
| `summary` | Auto-generated summaries | Compressed multi-conversation context |

---

### `goals`

User-defined nutritional and health goals with tracking.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id | Owning user |
| `goal_type` | TEXT | NOT NULL | `weight_loss`, `muscle_gain`, `health`, `nutrition` |
| `title` | TEXT | NOT NULL | Human-readable goal title |
| `description` | TEXT | | Detailed description |
| `target_value` | REAL | | Numeric target (e.g., 75.0 kg) |
| `current_value` | REAL | | Current progress value |
| `unit` | TEXT | | Unit of measurement |
| `status` | TEXT | DEFAULT 'active' | `active`, `completed`, `paused`, `cancelled` |
| `deadline` | TEXT | | Target completion date |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |
| `updated_at` | TEXT | NOT NULL | ISO 8601 timestamp |

**Indexes:**
- `idx_goals_user_id` — on `user_id`
- `idx_goals_status` — on `(user_id, status)` for active goal lookups

---

### `plans`

Generated meal plans (daily or weekly).

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id | Owning user |
| `plan_type` | TEXT | NOT NULL | `daily`, `weekly` |
| `title` | TEXT | NOT NULL | Plan title |
| `date_start` | TEXT | NOT NULL | Plan start date (ISO 8601) |
| `date_end` | TEXT | NOT NULL | Plan end date (ISO 8601) |
| `total_calories` | REAL | | Sum of all items |
| `status` | TEXT | DEFAULT 'draft' | `draft`, `active`, `completed`, `archived` |
| `metadata` | TEXT | | JSON: optimization scores, generation params |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |
| `updated_at` | TEXT | NOT NULL | ISO 8601 timestamp |

**Indexes:**
- `idx_plans_user_id` — on `user_id`
- `idx_plans_dates` — on `(user_id, date_start, date_end)` for date range queries
- `idx_plans_status` — on `(user_id, status)`

---

### `plan_items`

Individual food items within a plan. Linked to the parent `plans` table.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `plan_id` | TEXT | FK → plans.id, ON DELETE CASCADE | Parent plan |
| `meal_type` | TEXT | NOT NULL | `breakfast`, `lunch`, `dinner`, `snack` |
| `food_name` | TEXT | NOT NULL | Name of the food/recipe |
| `quantity` | REAL | | Serving quantity |
| `unit` | TEXT | | Serving unit (g, oz, cup, etc.) |
| `calories` | REAL | | Calories per serving |
| `protein_g` | REAL | | Protein in grams |
| `carbs_g` | REAL | | Carbohydrates in grams |
| `fat_g` | REAL | | Fat in grams |
| `fiber_g` | REAL | | Fiber in grams |
| `sort_order` | INTEGER | DEFAULT 0 | Display ordering within meal |

**Indexes:**
- `idx_plan_items_plan_id` — on `plan_id` for plan item retrieval

---

### `recommendations`

AI-generated recommendations for the user.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id | Target user |
| `recommendation_type` | TEXT | NOT NULL | `food`, `recipe`, `supplement`, `habit` |
| `title` | TEXT | NOT NULL | Short recommendation title |
| `description` | TEXT | | Detailed recommendation |
| `reasoning` | TEXT | | Why this was recommended |
| `score` | REAL | | 0.0–1.0 relevance score |
| `status` | TEXT | DEFAULT 'pending' | `pending`, `accepted`, `rejected`, `expired` |
| `metadata` | TEXT | | JSON: nutritional data, source references |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |

**Indexes:**
- `idx_recommendations_user_id` — on `user_id`
- `idx_recommendations_type` — on `(user_id, recommendation_type)`
- `idx_recommendations_score` — on `(user_id, score DESC)`

---

### `analytics`

Time-series metrics for tracking user progress and system behavior.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id | Owning user |
| `metric_type` | TEXT | NOT NULL | `nutrition`, `goal_progress`, `engagement` |
| `metric_name` | TEXT | NOT NULL | Specific metric name |
| `metric_value` | REAL | NOT NULL | Numeric value |
| `period` | TEXT | | `daily`, `weekly`, `monthly` |
| `recorded_at` | TEXT | NOT NULL | When this metric was recorded |
| `metadata` | TEXT | | JSON for additional context |

**Indexes:**
- `idx_analytics_user_metric` — on `(user_id, metric_type, metric_name)`
- `idx_analytics_recorded` — on `(user_id, recorded_at DESC)` for time-series queries

**Example Metrics:**
| metric_type | metric_name | metric_value | period |
|------------|-------------|-------------|--------|
| `nutrition` | `avg_calories` | 2150.0 | `daily` |
| `nutrition` | `avg_protein_g` | 120.5 | `daily` |
| `goal_progress` | `weight_kg` | 78.2 | `weekly` |
| `engagement` | `messages_sent` | 15 | `daily` |

---

### `sessions`

Chat sessions grouping related messages.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `user_id` | TEXT | FK → users.id | Owning user |
| `started_at` | TEXT | NOT NULL | Session start time |
| `ended_at` | TEXT | | Session end time (null if active) |
| `status` | TEXT | DEFAULT 'active' | `active`, `ended` |

**Indexes:**
- `idx_sessions_user_id` — on `user_id`
- `idx_sessions_status` — on `(user_id, status)`

---

### `messages`

Individual messages within a chat session.

| Column | Type | Constraints | Description |
|--------|------|------------|-------------|
| `id` | TEXT | PRIMARY KEY | UUID v4 |
| `session_id` | TEXT | FK → sessions.id, ON DELETE CASCADE | Parent session |
| `user_id` | TEXT | FK → users.id | Message author's user ID |
| `role` | TEXT | NOT NULL | `user`, `assistant`, `system` |
| `content` | TEXT | NOT NULL | Message text content |
| `intent` | TEXT | | Detected intent: `chat`, `plan`, `goal`, `question` |
| `metadata` | TEXT | | JSON: tokens used, latency, model |
| `created_at` | TEXT | NOT NULL | ISO 8601 timestamp |

**Indexes:**
- `idx_messages_session_id` — on `session_id` for conversation retrieval
- `idx_messages_user_id` — on `user_id`
- `idx_messages_created` — on `(session_id, created_at)` for ordered retrieval

---

## Relationships Summary

| Parent | Child | Type | ON DELETE |
|--------|-------|------|-----------|
| `users` | `profiles` | 1:1 | CASCADE |
| `users` | `preferences` | 1:N | CASCADE |
| `users` | `memories` | 1:N | CASCADE |
| `users` | `goals` | 1:N | CASCADE |
| `users` | `plans` | 1:N | CASCADE |
| `users` | `recommendations` | 1:N | CASCADE |
| `users` | `analytics` | 1:N | CASCADE |
| `users` | `sessions` | 1:N | CASCADE |
| `sessions` | `messages` | 1:N | CASCADE |
| `plans` | `plan_items` | 1:N | CASCADE |

---

## Migration System

Migrations are managed by `database/migrations.py` and run automatically on startup:

```python
# Automatic migration on app start
async def run_migrations():
    """Create all tables if they don't exist."""
    db = await get_database()
    await db.executescript(CREATE_TABLES_SQL)
```

The migration system is idempotent — running migrations multiple times has no effect on existing data (uses `CREATE TABLE IF NOT EXISTS`).

### Adding a New Table

1. Add the `CREATE TABLE IF NOT EXISTS` statement to `migrations.py`
2. Add any necessary indexes
3. Create a corresponding repository in `repositories/`
4. The table will be created on next application startup

### Schema Conventions

- All IDs are UUIDs stored as TEXT
- All timestamps are ISO 8601 strings stored as TEXT
- JSON data is stored as TEXT and parsed in application code
- Boolean values are stored as INTEGER (0/1)
- Foreign keys use `ON DELETE CASCADE` for clean user deletion
- All tables have explicit `created_at` timestamps
- Mutable tables also have `updated_at` timestamps
