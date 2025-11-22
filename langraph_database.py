from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
import sqlite3
from langchain_core.messages import HumanMessage

load_dotenv()

class ChatState(TypedDict):

    messages: Annotated[list[BaseMessage], add_messages]
    
llm = ChatGoogleGenerativeAI(model='gemini-2.0-flash')


def chat_node(state: ChatState):

    # take user query from state
    messages = state['messages']

    # send to llm
    response = llm.invoke(messages).content

    # response store state
    return {'messages': [response]}

graph = StateGraph(ChatState)

# add nodes
graph.add_node('chat_node', chat_node)

graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)


connection_obj = sqlite3.connect(database='chatbot.db',check_same_thread=False)
checkpointer = SqliteSaver(conn=connection_obj)

chatbot = graph.compile(checkpointer=checkpointer)

config={'configurable': {'thread_id': '2'}}

# print(chatbot.get_state(config={'configurable': {'thread_id': '1'}}).values)

# response = chatbot.invoke(
#                 {'messages': [HumanMessage(content='My name is Jugal')]},
#                 config=config,
            # )

# print(response)
def retrive_all_threads():
    all_thread = set()

    for chkp in checkpointer.list(None):
        all_thread.add(chkp.config['configurable']['thread_id'])
        
    return list(all_thread)