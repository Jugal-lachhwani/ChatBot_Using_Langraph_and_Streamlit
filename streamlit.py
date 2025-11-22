import streamlit as st
from langraph_beckend import chatbot
from langchain_core.messages import HumanMessage

# Initialize message history
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

# Display chat history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

# User input
user_input = st.chat_input('Type Here')

if user_input:
    # Show user message
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # Assistant reply
    with st.chat_message('assistant'):
        def response_generator():
            for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config={'configurable': {'thread_id': "thread-1"}},
                stream_mode='messages'
            ):
                yield message_chunk.content

        ai_message = st.write_stream(response_generator())

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
