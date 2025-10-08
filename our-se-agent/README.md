# Amicus

A ReAct-based intelligent agent that executes bash commands based on instruction documents.

## Installation

```bash
cd amicus
pip install -e .
```

## Setup

1. Set your OpenAI API key:
```bash
export OPENAI_API_KEY='your-api-key-here'
```

2. Create an instruction file (e.g., `instruction.md`) with your task description.

## Usage

```bash
amicus instruction.md
```

You can also specify a custom config file:
```bash
amicus instruction.md --config custom_config.toml
```

## Configuration

The `config.toml` file contains:

- **Agent settings**: system prompt, model, max iterations
- **Execution settings**: command timeout
- **Logging settings**: trace file path

## How it works

1. Amicus reads your instruction file
2. Uses a ReAct loop to think and act:
   - `<thought>`: Agent analyzes the situation
   - `<action>`: Agent generates a bash command
   - Executes the command and observes results
3. Continues until task is complete (`<finished>`) or max iterations reached
4. Saves execution trace to `last_run_trace.json`

## Example

Create `instruction.md`:
```markdown
# Task: Create a Python project

Please create a new Python project with the following structure:
- A main.py file that prints "Hello, World!"
- A requirements.txt file
- A README.md file

Test that the project works by running the Python script.
```

Then run:
```bash
amicus instruction.md
```

## Safety

Amicus executes bash commands directly. Be careful with:
- Destructive operations
- System-level commands
- Commands that require elevated privileges

Always review your instruction files and monitor the agent's actions.
