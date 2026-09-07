# Retrieval-Augmented Generation (RAG) Advanced

## Understanding Embeddings

**Estimated time:** 10 minutes

> **Embeddings are numerical representations of text (or other data) in a high-dimensional vector space where semantic similarities are preserved as geometric relationships.**
>
> In simpler terms: embeddings convert text into lists of numbers that capture meaning. Words or phrases with similar meanings will have similar number patterns.
>
> Example: `[0.243, 0.895803, -0.328932, 0.533, 0.1, ..., 0.7748]`

> **Dimensions is the number of numerical values in each embedding vector.**
>
> Vector: `[0.243, 0.895803, -0.328932, 0.533, 0.1, ..., 0.7748]`  
> Value at the 1st dimension: `0.243`  
> Value at the 2nd dimension: `0.895803`  
> Value at the 3rd dimension: `-0.328932`

### How Embeddings Are Created within the Embedding Model

> **Note:** This information provides a basic understanding of how embedding models work internally during vector generation. This foundational knowledge will help you grasp key concepts covered in the Additional task and avoid common misunderstandings when working with Embedding models.

| Input text → | Tokenizer → | Embedding lookup → |
|---|---|---|
| We start generating embeddings with some text: *“I love machine learning.”* | Converts text to subword/byte tokens, often something like:<br><br>Input: `"I love machine learning."`<br>→<br><br>Tokens: `["I", "love", "machine", "learning", "."]`<br>→<br><br>Token IDs: `[40, 4682, 903, 723, 11]`. | Each token ID maps to a learnable vector from the model’s embedding lookup.<br><br>`"I love machine learning."`<br><br>**After Transformer:**<br><br>Token `40` (`"I"`) → `[0.23, -0.45, 0.67, ..., 0.12]` (384 dimensions)<br><br>Token `4682` (`"love"`) → `[-0.12, 0.78, -0.34, ..., 0.89]` (384 dimensions)<br><br>Token `903` (`"machine"`) → `[0.45, -0.23, 0.91, ..., -0.56]` (384 dimensions)<br><br>Token `723` (`"learning"`) → `[0.78, 0.34, -0.67, ..., 0.23]` (384 dimensions)<br><br>Token `11` (`"."`) → `[-0.09, 0.12, 0.45, ..., -0.78]` (384 dimensions)<br><br>Read more: Article 1; Article 2 |

### Embedding Models

- **OpenAI models**
  - `text-embedding-3-small` — up to 1536 dimensions; cost-effective, good performance.
  - `text-embedding-3-large` — up to 3072 dimensions; can be reduced to lower dimensions; highest accuracy.
- **Open-source models**
  - `sentence-transformers/all-MiniLM-L6-v2` — up to 384 dimensions.
  - Various Hugging Face transformer models.

## Vector Databases and Storage

> A vector database is a specialized storage system optimized for:
>
> - Storing high-dimensional vectors (embeddings)
> - Performing fast similarity searches
> - Scaling to millions or billions of vectors
>
> Popular Vector Databases: FAISS, ChromaDB, Milvus, PGVector (PostgreSQL extension)

## Data Transformation Pipeline

**Estimated time:** 7 minutes

> Raw Data (source) → Load → Transform → Embed → Store → Retrieve

The data-connection diagram shows the following flow:

1. **Source:** Documents (`.PDF`, `.TXT`, `.HTML`), APIs, databases.
2. **Load:** Extract and clean text content from the source.
3. **Transform:** Split into chunks, preprocess.
4. **Embed:** Generate vector representations.
5. **Store:** Save in vector database with metadata.
6. **Retrieve:** Perform similarity searches.

## Document Chunking Strategy

Documents are typically split into smaller chunks because:

- LLMs have context length limits.
- Smaller chunks provide more precise retrieval.
- Smaller chunks provide better performance for similarity matching.

**Common chunking approaches:**

- Fixed size (100–500 words)
- Sentence-based boundaries
- Semantic chunking (maintaining topic coherence)

## Data Sample from Vector DB

A Vector DB record contains text chunks and their embeddings. The screenshot shows the following columns:

| `document_name` | `text` | `embedding` |
|---|---|---|
| In this column is stored metadata (and usually this column has the name `metadata`). | In this column are stored the text chunks. | In this column we can find all the embeddings (vectors) of the text chunks. |

Example records in the screenshot are from `embeddings/microwave_manual.txt`, with each chunk associated with a numeric embedding vector.

## RAG Pipeline

**Estimated time:** 3 minutes

