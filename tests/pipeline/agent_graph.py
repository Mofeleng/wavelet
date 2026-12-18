from langgraph.graph import StateGraph

class AgentState(StateGraph):
    messages: list[str]

    