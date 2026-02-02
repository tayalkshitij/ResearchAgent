"""Code Generation Agent for producing sample implementations."""

from typing import Optional
from .base_agent import BaseAgent
from prompts import paper_prompts
import config


CODE_SYSTEM_PROMPT = """You are an expert software engineer and machine learning researcher.
You write clean, well-documented, production-quality code.

Your code follows these principles:
- Clear documentation with docstrings and type hints
- Modular design with single-responsibility functions
- Proper error handling
- Follows PEP 8 style guidelines
- Uses modern Python features (3.9+)
- Leverages appropriate ML frameworks (PyTorch, TensorFlow, JAX)
- Includes example usage

You explain complex algorithms with inline comments and provide context for design decisions."""


class CodeGenerationAgent(BaseAgent):
    """Agent responsible for generating sample implementation code."""

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: float = 0.3,  # Lower temperature for code
    ):
        """Initialize the Code Generation Agent.

        Args:
            model: OpenAI model to use.
            temperature: Sampling temperature.
        """
        super().__init__(
            system_prompt=CODE_SYSTEM_PROMPT,
            model=model,
            temperature=temperature,
        )

    def generate_implementation(
        self,
        title: str,
        methodology: str,
        key_components: list[str],
    ) -> list[dict]:
        """Generate sample implementation code.

        Args:
            title: Paper title.
            methodology: The methodology description.
            key_components: Key components to implement.

        Returns:
            List of code snippet dictionaries.
        """
        prompt = paper_prompts.CODE_GENERATION_PROMPT.format(
            title=title,
            methodology=methodology,
            key_components="\n".join(f"- {c}" for c in key_components),
        )

        response = self.chat_json(prompt)

        return response.get("code_snippets", [])

    def generate_model_code(
        self,
        model_name: str,
        architecture_description: str,
        input_spec: str,
        output_spec: str,
    ) -> str:
        """Generate a neural network model implementation.

        Args:
            model_name: Name for the model class.
            architecture_description: Description of the architecture.
            input_spec: Input specification.
            output_spec: Output specification.

        Returns:
            Model implementation code.
        """
        prompt = f"""Generate a PyTorch neural network implementation.

**Model Name:** {model_name}

**Architecture Description:**
{architecture_description}

**Input Specification:** {input_spec}

**Output Specification:** {output_spec}

---

Generate a complete, runnable PyTorch model class with:
1. Clear __init__ with configurable hyperparameters
2. forward() method with proper tensor operations
3. Docstrings explaining each component
4. Type hints for all methods
5. Example usage at the bottom

Respond with JSON:
{{
    "code": "The complete model code",
    "dependencies": ["torch", "torch.nn", "etc"],
    "usage_example": "Example of how to use the model"
}}"""

        response = self.chat_json(prompt)
        return response.get("code", "")

    def generate_training_loop(
        self,
        model_description: str,
        dataset_description: str,
        optimization_strategy: str,
    ) -> str:
        """Generate a training loop implementation.

        Args:
            model_description: Description of the model.
            dataset_description: Description of the dataset.
            optimization_strategy: Training strategy description.

        Returns:
            Training loop code.
        """
        prompt = f"""Generate a PyTorch training loop.

**Model:** {model_description}

**Dataset:** {dataset_description}

**Optimization Strategy:** {optimization_strategy}

---

Generate a complete training script with:
1. Data loading with DataLoader
2. Training loop with proper batching
3. Validation loop
4. Logging (loss, metrics, etc.)
5. Model checkpointing
6. Early stopping
7. Learning rate scheduling
8. Progress tracking

Respond with JSON:
{{
    "code": "The complete training loop code",
    "config_template": "Configuration dictionary template"
}}"""

        response = self.chat_json(prompt)
        return response.get("code", "")

    def generate_evaluation_code(
        self,
        model_description: str,
        metrics: list[str],
        dataset_description: str,
    ) -> str:
        """Generate evaluation/inference code.

        Args:
            model_description: Description of the model.
            metrics: Metrics to compute.
            dataset_description: Description of test data.

        Returns:
            Evaluation code.
        """
        prompt = f"""Generate evaluation code for a trained model.

**Model:** {model_description}

**Metrics:** {', '.join(metrics)}

**Test Data:** {dataset_description}

---

Generate evaluation code with:
1. Model loading from checkpoint
2. Test data processing
3. Inference loop
4. Metric computation for: {', '.join(metrics)}
5. Results aggregation
6. Output formatting (tables, plots)

Respond with JSON:
{{
    "code": "The complete evaluation code",
    "visualization_code": "Optional visualization code"
}}"""

        response = self.chat_json(prompt)
        return response.get("code", "")

    def generate_utility_functions(
        self,
        functionality_list: list[str],
    ) -> list[dict]:
        """Generate utility functions.

        Args:
            functionality_list: List of required utilities.

        Returns:
            List of utility function code snippets.
        """
        prompt = f"""Generate utility functions for a research project.

**Required Utilities:**
{chr(10).join(f'- {f}' for f in functionality_list)}

---

For each utility, generate:
1. A clean function implementation
2. Docstring with Args and Returns
3. Type hints
4. Example usage

Respond with JSON:
{{
    "utilities": [
        {{
            "name": "function_name",
            "description": "What it does",
            "code": "The function code",
            "usage": "Example usage"
        }}
    ]
}}"""

        response = self.chat_json(prompt)
        return response.get("utilities", [])

    def generate_complete_codebase(
        self,
        title: str,
        methodology: str,
        experiments: list[str],
        verbose: bool = True,
    ) -> dict:
        """Generate a complete codebase structure.

        Args:
            title: Paper title.
            methodology: The methodology.
            experiments: Proposed experiments.
            verbose: Whether to print progress.

        Returns:
            Dictionary with all code components.
        """
        if verbose:
            print("\n[CODE] Generating implementation code...")

        # Identify key components from methodology
        key_components = self._extract_components(methodology)

        # Generate main implementation
        if verbose:
            print("  - Generating core implementation...")
        snippets = self.generate_implementation(title, methodology, key_components)

        # Generate training code
        if verbose:
            print("  - Generating training loop...")
        training_code = self.generate_training_loop(
            model_description=methodology,
            dataset_description="Standard benchmark datasets",
            optimization_strategy="Adam optimizer with cosine annealing",
        )

        # Generate evaluation code
        if verbose:
            print("  - Generating evaluation code...")
        eval_code = self.generate_evaluation_code(
            model_description=methodology,
            metrics=["accuracy", "f1-score", "precision", "recall"],
            dataset_description="Test split of benchmark datasets",
        )

        # Generate utilities
        if verbose:
            print("  - Generating utility functions...")
        utilities = self.generate_utility_functions([
            "Data preprocessing",
            "Configuration management",
            "Logging utilities",
            "Visualization helpers",
        ])

        if verbose:
            print("  - Code generation complete!")

        return {
            "main_implementation": snippets,
            "training_code": training_code,
            "evaluation_code": eval_code,
            "utilities": utilities,
            "requirements": self._generate_requirements(),
        }

    def _extract_components(self, methodology: str) -> list[str]:
        """Extract key components from methodology description.

        Args:
            methodology: The methodology text.

        Returns:
            List of identified components.
        """
        prompt = f"""Identify the key implementable components from this methodology:

{methodology}

---

List 3-5 key components that need to be implemented as code modules.

Respond with JSON:
{{
    "components": ["Component 1", "Component 2", "Component 3"]
}}"""

        response = self.chat_json(prompt)
        return response.get("components", ["Core model", "Training loop", "Evaluation"])

    def _generate_requirements(self) -> str:
        """Generate a requirements.txt content.

        Returns:
            Requirements file content.
        """
        return """# Core dependencies
torch>=2.0.0
numpy>=1.24.0
pandas>=2.0.0
scikit-learn>=1.3.0

# Deep learning utilities
transformers>=4.30.0
datasets>=2.14.0
accelerate>=0.21.0

# Experiment tracking
wandb>=0.15.0
tensorboard>=2.14.0

# Visualization
matplotlib>=3.7.0
seaborn>=0.12.0

# Configuration
hydra-core>=1.3.0
omegaconf>=2.3.0

# Utilities
tqdm>=4.65.0
rich>=13.0.0
"""

    def format_code_for_paper(self, code_snippets: list[dict]) -> list[str]:
        """Format code snippets for inclusion in the paper.

        Args:
            code_snippets: List of code snippet dictionaries.

        Returns:
            List of formatted code strings for paper.
        """
        formatted = []

        for snippet in code_snippets:
            title = snippet.get("title", "Code Snippet")
            description = snippet.get("description", "")
            code = snippet.get("code", "")
            language = snippet.get("language", "python")

            formatted_snippet = f"""
### {title}

{description}

```{language}
{code}
```
"""
            formatted.append(formatted_snippet.strip())

        return formatted
