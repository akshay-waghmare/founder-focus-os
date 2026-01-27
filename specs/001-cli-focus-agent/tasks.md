---
description: "Task list for CLI Focus Agent implementation"
---

# Tasks: CLI Focus Agent

**Input**: Design documents from `/specs/001-cli-focus-agent/`  
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅

**Tests**: Tests are NOT explicitly requested in spec, so test tasks are marked as optional enhancements.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

Single project structure (per plan.md):
- Source: `src/focus_agent/`
- Tests: `tests/`
- Built-in personas: `personas/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure per plan.md (src/focus_agent/ with cli/, core/, models/, ai/, utils/ subdirs)
- [ ] T002 Initialize Python 3.11 project with pyproject.toml (click, pydantic, pyyaml, openai, anthropic dependencies)
- [ ] T003 [P] Configure linting (ruff) and formatting (black) tools
- [ ] T004 [P] Create .gitignore for Python projects (.venv/, __pycache__/, *.pyc, .focus/, .env)
- [ ] T005 [P] Setup pytest configuration in pyproject.toml with coverage reporting
- [ ] T006 [P] Create README.md with installation instructions and quick start

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Data Models (Pydantic)

- [ ] T007 [P] Create ProjectContext model in src/focus_agent/models/project.py
- [ ] T008 [P] Create Bottleneck model in src/focus_agent/models/bottleneck.py
- [ ] T009 [P] Create MetricTracker and DataPoint models in src/focus_agent/models/bottleneck.py
- [ ] T010 [P] Create Recommendation model in src/focus_agent/models/recommendation.py
- [ ] T011 [P] Create ActionPlan and ActionStep models in src/focus_agent/models/recommendation.py
- [ ] T012 [P] Create Persona model in src/focus_agent/models/persona.py
- [ ] T013 [P] Create Interaction and InteractionOutcome models in src/focus_agent/models/conversation.py
- [ ] T014 [P] Create ConversationMemory model in src/focus_agent/models/conversation.py

### Core Utilities

- [ ] T015 [P] Implement filesystem utilities in src/focus_agent/utils/filesystem.py (.focus/ directory operations)
- [ ] T016 [P] Implement custom exceptions in src/focus_agent/utils/errors.py (NotInitializedError, ValidationError, AIClientError)
- [ ] T017 [P] Implement output formatters in src/focus_agent/utils/formatters.py (rich terminal formatting for 6-section output)

### Configuration & Storage

- [ ] T018 Create configuration manager in src/focus_agent/core/config.py (load/save config.yaml, validate settings)
- [ ] T019 Create memory manager in src/focus_agent/core/memory.py (load/save memory.json, append interactions, archiving)

### Constitutional Validation

- [ ] T020 Implement ConstitutionalValidator in src/focus_agent/core/validator.py (jargon detection, step count, section validation)

### AI Client Abstraction

- [ ] T021 [P] Create AI client interface in src/focus_agent/ai/client.py (abstract base class)
- [ ] T022 [P] Implement OpenAI client in src/focus_agent/ai/client.py (with retry logic)
- [ ] T023 [P] Implement Anthropic client in src/focus_agent/ai/client.py (with retry logic)
- [ ] T024 [P] Create prompt manager in src/focus_agent/ai/prompts.py (load persona templates, format messages)
- [ ] T025 [P] Create response parser in src/focus_agent/ai/parser.py (extract 6 sections from AI output)

### Built-in Personas

- [ ] T026 [P] Create Game Theory Copilot persona prompt in personas/game_theory.md (from user's original prompt)
- [ ] T027 [P] Create Growth Strategy Expert persona prompt in personas/growth_strategy.md (AARRR/ICE/Pareto expertise)
- [ ] T028 [P] Create StoryBrand Advisor persona prompt in personas/storybrand.md (SB7 framework expertise)

### CLI Entry Point

- [ ] T029 Create Click command group in src/focus_agent/cli/main.py (entry point with --version, --help)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Initialize Agent in New Project (Priority: P1) 🎯 MVP

**Goal**: User can run `focus init` to create `.focus/` workspace and start using the agent

**Independent Test**: Run `focus init` in empty directory, verify `.focus/config.yaml` created, 3 personas loaded

### Implementation for User Story 1

- [ ] T030 [P] [US1] Create init command in src/focus_agent/cli/init_cmd.py (Click command with options: --name, --type, --force, --api-key)
- [ ] T031 [US1] Implement interactive prompts for project setup in init_cmd.py (name, type, description)
- [ ] T032 [US1] Implement .focus/ directory creation logic (config.yaml, memory.json, personas/ subdirectory)
- [ ] T033 [US1] Copy built-in personas from personas/ to .focus/personas/ during init
- [ ] T034 [US1] Validate API key (check environment variables or --api-key option)
- [ ] T035 [US1] Create initial ProjectContext and save to config.yaml
- [ ] T036 [US1] Create empty ConversationMemory and save to memory.json
- [ ] T037 [US1] Display success message with next steps (per contracts/cli_commands.md)

### Optional: Tests for User Story 1

- [ ] T038 [P] [US1] Unit test for config.py: test save/load ProjectContext
- [ ] T039 [P] [US1] Unit test for filesystem.py: test .focus/ creation and validation
- [ ] T040 [P] [US1] Integration test for `focus init` using click.testing.CliRunner in tests/integration/test_cli_init.py
- [ ] T041 [P] [US1] Integration test for `focus init --force` (reinitialize existing project)

### Status Command (Supporting US1)

- [ ] T042 [P] [US1] Create status command in src/focus_agent/cli/status_cmd.py (display project state, bottleneck, personas)
- [ ] T043 [US1] Implement status output formatting (rich format per contracts/cli_commands.md)
- [ ] T044 [US1] Add --format json option for status command

**Checkpoint**: User Story 1 complete - users can initialize Focus Agent and check status

---

## Phase 4: User Story 2 - Get Daily Focus Recommendation (Priority: P1) 🎯 MVP

**Goal**: User can run `focus ask "question"` and receive 6-section recommendation with constitutional validation

**Independent Test**: Initialize project, run `focus ask "what should I work on?"`, verify 6-section output with no framework jargon

### Core Logic for User Story 2

- [ ] T045 [P] [US2] Implement bottleneck identification in src/focus_agent/core/bottleneck.py (analyze context, detect shifts)
- [ ] T046 [P] [US2] Implement persona loader in src/focus_agent/core/persona.py (load from .focus/personas/, parse YAML frontmatter)
- [ ] T047 [P] [US2] Implement persona scoring in src/focus_agent/core/persona.py (keyword matching, relevance calculation)
- [ ] T048 [US2] Implement multi-persona synthesizer in src/focus_agent/core/synthesizer.py (combine persona outputs, resolve conflicts)
- [ ] T049 [US2] Implement recommendation generator in src/focus_agent/core/recommendation.py (orchestrate bottleneck → personas → synthesis → validation)

### Ask Command Implementation

- [ ] T050 [P] [US2] Create ask command in src/focus_agent/cli/ask_cmd.py (Click command with options: --no-validation, --personas, --format)
- [ ] T051 [US2] Implement question processing (load memory, extract context, detect bottleneck shift)
- [ ] T052 [US2] Integrate AI client (call OpenAI/Anthropic with persona prompts)
- [ ] T053 [US2] Implement recommendation parsing (extract 6 sections from AI response using parser.py)
- [ ] T054 [US2] Apply constitutional validation (call validator.py, regenerate if failed, max 2 attempts)
- [ ] T055 [US2] Save interaction to memory.json (append to ConversationMemory)
- [ ] T056 [US2] Update current_bottleneck in config.yaml
- [ ] T057 [US2] Display recommendation in rich format (per contracts/cli_commands.md output spec)
- [ ] T058 [US2] Add --format json output option
- [ ] T059 [US2] Add --format plain output option (no colors, for piping)

### Error Handling for User Story 2

- [ ] T060 [P] [US2] Handle NotInitializedError (suggest running `focus init`)
- [ ] T061 [P] [US2] Handle AIClientError (auth failures, network errors, rate limits)
- [ ] T062 [P] [US2] Handle ValidationError (failed constitutional validation after 2 retries)
- [ ] T063 [P] [US2] Handle invalid persona names in --personas option

### Optional: Tests for User Story 2

- [ ] T064 [P] [US2] Unit test for bottleneck.py: test bottleneck identification logic
- [ ] T065 [P] [US2] Unit test for persona.py: test keyword scoring and selection
- [ ] T066 [P] [US2] Unit test for synthesizer.py: test multi-persona synthesis
- [ ] T067 [P] [US2] Unit test for validator.py: test jargon detection, step count, section validation
- [ ] T068 [P] [US2] Unit test for recommendation.py: test end-to-end recommendation generation (mocked AI)
- [ ] T069 [P] [US2] Integration test for `focus ask` with mocked AI responses in tests/integration/test_cli_ask.py
- [ ] T070 [P] [US2] Integration test for constitutional validation failure and regeneration

**Checkpoint**: User Story 2 complete - Core MVP functional (init + ask commands)

---

## Phase 5: User Story 3 - Maintain Conversation Memory (Priority: P2)

**Goal**: Agent remembers past interactions and references them in future recommendations

**Independent Test**: Have 3+ conversations, run `focus history`, verify chronological list; ask new question and verify agent references previous bottleneck

### History Command Implementation

- [ ] T071 [P] [US3] Create history command in src/focus_agent/cli/history_cmd.py (options: --limit, --format, --full)
- [ ] T072 [US3] Implement history formatting (summary view showing timestamp, question, bottleneck, outcome)
- [ ] T073 [US3] Implement --full flag (display complete recommendations)
- [ ] T074 [US3] Add --format json output for history
- [ ] T075 [US3] Handle empty history gracefully (no interactions yet)

### Report Command Implementation

- [ ] T076 [P] [US3] Create report command in src/focus_agent/cli/report_cmd.py (args: SUMMARY; options: --metric, --resolved, --notes)
- [ ] T077 [US3] Implement outcome recording (find most recent interaction, add InteractionOutcome)
- [ ] T078 [US3] Parse --metric option (format: metric_name=value)
- [ ] T079 [US3] Update MetricTracker history when metrics reported
- [ ] T080 [US3] Handle --resolved flag (mark bottleneck as resolved, trigger re-identification)
- [ ] T081 [US3] Save updated memory to memory.json
- [ ] T082 [US3] Display confirmation with metric changes

### Memory Enhancement in Ask Command

- [ ] T083 [US3] Enhance ask command to load conversation history before generating recommendation
- [ ] T084 [US3] Implement context injection (add relevant past interactions to AI prompt)
- [ ] T085 [US3] Implement bottleneck validation (check if previous bottleneck still relevant)

### Plateau Detection

- [ ] T086 [P] [US3] Implement plateau detection in src/focus_agent/core/bottleneck.py (check last 3 interactions, calculate metric change)
- [ ] T087 [US3] Trigger bottleneck shift when plateau detected (flat metrics for 2-3 weeks)
- [ ] T088 [US3] Prompt user to validate bottleneck shift

### Memory Archiving

- [ ] T089 [P] [US3] Implement auto-archiving in src/focus_agent/core/memory.py (move oldest interactions when >100 total)
- [ ] T090 [US3] Create compressed archive format (strip recommendation details, keep bottlenecks and outcomes)
- [ ] T091 [US3] Save archives to .focus/memory_archive_YYYY-MM.json

### Optional: Tests for User Story 3

- [ ] T092 [P] [US3] Unit test for memory.py: test append, load, archive operations
- [ ] T093 [P] [US3] Unit test for plateau detection algorithm
- [ ] T094 [P] [US3] Integration test for `focus history` command
- [ ] T095 [P] [US3] Integration test for `focus report` with metric updates
- [ ] T096 [P] [US3] Integration test for memory persistence across sessions

**Checkpoint**: User Story 3 complete - Agent has functional memory and learns from outcomes

---

## Phase 6: User Story 4 - Add Custom Personas/Prompts (Priority: P3)

**Goal**: User can add domain-specific personas to extend agent's expertise

**Independent Test**: Create custom persona markdown file, run `focus persona add`, verify it appears in `focus persona list`, ask question that triggers custom persona

### Persona Management Commands

- [ ] T097 [P] [US4] Create persona command group in src/focus_agent/cli/persona_cmd.py (subcommands: add, list, remove)
- [ ] T098 [US4] Implement `focus persona add` command (args: NAME; options: --prompt-file, --priority)
- [ ] T099 [US4] Validate persona markdown format (YAML frontmatter + body)
- [ ] T100 [US4] Check for duplicate persona names
- [ ] T101 [US4] Copy persona file to .focus/personas/ and register in config.yaml
- [ ] T102 [US4] Display success message with persona details

### Persona List Command

- [ ] T103 [P] [US4] Implement `focus persona list` command (options: --format)
- [ ] T104 [US4] Display builtin vs custom personas separately
- [ ] T105 [US4] Show expertise tags and activation keywords for each persona
- [ ] T106 [US4] Add --format json output

### Persona Remove Command (Optional Enhancement)

- [ ] T107 [P] [US4] Implement `focus persona remove` command (args: NAME)
- [ ] T108 [US4] Validate persona is custom (don't allow removing builtins)
- [ ] T109 [US4] Remove from config.yaml and optionally delete file

### Persona Integration in Ask

- [ ] T110 [US4] Enhance persona selector in core/persona.py to include custom personas
- [ ] T111 [US4] Respect --personas option to force specific persona selection
- [ ] T112 [US4] Display which personas contributed to recommendation (already in contracts)

### Optional: Tests for User Story 4

- [ ] T113 [P] [US4] Unit test for persona validation (markdown format, frontmatter parsing)
- [ ] T114 [P] [US4] Integration test for `focus persona add` with valid and invalid prompts
- [ ] T115 [P] [US4] Integration test for `focus persona list`
- [ ] T116 [P] [US4] Integration test for custom persona activation in `focus ask`

**Checkpoint**: User Story 4 complete - Agent is extensible with custom personas

---

## Phase 7: User Story 5 - View and Rollback Project State (Priority: P3)

**Goal**: User can view past state and optionally restore project context to previous checkpoint

**Independent Test**: Create several interactions over time, run `focus rollback "2 weeks"`, verify past state displayed, run with --apply and verify context restored

### Checkpoint Management

- [ ] T117 [P] [US5] Implement checkpoint creation in src/focus_agent/core/memory.py (auto-save every 10 interactions)
- [ ] T118 [US5] Save checkpoint snapshots to .focus/checkpoints/YYYY-MM-DD.json (ProjectContext + recent memory)

### Rollback Command

- [ ] T119 [P] [US5] Create rollback command in src/focus_agent/cli/rollback_cmd.py (args: TIMEFRAME; options: --apply, --format)
- [ ] T120 [US5] Parse timeframe specifications ("2w", "1 week", "2026-01-20", "5 days ago")
- [ ] T121 [US5] Find nearest checkpoint to specified time
- [ ] T122 [US5] Display preview of state at that timepoint (bottleneck, last recommendation, interaction count)
- [ ] T123 [US5] Implement --apply flag (restore config.yaml and memory.json from checkpoint)
- [ ] T124 [US5] Record rollback event in history
- [ ] T125 [US5] Display confirmation and instructions

### Error Handling

- [ ] T126 [P] [US5] Handle invalid timeframe format gracefully
- [ ] T127 [P] [US5] Handle case where no history exists at specified time
- [ ] T128 [P] [US5] Warn before destructive rollback (require confirmation or --force flag)

### Optional: Tests for User Story 5

- [ ] T129 [P] [US5] Unit test for timeframe parsing
- [ ] T130 [P] [US5] Unit test for checkpoint save/load operations
- [ ] T131 [P] [US5] Integration test for `focus rollback` preview mode
- [ ] T132 [P] [US5] Integration test for `focus rollback --apply` (restore state)

**Checkpoint**: User Story 5 complete - Full feature set implemented

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final enhancements, performance optimization, documentation

### Documentation

- [ ] T133 [P] Update README.md with complete installation, usage, and examples
- [ ] T134 [P] Add CONTRIBUTING.md with development setup and guidelines
- [ ] T135 [P] Create CHANGELOG.md documenting v0.1.0 features
- [ ] T136 [P] Add inline code documentation (docstrings for all public functions)

### Error Messages & UX

- [ ] T137 [P] Review all error messages for clarity and actionable fixes (per contracts error format)
- [ ] T138 [P] Add progress indicators for slow operations (AI generation, large history loads)
- [ ] T139 [P] Improve help text for all commands (ensure examples and tips are clear)

### Performance

- [ ] T140 [P] Optimize memory loading (lazy load archived interactions, keep sliding window)
- [ ] T141 [P] Add caching for persona prompts (don't re-read files on every ask)
- [ ] T142 [P] Profile command response times, ensure <2s for non-AI operations

### Security & Configuration

- [ ] T143 [P] Ensure API keys never logged or displayed in error messages
- [ ] T144 [P] Add .env file support for environment variables
- [ ] T145 [P] Document secure API key management in README

### Package & Distribution

- [ ] T146 Create setup.py or build with poetry for distribution
- [ ] T147 Configure entry point for `focus` command in pyproject.toml
- [ ] T148 Add package metadata (version, author, license, keywords)
- [ ] T149 [P] Create pyproject.toml with all dependencies and dev dependencies
- [ ] T150 Test installation in clean virtual environment

### Optional: Comprehensive Testing

- [ ] T151 [P] Create end-to-end test suite (init → ask → report → history → rollback workflow)
- [ ] T152 [P] Add test coverage reporting and aim for >80% coverage
- [ ] T153 [P] Test on multiple platforms (Windows, macOS, Linux)
- [ ] T154 [P] Create fixtures for common test scenarios (sample personas, memory states)

---

## Dependency Graph

### Critical Path (Must Complete in Order)

```
Phase 1 (Setup) → Phase 2 (Foundational) → Phase 3 (US1) → Phase 4 (US2)
```

**MVP Delivery Point**: After Phase 4 (US2) - Users can init and ask for guidance

### Parallel Opportunities

**After Phase 2 Foundational**:
- Phase 3 (US1: Init), Phase 4 (US2: Ask), Phase 5 (US3: Memory) can be worked on in parallel by different developers
- Phase 6 (US4: Personas), Phase 7 (US5: Rollback) can start after their respective dependencies

**Within Each Phase**:
- All tasks marked [P] can be executed in parallel
- Tasks without [P] have implicit dependencies on prior tasks in sequence

### Story Dependencies

- **US1** (Init): No dependencies (can implement immediately after Phase 2)
- **US2** (Ask): No dependencies on US1 (but complementary - both are P1 MVP)
- **US3** (Memory): Depends on US2 (needs ask command to generate interactions)
- **US4** (Personas): Depends on US2 (extends persona system already in ask)
- **US5** (Rollback): Depends on US3 (needs memory history to rollback)

---

## Parallel Execution Examples

### Scenario 1: Solo Developer (Sequential MVP)
1. Complete Phase 1 + Phase 2 (foundation) - 3-4 days
2. Implement US1 (Init command) - 1 day
3. Implement US2 (Ask command) - 3-4 days
4. **MVP LAUNCH** - Test with users
5. Add US3 (Memory) - 2 days
6. Add US4 (Personas) and US5 (Rollback) - 2-3 days each

**Total**: ~2-3 weeks to MVP, 4 weeks to full feature set

### Scenario 2: Team of 3 (Parallel Development)
**Week 1**: All work on Phase 1 + Phase 2 together
**Week 2**: 
- Developer A: US1 (Init) + US5 (Rollback)
- Developer B: US2 (Ask) core logic
- Developer C: US3 (Memory) + US4 (Personas)

**Week 3**: Integration, testing, polish

**Total**: 3 weeks to full feature set with parallelization

### Scenario 3: MVP-Only Focus
Only implement:
- Phase 1 (Setup)
- Phase 2 (Foundational)
- Phase 3 (US1 - Init)
- Phase 4 (US2 - Ask)

Skip US3, US4, US5 for initial launch. This delivers core value (bottleneck identification and recommendation) in ~1-2 weeks.

---

## Implementation Strategy

### Week 1: Foundation
- **Days 1-2**: Setup + Data Models (T001-T014)
- **Days 3-4**: Core Utilities + Configuration (T015-T020)
- **Day 5**: AI Client + Built-in Personas (T021-T029)

### Week 2: MVP Core
- **Days 1-2**: Init Command (T030-T044)
- **Days 3-5**: Ask Command (T045-T063)

### Week 3: Memory & Extensions
- **Days 1-2**: Memory System (T071-T091)
- **Days 3-4**: Persona Management (T097-T116)
- **Day 5**: Rollback (T117-T132)

### Week 4: Polish & Launch
- **Days 1-2**: Documentation (T133-T136)
- **Day 3**: Performance & UX (T137-T145)
- **Days 4-5**: Packaging + Testing (T146-T154)

---

## Success Metrics

From spec.md Success Criteria:

- **SC-001**: Users can initialize and receive first recommendation within 3 minutes ✓ (T001-T063 complete)
- **SC-002**: Recommendations contain all 6 sections with zero jargon ✓ (T020, T054 enforce)
- **SC-003**: 90% users report clearer focus after using agent (measure via optional feedback)
- **SC-004**: Memory persists across sessions ✓ (T019, T083-T085 implement)
- **SC-005**: Custom personas addable within 2 minutes ✓ (T097-T102 implement)
- **SC-006**: Bottleneck shifts detected on plateau ✓ (T086-T088 implement)
- **SC-007**: History/rollback execute in <2s for 100 interactions ✓ (T140-T142 optimize)
- **SC-008**: Ignore lists average 3-5 items ✓ (T011 ActionPlan model validates)

---

## Task Summary

**Total Tasks**: 154 tasks
- **Phase 1 (Setup)**: 6 tasks
- **Phase 2 (Foundational)**: 23 tasks  
- **Phase 3 (US1 - Init)**: 15 tasks
- **Phase 4 (US2 - Ask)**: 26 tasks
- **Phase 5 (US3 - Memory)**: 26 tasks
- **Phase 6 (US4 - Personas)**: 20 tasks
- **Phase 7 (US5 - Rollback)**: 16 tasks
- **Phase 8 (Polish)**: 22 tasks

**MVP Tasks** (Phases 1-4): 70 tasks  
**Full Feature Set**: 154 tasks

**Parallelizable Tasks**: 89 marked with [P] (58% can run concurrently)

**Story Distribution**:
- US1: 15 tasks
- US2: 26 tasks
- US3: 26 tasks
- US4: 20 tasks
- US5: 16 tasks
- Infrastructure: 51 tasks
