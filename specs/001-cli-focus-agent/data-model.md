# Data Model: CLI Focus Agent

**Purpose**: Define entities, relationships, and validation rules for the Focus Agent system  
**Date**: 2026-01-27

## Entity Definitions

### 1. ProjectContext

Represents the current state of a user's project being advised by the Focus Agent.

**Attributes**:
- `name` (string, required): Project name, user-defined during `focus init`
- `type` (enum, required): One of ["software", "business", "learning", "personal"]
- `description` (string, optional): Brief project description (max 500 chars)
- `current_bottleneck` (Bottleneck, optional): Most recent identified bottleneck
- `goals` (list[string], optional): High-level objectives (max 5 items)
- `constraints` (dict, optional): Resource limits (e.g., `{"budget": 5000, "timeline": "3 months", "team_size": 2}`)
- `created_at` (datetime, required): Initialization timestamp
- `last_interaction_at` (datetime, optional): Most recent `focus ask` timestamp

**Validation Rules**:
- `name` must be 1-100 characters, alphanumeric + spaces + hyphens
- `description` max 500 characters
- `goals` list max 5 items, each max 200 characters
- `type` must be one of the 4 allowed values

**Relationships**:
- Has one `current_bottleneck` (optional, nullable when project just initialized)
- Owns many `Interaction` objects via ConversationMemory
- References many `Persona` objects (active personas for this project)

**Storage**: `.focus/config.yaml`

**Example**:
```yaml
name: "Focus Agent MVP"
type: software
description: "Build a CLI tool that helps developers decide what to work on by identifying bottlenecks"
current_bottleneck:
  description: "No working initialization command"
  identified_at: "2026-01-27T10:00:00Z"
  metric: null
goals:
  - "Launch usable MVP in 4 weeks"
  - "Get 10 users trying the tool"
  - "Validate constitutional principles work in practice"
constraints:
  timeline: "4 weeks"
  team_size: 1
created_at: "2026-01-27T09:00:00Z"
last_interaction_at: "2026-01-27T10:00:00Z"
```

---

### 2. Bottleneck

The single limiting factor preventing project progress, identified through analysis.

**Attributes**:
- `description` (string, required): One-sentence bottleneck statement (max 200 chars)
- `identified_at` (datetime, required): When bottleneck was first identified
- `last_validated_at` (datetime, required): Most recent check-in confirming bottleneck still valid
- `category` (enum, optional): One of ["technical", "resource", "knowledge", "external", "unclear"]
- `metric` (MetricTracker, optional): Associated success metric being tracked
- `status` (enum, required): One of ["active", "resolved", "shifted"]

**Validation Rules**:
- `description` must be 10-200 characters
- `description` should be stated as a constraint, not a solution (e.g., "slow API response time" not "need to optimize database")
- `identified_at` <= `last_validated_at`
- When `status` is "resolved", must have non-null `resolved_at` timestamp

**Relationships**:
- Belongs to one ProjectContext (current bottleneck)
- May appear in multiple Interaction objects (historical tracking)
- Has zero or one MetricTracker

**Storage**: Embedded in `.focus/config.yaml` (current), `.focus/memory.json` (historical)

**Example**:
```json
{
  "description": "User onboarding conversion rate stuck at 30%",
  "identified_at": "2026-01-27T10:00:00Z",
  "last_validated_at": "2026-02-03T09:00:00Z",
  "category": "unclear",
  "metric": {
    "name": "onboarding_conversion_rate",
    "unit": "percentage",
    "target": 50.0,
    "current": 30.0,
    "history": [
      {"date": "2026-01-27", "value": 30.0},
      {"date": "2026-01-30", "value": 31.0},
      {"date": "2026-02-03", "value": 31.0}
    ]
  },
  "status": "active"
}
```

---

### 3. MetricTracker

Tracks quantitative progress toward resolving a bottleneck.

**Attributes**:
- `name` (string, required): Metric identifier (snake_case)
- `unit` (string, required): Unit of measurement (e.g., "percentage", "milliseconds", "count")
- `target` (float, required): Goal value
- `current` (float, required): Most recent measured value
- `history` (list[DataPoint], required): Time series of measurements
- `plateau_threshold` (float, optional): Minimum improvement to avoid plateau detection (default 0.05 = 5%)
- `plateau_window_days` (int, optional): Timespan to check for plateau (default 14 days)

