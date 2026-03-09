import tenseal as ts
import numpy as np
import base64

class HEManager:
    def __init__(self):
        # Setup TenSEAL context
        self.context = ts.context(
            ts.SCHEME_TYPE.CKKS,
            poly_modulus_degree=8192,
            coeff_mod_bit_sizes=[60, 40, 40, 60]
        )
        self.context.generate_galois_keys()
        self.context.global_scale = 2**40
        
    def encrypt_vector(self, vector: np.ndarray) -> str:
        """Encrypts a numpy array to a TenSEAL CKKS vector, serialized and base64 encoded."""
        # Normalize vector for cosine similarity
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
            
        enc_vec = ts.ckks_vector(self.context, vector.tolist())
        return base64.b64encode(enc_vec.serialize()).decode('utf-8')
        
    def decrypt_vector(self, enc_vec_b64: str) -> np.ndarray:
        enc_vec_bytes = base64.b64decode(enc_vec_b64)
        enc_vec = ts.ckks_vector_from(self.context, enc_vec_bytes)
        return np.array(enc_vec.decrypt())
        
    def compute_encrypted_cosine_similarity(self, enc_vec_b64_1: str, enc_vec_b64_2: str) -> float:
        """Computes dot product of two normalized CKKS vectors (equivalent to cosine similarity)."""
        enc_vec1_bytes = base64.b64decode(enc_vec_b64_1)
        enc_vec2_bytes = base64.b64decode(enc_vec_b64_2)
        
        enc_vec1 = ts.ckks_vector_from(self.context, enc_vec1_bytes)
        enc_vec2 = ts.ckks_vector_from(self.context, enc_vec2_bytes)
        
        # Dot product
        result_enc = enc_vec1.dot(enc_vec2)
        # We decrypt the result for the threshold check, 
        # normally in a fully secure P2P environment, the thresholding would also be oblivious.
        return result_enc.decrypt()[0]

he_manager = HEManager()
