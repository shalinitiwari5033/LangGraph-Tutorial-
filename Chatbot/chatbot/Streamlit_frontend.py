
import streamlit as st
from Streamlit_backend import chatbot
from langchain_core.messages import HumanMessage,AIMessage
import uuid

# utility function
def generate_thread_id():
    thread_id =str(uuid.uuid4())
    return thread_id
 
def reset_chat():
    thread_id=generate_thread_id()
    st.session_state['thread_id']=thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history']=[]

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    return chatbot.get_state(config={'configurable': {'thread_id':thread_id }}).values['messages']

# Session setup 
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []
if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads']=[]

add_thread(st.session_state['thread_id'])

# SideBar
st.sidebar.title("Langraph Chatbot")
if st.sidebar.button(" New Chat"):
      reset_chat()
 
st.sidebar.header("Conversation History")
for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id']=thread_id
        messages=load_conversation(thread_id)

        temp_messages=[]
        for msg in messages:
            if isinstance(msg,HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role':role,'content':msg.content})

        st.session_state['message_history']=temp_messages


 
# MAIN UI

# Loading conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

user_input = st.chat_input("Type Here")

if user_input:
    st.session_state['message_history'].append(
        {'role': 'user', 'content': user_input}
    )
    # CONFIG = {'configurable': {'thread_id':st.session_state['thread_id'] }}  
    CONFIG = {'configurable': {'thread_id':st.session_state['thread_id'] },     #add new config for adding langsmith thread
         'metadata':{
            "thread_id": st.session_state['thread_id']
         },
         "run_name":"chat_turn",}
    with st.chat_message('user'):
        st.markdown(user_input)

    with st.chat_message('assistant'):

        def generate_response():
            for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            ):
                content = message_chunk.content

                if isinstance(content, str):
                    if content:
                        yield content

                elif isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get('type') == 'text':
                            text = block.get('text', '')
                            if text:
                                yield text

        ai_message = st.write_stream(generate_response())

    st.session_state['message_history'].append(
        {'role': 'assistant', 'content': ai_message}
    )
