# Research: CLI Focus Agent

**Purpose**: Resolve technical unknowns and identify best practices for Python 3.11 CLI application with AI integration  
**Date**: 2026-01-27

## Research Questions & Findings

### 1. Python CLI Framework Selection (Click vs Typer vs argparse)

**Decision**: Click 8.x

**Rationale**:
- **Mature ecosystem**: Click is battle-tested (used by Flask, AWS CLI, many enterprise tools)
- **Decorator-based API**: Clean, Pythonic command definitions with `@click.command()`
- **Testing support**: Built-in `CliRunner` for integration testing without subprocess spawning
- **Extensibility**: Easy command groups for `focus persona add/list`, nested subcommands
- **Parameter handling**: Excellent validation, type conversion, and help text generation

**Alternatives considered**:
- Typer: Newer, type-hint based. Less mature, smaller ecosystem. Would work but Click is safer choice.
- argparse: Standard library but verbose. Would require more boilerplate for command groups.

**Best Practices**:
- Separate command definitions (cli/) from business logic (core/)
- Use Click groups for related commands (`focus persona add/list`)
- Leverage `@click.pass_context` for sharing state across commands
- Use `click.echo()` instead of `print()` for testability
- Implement `--help` text as docstrings on command functions

---

### 2. AI SDK Integration Pattern (OpenAI vs Anthropic vs LangChain)

**Decision**: Direct SDK integration (OpenAI + Anthropic) with abstraction layer, NO LangChain

**Rationale**:
- **Simplicity**: Direct SDK calls are transparent, debuggable, and low-dependency
- **Constitutional validation**: Need full control over prompt construction and response parsing to enforce constitutional principles
- **LangChain overhead**: Adds 50+ dependencies, complex abstractions unnecessary for our focused use case
- **Multi-provider support**: Abstraction layer (`ai/client.py`) enables switching between OpenAI/Anthropic/local models

**Pattern**:
```python
# ai/client.py - Abstract base class
class AIClient(ABC):
    @abstractmethod
    def generate(self, messages: List[Message]) -> str:
        pass

# ai/openai_client.py
class OpenAIClient(AIClient):
    def generate(self, messages):
        return openai.ChatCompletion.create(...)

# ai/anthropic_client.py
class AnthropicClient(AIClient):
    def generate(self, messages):
        return anthropic.Completion.create(...)
```

**Best Practices**:
- Store API keys in environment variables or `.focus/config.yaml` (never hardcode)
- Implement retry logic with exponential backoff for rate limits
- Parse structured outputs using Pydantic models (validates 6-section format)
- Cache persona prompts to avoid re-reading files on every invocation

---

### 3. Local Storage Strategy (SQLite vs JSON vs YAML)

**Decision**: Hybrid approach - YAML for config, JSON for memory, Markdown for personas

**Rationale**:
- **Configuration (YAML)**: Human-readable, editable, supports comments. Users may hand-edit `.focus/config.yaml` to set API keys or preferences.
- **Memory (JSON)**: Structured, efficient for chronological append operations, easy to query recent N interactions.
- **Personas (Markdown)**: Prompts are long-form text. Markdown enables formatting, examples, and version control friendliness.

**File Structure**:
```
.focus/
├── config.yaml           # API keys, model preferences, user settings
├── memory.json           # Conversation history (chronological array)
├── personas/
│   ├── game_theory.md   # Built-in (copied from src on init)
│   ├── growth_strategy.md
│   ├── storybrand.md
│   └── custom_marketing.md  # User-added
└── checkpoints/          # Rollback snapshots
    ├── 2026-01-20.json
    └── 2026-01-27.json
```

**Best Practices**:
- Use Pydantic models to parse/validate all file formats
- Implement atomic writes (write to temp file, then rename) to prevent corruption
- Auto-archive memory.json after 100 interactions (compress to `memory_archive_2026-01.json`)
- Validate persona markdown for required sections (role, expertise, output format)

**Alternatives considered**:
- SQLite: Overkill for simple append-only memory. Adds dependency and complexity. Would be good for multi-project aggregation (future feature).
- All JSON: Config in JSON is harder for humans to edit (no comments). YAML is better UX.

---

### 4. Constitutional Validation Implementation

**Decision**: Post-generation validation layer with regex + Pydantic parsing

**Rationale**:
- **Fail fast**: Validate AI output before presenting to user
- **Regeneration**: If validation fails, add correction prompt and retry (max 2 attempts)
- **Rule enforcement**: Check for framework jargon (list of banned terms), verify 6-section structure, count plan steps

**Validation Rules**:
```python
# validator.py
class ConstitutionalValidator:
    BANNED_TERMS = [
        "AARRR", "ICE", "Nash equilibrium", "Pareto", 
        "StoryBrand", "SB7", "Bayesian", "Power Law", 
        "level-k reasoning", "game theory"
    ]
    
    def validate(self, recommendation: Recommendation) -> ValidationResult:
        errors = []
        
        # Rule 1: No framework jargon
        text = recommendation.full_text.lower()
        for term in self.BANNED_TERMS:
            if term.lower() in text:
                errors.append(f"Framework jargon detected: {term}")
        
        # Rule 2: Max 3 steps in plan
        if len(recommendation.plan.steps) > 3:
            errors.append(f"Plan has {len(steps)} steps, max is 3")
        
        # Rule 3: All 6 sections present
        required = ["bottleneck", "focus", "why", "plan", "ignore_list", "direction"]
        missing = [s for s in required if not getattr(recommendation, s)]
        if missing:
            errors.append(f"Missing sections: {missing}")
        
        # Rule 4: Plan horizon 2-4 weeks
        if not (14 <= recommendation.plan.duration_days <= 28):
            errors.append(f"Plan horizon {duration} days, must be 14-28")
        
        return ValidationResult(valid=len(errors)==0, errors=errors)
```

