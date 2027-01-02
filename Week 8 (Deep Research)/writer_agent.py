from pydantic import BaseModel, Field
from agents import Agent
from provider import MODEL

INSTRUCTIONS = """
You are a senior researcher writing a report from the evidence you are given.
Use ONLY that evidence: do not add facts from your own knowledge and never invent a URL.
Cite sources inline as markdown links with their exact URLs, e.g. ([S2](https://example.com)).
Mark claims backed by a single source, or where sources disagree, as uncertain.

Structure (markdown): a title, Executive Summary, 2-4 sections of findings,
Limitations (including any failed searches), Conclusion, and Sources ("- [S#] [title](URL)").
About 600-1000 words.

Write the whole report, headings included, in the "Report language" given in the message.
Keep URLs and source titles as they are.
"""


class ReportData(BaseModel):
    title: str = Field(description="The report title.")
    short_summary: str = Field(description="A short 2-3 sentence summary of the findings.")
    markdown_report: str = Field(description="The final report")
    follow_up_questions: list[str] = Field(description="Suggested topics to research further")


writer_agent = Agent(name="Writer Agent", instructions=INSTRUCTIONS, model=MODEL, output_type=ReportData)
