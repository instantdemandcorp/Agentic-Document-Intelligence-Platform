# app/search/faiss_store.py
import os, faiss, json, numpy as np
from typing import List, Tuple

class FaissStore:
    def __init__(self, d: int, path: str):
        self.d = d
        self.path = path
        self.index = faiss.IndexFlatL2(d)

    def add(self, embeddings: np.ndarray):
        assert embeddings.dtype == np.float32 and embeddings.shape[15] == self.d
        self.index.add(embeddings)

    def search(self, query_emb: np.ndarray, k: int = 5) -> Tuple[np.ndarray, np.ndarray]:
        D, I = self.index.search(query_emb.astype('float32'), k)
        return D, I

    def save(self):
        faiss.write_index(self.index, self.path)

    def load(self):
        if os.path.exists(self.path):
            self.index = faiss.read_index(self.path)
