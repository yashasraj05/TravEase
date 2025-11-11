from google.adk.agents import LlmAgent
from agent.prompt import *
from agent.tools import *

Model = "gemini-2.0-flash"
root_agent=LlmAgent(
    name="travel_agent",
    model = Model,
    description="Travel tracking help you explore curated travel combos by adventure, culture, food, and more ", 
    instruction=ROOT_AGENT_PROMPT,
    tools= [
   get_combos]
)