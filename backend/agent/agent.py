# backend/agent/agent.py
from google.adk.agents import LlmAgent
from agent.prompt import ROOT_AGENT_PROMPT
from agent.tools import (
    # Analytics Tools
    get_combos,
    get_total_combos_count,
    get_most_popular_category,
    get_average_base_price,

    # CRUD Tools
    add_travel_combo,
    get_combos_by_category,
    get_combos_more_than_price,
    update_combo_price_by_title,
    remove_combo_by_title,

    # Auditing Tools (Challenge-4)
    get_most_recent_combo,
    get_combos_created_in_last_n_days,
    get_most_recently_updated_category,
    search_description_contains_word
)

# choose model as appropriate for your environment
Model = "gemini-2.0-flash"

root_agent = LlmAgent(
    name="travel_agent",
    model=Model,
    description="An agent that manages, analyzes and audits travel combo packages.",
    instruction=ROOT_AGENT_PROMPT,
    tools=[
        # Analytics
        get_combos,
        get_total_combos_count,
        get_most_popular_category,
        get_average_base_price,

        # CRUD
        add_travel_combo,
        get_combos_by_category,
        get_combos_more_than_price,
        update_combo_price_by_title,
        remove_combo_by_title,

        # Auditing
        get_most_recent_combo,
        get_combos_created_in_last_n_days,
        get_most_recently_updated_category,
        search_description_contains_word
    ]
)
