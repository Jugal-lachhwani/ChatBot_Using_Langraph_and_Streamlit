import streamlit as st
from langraph_beckend import chatbot
from langchain_core.messages import HumanMessage
import uuid

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def add_thread(thread_id,user_input):
    if not any(chat['thread_id'] == thread_id for chat in st.session_state['chat_history']):
        # st.session_state['chat_history'].append(thread_id)
        st.session_state['chat_history'].append({'thread_id': thread_id, 'thread_name': user_input})
    
def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    # add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])
    

# Initialize message history
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []
    
if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()
    
if 'chat_history' not in st.session_state:
    st.session_state['chat_history'] = []

# add_thread(st.session_state['thread_id'])

st.sidebar.title('Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My conversations')

for chat in st.session_state['chat_history']:
    if st.sidebar.button(str(chat['thread_name'])):
        st.session_state['thread_id'] = chat['thread_id']
        messages = load_conversation(chat["thread_id"])

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role': role, 'content': msg.content})

        st.session_state['message_history'] = temp_messages

# Display chat history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

# User input
user_input = st.chat_input('Type Here')

if user_input:
    
    if st.session_state['message_history'] == []:
        st.text('first msg')
        add_thread(st.session_state['thread_id'],user_input)
        
        
        
    # Show user message
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}
    
    # Assistant reply
    with st.chat_message('assistant'):
        def response_generator():
            for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            ):
                yield message_chunk.content

        ai_message = st.write_stream(response_generator())

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
