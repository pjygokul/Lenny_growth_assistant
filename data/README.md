# data/

Generated at ingest time — not checked into git (see .gitignore):

- `lennys-podcast-transcripts/` — shallow clone of the transcripts repo
- `chunks.json` — chunked transcript text + source file
- `tfidf_index.pkl` — fitted TF-IDF vectorizer + document-term matrix

Build these by running, from `backend/`:

```
python -m app.rag.ingest
```
