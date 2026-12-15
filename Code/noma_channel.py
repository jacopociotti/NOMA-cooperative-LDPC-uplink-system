# noma_channel.py
# Implementazione del canale NOMA cooperativo con fading Nakagami-m (m=1.0 → Rayleigh)

import numpy as np
from scipy.stats import nakagami

# Genera coefficienti di fading Nakagami-m
def generate_nakagami_fading(m, Omega, size):
    return nakagami.rvs(m, scale=np.sqrt(Omega), size=size)

# Simula il canale NOMA (BS2 riceve U1 senza interferenza da U2, con SNR superiore di 3 dB rispetto a BS1)
def noma_cooperative_channel(x1, x2, beta, P, sigma2_bs1):
    """
    Parameters
    ----------      
    x1 : array_like
        Simbolo trasmesso da U1 (dopo modulazione).
    x2 : array_like
        Simbolo trasmesso da U2 (dopo modulazione).
    beta : float
        Frazione di potenza allocata a U2 (debole). 
    P : float
        Potenza totale.
    sigma2_bs1 : float
        Varianza del rumore alla BS1 (Target BS).

    Returns
    ------- 
    y1 : array_like
        Segnale ricevuto alla BS1 (Target BS).
    y2 : array_like
        Segnale ricevuto alla BS2 (Cooperating BS).     
    h11, h12, h21, h22 : array_like
        Coefficienti di fading per i link U1-BS1, U1-BS2, U2-BS1, U2-BS2.
    sigma2_bs2 : float      
        Varianza del rumore alla BS2 (Cooperating BS).
    """

    N_len = len(x1)
    
    # Generazione dei 4 coefficienti di fading (Rayleigh m=1.0)
    h11 = generate_nakagami_fading(m=1.0, Omega=1.0, size=N_len)
    h12 = generate_nakagami_fading(m=1.0, Omega=1.0, size=N_len)
    h21 = generate_nakagami_fading(m=1.0, Omega=1.0, size=N_len)
    h22 = 0; # Non serve h22 perché BS2 non riceve U2 
    
    # Allocazione di potenza per U1 (dominante) e U2 (debole)
    amp1 = np.sqrt((1 - beta) * P)
    amp2 = np.sqrt(beta * P)
    
    # Ricezione alla Target Base Station (BS1)
    sigma_bs1 = np.sqrt(sigma2_bs1)
    noise1 = sigma_bs1 * np.random.randn(N_len)
    y1 = amp1 * h11 * x1 + amp2 * h21 * x2 + noise1
    
    # Ricezione alla Cooperating Base Station (BS2)
    sigma2_bs2 = sigma2_bs1 / (10 ** (3.0 / 10.0))
    sigma_bs2 = np.sqrt(sigma2_bs2)
    noise2 = sigma_bs2 * np.random.randn(N_len)
    y2 = amp1 * h12 * x1 + noise2   # BS2 riceve U1 senza l'interferenza di U2
    
    return y1, y2, h11, h12, h21, h22, sigma2_bs2
