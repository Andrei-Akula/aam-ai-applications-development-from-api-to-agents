import asyncio
from typing import Any

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from openai import OpenAI

from commons.constants import OPENAI_API_KEY
from t6_grounding.user_service_client import UserServiceClient

# The assistant must answer only from the retrieved context and conversation
# history, and must clearly say when the context does not contain an answer.
SYSTEM_PROMPT = """You are a RAG-powered assistant.

The user message contains two sections: RAG CONTEXT and USER QUESTION.
Answer only based on the provided RAG CONTEXT and conversation history.
Cite specific sources when using information from the context.
If the RAG CONTEXT does not contain relevant information, state that the
question cannot be answered based on the available information."""

# Keep the retrieved context and the original question in separate sections so
# the model can distinguish grounding data from the user's request.
USER_PROMPT = """RAG CONTEXT:
{context}

USER QUESTION:
{query}"""


def format_user_document(user: dict[str, Any]) -> str:
    # Represent every user as a readable document with one indented field per
    # line. The trailing blank line separates this document from the next one.
    user_details = "".join(f"  {key}: {value}\n" for key, value in user.items())
    return f"User:\n{user_details}\n"


class UserRAG:
    def __init__(self, embeddings: OpenAIEmbeddings):
        self.embeddings = embeddings
        self._llm_client = OpenAI(api_key=OPENAI_API_KEY)
        self.vectorstore = None

    async def __aenter__(self):
        # Load the current users once when the RAG context is entered.
        print("🔎 Loading all users...")
        users = UserServiceClient().get_all_users()

        # Convert each API record into a document that can be embedded.
        print(f"Formatting {len(users)} user documents...")
        documents = [
            Document(page_content=format_user_document(user))
            for user in users
        ]

        # Build the index in batches to make embedding a large user collection
        # more manageable while allowing independent batches to run in parallel.
        print(f"↗️ Creating embeddings and vectorstore for {len(documents)} documents...")
        self.vectorstore = await self._create_vectorstore_with_batching(
            documents,
            batch_size=100,
        )

        print("✅ Vectorstore is ready.")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

    async def _create_vectorstore_with_batching(self, documents: list[Document], batch_size: int = 100):
        # Split the documents into fixed-size batches before starting embedding.
        batches = [
            documents[start:start + batch_size]
            for start in range(0, len(documents), batch_size)
        ]

        # Each batch creates its own FAISS index. Gather all embedding jobs in
        # parallel and keep going if an individual batch fails.
        coroutines = [
            FAISS.afrom_documents(batch, self.embeddings)
            for batch in batches
        ]
        batch_results = await asyncio.gather(*coroutines, return_exceptions=True)

        final_vectorstore = None
        for batch_vectorstore in batch_results:
            # Failed batches are represented by exceptions because gather uses
            # return_exceptions=True; successful batches can still be merged.
            if isinstance(batch_vectorstore, Exception):
                continue

            if final_vectorstore is None:
                final_vectorstore = batch_vectorstore
            else:
                final_vectorstore.merge_from(batch_vectorstore)

        # An empty input or a total batch failure cannot produce a usable index.
        if final_vectorstore is None:
            raise Exception("All batches failed to process")

        return final_vectorstore

    async def retrieve_context(self, query: str, k: int = 10, score: float = 0.1) -> str:
        print("Retrieving context...")
        # Retrieve the most relevant documents while filtering out results
        # whose relevance score is below the configured threshold.
        retrieved_documents = self.vectorstore.similarity_search_with_relevance_scores(
            query,
            k=k,
            score_threshold=score,
        )

        context_parts = []
        for document, relevance_score in retrieved_documents:
            # Preserve the document text for the LLM and print the score to
            # make retrieval behavior visible while experimenting.
            context_parts.append(document.page_content)
            print(f"Retrieved (Score: {relevance_score:.3f}): {document.page_content}")

        print("=" * 100 + "\n")
        # Separate documents in the context so the model can read them as
        # distinct user records.
        return "\n\n".join(context_parts)

    def augment_prompt(self, query: str, context: str) -> str:
        # Inject retrieved user data and the unchanged user question into the
        # prompt template used by the answer-generation step.
        return USER_PROMPT.format(context=context, query=query)

    def generate_answer(self, augmented_prompt: str) -> str:
        # Give the model the grounding rules as a system message and the
        # context-plus-question prompt as the user message.
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": augmented_prompt},
        ]
        # Use deterministic generation because the answer should be based on
        # the retrieved records rather than creative variation.
        response = self._llm_client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.0,
            messages=messages,
        )
        return response.choices[0].message.content or ""


async def main():
    embeddings = OpenAIEmbeddings(
        model='text-embedding-3-small',
        api_key=OPENAI_API_KEY,
        dimensions=384,
    )

    async with UserRAG(embeddings) as rag:
        print("Query samples:")
        print(" - I need user emails that filled with hiking and psychology")
        print(" - Who is John?")
        while True:
            user_question = input("> ").strip()
            if user_question.lower() in ['quit', 'exit']:
                break

            # Retrieve relevant users, ground the original question with that
            # context, and ask the LLM to produce the final answer.
            context = await rag.retrieve_context(user_question)
            augmented_prompt = rag.augment_prompt(user_question, context)
            answer = rag.generate_answer(augmented_prompt)
            print(f"\nAnswer: {answer}\n")


asyncio.run(main())

# The problems with Vector based Grounding approach are:
#   - In current solution we fetched all users once, prepared Vector store (Embed takes money) but we didn't play
#     around the point that new users added and deleted every 5 minutes. (Actually, it can be fixed, we can create once
#     Vector store and with new request we will fetch all the users, compare new and deleted with version in Vector
#     store and delete the data about deleted users and add new users).
#   - Limit with top_k (we can set up to 100, but what if the real number of similarity search 100+?)
#   - With some requests works not so perfectly. (Here we can play and add extra chain with LLM that will refactor the
#     user question in a way that will help for Vector search, but it is also not okay in the point that we have
#     changed original user question).
#   - Need to play with balance between top_k and score_threshold
# Benefits are:
#   - Similarity search by context
#   - Any input can be used for search
#   - Costs reduce
