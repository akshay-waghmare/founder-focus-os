# CLI Command Contracts

**Purpose**: Define input/output contracts for all Focus Agent CLI commands  
**Date**: 2026-01-27

## Command: `focus init`

### Description
Initialize Focus Agent in the current directory by creating `.focus/` workspace.

### Usage
```bash
focus init [OPTIONS]
```

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--name` | string | No | Directory name | Project name |
| `--type` | choice | No | Interactive | Project type: software, business, learning, personal |
| `--force` | flag | No | False | Reinitialize even if .focus/ exists |
| `--api-key` | string | No | From env | OpenAI/Anthropic API key |

### Exit Codes
- `0`: Success, .focus/ created
- `1`: .focus/ already exists (use --force to override)
- `2`: Invalid project type
- `3`: Missing API key and not in environment

### Output Format
**Success**:
```
✓ Focus Agent initialized in: /path/to/project
✓ Created configuration: .focus/config.yaml
✓ Loaded 3 built-in personas: Game Theory, Growth Strategy, StoryBrand

Next steps:
  1. Set API key: export OPENAI_API_KEY=sk-...
  2. Ask for guidance: focus ask "what should I work on?"
  3. View status: focus status
```

**Interactive Prompt** (if --name not provided):
```
Project name: [user input]
Project type (software/business/learning/personal): [user selection]
Brief description (optional): [user input]
```

### Files Created
```
.focus/
├── config.yaml           # ProjectContext
├── memory.json          # Empty ConversationMemory
└── personas/            # Built-in personas copied
    ├── game_theory.md
    ├── growth_strategy.md
    └── storybrand.md
```

---

## Command: `focus ask`

### Description
Request guidance from Focus Agent on what to work on next.

### Usage
```bash
focus ask [QUESTION] [OPTIONS]
```

### Arguments
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `QUESTION` | string | Yes | Question or context (quotes recommended) |

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--no-validation` | flag | No | False | Skip constitutional validation (debugging) |
| `--personas` | list | No | Auto-select | Force specific personas (comma-separated) |
| `--format` | choice | No | rich | Output format: rich, plain, json |

### Exit Codes
- `0`: Success, recommendation generated
- `1`: Not initialized (run `focus init` first)
- `2`: AI API error (network/auth issue)
- `3`: Validation failure after 2 retries
- `4`: Invalid persona name(s) in --personas

### Output Format (rich - default)
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Current Bottleneck
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

User onboarding conversion drops 70% at signup form

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Recommended Focus
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Implement progressive signup (email-only first, details later)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Why This Focus
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Friction analysis shows users abandon when faced with 8 required fields.
Progressive disclosure reduces cognitive load and commitment fear. Similar
pattern raised conversion 2x in SaaS benchmarks.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Plan (2 weeks)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Ship email-only signup with magic link
   Metric: signup_completion_rate → 60%
   Deadline: Feb 3

2. Add progressive profile completion post-login
   Metric: profile_completion_rate → 80%
   Deadline: Feb 10

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Ignore List
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  • OAuth integration (adds complexity, unclear benefit)
  • Email verification before first login (friction point)
  • Password strength requirements (defer until proven security need)
  • Multi-step signup wizard (more steps = more drop-off)
  • Social proof widgets on signup page (optimization, not bottleneck)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Project Direction
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Minimize signup friction to unlock activation bottleneck, then focus on retention

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Personas consulted: Growth Strategy Expert, Game Theory Copilot
```

### Output Format (json)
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
  "personas_used": ["Growth Strategy Expert", "Game Theory Copilot"],
  "timestamp": "2026-01-27T10:30:00Z"
}
```

---

## Command: `focus status`

### Description
Display current project state and Focus Agent status.

