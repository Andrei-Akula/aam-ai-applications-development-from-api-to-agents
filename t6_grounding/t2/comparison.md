# Input Grounding Comparison

Both approaches retrieve user information before asking an LLM to answer the
original question. They differ in how they choose and retrieve that context.

| Aspect | API-based grounding | Vector-based grounding |
| --- | --- | --- |
| Entry point | `input_api_based.py` | `input_vector_based.py` |
| Retrieval method | An LLM extracts explicit `name`, `surname`, and `email` values, then calls the user-service search endpoint. | The application embeds all user records and searches a local FAISS vector store. |
| Query support | Only explicit values for API-supported fields. | Natural-language semantic queries, including concepts represented in a user's record. |
| Matching | Exact API field/value matching. Misspellings or unsupported attributes do not retrieve users. | Similarity matching. Results can be approximate rather than exact. |
| Data freshness | Live data is requested for every query. | Data is loaded and indexed once when the application starts, so it can become stale. |
| Initial work | No index construction. | Fetches every user, formats documents, creates embeddings, and builds the FAISS index. |
| Per-query work | Performs an extra LLM call to convert the question into structured API parameters, then calls the API. | Runs vector similarity search over the prebuilt index. |
| Result limit | Determined by the API response. | Limited to the configured top-$k$ results (`k=10`) and relevance threshold (`0.1`). |
| Cost profile | Avoids embedding costs, but uses an additional LLM call for query analysis. | Pays embedding costs during index creation; avoids the query-analysis LLM call. |
| Main strength | Accurate, current retrieval when the question maps to supported fields. | Flexible semantic retrieval for unstructured questions. |
| Main weakness | Cannot search unsupported properties such as hobbies without changing the API/search design. | May omit relevant users outside top-$k$ and needs a refresh strategy for user changes. |

## Shared Answer Generation

After retrieval, both implementations place the returned user records in a
`RAG CONTEXT` section alongside the original `USER QUESTION`. Both instruct
`gpt-4o-mini` to answer only from this context and use `temperature=0.0` for
deterministic answers.

## When To Use Each

Use API-based grounding when current, exact records matter and the question can
be expressed as a name, surname, or email filter. Use vector-based grounding
when users need to ask broader questions based on the content of user records,
accepting approximate results and the need to keep the index synchronized.