**Validation Rules**:
- `history` must be sorted by date ascending
- `current` must equal the most recent history entry value
- `target` and `current` must be non-negative if unit is "percentage", "count", or "milliseconds"
- For latency-type metrics (milliseconds), lower is better; for conversion-type (percentage), higher is better

**Relationships**:
- Belongs to one Bottleneck
- Referenced in Interaction outcomes

**Storage**: Embedded in Bottleneck objects in `.focus/memory.json`

**Example**:
```json
{
  "name": "api_response_time_p95",
  "unit": "milliseconds",
  "target": 200.0,
  "current": 450.0,
  "history": [
    {"date": "2026-01-20", "value": 500.0},
    {"date": "2026-01-23", "value": 475.0},
    {"date": "2026-01-27", "value": 450.0}
  ],
  "plateau_threshold": 0.05,
  "plateau_window_days": 14
}
```

---

### 4. Recommendation

A structured output from the Focus Agent containing guidance for the user.

**Attributes**:
- `bottleneck` (string, required): One-sentence bottleneck statement (max 200 chars)
- `focus` (string, required): One clear action to take (max 300 chars)
- `why` (string, required): 2-3 sentence explanation of why this focus (max 500 chars)
- `plan` (ActionPlan, required): Structured 2-4 week plan with max 3 steps
- `ignore_list` (list[string], required): 3-10 items explicitly NOT to do (each max 150 chars)
- `direction` (string, required): One-sentence project direction summary (max 200 chars)
- `generated_at` (datetime, required): Timestamp of generation
- `personas_used` (list[string], required): Names of personas that contributed to this recommendation
- `validation_status` (enum, required): One of ["valid", "failed_validation", "bypassed"]

**Validation Rules**:
- All 6 sections (bottleneck, focus, why, plan, ignore_list, direction) must be non-empty
- `plan.steps` must have 1-3 items
- `ignore_list` must have 3-10 items
- `why` should not contain framework jargon (validated by ConstitutionalValidator)
- `focus` should be actionable (starts with verb: "Implement", "Research", "Test", etc.)

**Relationships**:
- Generated from one or more Persona outputs
- Stored in one Interaction
- References one Bottleneck

**Storage**: `.focus/memory.json` within Interaction objects

**Example**:
```json
{
  "bottleneck": "User onboarding conversion drops 70% at signup form",
  "focus": "Implement progressive signup (email-only first, details later)",
  "why": "Friction analysis shows users abandon when faced with 8 required fields. Progressive disclosure reduces cognitive load and commitment fear. Similar pattern raised conversion 2x in SaaS benchmarks.",
  "plan": {
    "duration_weeks": 2,
    "steps": [
      {
        "description": "Ship email-only signup with magic link",
        "metric": "signup_completion_rate",
        "target": 60.0,
        "deadline": "2026-02-03"
      },
      {
        "description": "Add progressive profile completion post-login",
        "metric": "profile_completion_rate",
        "target": 80.0,
        "deadline": "2026-02-10"
      }
    ]
  },
  "ignore_list": [
    "OAuth integration (adds complexity, unclear benefit)",
    "Email verification before first login (friction point)",
    "Password strength requirements (defer until proven security need)",
    "Multi-step signup wizard (more steps = more drop-off)",
    "Social proof widgets on signup page (optimization, not bottleneck)"
  ],
  "direction": "Minimize signup friction to unlock activation bottleneck, then focus on retention",
  "generated_at": "2026-01-27T10:30:00Z",
  "personas_used": ["Growth Strategy Expert", "Game Theory Copilot"],
  "validation_status": "valid"
}
```

---

### 5. ActionPlan

A time-bounded experiment with specific steps and metrics.

**Attributes**:
- `duration_weeks` (int, required): Plan horizon in weeks (must be 2-4)
- `steps` (list[ActionStep], required): 1-3 concrete actions (ordered by sequence)
- `dependencies` (list[string], optional): Explicit prerequisite conditions