### Usage
```bash
focus status [OPTIONS]
```

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--format` | choice | No | rich | Output format: rich, plain, json |

### Exit Codes
- `0`: Success
- `1`: Not initialized

### Output Format (rich)
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Project Status
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Name:                Focus Agent MVP
Type:                Software
Created:             Jan 27, 2026
Last Interaction:    Jan 30, 2026 (3 days ago)
Total Interactions:  12

Current Bottleneck:
  "User onboarding conversion drops 70% at signup form"
  Identified: Jan 27, 2026
  Last validated: Jan 30, 2026

Active Personas:     3 built-in, 1 custom
  • Game Theory Copilot (builtin)
  • Growth Strategy Expert (builtin)
  • StoryBrand Advisor (builtin)
  • Marketing Automation Expert (custom)
```

### Output Format (json)
```json
{
  "project": {
    "name": "Focus Agent MVP",
    "type": "software",
    "created_at": "2026-01-27T09:00:00Z",
    "last_interaction_at": "2026-01-30T14:00:00Z"
  },
  "current_bottleneck": {
    "description": "User onboarding conversion drops 70% at signup form",
    "identified_at": "2026-01-27T10:30:00Z",
    "last_validated_at": "2026-01-30T14:00:00Z",
    "status": "active"
  },
  "stats": {
    "total_interactions": 12,
    "active_personas": 4,
    "builtin_personas": 3,
    "custom_personas": 1
  }
}
```

---

## Command: `focus history`

### Description
Display chronological list of past interactions and recommendations.

### Usage
```bash
focus history [OPTIONS]
```

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--limit` | int | No | 10 | Number of recent interactions to show |
| `--format` | choice | No | rich | Output format: rich, plain, json |
| `--full` | flag | No | False | Show full recommendations (not just summaries) |

### Exit Codes
- `0`: Success
- `1`: Not initialized
- `2`: No history found

### Output Format (rich, summary)
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Interaction History (10 most recent)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Jan 30, 2026 14:00]
Q: "Still working on signup, what's next?"
Bottleneck: User onboarding conversion stuck at 31%
Focus: Validate current approach, then optimize email flow
Outcome: ✓ Reported - "Shipped magic link, seeing 42% conversion"

[Jan 27, 2026 10:30]
Q: "What should I focus on to get users onboarding faster?"
Bottleneck: Signup form completion rate is 30%
Focus: Implement progressive signup (email-only first)
Outcome: ⏳ Pending

[Jan 25, 2026 09:00]
Q: "How do I prioritize features?"
Bottleneck: No clear product roadmap
Focus: Run AARRR funnel analysis to identify conversion drops
Outcome: ✓ Reported - "Found 70% drop at signup step"

...

Use --full to see complete recommendations
Use --limit N to show more/fewer interactions
```

### Output Format (json)
```json
{
  "interactions": [
    {
      "timestamp": "2026-01-30T14:00:00Z",
      "user_question": "Still working on signup, what's next?",
      "bottleneck": "User onboarding conversion stuck at 31%",
      "focus": "Validate current approach, then optimize email flow",
      "outcome": {
        "reported_at": "2026-02-03T16:00:00Z",
        "summary": "Shipped magic link, seeing 42% conversion"
      }
    },
    ...
  ],
  "total": 12,
  "showing": 10
}
```

---

## Command: `focus report`

### Description
Log the outcome of following a recommendation to inform future guidance.

### Usage
```bash
focus report [SUMMARY] [OPTIONS]
```

### Arguments
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `SUMMARY` | string | Yes | What you did (quotes recommended) |

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--metric` | string | No | None | Metric update: name=value (e.g., signup_rate=0.42) |
| `--resolved` | flag | No | False | Mark current bottleneck as resolved |
| `--notes` | string | No | None | Additional context |

### Exit Codes
- `0`: Success, outcome recorded
- `1`: Not initialized
- `2`: No interactions to report on
- `3`: Invalid metric format

### Output Format
```
✓ Outcome recorded for interaction from Jan 27, 2026

Summary: Shipped magic link, seeing 42% conversion
Metric update: signup_completion_rate: 30% → 42%
Bottleneck status: Still active (not resolved)

