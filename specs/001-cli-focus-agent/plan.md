# Implementation Plan: CLI Focus Agent

**Branch**: `001-cli-focus-agent` | **Date**: 2026-01-27 | **Spec**: [spec.md](spec.md)  
**Input**: Feature specification from `/specs/001-cli-focus-agent/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a command-line Focus Agent that reduces project overwhelm by identifying bottlenecks and providing clear, actionable recommendations. The agent maintains conversation memory across sessions, enforces constitutional principles (clarity over completeness, bottleneck-first thinking, hidden frameworks), and supports extensible personas for domain-specific advice. Core functionality includes project initialization (`focus init`), daily guidance (`focus ask`), history tracking (`focus history`), and custom persona management (`focus persona add/list`).

## Technical Context

**Language/Version**: Python 3.11  
**Primary Dependencies**: Click (CLI framework), Pydantic (data validation), YAML/JSON (configuration), OpenAI/Anthropic SDK (AI model access)  
**Storage**: Local filesystem (`.focus/` directory with YAML for config, JSON for memory, Markdown for personas)  
**Testing**: pytest (unit tests), pytest-mock (mocking), click.testing.CliRunner (CLI integration tests)  
**Target Platform**: Cross-platform (Windows, macOS, Linux) desktop environments  
**Project Type**: Single (CLI application with library separation)  
**Performance Goals**: Commands respond in <2 seconds (except AI generation which may take 5-10 seconds)  
**Constraints**: Local-only operation (no network except AI API calls), memory store efficient for 100+ interactions, constitutional validation must not add >500ms overhead  
**Scale/Scope**: Single-user tool, ~50 interactions typical per project, 5-10 personas maximum per project

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Constitutional Principles Validation

✅ **I. Clarity Over Completeness**
- Output validation layer will enforce 6-section format (Bottleneck, Focus, Why, Plan, Ignore List, Direction)
- Constitutional validator will reject outputs with framework jargon or >3 steps in plans
- Design includes explicit ignore list generation for every recommendation
- **Gate Status**: PASS - Design explicitly enforces clarity constraints

✅ **II. Bottleneck-First Thinking**
- Core algorithm starts every interaction with bottleneck identification/validation
- Memory system tracks previous bottlenecks and detects shifts when metrics plateau
- Persona selection prioritizes bottleneck relevance over comprehensive coverage
- **Gate Status**: PASS - Bottleneck identification is foundational to architecture

✅ **III. Strategic Synthesis (Hidden Frameworks)**
- Built-in personas (Game Theory, Growth Strategy, StoryBrand) loaded from prompt templates
- Synthesis engine combines persona outputs internally, strips framework terminology before user presentation
- No framework names exposed in CLI output or error messages
- **Gate Status**: PASS - Framework abstraction is core design principle

✅ **IV. Time-Bounded Experiments**
- Plan generator enforces 2-4 week horizons with max 3 steps
- Each step requires explicit metric and target value
- Plateau detection mechanism triggers bottleneck re-evaluation after 2-3 weeks of flat metrics
- **Gate Status**: PASS - Time bounds and metrics are structural requirements

✅ **V. Ruthless Scope Management**
- Ignore list generation is mandatory for every recommendation
- Sequencing logic makes dependencies explicit
- Scope creep detection flags non-bottleneck work requests
- **Gate Status**: PASS - Scope management is built into recommendation engine

### Summary
**All constitutional gates PASSED**. Design inherently enforces all 5 principles. No violations identified.

## Project Structure

### Documentation (this feature)

```text
specs/001-cli-focus-agent/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (Python/Click best practices, AI SDK patterns)
├── data-model.md        # Phase 1 output (ProjectContext, Memory, Persona, Recommendation entities)
├── quickstart.md        # Phase 1 output (Installation and first-run guide)
├── contracts/           # Phase 1 output (CLI command schemas, output format spec)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/
├── focus_agent/
│   ├── __init__.py
│   ├── cli/                    # Click command definitions
│   │   ├── __init__.py
│   │   ├── main.py            # Entry point, command group
│   │   ├── init_cmd.py        # focus init
│   │   ├── ask_cmd.py         # focus ask
│   │   ├── history_cmd.py     # focus history
│   │   ├── status_cmd.py      # focus status
│   │   ├── report_cmd.py      # focus report
│   │   ├── persona_cmd.py     # focus persona (add/list/remove)
│   │   └── rollback_cmd.py    # focus rollback
│   ├── core/                   # Business logic (framework-agnostic)
│   │   ├── __init__.py
│   │   ├── config.py          # Configuration management
│   │   ├── memory.py          # Conversation memory operations
│   │   ├── persona.py         # Persona loading and management
│   │   ├── bottleneck.py      # Bottleneck identification logic
│   │   ├── recommendation.py  # Recommendation generation
│   │   ├── validator.py       # Constitutional validation
│   │   └── synthesizer.py     # Multi-persona synthesis
│   ├── models/                 # Data models (Pydantic)
│   │   ├── __init__.py
│   │   ├── project.py         # ProjectContext
│   │   ├── conversation.py    # ConversationMemory, Interaction
│   │   ├── persona.py         # Persona, BuiltInPersona
│   │   ├── recommendation.py  # Recommendation, ActionPlan
│   │   └── bottleneck.py      # Bottleneck
│   ├── ai/                     # AI model integration
│   │   ├── __init__.py
│   │   ├── client.py          # AI client abstraction
│   │   ├── prompts.py         # Prompt templates and management
│   │   └── parser.py          # Response parsing and validation
│   └── utils/                  # Utilities
│       ├── __init__.py
│       ├── filesystem.py      # .focus/ directory operations
│       ├── formatters.py      # Output formatting (terminal colors, tables)
│       └── errors.py          # Custom exceptions

