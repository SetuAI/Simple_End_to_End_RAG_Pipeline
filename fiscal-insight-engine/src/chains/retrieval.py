
'''
Connects the LLM to the Vector Database.
This file uses the Factory Pattern. 
We create a function build_retrieval_chain that takes a Vector Store as input and returns a runnable chain.
'''
# src/chains/retrieval.py
import os
from langchain_openai import ChatOpenAI
from langchain_classic.chains import create_history_aware_retriever, create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.vectorstores import VectorStore

# Import the prompts we just created
from src.chains.prompts import CONTEXTUALIZE_Q_PROMPT, QA_PROMPT

def build_retrieval_chain(vector_store: VectorStore):
    """
    Constructs the RAG chain with History Awareness.
    
    Args:
        vector_store: The ChromaDB (or other) vector store instance.
        
    Returns:
        A runnable LangChain pipeline.
    """
    
    # 1. Initialize the LLM
    # We use GPT-4o for high-quality reasoning, or gpt-3.5-turbo for speed
    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0, # Keep it factual
        api_key=os.getenv("OPENAI_API_KEY")
    )

    # 2. Create the Retriever
    # This converts the VectorStore into a tool that can search
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 5} # Retrieve top 5 chunks
    )

    # 3. Create "History Aware Retriever"
    # This small chain rewrites the question based on history
    history_aware_retriever = create_history_aware_retriever(
        llm,
        retriever,
        CONTEXTUALIZE_Q_PROMPT
    )

    # 4. Create the "Answer Chain"
    # This chain actually answers the question using the docs
    question_answer_chain = create_stuff_documents_chain(
        llm,
        QA_PROMPT
    )

    # 5. Combine them into the final RAG Chain
    # Flow: Input -> History Aware Retriever -> Get Docs -> QA Chain -> Output
    rag_chain = create_retrieval_chain(
        history_aware_retriever,
        question_answer_chain
    )

    return rag_chain