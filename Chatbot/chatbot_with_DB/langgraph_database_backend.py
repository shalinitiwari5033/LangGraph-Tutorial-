from langgraph.graph import StateGraph,START,END
from langgraph.graph.message import add_messages
from typing import  TypedDict,Literal,Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage
from dotenv import load_dotenv
import os
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

load_dotenv()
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

conn=sqlite3.connect(database='chatbot.db',check_same_thread=False)
checkpointer=SqliteSaver(conn=conn)
graph=StateGraph(ChatState)
graph.add_node("chat_node",chat_node)
graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)
chatbot = graph.compile(checkpointer=checkpointer)

CONFIG = {'configurable': {'thread_id':'thread_id-1'}}
response=chatbot.invoke(
                {'messages': [HumanMessage(content="hello my name is shalu")]},
                config=CONFIG,
                stream_mode='messages'
 )
print(response)