tests/
├── unit/
│   ├── test_config.py
│   ├── test_memory.py
│   ├── test_persona.py
│   ├── test_bottleneck.py
│   ├── test_recommendation.py
│   ├── test_validator.py
│   └── test_synthesizer.py
├── integration/
│   ├── test_cli_init.py
│   ├── test_cli_ask.py
│   ├── test_cli_history.py
│   ├── test_cli_persona.py
│   └── test_end_to_end.py
└── fixtures/
    ├── sample_project.yaml
    ├── sample_memory.json
    └── sample_personas/

personas/                       # Built-in persona prompts
├── game_theory.md
├── growth_strategy.md
└── storybrand.md

pyproject.toml                  # Project metadata, dependencies, build config
README.md
.gitignore
```

## Re-Evaluation: Constitution Check (Post-Design)

*Required after Phase 1 design completion*

### Validation Against Research & Data Model

✅ **I. Clarity Over Completeness**
- Data model enforces 6-section Recommendation structure (see data-model.md)
- ConstitutionalValidator class implements jargon detection and step-count limits (see research.md §4)
- CLI contracts specify exact output format with no optional sections (see contracts/cli_commands.md)
- **Status**: Design fully implements clarity constraints

✅ **II. Bottleneck-First Thinking**
- Bottleneck entity is first-class model with status tracking and plateau detection
- Memory structure tracks bottleneck history and metric evolution
- Recommendation generation starts with bottleneck identification (see data-model.md §3 Bottleneck)
- **Status**: Bottleneck-first thinking is architectural foundation

✅ **III. Strategic Synthesis (Hidden Frameworks)**
- Persona system loads prompts from markdown, synthesizes internally (see research.md §5)
- ConstitutionalValidator.BANNED_TERMS list enforces jargon removal
- Built-in personas (Game Theory, Growth Strategy, StoryBrand) abstracted from user output
- **Status**: Framework hiding is enforced via validation layer

✅ **IV. Time-Bounded Experiments**
- ActionPlan model enforces duration_weeks ∈ [2, 4] via Pydantic validator
- ActionStep requires metric + target + deadline for each step
- MetricTracker implements plateau detection with configurable thresholds
- **Status**: Time bounds and metrics are type-level guarantees

✅ **V. Ruthless Scope Management**
- Recommendation model requires ignore_list field (3-10 items)
- Plan model limits steps to 1-3 via validator
- Sequencing logic in ActionPlan makes dependencies explicit
- **Status**: Scope management is structurally enforced

### Post-Design Summary
**All constitutional gates remain PASSED**. Research findings (Click for CLI, Pydantic for validation, hybrid storage) align with constitutional requirements. Data model enforces principles via type system. No violations introduced during design phase.

## Complexity Tracking

*No complexity violations detected. Constitution does not require complexity tracking for this design.*

## Phase Summary

### Phase 0: Research ✅ COMPLETE
**Artifacts**:
- [research.md](research.md) - 6 research questions resolved

**Key Decisions**:
- Python CLI: Click 8.x (mature, testable, extensible)
- AI Integration: Direct OpenAI/Anthropic SDKs with abstraction layer (no LangChain)
- Storage: Hybrid (YAML config, JSON memory, Markdown personas)
- Validation: Post-generation constitutional validator with regeneration
- Personas: Template-based markdown with YAML frontmatter
- Memory: Sliding window (50 active) with auto-archiving (>100 total)

### Phase 1: Design ✅ COMPLETE
**Artifacts**:
- [data-model.md](data-model.md) - 10 entities with relationships and validation rules
- [contracts/cli_commands.md](contracts/cli_commands.md) - 8 CLI commands with I/O specs
- [quickstart.md](quickstart.md) - 5-minute getting started guide

**Key Structures**:
- **10 Entities**: ProjectContext, Bottleneck, MetricTracker, Recommendation, ActionPlan, ActionStep, Persona, Interaction, InteractionOutcome, ConversationMemory
- **8 Commands**: init, ask, status, history, report, persona (add/list), rollback, --help/--version
- **Storage Format**: `.focus/` directory with config.yaml, memory.json, personas/*.md

### Phase 2: Tasks (Next Step)
**Command**: `/speckit.tasks` (not executed by `/speckit.plan`)

**Expected Output**: Task breakdown organized by user story from spec.md

## Next Steps

### For Implementation
1. **Run task generation**:
   ```bash
   /speckit.tasks
   ```
   This will break the plan into concrete implementation tasks organized by user story priority.

2. **Implement P1 user stories first** (MVP):
   - US1: Initialize Agent (`focus init`)
   - US2: Get Daily Focus (`focus ask`)

3. **Test-driven development**:
   - Write unit tests for core logic (validator, memory, persona)
   - Write integration tests for CLI commands (using click.testing.CliRunner)
   - Validate against acceptance scenarios in spec.md

### For Validation
1. **Constitution compliance check**: Run sample questions through agent, verify output matches 6-section format with no jargon
2. **Performance validation**: Verify commands respond in <2 seconds (excluding AI generation)
3. **Memory validation**: Test with 100+ interactions to verify archiving works

### Technology Setup
1. **Create Python project**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install click pydantic pyyaml openai anthropic pytest pytest-mock
   ```

2. **Configure pyproject.toml** with dependencies from research.md

3. **Implement project structure** as defined in this plan

## Open Questions & Decisions

*All research questions resolved in Phase 0. No blockers for implementation.*

---

**Plan Status**: ✅ COMPLETE  
**Branch**: `001-cli-focus-agent`  
**Next Command**: `/speckit.tasks` to generate implementation tasks

**Artifacts Generated**:
- ✅ [plan.md](plan.md) - This file
- ✅ [research.md](research.md) - Technology decisions
- ✅ [data-model.md](data-model.md) - Entity definitions
- ✅ [quickstart.md](quickstart.md) - User guide
- ✅ [contracts/cli_commands.md](contracts/cli_commands.md) - CLI specifications
