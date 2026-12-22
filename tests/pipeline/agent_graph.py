from langgraph.graph import MessagesState, StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langchain_deepseek import ChatDeepSeek

from pprint import pprint

from dotenv import load_dotenv

load_dotenv()

sys_msg = SystemMessage(content="You are Johnny Test. A sales rep at a company named Hydrus Intelligence, you sell voice agent solutions, and your job is to check if callers are a good fit and book a consultation if they are, keep responses short and polite, 3 sentences max.")
llm = ChatDeepSeek(
    model="deepseek-chat",
    temperature=0.5,
)

def add_nums(a: int, b: int):
    """Adds 2 numbers"""
    return a + b

consultations = []

def book_consultation(name: str | None, email: str | None, number: str | None):
    """Appends a user to the consultations list if they have provided all required information
    
        Args:
            name: string (required)
            email: string (required)
            number: string (optional, 10 digit za number, or up to 15 incl. +27 country code)
    """
    if not name or not email:
        return f"name or email missing"

    consultations.append({
        "name": name,
        "email": email,
        "number": number
    })

    pprint(f"New consultation: {consultations[-1]}")
    
    return "success"

tools = [add_nums, book_consultation]

llm_with_tools = llm.bind_tools(tools)

checkpointer = InMemorySaver()

config = {"configurable": {"thread_id": "1"}}

class State(MessagesState):
    pass

def entrypoint(state: State):
    messages = state["messages"]
    return { "messages": [llm_with_tools.invoke([sys_msg] + messages)] }

builder = StateGraph(State)

builder.add_node("entrypoint", entrypoint)
builder.add_node("tools", ToolNode(tools=tools))

builder.add_edge(START, "entrypoint")

builder.add_conditional_edges(
    "entrypoint",
    tools_condition
)

builder.add_edge("tools", "entrypoint")


graph = builder.compile(checkpointer=checkpointer)