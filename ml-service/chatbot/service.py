from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
import os

class CricketChatbot:
    def __init__(self, persist_directory: str = "e:/Projects/cricly/ml-service/chroma_db"):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.embeddings = OpenAIEmbeddings(api_key=self.api_key) if self.api_key else None
        self.persist_directory = persist_directory
        self.vector_db = None
        self.qa_chain = None
        
        if self.embeddings:
            self.vector_db = Chroma(
                persist_directory=persist_directory,
                embedding_function=self.embeddings
            )