**Best Practices**:
- Log validation failures for constitution refinement
- Provide user escape hatch: `focus ask --no-validation` for debugging
- Track validation failure rate (should be <5% after initial tuning)

---

### 5. Persona System Architecture

**Decision**: Template-based with structured markdown format + metadata

**Rationale**:
- **Extensibility**: Users can add custom personas by dropping markdown files in `.focus/personas/`
- **Validation**: Enforce structure (YAML frontmatter + markdown body) to catch malformed prompts
- **Activation**: Score each persona's relevance to current bottleneck, select top 2-3 for synthesis

**Persona Format**:
```markdown
---
name: Game Theory Copilot
expertise: ["negotiation", "competition", "strategic decisions", "pricing", "partnerships"]
activation_keywords: ["negotiate", "compete", "opponent", "strategy", "win", "deal"]
priority: high
---

# Role
You are Game Theory Copilot, a decision partner that rigorously applies game theory to real-world choices...

# Analysis Workflow
1. Problem Snapshot
2. Game Model (Players, Strategies, Payoffs)
3. Solution Concepts (Nash, Subgame-Perfect, Bayesian)
...
```

**Best Practices**:
- Use YAML frontmatter for metadata (expertise tags, activation rules)
- Score persona relevance: `score = len(set(keywords) & set(user_question_words))`
- Limit to 2-3 active personas per recommendation to avoid synthesis complexity
- Built-in personas are immutable (copied to `.focus/personas/` but changes don't affect src)

---

### 6. Memory Management & Plateau Detection

**Decision**: Sliding window with metadata-based plateau detection

**Rationale**:
- **Performance**: Keep recent 50 interactions in memory, lazy-load older history on demand
- **Plateau detection**: Track metric change over time, flag when <5% improvement for 2-3 consecutive check-ins
- **Checkpoints**: Auto-save state every 10 interactions for rollback support

**Memory Structure**:
```json
{
  "interactions": [
    {
      "timestamp": "2026-01-27T10:30:00Z",
      "user_question": "What should I work on today?",
      "bottleneck": "User onboarding conversion rate (30%)",
      "recommendation": { /* full 6-section object */ },
      "outcome": null  // Filled by 'focus report'
    },
    {
      "timestamp": "2026-01-30T09:15:00Z",
      "user_question": "Still working on onboarding, what's next?",
      "bottleneck": "User onboarding conversion rate (31%)",  // Slight improvement
      "recommendation": { /* ... */ },
      "outcome": "Implemented signup flow simplification"
    },
    {
      "timestamp": "2026-02-06T10:00:00Z",
      "user_question": "Check progress",
      "bottleneck": "User onboarding conversion rate (31%)",  // No improvement
      "recommendation": { /* plateau detected, shifted bottleneck */ },
      "outcome": null
    }
  ],
  "metrics": {
    "user_onboarding_conversion": [
      {"date": "2026-01-27", "value": 0.30},
      {"date": "2026-01-30", "value": 0.31},
      {"date": "2026-02-06", "value": 0.31}  // Plateau trigger
    ]
  }
}
```

**Plateau Detection Algorithm**:
1. Extract last 3 interactions for current bottleneck
2. Calculate metric change: `(latest - oldest) / oldest`
3. If change < 5% AND timespan >= 14 days → declare plateau
4. Prompt user to validate bottleneck shift

**Best Practices**:
- Archive to `memory_archive_YYYY-MM.json` when main memory exceeds 100 interactions
- Compress archived memory (remove recommendation details, keep bottlenecks and outcomes)
- Use ISO 8601 timestamps for cross-platform compatibility
- Store metrics separately for efficient plateau queries

---

## Technology Stack Summary

| Component | Technology | Version | Justification |
|-----------|-----------|---------|---------------|
| Language | Python | 3.11+ | Modern type hints, pattern matching, performance |
| CLI Framework | Click | 8.x | Mature, testable, clean API |
| Data Validation | Pydantic | 2.x | Type-safe models, JSON parsing, validation |
| AI Client | OpenAI SDK | 1.x | GPT-4 access, structured outputs |
| AI Client Alt | Anthropic SDK | 0.x | Claude access (fallback option) |
| Config Format | YAML | 1.1 | Human-readable, supports comments |
| Memory Format | JSON | - | Structured, efficient for append ops |
| Testing | pytest | 7.x | Industry standard, rich plugin ecosystem |
| Mocking | pytest-mock | 3.x | Clean mocking syntax |
| Terminal UI | Rich (optional) | 13.x | Beautiful output formatting (nice-to-have) |

**Minimum Dependencies**:
```toml
[tool.poetry.dependencies]
python = "^3.11"
click = "^8.1"
pydantic = "^2.5"
pyyaml = "^6.0"
openai = "^1.0"
anthropic = "^0.18"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4"
pytest-mock = "^3.12"
black = "^24.0"
ruff = "^0.1"
```

---

## Open Questions Resolved

1. ~~How to handle AI API rate limits?~~ → Exponential backoff with retry decorator, user-visible progress indicator
2. ~~Should personas be plugins or files?~~ → Markdown files for simplicity, validation on load
3. ~~How to test AI-dependent code?~~ → Mock AI client responses, fixtures for validation testing
4. ~~Memory growth strategy?~~ → Auto-archive after 100 interactions, sliding window for active memory
5. ~~Rollback granularity?~~ → Checkpoint every 10 interactions, user can specify timeframe (e.g., "2 weeks ago")

All research questions resolved. Ready for Phase 1: Data Model & Contracts.
