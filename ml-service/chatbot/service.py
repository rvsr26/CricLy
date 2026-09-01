from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
import os

_base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_default_chroma_dir = os.getenv("CHROMA_DB_PATH", os.path.join(_base_dir, "chroma_db"))

class CricketChatbot:
    def __init__(self, persist_directory: str = _default_chroma_dir):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.embeddings = OpenAIEmbeddings(api_key=self.api_key) if self.api_key else None
        self.persist_directory = persist_directory
        self.vector_db = None
        self.qa_chain = None
        
        if self.embeddings:
            self.vector_db = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
            self._init_qa_chain()

    def _init_qa_chain(self):
        llm = ChatOpenAI(model="gpt-3.5-turbo", api_key=self.api_key)
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=self.vector_db.as_retriever(),
            return_source_documents=True
        )

    def ask(self, query: str) -> str:
        if not self.qa_chain:
            return "Chatbot is not initialized with OpenAI API Key."
        
        result = self.qa_chain.invoke({"query": query})
        return result["result"]

    def add_knowledge(self, text: str):
        """Add new cricket facts or data to the vector store."""
        if not self.embeddings: return
        
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        chunks = splitter.split_text(text)
        
        if not self.vector_db:
            self.vector_db = Chroma.from_texts(
                chunks, 
                self.embeddings, 
                persist_directory=self.persist_directory
            )
        else:
            self.vector_db.add_texts(chunks)
        
        self._init_qa_chain()

chatbot = CricketChatbot()
