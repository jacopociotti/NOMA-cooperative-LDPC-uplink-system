# ldpc_encoder.py
# Implementazione dell'encoder LDPC utilizzando la matrice generatrice G

import scipy.io
import numpy as np


def ldpc_encode(G,b):
    """LDPC encoder using generator matrix G.

    Parameters
    ----------
    G : array_like
        Generator matrix (K x N).
    b : array_like
        Input bits (length K).

    Returns
    -------
    codeword : array_like
        Encoded codeword (length N).
    """
    return (G.T @ b) % 2