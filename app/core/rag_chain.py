from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from app.core.config import get_settings
from app.core.vectorstore import get_retriever
import logging

logger = logging.getLogger(__name__)


MEDICAL_PROMPT = ChatPromptTemplate.from_template("""You are a medical information assistant.
Answer using ONLY the sources below. If the sources don't contain enough information, say so.
Always cite sources using [Source: title].

Sources:
{context}

Question: {question}

Answer:""")


def format_docs(docs):
    return "\n\n".join(
        f"[Source: {doc.metadata.get('title', 'Unknown')}]\n{doc.page_content}"
        for doc in docs
    )


def get_rag_chain():
    settings = get_settings()

    llm = HuggingFaceEndpoint(
        repo_id="meta-llama/Llama-3.1-8B-Instruct",
        huggingfacehub_api_token=settings.hf_token,
        task="conversational",
        max_new_tokens=512,
        temperature=0.1,
    )

    chat_model = ChatHuggingFace(llm=llm)
    retriever = get_retriever()

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | MEDICAL_PROMPT
        | chat_model
        | StrOutputParser()
    )
    return chain


def run_query(question: str) -> dict:
    retriever = get_retriever()
    chain = get_rag_chain()

    # get answer
    answer = chain.invoke(question)

    # get sources separately
    docs = retriever.invoke(question)
    sources = []
    seen = set()
    for doc in docs:
        title = doc.metadata.get("title", "Unknown")
        if title not in seen:
            seen.add(title)
            sources.append({
                "title": title,
                "pmid": doc.metadata.get("pmid", ""),
                "year": doc.metadata.get("year", ""),
                "source": doc.metadata.get("source", ""),
                "snippet": doc.page_content[:200],
            })

    return {"answer": answer, "sources": sources}