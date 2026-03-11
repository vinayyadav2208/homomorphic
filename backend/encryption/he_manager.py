import tenseal as ts
import numpy as np
import base64
import os

# Path to persist the TenSEAL context (with secret key) across server restarts
_CONTEXT_FILE = os.path.join(os.path.dirname(__file__), "he_context.bin")


class HEManager:
    def __init__(self):
        if os.path.exists(_CONTEXT_FILE):
            print(f"[HEManager] Loading existing TenSEAL context from {_CONTEXT_FILE}")
            with open(_CONTEXT_FILE, "rb") as f:
                self.context = ts.context_from(f.read())
        else:
            print(f"[HEManager] Creating new TenSEAL context → {_CONTEXT_FILE}")
            self.context = ts.context(
                ts.SCHEME_TYPE.CKKS,
                poly_modulus_degree=8192,
                coeff_mod_bit_sizes=[60, 40, 40, 60]
            )
            self.context.generate_galois_keys()
            self.context.global_scale = 2 ** 40
            with open(_CONTEXT_FILE, "wb") as f:
                f.write(self.context.serialize(save_secret_key=True))

    # ------------------------------------------------------------------ #
    #  Homomorphic Encryption (CKKS) — used for demonstration / storage   #
    # ------------------------------------------------------------------ #

    def encrypt_vector(self, vector: np.ndarray) -> str:
        """Encrypts a unit-normalized numpy vector → base64 CKKS ciphertext."""
        vec = self._normalize(vector)
        enc_vec = ts.ckks_vector(self.context, vec.tolist())
        return base64.b64encode(enc_vec.serialize()).decode("utf-8")

    def decrypt_vector(self, enc_b64: str) -> np.ndarray:
        """Decrypts a base64 CKKS ciphertext → numpy array."""
        enc_bytes = base64.b64decode(enc_b64)
        enc_vec = ts.ckks_vector_from(self.context, enc_bytes)
        return np.array(enc_vec.decrypt())

    # ------------------------------------------------------------------ #
    #  Plaintext fingerprint — used for reliable similarity comparison     #
    # ------------------------------------------------------------------ #

    def encode_plaintext(self, vector: np.ndarray) -> str:
        """Serializes a unit-normalized numpy vector → base64 string (plaintext)."""
        vec = self._normalize(vector)
        return base64.b64encode(vec.astype(np.float32).tobytes()).decode("utf-8")

    def decode_plaintext(self, b64: str) -> np.ndarray:
        """Deserializes a base64 plaintext fingerprint → numpy array."""
        return np.frombuffer(base64.b64decode(b64), dtype=np.float32)

    def plaintext_cosine_similarity(self, query_vec: np.ndarray, stored_b64: str) -> float:
        """
        Cosine similarity between a live query vector and a stored plaintext fingerprint.
        Both are unit-normalized so dot product == cosine similarity.
        Returns a float in [-1, 1]; identical videos will score ~1.0.
        """
        stored = self.decode_plaintext(stored_b64)
        min_len = min(len(query_vec), len(stored))
        return float(np.dot(query_vec[:min_len], stored[:min_len]))

    # ------------------------------------------------------------------ #
    #  Helpers                                                             #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _normalize(vector: np.ndarray) -> np.ndarray:
        norm = np.linalg.norm(vector)
        return vector / norm if norm > 0 else vector


he_manager = HEManager()
