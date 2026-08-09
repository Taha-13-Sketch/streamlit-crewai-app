from crewai import Agent, Task, Crew, LLM
from dotenv import load_dotenv
import os

load_dotenv()


def create_crew(topic: str) -> Crew:
    """Create a CrewAI crew for researching the given topic."""
    llm = LLM(
        model="openai/gpt-4o",
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    research_agent = Agent(
        role="Research Agent",
        goal="Research the given topic",
        backstory=(
            "You are a research agent. You are tasked with researching the given topic "
            "and providing a summary of the research."
        ),
        llm=llm,
        verbose=True,
    )

    research_task = Task(
        description=f"Research the given topic: {topic}",
        expected_output="A summary of the research",
        agent=research_agent,
    )

    crew = Crew(
        agents=[research_agent],
        tasks=[research_task],
        verbose=True,
    )
    return crew


if __name__ == "__main__":
    default_topic = "Artificial Intelligence"
    crew = create_crew(default_topic)
    result = crew.kickoff()
    print(result)