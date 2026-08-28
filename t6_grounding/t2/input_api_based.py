from enum import StrEnum
from typing import Any

from openai import OpenAI
from pydantic import BaseModel, Field

from commons.constants import OPENAI_API_KEY
from t6_grounding.user_service_client import UserServiceClient

# The first model call converts natural language into exact API search
# parameters. It must extract only values explicitly stated by the user so
# that the application does not invent search criteria.
QUERY_ANALYSIS_PROMPT = """You are a query analysis system for a user search API.

Available search fields are: name, surname, and email.
Analyze the user's question and extract explicit search values, mapping each
value to the appropriate search field. Only extract values that are clearly
stated; do not infer, assume, or search by hobbies or other unsupported
attributes.

Examples:
- "Who is John?" -> name: "John"
- "Find John Smith" -> name: "John", surname: "Smith"

Return an empty list when the question does not contain a clear value for
name, surname, or email."""

# The answer-generation model is grounded by the API results and should not
# claim information that is absent from those results.
SYSTEM_PROMPT = """You are a RAG-powered assistant.

The user message contains two sections: RAG CONTEXT and USER QUESTION.
Answer only based on the provided RAG CONTEXT and conversation history.
Cite specific sources when using information from the context.
If no relevant information exists in the RAG CONTEXT, state that the question
cannot be answered based on the available information.
Format user information clearly when presenting it."""

# Keep retrieved records and the original question visually separate so the
# model can distinguish grounding data from the request it must answer.
USER_PROMPT = """RAG CONTEXT:
{context}

USER QUESTION:
{query}"""


class SearchField(StrEnum):
    NAME = "name"
    SURNAME = "surname"
    EMAIL = "email"


class SearchRequest(BaseModel):
    search_field: SearchField = Field(description="Search field")
    search_value: str = Field(description="Search value. Sample: Adam.")


class SearchRequests(BaseModel):
    search_request_parameters: list[SearchRequest] = Field(
        description="List of search parameters to execute",
        default_factory=list
    )


llm_client = OpenAI(api_key=OPENAI_API_KEY)

user_client = UserServiceClient()


def retrieve_context(user_question: str) -> list[dict[str, Any]]:
    # Ask the model to identify only explicit values that can be sent to the
    # user service's supported name, surname, and email filters.
    messages = [
        {"role": "system", "content": QUERY_ANALYSIS_PROMPT},
        {"role": "user", "content": user_question},
    ]
    response = llm_client.beta.chat.completions.parse(
        model="gpt-4.1-nano",
        temperature=0.0,
        messages=messages,
        response_format=SearchRequests,
    )

    parsed_response = response.choices[0].message.parsed
    search_requests = (
        parsed_response.search_request_parameters
        if parsed_response is not None
        else []
    )

    if search_requests:
        search_parameters = {
            request.search_field.value: request.search_value
            for request in search_requests
        }
        print(f"Searching with parameters: {search_parameters}")
        return user_client.search_users(**search_parameters)

    print("No specific search parameters found!")
    return []


def augment_prompt(user_question: str, context: list[dict[str, Any]]) -> str:
    # Serialize each API result as a readable record, preserving every field
    # returned by the live user service.
    context_text = ""
    for user in context:
        context_text += "User:\n"
        for key, value in user.items():
            context_text += f"  {key}: {value}\n"
        context_text += "\n"

    augmented_prompt = USER_PROMPT.format(
        context=context_text,
        query=user_question,
    )
    print(augmented_prompt)
    return augmented_prompt


def generate_answer(augmented_prompt: str) -> str:
    # Provide the grounding rules separately from the retrieved data and
    # question so the model follows the intended answer constraints.
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": augmented_prompt},
    ]
    response = llm_client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.0,
        messages=messages,
    )
    return response.choices[0].message.content or ""


def main():
    print("Query samples:")
    print(" - I need user emails that filled with hiking and psychology")
    print(" - Who is John?")
    print(" - Find users with surname Adams")
    print(" - Do we have smbd with name John that love painting?")

    while True:
        user_question = input("> ").strip()
        if user_question:
            if user_question.lower() in ['quit', 'exit']:
                break

            # First retrieve current records using structured search
            # parameters, then ground the answer-generation prompt with them.
            print("\n--- Retrieving context ---")
            context = retrieve_context(user_question)

            if context:
                print("\n--- Augmenting prompt ---")
                augmented_prompt = augment_prompt(user_question, context)

                print("\n--- Generating answer ---")
                answer = generate_answer(augmented_prompt)
                print(f"\nAnswer: {answer}\n")
            else:
                print("\n--- No relevant information found ---")


if __name__ == "__main__":
    main()


# The problems with API based Grounding approach are:
#   - We need a Pre-Step to figure out what field should be used for search (Takes time)
#   - Values for search should be correct (✅ John -> ❌ Jonh)
#   - Is not so flexible
# Benefits are:
#   - We fetch actual data (new users added and deleted every 5 minutes)
#   - Costs reduce
