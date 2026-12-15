# LLR_definition.py
# Definizione della funzione per calcolare LLR usando la definizione completa (log-sum-exp) per il caso di fading con interferenza
import numpy as np

def logsumexp(a, b):
    m = np.maximum(a, b)
    return m + np.log(np.exp(a - m) + np.exp(b - m))
    #return m + np.log(1 + np.exp(np.abs(-(a - b))))


def llr_from_definition(y, a1, a2, sigma2):
    """
    Calcola LLR per x1 in:
        y = a1*x1 + a2*x2 + n

    Parametri:
        y       : valore ricevuto (float)
        a1, a2  : coefficienti di canale
        sigma2  : varianza del rumore

    Ritorna:
        LLR(y)
    """

    # termini esponenziali (log-domain)
    A = - (y - a1 - a2)**2 / (2 * sigma2)
    B = - (y - a1 + a2)**2 / (2 * sigma2)
    C = - (y + a1 - a2)**2 / (2 * sigma2)
    D = - (y + a1 + a2)**2 / (2 * sigma2)

    # log-sum-exp
    num = logsumexp(A, B)
    den = logsumexp(C, D)

    return num - den