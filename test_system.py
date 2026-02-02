#!/usr/bin/env python3
"""Test script to verify the Academic Research Agent System works correctly."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))


async def test_api_clients():
    """Test that the API clients can fetch papers."""
    print("\n" + "=" * 50)
    print("Testing API Clients")
    print("=" * 50)
    
    from tools.semantic_scholar import SemanticScholarClient
    from tools.arxiv_client import ArxivClient
    
    # Test Semantic Scholar
    print("\n[1] Testing Semantic Scholar API...")
    ss_client = SemanticScholarClient()
    try:
        papers = await ss_client.search_papers("transformer attention", limit=5)
        print(f"    Found {len(papers)} papers from Semantic Scholar")
        if papers:
            print(f"    Sample: {papers[0].title[:60]}...")
    except Exception as e:
        print(f"    Error: {e}")
        return False
    
    # Test arXiv
    print("\n[2] Testing arXiv API...")
    arxiv_client = ArxivClient()
    try:
        papers = await arxiv_client.search_cs_papers("neural networks", max_results=5)
        print(f"    Found {len(papers)} papers from arXiv")
        if papers:
            print(f"    Sample: {papers[0].title[:60]}...")
    except Exception as e:
        print(f"    Error: {e}")
        return False
    
    print("\n[OK] API clients working correctly!")
    return True


def test_schemas():
    """Test that the Pydantic schemas work correctly."""
    print("\n" + "=" * 50)
    print("Testing Pydantic Schemas")
    print("=" * 50)
    
    from models.schemas import Paper, ResearchOutput, EvaluationOutput
    
    # Test Paper
    print("\n[1] Testing Paper schema...")
    paper = Paper(
        id="test123",
        title="Test Paper",
        abstract="This is a test abstract.",
        authors=["Author One", "Author Two"],
        year=2024,
        citation_count=100,
        url="https://example.com",
        source="test",
    )
    print(f"    Created paper: {paper.title}")
    print(f"    Context string length: {len(paper.to_context_string())} chars")
    
    # Test ResearchOutput
    print("\n[2] Testing ResearchOutput schema...")
    research = ResearchOutput(
        topic="Test Topic",
        literature_review="This is a test review.",
        research_gaps=["Gap 1", "Gap 2"],
        novel_idea="A novel test idea",
        methodology="Test methodology",
        experiments=["Experiment 1"],
        abstract="Test abstract",
        key_references=["Ref 1"],
    )
    print(f"    Created research output for: {research.topic}")
    
    # Test EvaluationOutput
    print("\n[3] Testing EvaluationOutput schema...")
    evaluation = EvaluationOutput(
        novelty_score=7,
        feasibility_score=8,
        clarity_score=9,
        scientific_rigor_score=7,
        strengths=["Strong point 1"],
        weaknesses=["Weak point 1"],
        suggestions=["Suggestion 1"],
        missing_references=[],
        overall_assessment="Good proposal overall.",
        recommendation="minor_revision",
    )
    print(f"    Average score: {evaluation.average_score}")
    
    print("\n[OK] All schemas working correctly!")
    return True


def test_agents_init():
    """Test that agents can be initialized (requires OpenAI key)."""
    print("\n" + "=" * 50)
    print("Testing Agent Initialization")
    print("=" * 50)
    
    import os
    if not os.getenv("OPENAI_API_KEY"):
        print("\n[SKIP] OPENAI_API_KEY not set - skipping agent tests")
        print("       Set the environment variable to test agents")
        return True
    
    try:
        from agents.research_agent import ResearchAgent
        from agents.evaluation_agent import EvaluationAgent
        
        print("\n[1] Testing ResearchAgent initialization...")
        research_agent = ResearchAgent()
        print(f"    Model: {research_agent.model}")
        
        print("\n[2] Testing EvaluationAgent initialization...")
        eval_agent = EvaluationAgent()
        print(f"    Model: {eval_agent.model}")
        
        print("\n[OK] Agents initialized successfully!")
        return True
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        return False


async def test_full_pipeline():
    """Test the full pipeline (requires OpenAI key)."""
    print("\n" + "=" * 50)
    print("Testing Full Pipeline")
    print("=" * 50)
    
    import os
    if not os.getenv("OPENAI_API_KEY"):
        print("\n[SKIP] OPENAI_API_KEY not set - skipping full pipeline test")
        return True
    
    try:
        from main import ResearchOrchestrator
        
        print("\n[1] Creating orchestrator...")
        orchestrator = ResearchOrchestrator(max_iterations=1)
        
        print("\n[2] Running with test topic...")
        topic = "attention mechanisms in transformer architectures"
        
        research_output, evaluation = await orchestrator.run(
            topic=topic,
            papers_per_source=5,  # Use fewer papers for faster testing
            verbose=True,
        )
        
        print(f"\n[3] Results:")
        print(f"    Topic: {research_output.topic}")
        print(f"    Gaps found: {len(research_output.research_gaps)}")
        print(f"    Experiments: {len(research_output.experiments)}")
        print(f"    Average score: {evaluation.average_score}")
        print(f"    Recommendation: {evaluation.recommendation}")
        
        print("\n[OK] Full pipeline completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("ACADEMIC RESEARCH AGENT SYSTEM - TEST SUITE")
    print("=" * 60)
    
    results = {}
    
    # Test schemas (no external dependencies)
    results["schemas"] = test_schemas()
    
    # Test API clients (requires network)
    results["api_clients"] = await test_api_clients()
    
    # Test agent initialization (requires OpenAI key)
    results["agents"] = test_agents_init()
    
    # Optionally test full pipeline
    if "--full" in sys.argv:
        results["pipeline"] = await test_full_pipeline()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    for test_name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {test_name}: {status}")
    
    all_passed = all(results.values())
    print("\n" + ("All tests passed!" if all_passed else "Some tests failed."))
    
    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
