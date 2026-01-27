# Feature Specification: CLI Focus Agent

**Feature Branch**: `001-cli-focus-agent`  
**Created**: 2026-01-27  
**Status**: Draft  
**Input**: User description: "Build a command-line agent that helps decide what to work on each day, can be initialized in a project, has memory of last discussions, and is scalable to add more GPT prompts/personas later"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Initialize Agent in New Project (Priority: P1)

A developer starts a new project and wants immediate focus guidance without complex setup. They run a single command to initialize the Focus Agent, which creates a local workspace and immediately asks clarifying questions to understand the project context.

**Why this priority**: Without initialization, no other functionality works. This is the entry point that makes the agent accessible.

**Independent Test**: Can be fully tested by running `focus init` in an empty directory and verifying that configuration files are created and the agent prompts for project details.

**Acceptance Scenarios**:

1. **Given** a directory without Focus Agent configuration, **When** user runs `focus init`, **Then** agent creates `.focus/` directory with configuration and prompts for project name and type
2. **Given** a directory with existing Focus Agent configuration, **When** user runs `focus init`, **Then** agent warns about existing configuration and asks if user wants to reinitialize
3. **Given** initialization is complete, **When** user runs `focus status`, **Then** agent displays project context (name, bottleneck if set, last interaction date)

---

### User Story 2 - Get Daily Focus Recommendation (Priority: P1)

A developer sits down to work and feels overwhelmed by multiple competing priorities. They run `focus ask "what should I work on today?"` and receive a clear, single recommendation with a 3-step plan and explicit ignore list.

**Why this priority**: This is the core value proposition—reducing overwhelm through clear decision-making. Without this, the agent is useless.

**Independent Test**: Can be fully tested by initializing a project, describing current state, and verifying the agent returns the 6-section output format (Bottleneck, Focus, Why, Plan, Ignore List, Direction).

**Acceptance Scenarios**:

1. **Given** an initialized project with no history, **When** user runs `focus ask "what should I work on?"`, **Then** agent asks clarifying questions about project state and goals
2. **Given** an initialized project with conversation history, **When** user runs `focus ask "what should I work on?"`, **Then** agent references previous bottleneck and either confirms it's still valid or identifies a new one
3. **Given** a clear project context, **When** user asks for guidance, **Then** agent returns exactly 6 sections: Current Bottleneck, Recommended Focus, Why This Focus, Plan (max 3 steps), Ignore List, Project Direction

---

### User Story 3 - Maintain Conversation Memory (Priority: P2)

A developer has been working with the Focus Agent for a week. They check in daily, and the agent remembers previous bottlenecks, completed experiments, and project evolution. When they run `focus history`, they see a timeline of past recommendations and outcomes.

**Why this priority**: Memory enables compound learning and prevents repetitive questioning. The agent becomes more valuable over time.

**Independent Test**: Can be fully tested by having multiple conversations, checking history output, and verifying new recommendations reference past context.

**Acceptance Scenarios**:

1. **Given** multiple past interactions, **When** user runs `focus history`, **Then** agent displays a chronological list of bottlenecks identified and actions taken
2. **Given** a previous bottleneck was identified, **When** user asks for new guidance, **Then** agent first validates if the bottleneck has shifted before recommending next action
3. **Given** user reports completing an action, **When** user runs `focus report "implemented feature X"`, **Then** agent stores the outcome and uses it to inform future recommendations

---

### User Story 4 - Add Custom Personas/Prompts (Priority: P3)

A developer wants to add a domain-specific advisor (e.g., "marketing strategy" or "infrastructure security"). They run `focus persona add marketing` and provide a custom prompt. The agent integrates this new persona and can invoke it when relevant to the current bottleneck.

**Why this priority**: Extensibility is critical for long-term value, but core decision-making functionality must work first.

**Independent Test**: Can be fully tested by adding a custom persona, asking a question that triggers it, and verifying the response incorporates that persona's expertise.

**Acceptance Scenarios**:

