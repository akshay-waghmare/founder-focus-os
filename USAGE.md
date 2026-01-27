# How to Use Focus Agent

## Prerequisites

Before using Focus Agent, you need:

1. **Python 3.11+** installed
2. **GitHub CLI** (`gh`) installed and authenticated
3. **GitHub Copilot CLI** installed (for the default AI provider)

### One-Time Setup (Already done on your machine)

```powershell
# 1. Install GitHub CLI
winget install --id GitHub.cli -e

# 2. Authenticate with GitHub
gh auth login --web

# 3. Install GitHub Copilot CLI (standalone)
winget install --id GitHub.Copilot -e

# 4. Install the Python SDK
pip install git+https://github.com/github/copilot-sdk.git#subdirectory=python
```

---

## Using Focus Agent with ANY Project

### Step 1: Install Focus Agent Globally

From the Focus Agent repository directory:

```powershell
cd C:\Users\ADMINS\Documents\projects\focus_agent
pip install -e .
```

This installs the `focus` command globally so you can use it from any directory.

### Step 2: Navigate to Your Project

```powershell
cd C:\path\to\your\project
```

### Step 3: Initialize Focus Agent

```powershell
focus init --name "Your Project Name" --type software
```

**Options for `--type`:**
- `software` - Software development projects
- `business` - Business/startup projects  
- `learning` - Learning/educational projects
- `personal` - Personal projects

**Optional flags:**
```powershell
# Add a description
focus init --name "My App" --type software --description "A mobile app for tracking habits"

# Use OpenAI instead of Copilot
focus init --name "My App" --type software --provider openai --api-key sk-xxx

# Force reinitialize (overwrites existing .focus/)
focus init --name "My App" --type software --force
```

### Step 4: Ask for Recommendations

```powershell
focus ask "What should I work on today?"
```

**More example questions:**
```powershell
focus ask "What's blocking my progress?"
focus ask "Should I build feature X or Y first?"
focus ask "How do I increase user activation?"
focus ask "I'm stuck on the authentication system, what should I do?"
```

### Step 5: Check Your Status

```powershell
focus status
```

### Step 6: Report Outcomes (After You Complete Work)

```powershell
focus report "Shipped the login feature"

# With metrics
focus report "Improved conversion" --metric conversion_rate=45

# Mark bottleneck as resolved
focus report "Fixed the bug" --resolved
```

### Step 7: View History

```powershell
focus history

# Show more details
focus history --full

# Limit to last 5
focus history --limit 5
```

---

## Complete Example: Using Focus Agent on a New Project

```powershell
# 1. Create a new project
mkdir C:\Users\ADMINS\Documents\projects\my-new-app
cd C:\Users\ADMINS\Documents\projects\my-new-app

# 2. Initialize git
git init

# 3. Initialize Focus Agent
focus init --name "My New App" --type software --description "A task management app"

# 4. Ask for initial guidance
focus ask "I'm just starting this project. What should I focus on first?"

# 5. After working, report what you did
focus report "Created initial project structure and database schema"

# 6. Next day, ask again
focus ask "What should I work on today?"

# 7. Check your progress
focus status
focus history
```

---

## Available Commands Reference

| Command | Description | Example |
|---------|-------------|---------|
| `focus init` | Initialize in current directory | `focus init --name "My App" --type software` |
| `focus ask` | Get a recommendation | `focus ask "What should I do?"` |
| `focus status` | Show current state | `focus status` |
| `focus history` | View past interactions | `focus history --limit 10` |
| `focus report` | Log outcomes | `focus report "Done" --metric users=100` |
| `focus persona list` | List advisors | `focus persona list` |
| `focus persona add` | Add custom advisor | `focus persona add expert --file expert.md` |
| `focus rollback` | View past states | `focus rollback 1w` |

---

## Tips

1. **Be Specific**: The more context you give, the better the recommendations
   - ❌ "What should I do?"
   - ✅ "We have 100 users but only 10% are returning. What should I focus on?"

2. **Report Outcomes**: After completing work, use `focus report` to help the agent learn

3. **Check History**: Use `focus history` to see patterns in your bottlenecks

4. **One Project at a Time**: Each project has its own `.focus/` directory with separate memory

---

## Troubleshooting

### "copilot: command not found"
```powershell
# Refresh your PATH
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Or restart your terminal
```

### "Not initialized" error
```powershell
# Make sure you're in the project directory and run init
focus init --name "Project" --type software
```

### Copilot authentication issues
```powershell
# Re-authenticate with GitHub
gh auth login --web
```

---

## File Structure Created

When you run `focus init`, it creates:

```
your-project/
├── .focus/
│   ├── config.yaml      # Project settings
│   ├── memory.json      # Conversation history
│   └── personas/        # Custom personas (if added)
└── ... your project files
```

The `.focus/` directory is automatically added to `.gitignore`.
