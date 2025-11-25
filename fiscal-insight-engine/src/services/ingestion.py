'''
This is the "ETL" (Extract, Transform, Load) part of your RAG pipeline. 
It takes a raw PDF, processes it, and makes it searchable.

The Ingestion Logic: 

We are using a Temporary File Strategy. Since PyPDFLoader expects a physical file path (not a memory stream), we:

a. Save the uploaded file to a temporary location.
b. Load it with LangChain.
c. Split it into chunks (critical for good retrieval).
d. Index it into ChromaDB.
e. Clean up (delete the temp file).

'''
import os
import shutil
import tempfile
from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.database.chroma import get_vector_store

async def ingest_file(file: UploadFile):
    """
    Ingests a PDF file into the vector database.
    
    Args:
        file: The PDF file uploaded via FastAPI
        
    Returns:
        dict: Status report containing number of chunks indexed
    """
    
    # 1. Save UploadFile to a temporary file
    # PyPDFLoader needs a file path, it can't read from memory directly
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name

    try:
        # 2. Load the PDF
        loader = PyPDFLoader(tmp_path)
        documents = loader.load()

        # 3. Split Text into Chunks
        # We use a chunk size of 1000 chars with 200 overlap.
        # Overlap is crucial: it ensures context isn't lost if a sentence 
        # is cut in the middle.
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            add_start_index=True
        )
        splits = text_splitter.split_documents(documents)

        # 4. Add Metadata (Optional but recommended)
        # This allows us to filter by filename later if we want
        for split in splits:
            split.metadata["source_file"] = file.filename

        # 5. Index into ChromaDB
        vector_store = get_vector_store()
        
        # This usually takes the longest time (calling OpenAI Embedding API)
        vector_store.add_documents(documents=splits)

        return {
            "status": "success",
            "filename": file.filename,
            "chunks_created": len(splits),
            "total_characters": sum(len(doc.page_content) for doc in splits)
        }

    finally:
        # 6. Cleanup: Remove the temp file
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


'''
Why Split? 
If you feed a whole 50-page PDF into GPT-4, it's expensive and slow. 
We split it so we can retrieve only the relevant paragraph.

Why Overlap? What happens if the answer to a question starts at character 990 and ends at 1020?" 
Without overlap, the answer gets cut in half. Overlap fixes this.

IO Bound: This function is I/O heavy (File writing + API Network calls). 
This is why we defined it as async def.

'''