1. **Given** an initialized project, **When** user runs `focus persona add <name> --prompt-file path/to/prompt.md`, **Then** agent loads and validates the prompt, stores it in `.focus/personas/`
2. **Given** multiple personas are available, **When** user asks for guidance, **Then** agent selects the most relevant persona(s) based on the current bottleneck
3. **Given** a custom persona is added, **When** user runs `focus persona list`, **Then** agent displays all available personas (built-in and custom) with descriptions

---

### User Story 5 - View and Rollback Project State (Priority: P3)

A developer realizes they went down the wrong path two weeks ago. They run `focus rollback 2w` to see what the agent recommended at that point, and optionally reset the project context to that state.

**Why this priority**: Enables experimentation and learning from mistakes, but not critical for initial value delivery.

**Independent Test**: Can be fully tested by creating multiple conversation checkpoints, running rollback command, and verifying context is restored correctly.

**Acceptance Scenarios**:

1. **Given** conversation history exists, **When** user runs `focus rollback <timeframe>`, **Then** agent displays the state at that point (bottleneck, recommendations, project direction)
2. **Given** user views a past state, **When** user confirms rollback, **Then** agent resets conversation memory to that checkpoint but preserves history for later review
3. **Given** a rollback is performed, **When** user runs `focus history`, **Then** history shows the rollback event and branches from that point

---

### Edge Cases

- What happens when user runs `focus ask` in a non-initialized directory? (Error with helpful message to run `focus init`)
- How does system handle corrupted `.focus/` configuration? (Detect corruption, backup, offer to reinitialize)
- What happens when conversation memory grows very large (>100 interactions)? (Auto-archive old conversations, keep recent 50 by default)
- How does agent behave when multiple personas give conflicting advice? (Apply constitutional principles: bottleneck-first thinking wins, show reasoning for persona selection)
- What happens when user asks about implementation details that violate the constitution (e.g., "tell me what database to use")? (Flag the request, explain constitutional principle, redirect to outcome-focused question)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a `focus init` command that creates `.focus/` directory structure with configuration, memory store, and persona registry
- **FR-002**: System MUST provide a `focus ask <question>` command that returns guidance in the 6-section format (Bottleneck, Focus, Why, Plan, Ignore List, Direction)
- **FR-003**: System MUST maintain conversation memory persistently across sessions in `.focus/memory/` directory
- **FR-004**: System MUST validate all outputs against constitutional principles (clarity over completeness, bottleneck-first thinking, hidden frameworks)
- **FR-005**: System MUST support loading custom personas from `.focus/personas/` directory with validation
- **FR-006**: System MUST provide a `focus history` command that displays past interactions chronologically
- **FR-007**: System MUST provide a `focus status` command that displays current project state (name, current bottleneck, last interaction, active personas)
- **FR-008**: System MUST detect bottleneck shifts automatically when metrics plateau (no improvement for 2-3 weeks)
- **FR-009**: System MUST provide a `focus report <outcome>` command to log action results and inform future recommendations
- **FR-010**: System MUST limit each plan to maximum 3 steps with 2-4 week time horizons
- **FR-011**: System MUST generate explicit ignore lists for every recommendation
- **FR-012**: System MUST apply Game Theory, AARRR/ICE, StoryBrand, and Pareto/Power Law frameworks internally without exposing terminology
- **FR-013**: System MUST provide a `focus persona add <name>` command with validation and conflict detection
- **FR-014**: System MUST provide a `focus persona list` command showing all available personas
- **FR-015**: System MUST provide a `focus rollback <timeframe>` command to view/restore past project states

### Key Entities

