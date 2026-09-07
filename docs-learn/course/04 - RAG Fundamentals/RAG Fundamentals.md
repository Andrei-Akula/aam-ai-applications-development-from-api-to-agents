# RAG Fundamentals

## About RAG

*Estimated time: 3 minutes*

**Retrieval-Augmented Generation (RAG)** is a technique that enhances Large Language Models (LLMs) by combining their generative capabilities with external knowledge retrieval. Instead of relying solely on information learned during the model training, RAG systems dynamically access and incorporate relevant data from external sources to generate more accurate, up-to-date, and contextually relevant responses.

### Why is RAG Important?

Traditional LLMs face several limitations that RAG addresses:

- **Knowledge Cutoff:** LLMs are trained on data up to a specific date and cannot access newer information.
- **Hallucinations:** Models may generate plausible but incorrect information.
- **Domain Limitations:** General models lack specialized knowledge for specific industries or organizations.
- **Static Knowledge:** Information becomes outdated quickly, but retraining models is expensive.

> **RAG solves these problems by acting as a "research assistant" that finds relevant, current information to inform the LLM's responses.**

## RAG Concept

*Estimated time: 7 minutes*

### Classic RAG Application

```text
User
  │ input
  ▼
Retrieval ◄── retrieved context ── Vector database (FAISS, PgVector)
  │ input                              ▲
  ▼                                    │ embeddings
Convert request to embeddings ◄── Embedding model
  │
  ├── input ───────────────────────────────────────────┐
  └── retrieved context ───────────────────────────────┤
                                                     ▼
                                              Augmentation
                                                     │
                                              Augmented prompt
                                                     │
                                                     ▼
                                                Generation ◄── LLM (for example, GPT-4o)
                                                     │
                                                  response
                                                     ▼
                                                    User
```

### The Three Components of RAG

#### 1. Retrieval (R)

**Purpose:** Find relevant information from external knowledge sources.

**How it works:**

- The system searches through databases, documents, or knowledge bases.
- Uses semantic search (understanding meaning, not just keywords) via vector embeddings.
- Compares the user's query with indexed information to find the most relevant matches.

**Key Technologies:**

- Vector databases (FAISS, ChromaDB, Pinecone, PgVector)
- Embedding models (`text-embedding-3-large`, sentence-transformers)
- Similarity search algorithms

#### 2. Augmentation (A)

**Purpose:** Combine user input with retrieved information.

**How it works:**

- Takes the original user query.
- Adds the relevant retrieved context.
- Creates an enhanced prompt: `Retrieved Context + Original Query`
- This enriched prompt provides the LLM with specific, relevant information.

**Example:**

| Original Query | Retrieved Context | Augmented Prompt |
| --- | --- | --- |
| “How do I troubleshoot microwave heating issues?” | `[Microwave manual excerpt about magnetron problems, safety procedures, ...]` | “Context: Microwave manual excerpt about magnetron problems, safety procedures, ...<br><br>User query: How do I troubleshoot microwave heating issues?” |

#### 3. Generation (G)

**Purpose:** Create the final response using both the query and retrieved context.

**How it works:**

- The LLM processes the augmented prompt.
- Generates a response that draws from both its training knowledge and the retrieved information.
- Can include citations and specific references to source materials.
- Provides more accurate, contextual, and verifiable answers.

### Real-World Analogy: The Laundry Example

Imagine you ask someone to “wash all the red clothes.” Here's how RAG works:

1. **Retrieval:** Physically searches through your laundry basket to find all red items.
2. **Augmentation:** Combines your original request (“wash red clothes”) with the actual red items found.
3. **Generation:** Responds with specific details about what was found and washed.

Think of RAG like having a conversation with an expert who:

1. Listens to your question.
2. Quickly searches through a vast library of relevant documents.
3. Uses the most relevant information found to give you a well-informed answer.
4. Can cite their sources.

## Technical Implementation

*Estimated time: 3 minutes*

A typical RAG system consists of:

```text
User → Retrieval → Augmentation → Generation → User
          ↕             ↕
   Embedding Model      LLM
          ↕
   Vector Database
```

### Key Components

#### 1. Vector Database

Stores document embeddings for fast similarity search (more detailed in the next section).

**Popular Options:**

- **FAISS** (Facebook AI Similarity Search): Fast, local, open-source.
- **ChromaDB:** Developer-friendly, good for prototypes.
- **Pinecone:** Managed cloud service, highly scalable.
- **PgVector:** PostgreSQL extension for vectors.

#### 2. Embedding Models

Convert text into numerical vectors that capture semantic meaning (more detailed in the next section).

**Current Leading Models:**

- **OpenAI:** `text-embedding-3-large`, `text-embedding-3-small`
- **Sentence Transformers:** `all-MiniLM-L6-v2` (lightweight)

## Context Preparation

*Estimated time: 3 minutes*

### Document Processing Pipeline

```text
Documents → Cleaning → Chunking → Embedding → Vector Storage
```

#### Step 1: Document Ingestion

- Load documents (PDFs, text files, web pages, databases).
- Extract and clean text content.

#### Step 2: Text Chunking

Break large documents into manageable chunks.

**Common Strategies:**

- **Recursive Character Text Splitter:** Splits by paragraphs, sentences, then characters.
- **Semantic Splitters:** Split based on meaning and context.
- **Fixed-size Chunking:** Simple character- or token-based splitting.

**Example chunking strategy:**

```python
RecursiveCharacterTextSplitter(
    chunk_size=300,      # Characters per chunk
    chunk_overlap=50,    # Overlap between chunks
    separators=["\n\n", "\n", "."]  # Split hierarchy
)
```

#### Step 3: Embedding Generation *(will be covered in the next section)*

- Convert text chunks into vector representations.
- Store embeddings in a vector database with metadata.
- Index for fast retrieval.

## Benefits of RAG

*Estimated time: 3 minutes*

RAG provides significant advantages over traditional LLM approaches:

### 1. Provides Most Relevant Context

- Retrieves only information directly related to the user's query (input).
- Avoids information overload by filtering for relevance.

### 2. Reduces Hallucinations

- Grounds responses in actual retrieved documents.
- Provides verifiable sources for claims.
- Reduces the model's tendency to “make up” information.

### 3. Enables Up-to-Date Knowledge

- Can incorporate information published after the model's training cutoff.
- Knowledge base can be updated without retraining the entire model.

### 4. Enables Domain Specialization

- Organizations can use their proprietary documents and data.
- Creates domain experts without expensive fine-tuning.
- Maintains competitive advantages through private knowledge.

### 5. Reduces Context Window Usage

- Only includes relevant information rather than entire documents.
- More efficient use of the model's context limitations.

### 6. Reduces Costs (Usually)

- Avoids expensive retraining for new information.
- More efficient than fine-tuning for many use cases.
- Can reduce inference costs by providing focused context (instead of the full document).

> **Note:** Costs can vary depending on the frequency of retrieval operations and the size of the knowledge base.

## Summary

*Estimated time: 2 minutes*

# Key Takeaways

1. **RAG is Simple at its Core:** Despite the technical complexity, RAG follows a straightforward pattern: retrieve relevant information, combine it with the user's query, and generate a response.
2. **No Magic Involved:** RAG systems use standard REST APIs and well-established machine learning techniques. The “magic” is in the careful orchestration of these components.
3. **Quality Depends on Your Data:** The best RAG system is only as good as the knowledge base it searches. Invest time in preparing, cleaning, and organizing your documents.
