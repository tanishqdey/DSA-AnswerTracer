
# DSA-AnswerTracer

A Retrieval-Augmented Generation (RAG) assistant for learning Java, Data Structures, and Algorithms from Apna College's DSA video lectures. Ask a question, retrieve the most relevant transcript segments, and get a concise explanation with a video reference and approximate timestamp range.

## Overview

DSA-AnswerTracer uses lecture transcripts as its knowledge base. Instead of fine-tuning an LLM, it retrieves relevant pieces of lecture content and supplies them as context to a locally running language model.

The project is based on the Apna College Java and DSA YouTube lecture collection (2020). Its goal is to help learners find explanations inside long lectures without manually searching through entire videos.

## How It Works

The system has two main stages: knowledge-base preparation and question answering.

### 1. Knowledge-Base Preparation

The preparation workflow used for this project is:

1. **Video-to-audio conversion:** Extract audio from the source lecture videos.
2. **Audio segmentation:** Split the extracted audio into fixed 60-second audio chunks.
3. **Transcription:** Use OpenAI Whisper to transcribe each audio chunk.
4. **Text chunk creation:** Create text chunks from the transcriptions while retaining the associated video information, chunk number, and local timestamps.
5. **Embedding generation:** Generate an embedding for each text chunk using Ollama's `nomic-embed-text` model.
6. **Persistence:** Store the processed text, metadata, and embeddings in local files. Joblib is used for serialized data, while the embedding outputs are organized by lecture.

The audio chunks are fixed at 60 seconds, but the text chunks produced from their transcripts can have variable lengths.

### 2. Question Answering

When a learner submits a question:

1. The question is embedded using the same `nomic-embed-text` model.
2. Cosine similarity is calculated between the question embedding and the stored transcript embeddings.
3. The most relevant five text chunks are selected.
4. The question and retrieved context are sent to the locally running `llama3:8b` model through Ollama.
5. The model generates an answer grounded in the retrieved lecture content and includes a relevant video reference.

The generated response is organized around:

- A clear and direct answer
- Where to find the explanation in the video
- What the learner can expect to understand there
- A more detailed explanation

The retrieved transcript context is intended to be the primary source for the answer. The LLM is instructed not to invent lecture details that are not supported by the retrieved content.

## Timestamp Handling

Each audio chunk represents 60 seconds of the original lecture. Transcript timestamps are local to their respective audio chunks.

The original video timestamp is reconstructed using:

```python
total_seconds = (chunk_number * 60) + local_timestamp
```

The chunk numbering starts at zero. The resulting time is converted into a video timestamp (MM:SS).

The current implementation uses the earliest start time and latest end time among the retrieved chunks to form a reference range. This is an approximate navigation aid, not a frame-accurate timestamp. If retrieved chunks belong to different videos, their time ranges should be treated separately.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.10 |
| Speech-to-text | OpenAI Whisper |
| Embedding model | Ollama `nomic-embed-text` |
| Language model | Ollama `llama3:8b` |
| Similarity metric | Cosine similarity |
| Data processing | Pandas |
| Serialization | Joblib |
| HTTP communication | Requests |
| Local model runtime | Ollama |

## Project Structure

The following is a simplified view of the local project layout based on the current directory structure. Generated data and source media are not necessarily included in the GitHub repository.

```text
DSA-AnswerTracer/
│
├── audios/                         # Extracted audio files
│
├── bin/                            # Local preprocessing scripts (not included in this repository)
│   ├── video_to_audio.py
│   ├── make_audio_chunks.py
│   ├── create_text_chunks.py
│   ├── merge_chunks.py
│   └── create_embeddings.py
│
├── chunks/                         # 60-second audio chunks, grouped by lecture
│
├── embeddings/                     # Generated embedding outputs, grouped by lecture
│
├── new_text_chunks/                # Processed transcript text chunks
│
├── outputs/                        # Serialized data and intermediate outputs
│   ├── chunks_with_embeddings.joblib
│   ├── context.joblib
│   ├── question.joblib
│   └── DSML_data.xlsx
│
├── videos (Java & DSA)/            # Source lecture videos
│
├── finding_similarities.py         # Embedding similarity search and retrieval
├── response_from_llm.py            # LLM response generation
├── store_to_pandas.py              # Data processing and storage
│
├── .gitignore
└── README.md
```

**Important notes about the repository structure:**

- The `bin/` directory is part of the local development workflow, but its preprocessing scripts are not included in this GitHub repository. You will need to implement or provide equivalent preprocessing scripts to reproduce the knowledge-base preparation stage.
- The `dsml_env/` directory shown in the local machine's directory listing is a Python virtual environment. It is intentionally omitted from the project structure and should not be committed to Git.
- The `audios/`, `chunks/`, `embeddings/`, `new_text_chunks/`, `outputs/`, and `videos (Java & DSA)/` directories contain source media or generated artifacts. The processed knowledge base and media files are not distributed with this repository; you must generate or provide your own data.
- The tree above describes the local project layout, not a guarantee that every listed directory or generated file is present in the public repository.

## Requirements

Before attempting to run the project, make sure you have:

- Python 3.10
- [Ollama](https://ollama.com/) installed and running locally
- The required Python packages used by the scripts (including Pandas, Requests, and Joblib)
- The Whisper package and its runtime dependencies for transcription
- The source lecture audio/video files and a generated transcript/embedding knowledge base

Install the Ollama models used by the project:

```bash
ollama pull nomic-embed-text
ollama pull llama3:8b
```

The project communicates with Ollama locally. The generation workflow uses the Ollama API at `http://localhost:11434/api/generate`.

## Reproducing the Workflow

The preprocessing scripts are not included in this repository, and the exact execution order has not been packaged into a single automated entry point. The following is a conceptual workflow to guide a reproduction; it is not a tested one-command setup:

1. Obtain the source lecture videos and place them in your source-media directory.
2. Extract audio from the videos.
3. Split the audio into 60-second chunks.
4. Transcribe the audio chunks with Whisper.
5. Build transcript text chunks and retain their video/chunk/timestamp metadata.
6. Generate embeddings with `nomic-embed-text`.
7. Save the processed transcript data and embeddings in the file formats expected by the retrieval code.
8. Run the similarity-search and LLM-response components after configuring their expected input paths and data structures.

The root-level Python files are separate components; this repository does not currently provide a master script that runs the entire preparation and query pipeline automatically. Inspect the scripts and adjust local file paths and data formats to match your generated knowledge base before running them.

## Current Limitations

- The preprocessing scripts in `bin/` are not included in the GitHub repository.
- The generated transcript chunks, embeddings, and source media are not bundled with the repository.
- A knowledge base must be generated before meaningful retrieval can take place.
- Timestamp ranges are approximate and depend on the retrieved chunk metadata.
- The system relies on the locally installed Ollama models and available machine resources.
- The project is a learning/portfolio implementation; the full workflow has not yet been packaged as a reproducible, automated setup.

## Future Improvements

Potential improvements include:

- Add a single orchestration script for the complete preprocessing pipeline.
- Provide a dependency file and a reproducible setup guide.
- Group retrieved timestamp references by video instead of combining ranges from different lectures.
- Improve retrieval with metadata filtering and more advanced ranking.
- Add a user interface for submitting questions and viewing lecture references.

## Acknowledgements

The lecture content used as the source material is from Apna College's Java and DSA YouTube videos. This project is an independent learning project and is not affiliated with or endorsed by Apna College.

## License

Add a license before redistributing this project. Also make sure that any source videos, audio, transcripts, or other third-party content are used and shared in accordance with their respective terms and permissions.