> User Input → Retrieval [Embed → Vector Search] → Augmentation → Generation → Response

The pipeline diagram shows the user request being embedded, searched against a vector database (for example, FAISS or PGVector), and combined with retrieved context before it is sent to an LLM such as GPT-4o.

| User Input → | Embed → | Vector Search → | Augmentation → | Generation → | Response |
|---|---|---|---|---|---|
| Original user input | Convert user input into embeddings | Search the *top-k* most relevant text chunks by comparing the embedding from the user input with the embeddings that represent chunks. Algorithms for vector search are provided below. | Concatenate retrieved context after the retrieval step with the original user input. | Provide the LLM with the augmented prompt for response generation. | Response from LLM |

## Search Algorithms in RAG

**Estimated time:** 3 minutes

### 1. Euclidean Distance (L2 Distance)

Euclidean distance measures the straight-line (geometric) distance between two points in vector space.

\[
d(\mathbf{p}, \mathbf{q}) = \sqrt{\sum_{i=1}^{n}(q_i - p_i)^2}
\]

- The smaller the distance, the more similar the vectors.
- In Postgres, use the `<->` operator for similarity search with Euclidean distance.

### 2. Cosine Similarity

\[
\cos(\theta) =
\frac{\mathbf{A} \cdot \mathbf{B}}{\lVert\mathbf{A}\rVert\lVert\mathbf{B}\rVert}
=
\frac{\sum_{i=1}^{n} A_i B_i}
{\sqrt{\sum_{i=1}^{n} A_i^2}\sqrt{\sum_{i=1}^{n} B_i^2}}
\]

- Measures the cosine of the angle between two vectors.
- It ranges from `-1` (opposite), `0` (no similarity), to `1` (similar).
- In Postgres, use the `<=>` operator for similarity search with cosine similarity.

> **Note:** You rarely need to understand all these algorithms in detail. The two mentioned above are included because you will use them in the practice tasks. Other popular algorithms include Manhattan Distance (L1), Minkowski Distance, Dot Product, and Jaccard Similarity, among others.

## Tuning RAG Performance

**Estimated time:** 4 minutes

Many people see vector search in Vector DBs as mysterious, but let's examine how PgVector (a PostgreSQL extension) actually works. In reality, there's no magic involved. It's simply a `SELECT` query that compares vectors using the algorithms described above.

The example uses a `microwave_data` table in an SQL DB (PgVector).

**Query sample:**

```sql
SELECT text, embedding <-> '[0.23, -0.45, 0.67, ..., 0.12]'::vector AS distance
FROM vectors_table
WHERE embedding <-> '[0.23, -0.45, 0.67, ..., 0.12]'::vector <= {score}
ORDER BY distance
LIMIT {top_k};
```

### Key Parameters

#### `top_k`: Number of retrieved documents

- **Low values (1–3):** Focused, specific context.
- **High values (5–10):** Broader context, higher computational cost.
- **Optimal range:** Usually 3–5 for most applications.

#### `score`: Quality filter (for this particular SQL query)

- **0.8–0.9:** Include more documents; some may be less relevant.
- **0.4–0.7:** Balanced relevance.
- **0.1–0.3:** Only highly relevant documents.

#### `score_threshold`: Quality filter for search results

Commonly used in code and standard across many libraries.

- **Low threshold (0.1–0.3):** Include more documents; some may be less relevant.
- **Medium threshold (0.4–0.7):** Balanced relevance.
- **High threshold (0.8–0.9):** Only highly relevant documents.

> **Note:** While you'll likely never write vector search queries manually, we're demonstrating this to show there's no magic—it's just a simple SQL query.

## Summary

**Estimated time:** 2 minutes

### Key Takeaways

- **RAG is Not Magic:** It's standard technology: SQL queries with similarity operators, REST APIs, and proven information-retrieval techniques combined with LLMs.
- **Solves Knowledge Gaps:** Enables LLMs to access current, domain-specific information beyond training data instead of hallucinating outdated responses.
- **Simple Implementation:** Standard ETL pipeline: chunk text, generate embeddings via APIs, store in vector databases, retrieve using similarity search.
- **Basic Parameter Tuning:** Performance optimization through adjusting `top_k`, similarity thresholds, and chunking strategies—no complex algorithms required.

### Useful Links

- Watch the video: *Transformers with 3Blue1Brown* and *What are Word Embeddings?*
- *Embeddings, explanation from Google*
- *Dimensionality of Word Embeddings*
- *Transformers with interactions*
- Watch the video: *Deep Dive into LLMs with Andrej Karpathy*
