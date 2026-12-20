"""A router 'new_search' must not silently wipe a budget or brand exclusion the user never withdrew.

Regression for held-out script H2 (2026-12-19): after "$1100, avoid Lenovo", the follow-up
"Can you show me models for photo editing?" was routed to new_search, reset_session ran,
and Lenovo laptops and over-budget laptops came back.
"""
from agent.chat_endpoint import _new_search_would_drop_hard_constraints as drops

H2_FILTERS = {"budget": "$0-$1100", "excluded_brands": ["Lenovo"], "use_case": "photo editing"}


def test_h2_followup_keeps_constraints():
    assert drops("Can you show me models for photo editing?", H2_FILTERS)


def test_use_case_followups_keep_constraints():
    for m in ("What should I get for gaming and streaming?", "Show me something good for video meetings"):
        assert drops(m, {"budget": "$0-$950"})
        assert drops(m, {"excluded_brands": ["Dell"]})


def test_no_hard_constraints_means_no_veto():
    assert not drops("Can you show me models for photo editing?", {"use_case": "school"})
    assert not drops("Can you show me models for photo editing?", {})


def test_new_price_or_other_domain_lets_reset_happen():
    assert not drops("Now I want a gaming laptop under $2500", H2_FILTERS)
    assert not drops("Show me SUVs with good mileage", H2_FILTERS)
    assert not drops("Recommend some mystery books", H2_FILTERS)


def _agent_after_h2_turn2(intent_result):
    from unittest.mock import MagicMock
    from agent.universal_agent import UniversalAgent
    agent = UniversalAgent(session_id="test-h2", max_questions=0)
    agent.domain = "laptops"
    agent.filters = {"budget": "$0-$1100", "excluded_brands": ["Lenovo"]}
    agent.client = MagicMock()
    agent.client.beta.chat.completions.parse.return_value.choices = [
        MagicMock(message=MagicMock(parsed=intent_result))]
    agent._handoff_to_search = MagicMock(return_value={"response_type": "recommendations_ready"})
    return agent


def test_agent_new_search_keeps_unwithdrawn_constraints():
    from agent.universal_agent import RefinementClassification, SlotValue
    res = RefinementClassification(intent="new_search",
                                   updated_criteria=[SlotValue(slot_name="use_case", value="photo editing")])
    agent = _agent_after_h2_turn2(res)
    agent.process_refinement("Can you show me models for photo editing?")
    assert agent.filters.get("excluded_brands") == ["Lenovo"]
    assert agent.filters.get("budget") == "$0-$1100"
    assert agent.filters.get("use_case") == "photo editing"


def test_agent_new_search_with_new_price_still_starts_over():
    from agent.universal_agent import RefinementClassification, SlotValue
    res = RefinementClassification(intent="new_search",
                                   updated_criteria=[SlotValue(slot_name="budget", value="$0-$2500")])
    agent = _agent_after_h2_turn2(res)
    agent.process_refinement("Now I want a gaming laptop under $2500")
    assert agent.filters.get("budget") == "$0-$2500"
    assert "excluded_brands" not in agent.filters
