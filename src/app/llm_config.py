"""LLM configuration via environment variables (OpenAI-compatible APIs)."""

import os

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_API_KEY = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
LLM_API_BASE = os.getenv("LLM_API_BASE")  # e.g. http://localhost:11434/v1 for Ollama
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

_llm_kwargs = {"model": LLM_MODEL, "temperature": 0}
if LLM_API_KEY:
    _llm_kwargs["api_key"] = LLM_API_KEY
if LLM_API_BASE:
    _llm_kwargs["base_url"] = LLM_API_BASE

model = ChatOpenAI(**_llm_kwargs)

_embed_kwargs = {"model": EMBEDDING_MODEL}
if LLM_API_KEY:
    _embed_kwargs["api_key"] = LLM_API_KEY
if LLM_API_BASE:
    _embed_kwargs["base_url"] = LLM_API_BASE

embeddings = OpenAIEmbeddings(**_embed_kwargs)
