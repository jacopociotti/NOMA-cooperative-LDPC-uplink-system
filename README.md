# 📡 Cooperative NOMA Uplink System with LDPC Coding

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-Scientific-013243.svg?logo=numpy&logoColor=white)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/SciPy-Signal_Processing-8CAAE6.svg?logo=scipy&logoColor=white)](https://scipy.org/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-11557c.svg)](https://matplotlib.org/)

Simulazione e analisi delle prestazioni di un sistema di comunicazione **Uplink NOMA (Non-Orthogonal Multiple Access) Cooperativo** a due utenti assistito da codici **LDPC (Low-Density Parity-Check)**.

---

## 🎯 Panoramica del Progetto

Il progetto implementa un sistema di accesso multiplo non ortogonale in uplink operante su canali a banda stretta (AWGN e fading piatto di Rayleigh), in cui due utenti trasmettono simultaneamente sulla stessa risorsa tempo-frequenza verso due stazioni base spazialmente separate.

Per contrastare l'interferenza reciproca e il degrado dovuto al fading, l'architettura sfrutta:
* **Codifica PRC-LDPC $(128, 64)$** con rate $R = 1/2$ e modulazione **BPSK**, che offre un'elevata capacità di correzione degli errori e funge da indicatore naturale di affidabilità tramite il controllo della sindrome ($H\hat{c}^T = 0$).
* **Ricezione Cooperativa con SIC (Successive Interference Cancellation):** le stazioni base monitorano la convergenza del proprio decoder e attivano lo scambio cooperativo delle stime solo quando viene rilevato un errore di decodifica.
* **Confronto tra strategie di calcolo degli LLR:** valutazione delle curve di **Bit Error Rate (BER)** in tre differenti scenari (solo rumore termico, utente debole trattato come interferente gaussiano e calcolo esatto tramite *Log-Sum-Exp*).
* **Algoritmi di decodifica iterativa:** implementazioni basate su **Sum-Product Algorithm (SPA)** (anche con quantizzazione a 8 bit) e **Scaled Min-Sum**.

---

## 🏗️ Modello di Sistema

<p align="center">
  <img src="images/modello.png" alt="Modello del Sistema NOMA Cooperativo" width="650"/>
</p>

Il sistema prevede due utenti — **Utente 1 ($U_1$, dominante)** e **Utente 2 ($U_2$, debole)** — che comunicano in uplink con due stazioni base: una stazione base target (**$\text{BS}_1$**) e una stazione base cooperante (**$\text{BS}_2$**), quest'ultima caratterizzata da un rapporto segnale-rumore medio superiore di **$3\text{ dB}$** e priva dell'interferenza di $U_2$ ($h_{22} = 0$).

### Funzionamento della Ricezione Cooperativa e SIC
1. **Codifica e Trasmissione:** Ciascun utente codifica un blocco di $k = 64$ bit informativi $\mathbf{b}_i$ in una codeword $\mathbf{c}_i$ di lunghezza $n = 128$ bit, modulandola in simboli BPSK $x_i(l) \in \{-1, +1\}$. I segnali si sovrappongono nel dominio della potenza con fattore di allocazione $\beta \in [0, 1]$:
   $$y_j(l) = \sqrt{(1-\beta)P}\, h_{1j}(l)x_1(l) + \sqrt{\beta P}\, h_{2j}(l)x_2(l) + n_j(l)$$
2. **Stadio 1 – Decodifica di $U_1$ e Controllo Sindrome:** Entrambe le stazioni base tentano la decodifica dell'utente dominante $U_1$, generando le stime locali $\hat{\mathbf{x}}_{11}$ (presso $\text{BS}_1$) e $\hat{\mathbf{x}}_{21}$ (presso $\text{BS}_2$) insieme ai rispettivi flag di convergenza binari $f_{11}, f_{21} \in \{0, 1\}$ ($0$ = sindrome nulla, $1$ = errore rilevato).
3. **Attivazione della Cooperazione:** Se $\text{BS}_1$ fallisce la decodifica ($f_{11} = 1$) mentre $\text{BS}_2$ converge correttamente ($f_{21} = 0$), $\text{BS}_2$ inoltra la propria stima $\hat{\mathbf{x}}_{21}$ a $\text{BS}_1$. In tutti gli altri casi, $\text{BS}_1$ prosegue utilizzando la propria stima locale $\hat{\mathbf{x}}_{11}$.
4. **Stadio 2 – Cancellazione dell'Interferenza (SIC) e Decodifica di $U_2$:** Presso $\text{BS}_1$, il contributo stimato dell'utente dominante viene sottratto dal segnale ricevuto per ottenere il segnale residuo $y'(l)$, da cui viene infine decodificato il messaggio dell'utente debole $U_2$.

---

## 📄 Documentazione

Per un approfondimento dettagliato sulle formulazioni matematiche degli LLR, sui parametri di simulazione e sull'analisi completa delle curve BER ottenute, è possibile consultare i documenti allegati:

* 📘 [**Relazione Tecnica (PDF)**](./Relazione_Ciotti_Jacopo.pdf) — Studio, implementazione Python e analisi sperimentale dei risultati.
* 📑 [**Paper di Riferimento (PDF)**](./NOMA_CODING_COOPERATION.pdf) — *A Cooperative LDPC-Aided Detection Scheme for Uplink NOMA Systems*.

---

## ✍️ Autore

* **Jacopo Ciotti**
