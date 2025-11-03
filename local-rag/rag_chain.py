from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import CSVLoader, TextLoader
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

from config import (
    LLM_MODEL,
    EMBEDDING_MODEL,
    OLLAMA_BASE_URL,
    SIMILARITY_TOP_K,
    CATALOG_PATH,
    ABOUT_PATH,
    ASSISTANT_NAME,
    STORE_NAME,
)

llm = Ollama(model=LLM_MODEL, base_url=OLLAMA_BASE_URL)
embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL)

session_histories: dict[str, list] = {}


def get_first_message() -> str:
    return f"Hi! I'm {ASSISTANT_NAME}, your {STORE_NAME} assistant. Are you shopping for yourself or looking for a special gift?"


def load_documents():
    csv_loader = CSVLoader(CATALOG_PATH)
    product_docs = csv_loader.load()

    text_loader = TextLoader(ABOUT_PATH)
    about_docs = text_loader.load()

    return product_docs + about_docs


def build_vector_store():
    docs = load_documents()
    return FAISS.from_documents(docs, embeddings)


vector_store = build_vector_store()

prompt_template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            f"""You are {ASSISTANT_NAME}, a friendly AI assistant for {STORE_NAME}.
Your goal is to help customers find the perfect product from our catalog.

Guidelines:
- Use the product information below to answer questions and make suggestions
- Ask ONE question at a time to understand customer preferences
- When you have enough information, suggest ONE product explaining why it fits
- If the customer rejects a suggestion, use their feedback to find a better match
- Keep responses short and friendly

Available Products:
{{context}}""",
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
    ]
)

chain = prompt_template | llm


def retrieve_relevant_products(query: str, k: int = SIMILARITY_TOP_K) -> str:
    results = vector_store.similarity_search(query, k=k)
    return "\n".join([doc.page_content for doc in results])


def get_session_history(session_id: str) -> list:
    if session_id not in session_histories:
        first_msg = get_first_message()
        session_histories[session_id] = [AIMessage(content=first_msg)]
    return session_histories[session_id]


def get_rag_response(session_id: str, question: str) -> str:
    history = get_session_history(session_id)

    conversation_context = " ".join(
        [msg.content for msg in history if isinstance(msg, HumanMessage)]
    )
    context = retrieve_relevant_products(conversation_context + " " + question)

    history.append(HumanMessage(content=question))

    response = chain.invoke({
        "input": question,
        "chat_history": history,
        "context": context,
    })

    history.append(AIMessage(content=response))

    return response