Next: Run 'focus ask' to get updated guidance based on this progress
```

---

## Command: `focus persona add`

### Description
Add a custom persona from a markdown file.

### Usage
```bash
focus persona add <NAME> [OPTIONS]
```

### Arguments
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `NAME` | string | Yes | Persona name (displayed in output) |

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--prompt-file` | path | Yes | - | Path to markdown prompt file |
| `--priority` | choice | No | medium | Priority: high, medium, low |

### Exit Codes
- `0`: Success, persona added
- `1`: Not initialized
- `2`: Persona name already exists
- `3`: Invalid prompt file (missing required sections)
- `4`: File not found

### Output Format
```
✓ Custom persona added: Marketing Automation Expert

Loaded from: ./prompts/marketing.md
Expertise: email campaigns, segmentation, funnel optimization
Activation keywords: email, campaign, automate, funnel
Priority: medium

Next: Use 'focus persona list' to see all personas
```

---

## Command: `focus persona list`

### Description
Display all available personas (built-in and custom).

### Usage
```bash
focus persona list [OPTIONS]
```

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--format` | choice | No | rich | Output format: rich, plain, json |

### Exit Codes
- `0`: Success
- `1`: Not initialized

### Output Format (rich)
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Available Personas (4 total)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Built-in Personas (3):

  Game Theory Copilot [HIGH]
  Expertise: negotiation, competition, strategic decisions, pricing
  Activation: negotiate, compete, deal, strategy, opponent

  Growth Strategy Expert [HIGH]
  Expertise: acquisition, activation, retention, revenue, referral
  Activation: growth, funnel, conversion, metrics, experiment

  StoryBrand Advisor [MEDIUM]
  Expertise: messaging, positioning, narrative, customer journey
  Activation: message, story, brand, communicate, pitch

Custom Personas (1):

  Marketing Automation Expert [MEDIUM]
  Expertise: email campaigns, segmentation, funnel optimization
  Activation: email, campaign, automate, funnel
  File: .focus/personas/custom_marketing.md
```

---

## Command: `focus rollback`

### Description
View or restore project state from a past timepoint.

### Usage
```bash
focus rollback <TIMEFRAME> [OPTIONS]
```

### Arguments
| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `TIMEFRAME` | string | Yes | Time spec: "2w", "1 week", "2026-01-20", "5 days ago" |

### Options
| Option | Type | Required | Default | Description |
|--------|------|----------|---------|-------------|
| `--apply` | flag | No | False | Actually restore state (default is preview) |
| `--format` | choice | No | rich | Output format: rich, plain, json |

### Exit Codes
- `0`: Success
- `1`: Not initialized
- `2`: No history at specified timeframe
- `3`: Invalid timeframe format

### Output Format (preview)
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
State at Jan 20, 2026 (7 days ago)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Current Bottleneck:
  "No clear product roadmap"

Last Recommendation:
  Focus: Run AARRR funnel analysis to identify conversion drops
  Plan: 2 weeks, 2 steps

Interactions since then: 7
Outcomes reported: 4

⚠ Preview mode - no changes made

To restore this state:
  focus rollback "1 week" --apply
```

---

## Command: `focus --version`

### Description
Show Focus Agent version information.

### Usage
```bash
focus --version
```

### Output Format
```
Focus Agent v0.1.0
Python 3.11.7
Constitution: v1.0.0
```

---

## Command: `focus --help`

### Description
Display help for all commands.

### Usage
```bash
focus --help
focus <command> --help
```

### Output Format
```
Usage: focus [OPTIONS] COMMAND [ARGS]...

  Focus Agent - A thinking partner that helps you decide what to work on.

Options:
  --version   Show version and exit.
  --help      Show this message and exit.

Commands:
  init      Initialize Focus Agent in current directory
  ask       Request guidance on what to work on next
  status    Show project state and current bottleneck
  history   View past interactions and recommendations
  report    Log outcome of following a recommendation
  persona   Manage custom advisor personas
  rollback  View or restore past project state
