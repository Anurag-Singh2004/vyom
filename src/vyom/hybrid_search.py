"""Loads both searches once and offers BM25, dense and hybrid search."""

from vyom import bm25_search, dense_search
from vyom.embedder import load_model
from vyom.fusion import fuse_rankings

# Each search hands this many chunks to the fusion step
CANDIDATES_PER_SEARCH = 20


class SearchEngine:
    """Keeps the chunks, the BM25 index, the embeddings and the model in memory.

    Loading them takes a few seconds, so we do it once and then search many times.
    """

    def __init__(self):
        """Load everything the three searches need."""
        self.chunks = bm25_search.load_chunks()
        self.bm25_index = bm25_search.build_index(self.chunks)
        self.embeddings = dense_search.load_embeddings(self.chunks)
        self.model = load_model()

    def search_bm25(self, question, top_count):
        """Return the top_count chunks from the keyword search."""
        return bm25_search.search(self.bm25_index, self.chunks, question, top_count)

    def search_dense(self, question, top_count):
        """Return the top_count chunks from the meaning search."""
        return dense_search.search(self.model, self.embeddings, self.chunks, question, top_count)

    def search_hybrid(self, question, top_count):
        """Run both searches, fuse their lists with RRF, and return the best chunks."""
        bm25_results = self.search_bm25(question, CANDIDATES_PER_SEARCH)
        dense_results = self.search_dense(question, CANDIDATES_PER_SEARCH)
        return fuse_rankings([bm25_results, dense_results], top_count)