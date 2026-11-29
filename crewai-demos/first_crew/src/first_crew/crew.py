from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent


@CrewBase
class FirstCrew():
    """FirstCrew crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    @agent
    def transcript_cleaner(self) -> Agent:
        return Agent(
            config=self.agents_config['transcript_cleaner'], # type: ignore[index]
            verbose=True
        )

    @agent
    def meeting_summarizer(self) -> Agent:
        return Agent(
            config=self.agents_config['meeting_summarizer'], # type: ignore[index]
            verbose=True
        )

    @agent
    def action_item_extractor(self) -> Agent:
        return Agent(
            config=self.agents_config['action_item_extractor'], # type: ignore[index]
            verbose=True
        )

    @task
    def clean_transcript(self) -> Task:
        return Task(
            config=self.tasks_config['clean_transcript'], # type: ignore[index]
        )

    @task
    def generate_summary(self) -> Task:
        return Task(
            config=self.tasks_config['generate_summary'], # type: ignore[index]
        )

    @task
    def extract_action_items(self) -> Task:
        return Task(
            config=self.tasks_config['extract_action_items'], # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        """Creates the FirstCrew crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
