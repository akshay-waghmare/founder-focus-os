# Quickstart Guide: Focus Agent

**For**: Developers, product managers, founders, students  
**Time**: 5 minutes to first recommendation  
**Requirements**: Python 3.11+, OpenAI or Anthropic API key

## What is Focus Agent?

A command-line thinking partner that helps you decide what to work on by:
1. Identifying your project's single biggest bottleneck
2. Recommending one clear focus with a 2-4 week plan
3. Explicitly telling you what NOT to do (ignore list)
4. Remembering past conversations to compound learning

**Core Philosophy**: Reduce overwhelm through bottleneck-first thinking, not comprehensive advice.

---

## Installation

### Option 1: Install via pip (when published)
```bash
pip install focus-agent
```

### Option 2: Install from source
```bash
git clone https://github.com/yourusername/focus_agent.git
cd focus_agent
pip install -e .
```

### Verify Installation
```bash
focus --version
# Output: Focus Agent v0.1.0
```

---

## Quick Start (5 minutes)

### Step 1: Set API Key
```bash
# Option A: Environment variable (recommended)
export OPENAI_API_KEY=sk-your-key-here

# Option B: Or for Anthropic
export ANTHROPIC_API_KEY=sk-ant-your-key-here

# Option C: Or set in config later
```

### Step 2: Initialize in Your Project
```bash
cd /path/to/your/project
focus init

# Interactive prompts:
# Project name: [Your Project]
# Project type: software
# Brief description: [Optional]
```

**What just happened:**
- Created `.focus/` directory with configuration
- Loaded 3 built-in personas (Game Theory, Growth Strategy, StoryBrand)
- Ready to receive your first question

### Step 3: Ask for Guidance
```bash
focus ask "What should I work on to launch this MVP in 4 weeks?"
```

**You'll receive:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Current Bottleneck
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

No core feature built yet (zero value delivery possible)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Recommended Focus
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Implement simplest version of core user flow end-to-end

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Why This Focus
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Without a working core flow, you can't validate assumptions or get
user feedback. Everything else is optimization of zero value. Ship
the thinnest slice that demonstrates value first.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Plan (2 weeks)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Define core user journey (5 steps max)
   Metric: journey_defined → true
   Deadline: Feb 1

2. Build and ship one complete flow
   Metric: users_completing_flow → 1
   Deadline: Feb 8

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Ignore List
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  • User authentication (use magic links or skip for now)
  • Database optimization (premature, no scale yet)
  • UI polish and animations (nice-to-have, not bottleneck)
  • Edge case handling (handle happy path first)
  • Test coverage (manual testing sufficient for MVP)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Project Direction
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ship minimal viable core, validate with users, iterate on feedback
```

### Step 4: Report Progress (Later)
```bash
# After working on it for a week
focus report "Built basic user flow, got 3 people testing it" \
  --metric users_completing_flow=3

# Agent remembers this and adjusts future recommendations
```

### Step 5: Check Status Anytime
```bash
focus status

# Shows:
# - Current bottleneck
# - When you last checked in
# - Active personas
# - Interaction count
```

---

## Common Workflows

### Daily Check-In
```bash
# Morning routine
cd ~/projects/my-app
focus ask "What should I work on today?"
```

### Weekly Progress Review
```bash
# End of week
focus history --limit 5        # Review last 5 interactions
focus report "Shipped X, saw Y% improvement" --metric conversion=0.42
focus ask "Given this progress, what's next?"
```

### Exploring Different Angles
```bash
# Get growth-focused advice
focus ask "How do I increase user retention?" --personas "Growth Strategy Expert"

# Get negotiation-focused advice
focus ask "Should I give this client a discount?" --personas "Game Theory Copilot"
```

### Rolling Back Mistakes
```bash
# Realized you went off-track
focus rollback "2 weeks"          # Preview state from 2 weeks ago
focus rollback "2 weeks" --apply  # Actually restore that state
```

---

## Adding Custom Personas

Create a markdown file with this format:

**`./prompts/seo_expert.md`**:
```markdown
---
name: SEO Expert
expertise: ["search", "keywords", "ranking", "backlinks", "content"]
activation_keywords: ["seo", "google", "search", "ranking", "traffic"]
priority: medium
---

# Role
You are an SEO Expert who helps optimize content for search engines...

