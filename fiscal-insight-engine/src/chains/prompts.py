'''
Stores the instructions for the LLM.
These prompts are the "secret sauce." The Contextualize Prompt handles the follow-up questions 
(e.g., changing "What is the revenue?" -> "And the profit?" into "What is the profit of Nvidia?").
'''

# src/chains/prompts.py
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# 1. The "History Aware" Prompt
# This tells the LLM to rewrite the user's latest question to be standalone
contextualize_q_system_prompt = (
    "Given a chat history and the latest user question "
    "which might reference context in the chat history, "
    "formulate a standalone question which can be understood "
    "without the chat history. Do NOT answer the question, "
    "just reformulate it if needed and otherwise return it as is."
)

CONTEXTUALIZE_Q_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", contextualize_q_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ]
)

# 2. The "Answer" Prompt
# This tells the LLM to answer ONLY using the retrieved context
qa_system_prompt = (
    "You are an assistant for question-answering tasks. "
    "Use the following pieces of retrieved context to answer "
    "the question. If you don't know the answer, say that you "
    "don't know. Use three sentences maximum and keep the "
    "answer concise."
    "\n\n"
    "{context}"
)

QA_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", qa_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ]
)