**Validation Rules**:
- `duration_weeks` must be 2, 3, or 4
- `steps` must have 1-3 items
- `steps` must be sequenced (each has implicit dependency on prior)
- Each step must have a metric and target

**Relationships**:
- Belongs to one Recommendation
- Steps reference MetricTracker objects

**Storage**: Embedded in Recommendation in `.focus/memory.json`

---

### 6. ActionStep

A single concrete action within an ActionPlan.

**Attributes**:
- `description` (string, required): What to do (max 200 chars)
- `metric` (string, required): Metric name to track (must match existing MetricTracker or be creatable)
- `target` (float, required): Success threshold
- `deadline` (date, required): When this step should complete (within plan horizon)

**Validation Rules**:
- `description` should start with action verb
- `deadline` must be within ActionPlan duration
- `metric` should be measurable (avoid vague "research", prefer "research_doc_created: bool")

**Relationships**:
- Belongs to one ActionPlan
- References one MetricTracker

**Storage**: Embedded in ActionPlan

---

### 7. Persona

A strategic advisor with domain-specific expertise.

**Attributes**:
- `name` (string, required): Display name (e.g., "Game Theory Copilot")
- `type` (enum, required): One of ["builtin", "custom"]
- `expertise` (list[string], required): Domain keywords (used for activation scoring)
- `activation_keywords` (list[string], required): Trigger words in user questions
- `priority` (enum, required): One of ["high", "medium", "low"] - tie-breaker when multiple personas match
- `prompt_template` (string, required): Full persona prompt (loaded from markdown file)
- `file_path` (Path, required): Location of source markdown file
- `loaded_at` (datetime, required): When persona was loaded/validated

**Validation Rules**:
- `name` must be unique within project
- `expertise` must have 1-10 keywords
- `activation_keywords` must have 1-20 keywords
- `prompt_template` must be 100-50000 characters
- Built-in personas (`type=builtin`) are immutable after load

**Relationships**:
- Referenced by multiple Recommendation objects
- Stored separately from ProjectContext (personas are shared resources)

**Storage**: Prompt templates in `.focus/personas/*.md`, registry in `.focus/config.yaml`

**Example** (registry entry):
```yaml
personas:
  - name: "Game Theory Copilot"
    type: builtin
    expertise: ["negotiation", "competition", "strategic decisions", "pricing"]
    activation_keywords: ["negotiate", "compete", "deal", "strategy", "opponent"]
    priority: high
    file_path: ".focus/personas/game_theory.md"
    loaded_at: "2026-01-27T09:05:00Z"
  - name: "Marketing Automation Expert"
    type: custom
    expertise: ["email campaigns", "segmentation", "funnel optimization"]
    activation_keywords: ["email", "campaign", "automate", "funnel"]
    priority: medium
    file_path: ".focus/personas/custom_marketing.md"
    loaded_at: "2026-01-28T14:00:00Z"
```

---

### 8. Interaction

A single conversation turn between user and Focus Agent.

**Attributes**:
- `id` (string, required): Unique identifier (UUID)
- `timestamp` (datetime, required): When interaction occurred
- `user_question` (string, required): User's input question/command
- `bottleneck` (Bottleneck, required): Identified or validated bottleneck
- `recommendation` (Recommendation, required): Agent's guidance
- `outcome` (InteractionOutcome, optional): User-reported result (filled by `focus report`)

**Validation Rules**:
- `user_question` must be 5-2000 characters
- `timestamp` should be chronologically after previous interaction
- `outcome` is nullable until user runs `focus report`

**Relationships**:
- Belongs to one ProjectContext via ConversationMemory
- Contains one Bottleneck and one Recommendation
- May have one InteractionOutcome

**Storage**: `.focus/memory.json` as array element

**Example**:
```json
{
  "id": "a3f2d1c8-9b4e-4a7f-8c2d-1e5f6a7b8c9d",
  "timestamp": "2026-01-27T10:30:00Z",
  "user_question": "What should I focus on to get users onboarding faster?",
  "bottleneck": {
    "description": "Signup form completion rate is 30% (target 50%+)",
    "identified_at": "2026-01-27T10:30:00Z",
    "status": "active"
  },
  "recommendation": {
    "bottleneck": "Signup form completion rate is 30% (target 50%+)",
    "focus": "Implement email-only signup with progressive profile completion",
    "why": "...",
    "plan": { "..." },
    "ignore_list": ["..."],
    "direction": "..."
  },
  "outcome": null
}
```

