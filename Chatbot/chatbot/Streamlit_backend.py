from langgraph.graph import StateGraph,START,END
from langgraph.graph.message import add_messages
from typing import  TypedDict,Literal,Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage
from dotenv import load_dotenv
import os
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv("D:\shalini info\shalini projects\LangGraph\.env")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY
)

class ChatState(TypedDict):
    messages:Annotated[list[BaseMessage],add_messages]

def chat_node(state:ChatState):
    messages=state["messages"]
    response=llm.invoke(messages)
    return {"messages":[response]}

checkpointer=InMemorySaver()
graph=StateGraph(ChatState)
graph.add_node("chat_node",chat_node)
graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)
chatbot = graph.compile(checkpointer=checkpointer)
