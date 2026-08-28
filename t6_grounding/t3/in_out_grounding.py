import asyncio
import json
from typing import Any

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from openai import OpenAI
from pydantic import BaseModel, Field

from commons.constants import OPENAI_API_KEY
from t6_grounding.user_service_client import UserServiceClient

# This example is a hobbies-searching wizard:
# 1. Semantic retrieval finds users whose `about_me` text is relevant to the
#    request.
# 2. The LLM groups the retrieved user IDs by hobby using structured output.
# 3. Output grounding verifies every ID against the live User Service and
#    replaces each ID with the user's complete, current record.
#
# Only the user ID and `about_me` field are embedded. The other fields are
# fetched after generation so the embedding context stays small and personal
# information is not unnecessarily sent to the embedding model.

QUERY_SYSTEM_PROMPT = """You are a structured user-hobby matching assistant.

The user message contains:
- RAG CONTEXT: user IDs and their about-me descriptions
- USER QUESTION: the user's original request

Find users whose descriptions are relevant to the request and group their IDs
by the hobbies or activities they match. Use only IDs present in RAG CONTEXT.
Do not invent users, IDs, hobbies, or personal information.

Return an empty object when no users are relevant. A user may appear under more
than one hobby when the context supports multiple matches."""

QUERY_USER_PROMPT = """RAG CONTEXT:
{context}

USER QUESTION:
{query}"""


class HobbyMatches(BaseModel):
    users_by_hobby: dict[str, list[int]] = Field(
        default_factory=dict,
        description="Hobby names mapped to matching user IDs from the context",
    )


class HobbiesRAG:
    def __init__(self, embeddings: OpenAIEmbeddings):
        self.embeddings = embeddings
        self._llm_client = OpenAI(api_key=OPENAI_API_KEY)
        self._user_client = UserServiceClient()
        self.vectorstore = Chroma(
            collection_name="t6_grounding_hobbies",
            embedding_function=embeddings,
        )

    @staticmethod
    def _user_id(user: dict[str, Any]) -> str:
        return str(user["id"])

    @staticmethod
    def _user_document(user: dict[str, Any]) -> Document:
        user_id = user["id"]
        about_me = user.get("about_me", "")
        return Document(
            page_content=f"User ID: {user_id}\nAbout me: {about_me}",
            metadata={"user_id": user_id},
        )

    def _indexed_documents(self) -> dict[str, str]:
        stored = self.vectorstore.get(include=["documents"])
        ids = stored.get("ids", [])
        documents = stored.get("documents", [])
        return {
            str(user_id): document
            for user_id, document in zip(ids, documents)
        }

    def _add_documents_in_batches(
        self,
        documents_by_id: dict[str, Document],
        batch_size: int = 100,
    ) -> None:
        documents = list(documents_by_id.values())
        ids = list(documents_by_id.keys())

        for start in range(0, len(documents), batch_size):
            document_batch = documents[start:start + batch_size]
            id_batch = ids[start:start + batch_size]
            self.vectorstore.add_documents(document_batch, ids=id_batch)

    def _update_documents(
        self,
        documents_by_id: dict[str, Document],
        user_ids: set[str],
        batch_size: int = 100,
    ) -> None:
        updated_ids = list(user_ids)
        for start in range(0, len(updated_ids), batch_size):
            id_batch = updated_ids[start:start + batch_size]
            document_batch = [documents_by_id[user_id] for user_id in id_batch]
            self.vectorstore.update_documents(id_batch, document_batch)

    def synchronize_vectorstore(self, users: list[dict[str, Any]]) -> None:
        current_documents = {
            self._user_id(user): self._user_document(user)
            for user in users
        }
        indexed_documents = self._indexed_documents()
        current_ids = set(current_documents)
        indexed_ids = set(indexed_documents)

        deleted_ids = indexed_ids - current_ids
        if deleted_ids:
            print(f"Removing {len(deleted_ids)} deleted users from vectorstore...")
            self.vectorstore.delete(ids=list(deleted_ids))

        new_ids = current_ids - indexed_ids
        if new_ids:
            print(f"Embedding {len(new_ids)} new users...")
            self._add_documents_in_batches(
                {user_id: current_documents[user_id] for user_id in new_ids}
            )

        changed_ids = {
            user_id
            for user_id in current_ids & indexed_ids
            if current_documents[user_id].page_content != indexed_documents[user_id]
        }
        if changed_ids:
            print(f"Updating {len(changed_ids)} changed users...")
            self._update_documents(current_documents, changed_ids)

    async def retrieve_context(
        self,
        query: str,
        k: int = 100,
        score: float = 0.3,
    ) -> str:
        print("🔎 Synchronizing users and retrieving relevant context...")
        users = self._user_client.get_all_users()
        self.synchronize_vectorstore(users)

        relevant_documents = (
            self.vectorstore.similarity_search_with_relevance_scores(
                query,
                k=k,
                score_threshold=score,
            )
        )

        context_parts = []
        for document, relevance_score in relevant_documents:
            context_parts.append(document.page_content)
            print(
                f"Retrieved (Score: {relevance_score:.3f}): "
                f"{document.page_content}"
            )

        print("=" * 100)
        return "\n\n".join(context_parts)

    def augment_prompt(self, query: str, context: str) -> str:
        return QUERY_USER_PROMPT.format(context=context, query=query)

    def generate_answer(self, augmented_prompt: str) -> dict[str, list[int]]:
        messages = [
            {"role": "system", "content": QUERY_SYSTEM_PROMPT},
            {"role": "user", "content": augmented_prompt},
        ]
        response = self._llm_client.beta.chat.completions.parse(
            model="gpt-4o",
            temperature=0.0,
            messages=messages,
            response_format=HobbyMatches,
        )

        parsed_response = response.choices[0].message.parsed
        if parsed_response is None:
            return {}

        return parsed_response.users_by_hobby

    async def output_ground(self, users_by_hobby: dict[str, list[int]]) -> dict[str, list[dict[str, Any]]]:
        user_ids = {
            user_id
            for user_ids_for_hobby in users_by_hobby.values()
            for user_id in user_ids_for_hobby
        }
        if not user_ids:
            return {}

        user_results = await asyncio.gather(
            *(self._user_client.get_user(user_id) for user_id in user_ids),
            return_exceptions=True,
        )
        verified_users = {
            user_id: user
            for user_id, user in zip(user_ids, user_results)
            if not isinstance(user, Exception)
        }

        return {
            hobby: [
                verified_users[user_id]
                for user_id in user_ids_for_hobby
                if user_id in verified_users
            ]
            for hobby, user_ids_for_hobby in users_by_hobby.items()
            if any(user_id in verified_users for user_id in user_ids_for_hobby)
        }


async def main():
    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=OPENAI_API_KEY,
        dimensions=384,
    )
    rag = HobbiesRAG(embeddings)

    print("Hobbies Searching Wizard")
    print(" - I need people who love to go to mountains")
    print(" - Find users interested in hiking and psychology")
    print("Type 'quit' or 'exit' to stop.")

    while True:
        user_question = input("> ").strip()
        if user_question.lower() in {"quit", "exit"}:
            break
        if not user_question:
            continue

        context = await rag.retrieve_context(user_question)
        if not context:
            print("\nNo relevant users found.\n")
            continue

        augmented_prompt = rag.augment_prompt(user_question, context)
        users_by_hobby = rag.generate_answer(augmented_prompt)
        grounded_result = await rag.output_ground(users_by_hobby)
        print(json.dumps(grounded_result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
