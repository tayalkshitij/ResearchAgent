# Academic Research Multi-Agent System

A multi-agent system that automates academic research literature review, synthesizes findings, and proposes novel research ideas with an iterative evaluation and refinement loop.

## Features

- **Research Agent**: Searches academic databases (Semantic Scholar, arXiv), synthesizes literature, and proposes novel research ideas
- **Evaluation Agent**: Critiques research proposals, identifying strengths, weaknesses, and providing actionable feedback
- **Iterative Refinement**: Automatically refines proposals based on evaluation feedback
- **Structured Output**: Generates comprehensive reports in Markdown and JSON formats

## Architecture

```
User Input (Topic)
       │
       ▼
┌──────────────────┐
│  Research Agent  │ ──► Searches Semantic Scholar + arXiv
│                  │ ──► Generates Literature Review
│                  │ ──► Proposes Novel Ideas
│                  │ ──► Suggests Experiments
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Evaluation Agent │ ──► Scores: Novelty, Feasibility, Clarity, Rigor
│                  │ ──► Identifies Strengths & Weaknesses
│                  │ ──► Provides Suggestions
└────────┬─────────┘
         │
         ▼
   ┌─────────────┐
   │  Refinement │ ◄─── Iterates until acceptable
   │    Loop     │      or max iterations reached
   └─────────────┘
         │
         ▼
   Final Output
   (Abstract, Literature Review, Proposal)
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd academicpaper
```

2. Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Configuration

Create a `.env` file with the following variables:

```
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional
OPENAI_MODEL=gpt-4o  # Default model
SEMANTIC_SCHOLAR_API_KEY=your_key_here  # For higher rate limits
```

## Usage

### Command Line

Run with a topic as an argument:
```bash
python main.py "attention mechanisms in transformer architectures"
```

Or run interactively:
```bash
python main.py
# Enter your research topic when prompted
```

### Programmatic Usage

```python
import asyncio
from main import ResearchOrchestrator

async def run_research():
    orchestrator = ResearchOrchestrator(max_iterations=2)
    
    research_output, evaluation = await orchestrator.run(
        topic="self-supervised learning for computer vision",
        verbose=True,
    )
    
    print(f"Abstract: {research_output.abstract}")
    print(f"Score: {evaluation.average_score}/10")

asyncio.run(run_research())
```

### Using Individual Agents

```python
from agents import ResearchAgent, EvaluationAgent
import asyncio

async def main():
    # Research Agent
    research_agent = ResearchAgent()
    output = await research_agent.generate("neural architecture search")
    
    # Evaluation Agent
    eval_agent = EvaluationAgent()
    evaluation = eval_agent.evaluate(output)
    
    print(eval_agent.get_summary_report(evaluation))

asyncio.run(main())
```

## Output

The system generates outputs in the `outputs/` directory:

- `{timestamp}_{topic}_research.json` - Raw research output
- `{timestamp}_{topic}_evaluation.json` - Raw evaluation data
- `{timestamp}_{topic}_report.md` - Human-readable Markdown report

## Project Structure

```
academicpaper/
├── main.py                   # Entry point and orchestrator
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── agents/
│   ├── base_agent.py         # Base agent with OpenAI integration
│   ├── research_agent.py     # Literature review and idea generation
│   └── evaluation_agent.py   # Proposal critique and evaluation
├── tools/
│   ├── semantic_scholar.py   # Semantic Scholar API client
│   └── arxiv_client.py       # arXiv API client
├── prompts/
│   ├── research_prompts.py   # Research agent prompts
│   └── evaluation_prompts.py # Evaluation agent prompts
├── models/
│   └── schemas.py            # Pydantic data models
└── outputs/                  # Generated reports (created on first run)
```

## API Sources

- **Semantic Scholar**: General academic papers with citation data
- **arXiv**: Preprints focused on CS/AI/ML research

## Customization

### Adjusting Iterations
```python
orchestrator = ResearchOrchestrator(max_iterations=3)  # More refinement
```

### Using Different Models
```python
research_agent = ResearchAgent(model="gpt-4-turbo")
eval_agent = EvaluationAgent(model="gpt-4o", temperature=0.3)
```

### Filtering by Category
```python
# Search only in specific arXiv categories
papers = await arxiv_client.search_papers(
    query="transformers",
    categories=["cs.LG", "cs.AI"]
)
```

## Limitations

- Relies on public APIs which may have rate limits
- Paper abstracts may be truncated for context length management
- Novel ideas are AI-generated and should be validated by domain experts
- Cannot access full paper PDFs, only abstracts

## License

MIT License