---

### 9. InteractionOutcome

User-reported result after following a recommendation.

**Attributes**:
- `reported_at` (datetime, required): When user ran `focus report`
- `summary` (string, required): What the user did (max 500 chars)
- `metric_change` (dict, optional): Metric name → new value (e.g., `{"signup_rate": 0.42}`)
- `bottleneck_resolved` (bool, required): Whether bottleneck is now resolved
- `notes` (string, optional): Additional context (max 1000 chars)

**Validation Rules**:
- `summary` must be 10-500 characters
- `metric_change` keys must match existing MetricTracker names
- `reported_at` must be after parent Interaction timestamp

**Relationships**:
- Belongs to one Interaction
- Updates MetricTracker history when provided

**Storage**: Embedded in Interaction in `.focus/memory.json`

**Example**:
```json
{
  "reported_at": "2026-02-03T16:00:00Z",
  "summary": "Shipped email-only signup. Removed 7 fields from initial form.",
  "metric_change": {
    "signup_completion_rate": 0.58
  },
  "bottleneck_resolved": false,
  "notes": "Completion improved significantly but still seeing drop-off after email verification. May need to investigate verification UX next."
}
```

---

### 10. ConversationMemory

Collection of all interactions for a project.

**Attributes**:
- `interactions` (list[Interaction], required): Chronologically sorted interactions
- `total_count` (int, required): Total interactions (including archived)
- `archived_files` (list[string], optional): Paths to archived memory files

**Validation Rules**:
- `interactions` must be sorted by timestamp ascending
- `total_count` >= `len(interactions)`
- When `len(interactions)` > 100, oldest should be archived

**Relationships**:
- Belongs to one ProjectContext
- Contains many Interaction objects

**Storage**: `.focus/memory.json` (active), `.focus/memory_archive_*.json` (historical)

**Example**:
```json
{
  "interactions": [
    { "id": "...", "timestamp": "2026-01-27T10:30:00Z", "..." },
    { "id": "...", "timestamp": "2026-01-30T09:00:00Z", "..." }
  ],
  "total_count": 47,
  "archived_files": [
    ".focus/memory_archive_2025-12.json"
  ]
}
```

---

## Entity Relationship Diagram

```
ProjectContext
  ├── has one current_bottleneck: Bottleneck
  ├── has one memory: ConversationMemory
  └── references many personas: Persona

ConversationMemory
  └── contains many interactions: Interaction

Interaction
  ├── contains one bottleneck: Bottleneck
  ├── contains one recommendation: Recommendation
  └── has one outcome: InteractionOutcome (optional)

Recommendation
  ├── contains one plan: ActionPlan
  └── references many personas: Persona (via personas_used)

ActionPlan
  └── contains 1-3 steps: ActionStep

Bottleneck
  └── has one metric: MetricTracker (optional)

ActionStep
  └── references one metric: MetricTracker

InteractionOutcome
  └── updates many metrics: MetricTracker (via metric_change)
```

---

## State Transitions

### Bottleneck Status
- **active** → **resolved**: When user reports bottleneck cleared (outcome.bottleneck_resolved = true)
- **active** → **shifted**: When plateau detected and new bottleneck identified
- **resolved** → (final state): Bottleneck archived, no longer current

### Recommendation Validation Status
- **valid**: Passed constitutional validation
- **failed_validation**: Failed validation, regeneration triggered
- **bypassed**: User used `--no-validation` flag (for debugging)

### Persona Type
- **builtin**: Shipped with Focus Agent, immutable
- **custom**: User-added, can be edited or removed

---

## Validation Summary

All entities have well-defined validation rules enforced via Pydantic models. Key constraints:

1. **String length limits** prevent memory bloat and ensure conciseness
2. **Enum types** enforce valid state values
3. **Date/time ordering** ensures chronological consistency
4. **Relationship cardinality** enforced via optional/required fields
5. **Custom validators** for domain rules (e.g., plan steps ≤ 3, ignore list 3-10 items)

Ready for Phase 1: Contract definitions.