# Analysis Workflow
1. Keyword Research
2. On-Page Optimization
3. Content Strategy
...
```

Then add it:
```bash
focus persona add "SEO Expert" --prompt-file ./prompts/seo_expert.md
focus persona list  # Verify it's loaded
```

Now when you ask SEO-related questions, this persona will activate.

---

## Understanding Output Structure

Every recommendation has **exactly 6 sections** (constitutional requirement):

1. **Current Bottleneck**: The single limiting factor (1 sentence)
2. **Recommended Focus**: One clear action (not multiple options)
3. **Why This Focus**: 2-3 sentence rationale
4. **Plan**: 2-4 week experiment, max 3 steps, each with metric and deadline
5. **Ignore List**: 3-10 things explicitly NOT to do right now
6. **Project Direction**: Where this leads long-term (1 sentence)

**No framework jargon**: You'll never see "AARRR", "ICE", "Nash equilibrium", etc. in output (constitutional requirement).

---

## Tips for Better Results

### 1. Provide Context
**Bad**: "What should I do?"  
**Good**: "I have 2 weeks before demo day. Current signup rate is 20%. What should I focus on?"

### 2. Report Outcomes
The agent learns from your reports:
```bash
focus report "Implemented feature X but saw no improvement in Y" \
  --metric signup_rate=0.20  # Same as before
```
This triggers bottleneck re-evaluation.

### 3. Use Project-Specific Personas
Add personas for your domain:
- **B2B SaaS**: Sales process expert, enterprise security expert
- **Consumer Apps**: Viral growth expert, app store optimization expert
- **Open Source**: Community management expert, documentation expert

### 4. Check History Regularly
```bash
focus history --full  # See full recommendations, spot patterns
```

---

## File Structure After Init

```
your-project/
├── .focus/
│   ├── config.yaml              # Project context, settings
│   ├── memory.json              # Conversation history
│   └── personas/
│       ├── game_theory.md       # Built-in personas (copied)
│       ├── growth_strategy.md
│       ├── storybrand.md
│       └── custom_seo.md        # Your custom personas
├── [your project files...]
└── README.md
```

**Safe to commit**: `.focus/` to version control (but add API keys to .gitignore or use env vars).

**Safe to delete**: `.focus/` if you want to start fresh (run `focus init` again).

---

## Troubleshooting

### "Error: Not initialized"
```bash
# Fix: Run init in your project directory
cd /path/to/project
focus init
```

### "Error: API authentication failed"
```bash
# Fix: Set your API key
export OPENAI_API_KEY=sk-your-key-here

# Or add to config
echo "ai:\n  api_key: sk-your-key-here" >> .focus/config.yaml
```

### "Error: Validation failed"
This means the AI output violated constitutional principles (e.g., contained framework jargon). The agent automatically retries. If it fails twice, you'll see:
```bash
# Override validation for debugging
focus ask "your question" --no-validation
```

### Agent seems repetitive
```bash
# Check if bottleneck shifted
focus status  # Look at "last_validated_at"

# Manually trigger re-evaluation
focus ask "Has my bottleneck shifted? I feel stuck."
```

### Memory file getting large
```bash
# Memory auto-archives after 100 interactions
# Check archived files:
ls -la .focus/memory_archive_*.json

# Or manually archive:
# (Not yet implemented - v0.1 auto-handles this)
```

---

## What's Next?

After using Focus Agent for a week:

1. **Check plateau detection**: If metrics flat for 2-3 weeks, agent flags bottleneck shift
2. **Add domain personas**: Tailor advice to your specific field
3. **Review history**: Look for patterns in your decision-making
4. **Experiment with questions**: Try "Should I pivot?" or "How do I negotiate X?"

---

## Constitutional Principles (How It Works)

Focus Agent enforces 5 principles internally:

1. **Clarity Over Completeness**: One focus, max 3 steps, explicit ignore lists
2. **Bottleneck-First**: Only work on the actual constraint
3. **Strategic Synthesis**: Hide framework complexity (Game Theory + Growth Strategy + StoryBrand), show judgment
4. **Time-Bounded Experiments**: 2-4 week cycles with metrics
5. **Ruthless Scope Management**: Say "no" to non-bottlenecks

You never see the frameworks—just clear decisions.

---

## Get Help

- **View all commands**: `focus --help`
- **Command-specific help**: `focus ask --help`
- **Check version**: `focus --version`
- **Report issues**: [GitHub Issues](https://github.com/yourusername/focus_agent/issues)

---

**Ready to try it?** Run `focus init` in your project directory and ask your first question.
