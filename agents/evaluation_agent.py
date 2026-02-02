"""Evaluation Agent for critiquing research proposals."""

from typing import Optional
from .base_agent import BaseAgent
from models.schemas import ResearchOutput, EvaluationOutput
from prompts import evaluation_prompts


class EvaluationAgent(BaseAgent):
    """Agent responsible for evaluating and critiquing research proposals."""

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: float = 1,  # Lower temperature for more consistent evaluation
    ):
        """Initialize the Evaluation Agent.
        
        Args:
            model: OpenAI model to use.
            temperature: Sampling temperature (lower for consistency).
        """
        super().__init__(
            system_prompt=evaluation_prompts.SYSTEM_PROMPT,
            model=model,
            temperature=temperature,
        )

    def evaluate(self, research_output: ResearchOutput) -> EvaluationOutput:
        """Evaluate a research proposal.
        
        Args:
            research_output: The research proposal to evaluate.
            
        Returns:
            EvaluationOutput with scores and feedback.
        """
        prompt = evaluation_prompts.EVALUATION_PROMPT.format(
            topic=research_output.topic,
            literature_review=research_output.literature_review,
            research_gaps="\n".join(f"- {gap}" for gap in research_output.research_gaps),
            novel_idea=research_output.novel_idea,
            methodology=research_output.methodology,
            experiments="\n".join(f"- {exp}" for exp in research_output.experiments),
            abstract=research_output.abstract,
            key_references="\n".join(f"- {ref}" for ref in research_output.key_references),
        )
        
        response = self.chat_json(prompt)
        
        return EvaluationOutput(
            novelty_score=response.get("novelty_score", 5),
            feasibility_score=response.get("feasibility_score", 5),
            clarity_score=response.get("clarity_score", 5),
            scientific_rigor_score=response.get("scientific_rigor_score", 5),
            technical_depth_score=response.get("technical_depth_score", 5),
            presentation_score=response.get("presentation_score", 5),
            strengths=response.get("strengths", []),
            weaknesses=response.get("weaknesses", []),
            suggestions=response.get("suggestions", []),
            missing_references=response.get("missing_references", []),
            section_feedback=response.get("section_feedback", {}),
            overall_assessment=response.get("overall_assessment", ""),
            recommendation=response.get("recommendation", "major_revision"),
        )

    def compare_revisions(
        self,
        original: ResearchOutput,
        revised: ResearchOutput,
        previous_evaluation: EvaluationOutput,
    ) -> dict:
        """Compare original and revised proposals to assess improvement.
        
        Args:
            original: The original research proposal.
            revised: The revised research proposal.
            previous_evaluation: The evaluation of the original proposal.
            
        Returns:
            Dictionary with comparison results.
        """
        previous_feedback = f"""
Strengths: {', '.join(previous_evaluation.strengths)}
Weaknesses: {', '.join(previous_evaluation.weaknesses)}
Suggestions: {', '.join(previous_evaluation.suggestions)}
Overall: {previous_evaluation.overall_assessment}
"""
        
        prompt = evaluation_prompts.COMPARATIVE_EVALUATION_PROMPT.format(
            topic=original.topic,
            original_literature_review=original.literature_review,
            original_novel_idea=original.novel_idea,
            original_methodology=original.methodology,
            original_experiments="\n".join(f"- {exp}" for exp in original.experiments),
            original_abstract=original.abstract,
            revised_literature_review=revised.literature_review,
            revised_novel_idea=revised.novel_idea,
            revised_methodology=revised.methodology,
            revised_experiments="\n".join(f"- {exp}" for exp in revised.experiments),
            revised_abstract=revised.abstract,
            previous_feedback=previous_feedback,
        )
        
        return self.chat_json(prompt)

    def get_summary_report(self, evaluation: EvaluationOutput) -> str:
        """Generate a human-readable summary of the evaluation.
        
        Args:
            evaluation: The evaluation to summarize.
            
        Returns:
            Formatted string summary.
        """
        report = []
        report.append("=" * 60)
        report.append("EVALUATION SUMMARY")
        report.append("=" * 60)
        report.append("")
        
        # Scores
        report.append("SCORES:")
        report.append(f"  Novelty:          {evaluation.novelty_score}/10")
        report.append(f"  Feasibility:      {evaluation.feasibility_score}/10")
        report.append(f"  Clarity:          {evaluation.clarity_score}/10")
        report.append(f"  Scientific Rigor: {evaluation.scientific_rigor_score}/10")
        report.append(f"  Average:          {evaluation.average_score:.1f}/10")
        report.append("")
        
        # Recommendation
        report.append(f"RECOMMENDATION: {evaluation.recommendation.upper()}")
        report.append("")
        
        # Strengths
        report.append("STRENGTHS:")
        for i, strength in enumerate(evaluation.strengths, 1):
            report.append(f"  {i}. {strength}")
        report.append("")
        
        # Weaknesses
        report.append("WEAKNESSES:")
        for i, weakness in enumerate(evaluation.weaknesses, 1):
            report.append(f"  {i}. {weakness}")
        report.append("")
        
        # Suggestions
        report.append("SUGGESTIONS FOR IMPROVEMENT:")
        for i, suggestion in enumerate(evaluation.suggestions, 1):
            report.append(f"  {i}. {suggestion}")
        report.append("")
        
        # Missing References
        if evaluation.missing_references:
            report.append("POTENTIALLY MISSING REFERENCES:")
            for i, ref in enumerate(evaluation.missing_references, 1):
                report.append(f"  {i}. {ref}")
            report.append("")
        
        # Overall Assessment
        report.append("OVERALL ASSESSMENT:")
        report.append(evaluation.overall_assessment)
        report.append("")
        report.append("=" * 60)
        
        return "\n".join(report)

    def is_acceptable(self, evaluation: EvaluationOutput) -> bool:
        """Check if the proposal meets acceptance criteria.
        
        Args:
            evaluation: The evaluation to check.
            
        Returns:
            True if the proposal is acceptable or needs only minor revision.
        """
        return evaluation.recommendation in ["accept", "minor_revision"]

    def needs_major_revision(self, evaluation: EvaluationOutput) -> bool:
        """Check if the proposal needs major revision.
        
        Args:
            evaluation: The evaluation to check.
            
        Returns:
            True if the proposal needs major revision.
        """
        return evaluation.recommendation == "major_revision"
