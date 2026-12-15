# main_rayleigh_plot.py
# Ciclo main per simulare e plottare le curve BER su canale fading Rayleigh

import numpy as np
import scipy.io
import matplotlib.pyplot as plt
from ldpc_encoder import ldpc_encode
from noma_channel import noma_cooperative_channel
from LLR_definition import llr_from_definition
from spa_decoder2 import spa_decoder
from spa_minsum_opt import spa_decoder_minsum

# PARAMETRI DI SIMULAZIONE
N = 128
K = 64
P = 1.0
rate = K / N
beta = 0.5           # Allocazione di potenza
max_iter = 10        # Iterazioni SPA

# Parametri per la curva BER
EBN0_RANGE = np.arange(0, 11, 1) 
MAX_PACKETS = 1000 
MIN_ERRORS = 100      

# FUNZIONI DI SUPPORTO
def bpsk_mod(bits):
    return 1 - 2 * bits 

def sigma2_from_ebn0_db(ebn0_db, rate, power=P):
    ebn0 = 10 ** (ebn0_db / 10)
    return power / (2 * rate * ebn0)                # mettere 1 se si condidera sigma^2 = N0

def llr_from_fading(y, h, amplitude, sigma2):
    return (2 * h * amplitude * y) / sigma2


# SETUP INIZIALE
H_data = scipy.io.loadmat('H_128_64_PRC_LDPCcode.mat')
H = H_data['H']
G_data = scipy.io.loadmat('G_left_128_64_PRC_LDPCcode.mat')
G = G_data['G']

amp1 = np.sqrt((1 - beta) * P)
amp2 = np.sqrt(beta * P)

ber_u1_list = []
ber_u2_list = []

print(f"{'Eb/N0 (dB)':>10} | {'BER U1':>10} | {'Err U1':>8} | {'BER U2':>10} | {'Err U2':>8} | {'Bit Tot'}")
print("-" * 75)


# CICLO SUI VALORI DI Eb/N0
for ebn0_db in EBN0_RANGE:
    
    sigma2_bs1 = sigma2_from_ebn0_db(ebn0_db, rate, P)
    
    total_bits = 0
    total_errors_u1 = 0
    total_errors_u2 = 0
    
    for packet in range(MAX_PACKETS):
        # Generazione e codifica
        b1 = np.random.randint(0, 2, K)
        b2 = np.random.randint(0, 2, K)
        c1 = ldpc_encode(G, b1)
        c2 = ldpc_encode(G, b2)
        x1 = bpsk_mod(c1)
        x2 = bpsk_mod(c2)

        # Canale
        y1, y2, h11, h12, h21, h22, sigma2_bs2 = noma_cooperative_channel(x1, x2, beta, P, sigma2_bs1)

        a1 = amp1 * h11
        a2 = amp2 * h21

        # RICEVITORE 1° STADIO (U1)
        # var_eq_U1 = sigma2_bs1 + (amp2 * h21)**2 
        # llr1_bs1 = llr_from_fading(y1, h11, amp1, var_eq_U1)

        # LLR y1 logsumexp
        llr1_bs1 = llr_from_definition(y1, a1, a2, sigma2_bs1)
        
        # LLR y2
        llr1_bs2 = llr_from_fading(y2, h12, amp1, sigma2_bs2)


        # decoded_c1_bs1_spa = spa_decoder(llr1_bs1, H, max_iter=max_iter)
        # decoded_c1_bs2_spa = spa_decoder(llr1_bs2, H, max_iter=max_iter)

        decoded_c1_bs1_minsum = spa_decoder_minsum(llr1_bs1, H, max_iter=max_iter)
        decoded_c1_bs2_minsum = spa_decoder_minsum(llr1_bs2, H, max_iter=max_iter)

        syndrome_bs1 = np.sum((H @ decoded_c1_bs1_minsum) % 2)
        syndrome_bs2 = np.sum((H @ decoded_c1_bs2_minsum) % 2)
        f11 = 0 if syndrome_bs1 == 0 else 1
        f21 = 0 if syndrome_bs2 == 0 else 1

        # LOGICA COOPERATIVA
        if f11 == 0:
            c1_hat = decoded_c1_bs1_minsum
        elif f11 == 1 and f21 == 0:
            c1_hat = decoded_c1_bs2_minsum
        else:
            c1_hat = decoded_c1_bs1_minsum

        # RICEVITORE 2° STADIO (SIC e U2)
        x21_hat = bpsk_mod(c1_hat)
        y2_prime = y1 - (amp1 * h11 * x21_hat)

        llr2_bs1 = llr_from_fading(y2_prime, h21, amp2, sigma2_bs1)
        decoded_c2_bs1 = spa_decoder_minsum(llr2_bs1, H, max_iter=max_iter)
        
        # Statistiche
        total_errors_u1 += np.sum(b1 != c1_hat[:K])
        total_errors_u2 += np.sum(b2 != decoded_c2_bs1[:K])
        total_bits += K
        
        # Early Stopping
        if total_errors_u1 >= MIN_ERRORS and total_errors_u2 >= MIN_ERRORS:
            break
            
    # Calcolo BER per il punto attuale
    ber_u1 = total_errors_u1 / total_bits
    ber_u2 = total_errors_u2 / total_bits
    
    ber_u1_list.append(ber_u1)
    ber_u2_list.append(ber_u2)
    
    print(f"{ebn0_db:10.1f} | {ber_u1:10.2e} | {total_errors_u1:8} | {ber_u2:10.2e} | {total_errors_u2:8} | {total_bits}")


# GRAFICI
ber_u1_arr = np.array(ber_u1_list)
ber_u2_arr = np.array(ber_u2_list)

# Maschere per evitare di plottare i punti con 0 errori (problema del logaritmo)
mask_u1 = ber_u1_arr > 0
mask_u2 = ber_u2_arr > 0

plt.figure(figsize=(8, 6))

# Plot Utente 1 e Utente 2
plt.semilogy(EBN0_RANGE[mask_u1], ber_u1_arr[mask_u1], 'r-o', linewidth=2, label='Utente 1 (Dominante) - LDPC Coop')
plt.semilogy(EBN0_RANGE[mask_u2], ber_u2_arr[mask_u2], 'b-s', linewidth=2, label='Utente 2 (Debole) - LDPC Coop')

plt.grid(True, which='both', linestyle='--', linewidth=0.5)
plt.xlabel('Eb/N0 (dB) non codificato')
plt.ylabel('Bit Error Rate (BER)')
plt.title('Prestazioni NOMA Cooperativo su Canale Fading Rayleigh')
plt.legend()
plt.tight_layout()

# Salva l'immagine
plt.savefig('BER_plot_MIN_SUM.png', dpi=150)
plt.show()