- **Project Context**: Represents the current state of a software project including name, type (software/business/learning/personal), current bottleneck, constraints (budget, team size, timeline), and goals
- **Conversation Memory**: Chronological record of all interactions including user questions, agent recommendations (with all 6 sections), user-reported outcomes, and timestamps
- **Persona**: A strategic advisor with a specific domain focus (e.g., Game Theory, Growth Strategy, StoryBrand) defined by a prompt template, activation criteria, and integration rules
- **Bottleneck**: The single limiting factor preventing progress, identified through analysis and validated with metrics
- **Recommendation**: A structured output containing the 6 mandatory sections, generated by synthesizing relevant personas and constitutional principles
- **Action Plan**: A 2-4 week experiment with max 3 steps, each step having a metric, target value, and validation criteria

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can initialize Focus Agent in a new project and receive first meaningful recommendation within 3 minutes
- **SC-002**: Agent recommendations consistently contain all 6 required sections (Bottleneck, Focus, Why, Plan, Ignore List, Direction) with zero framework jargon in output
- **SC-003**: 90% of users report clearer focus after using the agent (measured via optional feedback prompt after 7 days)
- **SC-004**: Conversation memory successfully persists across sessions and is referenced in subsequent recommendations (testable by checking for context references)
- **SC-005**: Custom personas can be added and activated within 2 minutes without errors
- **SC-006**: Agent detects bottleneck shifts when user reports no metric improvement for 2-3 consecutive check-ins
- **SC-007**: History and rollback commands execute in under 2 seconds for projects with up to 100 interactions
- **SC-008**: Agent generates ignore lists averaging 3-5 items per recommendation, preventing scope creep

## Assumptions

- **A-001**: Users are comfortable with command-line interfaces and have basic terminal proficiency
- **A-002**: Projects are software-related (business, learning, personal) but not exclusively code—agent should work for strategy, marketing, personal projects too
- **A-003**: Users run the CLI from within project directories (not a global daemon service)
- **A-004**: Conversation memory is stored locally (no cloud sync initially—could be added later)
- **A-005**: Built-in personas are Game Theory Copilot, Growth Strategy Expert, and StoryBrand Advisor as described in user's original prompts
- **A-006**: Users check in periodically (daily/weekly) rather than continuous monitoring—agent is pull-based, not push-based
- **A-007**: The constitution principles (clarity over completeness, bottleneck-first, etc.) are non-negotiable and hard-coded

## Out of Scope

- **Web or GUI interface** – CLI-only for MVP; web interface could be a future feature
- **Cloud synchronization** – Local-only memory store initially
- **Team collaboration** – Single-user tool; multi-user features deferred
- **Automated metric tracking** – Users must manually report outcomes; integration with analytics tools is future work
- **Real-time notifications** – No background processes or alerts; user initiates all interactions
- **Version control integration** – No automatic detection of git commits, branches, or PR activity (could be added later)
- **Custom framework addition** – Users can add personas but not entirely new strategic frameworks (e.g., adding "Six Sigma" would require code changes, not just a prompt)

## Dependencies

- **D-001**: Requires local file system access for `.focus/` directory creation and management
- **D-002**: Requires AI language model access (API or local) for persona synthesis and recommendation generation
- **D-003**: Requires JSON/YAML parsing for configuration and memory storage
- **D-004**: May require markdown rendering library for improved terminal output formatting

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| AI model produces output violating constitution (e.g., includes framework jargon) | High - undermines core value prop | Medium | Implement post-generation validation layer that checks output against constitutional rules and regenerates if violations detected |
| Conversation memory grows unbounded, slowing performance | Medium - degrades UX | High | Implement auto-archiving after 50-100 interactions; compress old memory using summarization |
| Users add low-quality custom personas that give bad advice | Medium - reduces trust | Medium | Validate persona prompts against template structure; add quality scoring and warnings |
| Bottleneck detection fails when user doesn't provide enough context | High - agent can't deliver value | Medium | Use progressive disclosure: start with minimal questions, request more details only when necessary for decision-making |
| Multiple personas conflict without clear resolution | Medium - confusing output | Low | Apply decision protocol from constitution: bottleneck-first thinking wins, document tie-breaker logic |

## Open Questions

*No critical open questions remain. Implementation can proceed to planning phase.*
