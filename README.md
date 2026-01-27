# Focus Agent

> Identify your bottleneck and decide what to work on today.

Focus Agent is a CLI tool that helps you reduce project overwhelm by identifying the single constraint blocking progress and providing clear, actionable recommendations.

## Features

- **Bottleneck-First Thinking**: Identifies the single constraint limiting your progress
- **Strategic Synthesis**: Combines insights from multiple advisory perspectives (Game Theory, Growth Strategy, StoryBrand) without exposing framework jargon
- **Time-Bounded Experiments**: All recommendations are 2-4 week plans with measurable outcomes
- **Conversation Memory**: Remembers past discussions and outcomes to improve future advice
- **Extensible Personas**: Add custom strategic advisors for domain-specific guidance

## Installation

```bash
# Clone the repository
git clone https://github.com/your-org/focus_agent.git
cd focus_agent

# Install with pip (uses Copilot by default, no API key needed)
pip install -e .

# Or install with specific AI provider
pip install -e ".[openai]"      # For OpenAI
pip install -e ".[anthropic]"   # For Anthropic  
pip install -e ".[copilot]"     # For GitHub Copilot SDK
pip install -e ".[all-providers]"  # For all providers

# Install with dev dependencies
pip install -e ".[dev]"
```

## Quick Start

```bash
# Initialize with GitHub Copilot (default, no API key needed)
focus init

# Or initialize with OpenAI/Anthropic
export OPENAI_API_KEY="your-key-here"
focus init --provider openai

# Get a recommendation
focus ask "What should I work on today?"

# View your project status
focus status

# Report outcomes to improve future recommendations
focus report "Shipped the feature" --metric conversion_rate=45

# View past interactions
focus history
```

## AI Providers

Focus Agent supports three AI providers:

| Provider | API Key Required | Installation |
|----------|------------------|--------------|
| **Copilot** (default) | No (uses GitHub auth) | `pip install -e ".[copilot]"` |
| OpenAI | Yes (`OPENAI_API_KEY`) | `pip install -e ".[openai]"` |
| Anthropic | Yes (`ANTHROPIC_API_KEY`) | `pip install -e ".[anthropic]"` |

## Commands

| Command | Description |
|---------|-------------|
| `focus init` | Initialize Focus Agent in the current directory |
| `focus ask "question"` | Get a focused recommendation |
| `focus status` | Show current project state and bottleneck |
| `focus history` | View past interactions |
| `focus report "outcome"` | Log what happened after a recommendation |
| `focus persona list` | List available strategic advisors |
| `focus persona add name` | Add a custom persona |
| `focus rollback 2w` | View or restore past states |

## Constitutional Principles

Focus Agent follows five core principles:

1. **Clarity Over Completeness**: Maximum 3 action steps, all 6 sections required
2. **Bottleneck-First Thinking**: Always identify the single constraint first
3. **Strategic Synthesis**: Apply frameworks internally, never expose jargon
4. **Time-Bounded Experiments**: 2-4 week cycles with measurable outcomes
5. **Ruthless Scope Management**: Explicit ignore lists (3-10 items)

See [.specify/memory/constitution.md](.specify/memory/constitution.md) for full details.

## Output Format

Every recommendation includes six sections:

```
## Current Bottleneck
[One sentence identifying the constraint]

## Recommended Focus
[One clear action to take]

## Why This Focus
[2-3 sentences of reasoning]

## Plan
Duration: 2-4 weeks
1. [Step with metric and target]
2. [Step with metric and target]
3. [Step with metric and target] (max 3)

## Ignore List
- [What NOT to do and why]
- [At least 3, up to 10 items]

## Project Direction
[One-sentence strategic compass]
```

## Built-in Personas

Focus Agent includes three strategic advisors:

### Game Theory Copilot
Analyzes competitive dynamics, incentive structures, and strategic positioning using game-theoretic principles.

### Growth Strategy Expert
Focuses on user acquisition, activation, retention, and revenue optimization using growth frameworks.

### StoryBrand Advisor
Ensures clear communication, customer-centric messaging, and compelling narrative structure.

## Custom Personas

Create a markdown file with YAML frontmatter:

```markdown
---
name: My Custom Advisor
type: custom
expertise: [domain1, domain2]
activation_keywords: [keyword1, keyword2]
priority: medium
description: Brief description
---

Your full persona prompt here...
```

Then add it:

```bash
focus persona add my_advisor --file my_advisor.md
```

## Configuration

Configuration is stored in `.focus/config.yaml`:

```yaml
project:
  name: My Project
  type: software
ai_provider: copilot  # or openai, anthropic
ai_model: gpt-4o      # model depends on provider
active_personas:
  - Game Theory Copilot
  - Growth Strategy Expert
  - StoryBrand Advisor
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key |
| `ANTHROPIC_API_KEY` | Anthropic API key (if using Claude) |

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=focus_agent

# Run linting
ruff check src tests
black --check src tests
mypy src
```

## Project Structure

```
src/focus_agent/
  ├── cli/               # CLI commands (Click)
  ├── core/              # Config, memory, validator
  ├── models/            # Pydantic data models
  ├── ai/                # AI client and prompts
  └── utils/             # Filesystem, errors, formatters
personas/                # Built-in persona prompts
tests/                   # Unit and integration tests
```

## Version

Constitution: 1.0.0 (Ratified 2026-01-27)

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

---

Built with ❤️ to help you focus on what matters.