```

---

## Error Messages

All error messages follow this format:
```
Error: <Brief description>

<Detailed explanation>

<Suggested fix>
```

**Examples**:

Not initialized:
```
Error: Focus Agent not initialized

The current directory doesn't have a .focus/ workspace.

Fix: Run 'focus init' to initialize
```

AI API error:
```
Error: Unable to generate recommendation

API request failed: Authentication error (401)

Fix: Set your API key: export OPENAI_API_KEY=sk-...
     Or add to config: .focus/config.yaml
```

Validation failure:
```
Error: Recommendation failed constitutional validation

The generated output contained framework jargon: "AARRR"

This violates Principle III: Strategic Synthesis (Hidden Frameworks)

Retrying... (attempt 2/2)
```

---

## Configuration File Format

`.focus/config.yaml`:
```yaml
# Project configuration
project:
  name: "Focus Agent MVP"
  type: software
  description: "Build a CLI tool that helps developers decide what to work on"
  created_at: "2026-01-27T09:00:00Z"
  last_interaction_at: "2026-01-30T14:00:00Z"

# Current bottleneck
current_bottleneck:
  description: "User onboarding conversion drops 70% at signup form"
  identified_at: "2026-01-27T10:30:00Z"
  last_validated_at: "2026-01-30T14:00:00Z"
  status: active

# AI configuration
ai:
  provider: openai  # or anthropic
  model: gpt-4-turbo-preview
  api_key: null  # Set via environment or here
  temperature: 0.7
  max_tokens: 2000

# Personas
personas:
  builtin:
    - name: "Game Theory Copilot"
      priority: high
      file_path: ".focus/personas/game_theory.md"
  custom:
    - name: "Marketing Automation Expert"
      priority: medium
      file_path: ".focus/personas/custom_marketing.md"

# Preferences
preferences:
  output_format: rich  # rich, plain, json
  auto_archive_threshold: 100  # interactions before archiving
  plateau_detection_weeks: 2
  max_personas_per_recommendation: 3
```

---

## Memory File Format

`.focus/memory.json`:
```json
{
  "interactions": [
    {
      "id": "a3f2d1c8-9b4e-4a7f-8c2d-1e5f6a7b8c9d",
      "timestamp": "2026-01-27T10:30:00Z",
      "user_question": "What should I focus on?",
      "bottleneck": {
        "description": "Signup form completion rate is 30%",
        "identified_at": "2026-01-27T10:30:00Z",
        "status": "active",
        "metric": {
          "name": "signup_completion_rate",
          "unit": "percentage",
          "target": 50.0,
          "current": 30.0
        }
      },
      "recommendation": {
        "bottleneck": "Signup form completion rate is 30%",
        "focus": "Implement progressive signup",
        "why": "...",
        "plan": { "..." },
        "ignore_list": ["..."],
        "direction": "...",
        "personas_used": ["Growth Strategy Expert"],
        "validation_status": "valid"
      },
      "outcome": {
        "reported_at": "2026-02-03T16:00:00Z",
        "summary": "Shipped magic link",
        "metric_change": {"signup_completion_rate": 0.42},
        "bottleneck_resolved": false
      }
    }
  ],
  "total_count": 12,
  "archived_files": []
}
```

---

## Contract Validation Checklist

All commands MUST:
- ✓ Return proper exit codes (0 for success, non-zero for errors)
- ✓ Provide helpful error messages with suggested fixes
- ✓ Support --help flag
- ✓ Validate inputs before processing
- ✓ Handle missing .focus/ gracefully (suggest `focus init`)
- ✓ Support --format flag for machine-readable output
- ✓ Use consistent terminology (from data model)
- ✓ Log errors for debugging (stderr)
- ✓ Never expose framework jargon to users
- ✓ Enforce constitutional principles in outputs
