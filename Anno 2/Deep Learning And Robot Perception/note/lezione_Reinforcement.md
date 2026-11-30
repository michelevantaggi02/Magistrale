# lezione\_Reinforcement

cap 1.2: indica quanto buono è uno stato secondo la nostra funzione.

la value function indica il ritorno atteso da uno stato secondo una data policy.

//// immagine esempio: griglia 4x4, voglio calcolare il return dello stato s_1 che è rappresentato dalla cella in basso a sinistra. mi muovo con una freccia di 1 in alto, poi 1 a detra, poi 2 in alto fino al goal state. in un altra occasione mi muovo prima a destra poi in alto poi 2 volte a destra e 2 volte in alto (non c'è scritto goal state). ci sono dei -1 in ogni cella esplorata ma non ho capito perché.

La policy era però di andare sempre in alto, ma dato che è stocastica ho dei comportamenti inattesi??

La value function di uno stato è il valore atteso su tutti i possibili sample di traiettorie che posso ottenere dalla funzione di transizione.

cambio la policy per rendere la value function la più alta possibile per ogni stato del mio problema.

la mega probabilità modella la probabilità della serie di passi che servono per raggiungere il risultato a partire dallo stato s.
ovvero la probabilità che tutti quegli stati, azioni e reward hanno a partire dallo stato iniziale s.

applicando la regola di markov e la regola della catena abbiamo che $\sum_{traj} g_t$ (secondo step della mega formula non ho voglia di scrivere) ho scomposto il value in bohhhhh.

al quarto step cambio il modo con cui esprimo g_t in (r_{t+1} + \gamma g_{t+1}) lasciando il resto invariato.

da s_t mi posso muovere in s_{t+1} = s_1 oppure s_2 oppure s_3, e questo è stocastico dipende dalla state transition probability.

lo step 5 è conveniente perché posso tirare fuori la somma di r_{t+1} e anche le altre probabilità che non dipendono da s_{t+1} (quindi le probabilità che non dipendono dalla prossima traiettoria????)

////fai attenzione agli step ricontrolla per bene le formule, sto perdendo il conto delle righe e tutto il resto.

l'espressione finale si chiama equazione di bellman per la state value function.

il valore di uno stato è composto di 2 parti:
1. la moltiplicazione della probabilità per r (immediate reward)
2. la moltiplicazione della probabilità per il valore del prossimo stato (return from the future)

la action value function è una funzione dello stato e dell'azione.
prendiamo il valore atteso della policy, avendo lo stato s e l'azione a.

nel reinforcement learning è più semplice lavorare con la action value function.

selezioniamo l'azione solo dallo stato iniziale, le azioni successive devono comunque essere prese dalla policy.
Il motivo per cui lavorare con q invece che con t nonostante siano simili lo vedremo in futuro.

cap 1.2.2:

//// immagine di esempio è la figura 1.10 del pdf.
assumiamo che dal primo calcolo che il mondo è deterministico e la policy pure. Questo significa che la probabilità \pi(a=RIGHT | S_3) = 1, \pi(a \noteq RIGHT | S_3) = 0, P(S_4, r=1 | S_3, RIGHT) = 1, P(S\noteq S_4, r \noteq 1 | S_3, RIGHT) = 0.

$v_\pi(S_1) = 1 \cdot 1 \cdot[0 + \gamma \cdot v_\pi(S_3) = 0 + \gamma v_\pi(S_3)$
$v_\pi(S_2) = 1 + \gamma v_\pi(S_4)$
ecc…
usiamo queste equazioni per trovare i valori di tutti gli stati.

considerando invece il mondo stocastico della figura 1.11

se calcoliamo di nuovo abbiamo:
$v_\pi(s_1) = 0.4[0 + \gamma v_\pi(s_3)] + 0.5[-1 + \gamma v_\pi(s_2)]$
c'è il 50% di probabilità di andare in una o nell'altra direzione.

quello che cambia è l'azione verso il prossimo stato, devo quindi sommare 2 direzioni diverse.

se risolviamo di nuovo le equazioni avremo che v_\pi(s_1) = 8.5$, che è meno del valore che abbiamo nel mondo deterministico, perché ci da una possibilità di andare nello stato con reward -1 (da quello che ho capito è questo il motivo per cui si abbassa = 8.5$, che è meno del valore che abbiamo nel mondo deterministico, perché ci da una possibilità di andare nello stato con reward -1 (da quello che ho capito è questo il motivo per cui si abbassa))

cap 1.2.3:
formula in versione vettoriale per calcolare tutti gli stati dello spazio degli stati S.

cap 1.2.4:
se k tende a infinito avremo che v_k tenderà alla soluzione in forma chiusa

cap 2:

DEFINIZIONE DELLA POLICY OTTIMALE:
una policy \pi^* è ottima se v_{\pi^*}(s) \geq v_\pi(s), \forall s \in S e per ogni altra policy \pi \in \Pi(s)
è quindi ottima se la state value function di quella policy è maggiore per tutti gli stati di tutte le altre possibili policy.
dobbiamo trovare queste 3 cose:
- existence:
- uniqueness:
- algorithm:
Per questo introduciamo la bellman optimality equation (BOE)
v(s) = max_{\pi(s) \in \Pi(s)} \sum_a \….. formula 2.1

cap 2.1:
formula vettoriale

la bellman optimality equation è una funzione di v con risultato v, è quindi una mappa non lineare tra v e se stessa

cap 2.2:
fixed point: data una funzione f(v) dove (condizione) un punto v^* viene chiamato fixed point quando la funzione valutata in quel punto è quel punto stesso.
contraction mapping: data una funzione f(v), f è una contraction mapping se esiste \gamma \in (0,1) tale che: $||f(v_1) - f(v_2)|| \leq \gamma ||v_1 - v_2||$
è un modo matematico per dire che la funzione contrae gli intervalli, prende un intervallo nel dominio e lo rende più piccolo nel codominio.

teorema contraction mapping:
per ogni funzione f(v), dove f mappa R a se stesso, se f è una contraction mapping, allora:
- existence: esiste un fixed point v^* tale che f(v^_) = v^_
- uniqueness: v^* è unico
- algorithm: v_{k+1} = f(v) allora v_k \to v^* per k \to \infty \forall v_0.

teorema: la BOE è una contraption mapping, non lo dimostreremo.

per trovare il fixed point mi basta utilizzare la soluzione iterativa del boe.

una volta raggiungo v^* possiamo calcolare la policy ottimale sostituendo v^* nella BOE:
$\pi^* = argmax_{\pi \in \Pi}(r_\pi + \gamma P_\pi v^*)$
possiamo ottenere la policy ottima usando una strategia greedy.

cap 3.1:
la $q$ dello step $k$ ($q_k(s, a)$) è data dalla somma sulla probabilità di reward di tutti i possibili stati raggi.

cap 4-4.1-4.2:

$q_{\pi k}(s, a) = E_\pi[r_{t+1} + \gamma r_{t+2} + \gamma^2 r_{t+3} + … | s_t = s, a_t = a] = E_\pi[g_t = g | s_t = s, a_t = a] \approx \frac 1N \sum_{i = 0}^{N-1}g_{\pi k}^{(i)}(s, a)$

grazie all'equazione di bellman possiamo riscrivere il valore atteso con la formula vista nell'algoritmo in pseudocodice.

L'approccio di montecarlo ci dice che posso approssimare q collezionando molte esperienze dall'ambiente.
Lascio il mio robot girare per N episodi e avrò risultato diversi in quanto il mondo è stocastico, riuscendo a individuare una stima della true value function.

cap 5.1:
il teorema di robbins-monro:
$v_{k+1}(s)$: new value
$v_k(s)$: old value
$\alpha$: learning rate
$v_k(s)$: old value
$r_{t+1} + \sigma v_t(s_{t+1})$: target
$v_k(s) - (r_{t+1} + \sigma v_t(s_{t+1}))$ : error

cap 6:
$J = \sum_{i=0}^{N-1}(\hat v (s^{(i)}, w) - v_\pi(s^{(i)}))^2$
$SGD \quad w_{k+1} = w_k + \alpha 2 \sum_{i = 0}^{N-1}(\hat v(s^{(i)}, w) - \underbracket{v_\pi(s)}_{r_{t+1} + \gamma \hat v(s_{t+1})}) \nabla_w \hat v(s^{(i)}, w)$
ricavo quindi la formula 6.13 del pdf.

Le label dipendono dal parametro che sto aggiornando, quindi cambiano durante l'addestramento (moving target problem).

cap 8:
value based approaches: troviamo v* o q*, se abbiamo quindi dati tabulari avremo la tabella degli stati e delle azioni con ogni cella una q corrispondente.
prima calcoliamo la optimal value function, poi aggiorniamo la policy (come q-learning).
La policy è quindi derivata dalla value function.
in DQN abbiamo una neural network al posto della tabella, ma il concetto è lo stesso.

con il policy gradient vogliamo lavorare direttamente con la policy $\pi$, che ci dà l'azione, dato lo stato parametrizzato per un parametro $\theta$.

l'idea è di ottimizzare il parametro della rete $\theta$ per prevedere la prossima azione dello stato.
Addestriamo quindi direttamente la policy.
esempio cartpole: passo in input alla rete $[x,\dot x, \phi, \dot\phi]$ e ottengo come output le probabilità di ogni azione.

(formula 8.2): $h(a, s, \theta)$ è la hypotesis function della rete neurale.

possiamo però parametrizzare la rete anche in forma continua, ad esempio avendo una policy gaussiana: $\pi(a | s, \theta) = N(a | h(a, s, \theta), \sigma(a, s, \theta))$ avendo come output i parametri di media e di varianza della gaussiana. in questo modo possiamo avere delle policy continue.
Questo non era possibile con approcci value based, perché approssimano i valori, l'output è il valore dello stato.

nel value function approximation abbiamo l'input (che può essere un vettore continuo) e l'output che è il valore dello stato v(s).

Se vogliamo approssimare l'action value function si tratta della stessa cosa, ma avremo tanti output quante le azioni, non abbiamo quindi infiniti output possibili.

un'altra possibilità è di estendere l'input con l'azione ed avendo come output solo q, ma devo poi calcolare l'argmax rispetto a ogni possibile azione, avendo quindi una non ottimalità.

//// creare immagini 3 reti neurali di esempio generiche dei 3 esempi fatti qua sopra, con input e output come descritti e con hidden layer generici usando punti di sospensione per indicare che si tratta di reti di dimensioni generiche e possibilmente profonde.

////immagine di esempio tabella 5 colonne 1 riga, poi sulla seconda riga stato x, vuoto, stato goal, vuoto e stato x. il professore ha fatto l'esempio partendo dallo stato a destra della prima riga, spiegando che una policy deterministica potrebbe sbagliarsi se una volta addestrata si prova a far partire dallo stato a sinistra della prima riga.

dobbiamo usare lo stochastic gradient descent per addestrare il valore theta: $\theta_{t+1} = \theta_t + \alpha \nabla_\theta J(\theta_t)$. questa loss function deve essere collegata in qualche modo al valore dello stato.

non è facile calcolare il gradiente, ma fortunatamente abbiamo il policy gradient theorem.

cosa dobbiamo massimizzare per trovare la policy ottimale, ci sono diverse possibilità:
- average state value, massimizziamo la media del valore degli stati di tutti i possibili stati del nostro problema. la media viene calcolata come il valore atteso della distribuzione degli stati: $\bar v_\pi = E_{s \sim d\pi}[v_\pi(s)]=\sum_s d_\pi(s)v_\pi(s) == d_\pi^t v_\pi$, $d_\pi$ è lo state distribution vecor, che ci dà due possibilità ulteriori:
	- $d_\pi$ è indipendente da $\pi$, $d_\pi = d_0$, una possibilità è quindi di avere la distribuzione degli stati uniforme. Un'altra possibilità è di concentrarci su un unico stato.


la matrice diventa costante dopo un certo numero di step.

un processo di markov è regolare se da ogni stato posso raggiungere ogni altro stato, e ho almeno uno stato goal.

stationary distribution objective: $J(\theta) = d_\pi^T v_\pi(s)$, dove $d_\pi$ è la distribuzione stazionaria.

il policy gradient theorem ci dice che:
$\nabla_\theta v_t(s_0) = \sum_{s\sim P(s)}P(s) \sum_a\nabla \pi(a|s, \theta) q_\pi(s, a),$ 
$\nabla_\theta \bar v_\pi \approx \frac 1{1-\gamma} \sum_s d_\pi(s)\sum_a\nabla \pi(a|s, \theta) q_\pi(s, a)$
$\nabla_\theta \bar r_\pi \approx  \sum_s d_\pi(s)\sum_a\nabla \pi(a|s, \theta) q_\pi(s, a)$

tutte queste formule possono essere compresse in una singola espressione:
$\nabla_\theta J(\theta) = E[\nabla_\theta \log \pi(A | S, \theta) q_\pi(S,A)] = E_{s\sim d_\pi(s), a\sim \pi(a|s, \theta)}[\nabla_\theta\log\pi(A|S, \theta)q_\pi(S, A)] = \sum_s d_\pi(s) \sum_a\pi(a|s, \theta)\nabla_\theta\log\pi(A|S, \theta)q_\pi(S, A) = \sum_sd_\pi(s) \sum_a\nabla_\theta\pi(A|S,\theta)q_\pi(S,A)$

$\underbracket{\log \pi(A, S, \theta)}_{\frac{\nabla_\theta\pi(A|S, \theta)}{\pi(A|S, \theta)}}$ 

cap 9:
$\theta_{t+1} = \theta_t + \alpha \nabla_\theta J(\theta) = \theta_t + \alpha E[\nabla_\theta\log\pi(A|S,\theta_t)q_\pi(S,A)] \approx \theta_t + \alpha \nabla_\theta\log\pi(a_t|s_t, \theta_t)q_t(s_t, a_t) \approx \theta_t + \alpha \underbracket{\frac{q_t(s_t,a_t)}{\pi(a_t|s_t,\theta_t)}}_{\beta}\nabla_\theta\pi(a_t|s_t,\theta_t)$
$\pi(A_t|s_t, \theta_{t+1})\approx \pi(a_t|s_t,\theta_t) + \nabla_\theta\pi(a_t|s_t,\theta_t)^T(\theta_{t+1} - \theta_t)=\pi(a_t|s_t,\theta_t) + \alpha\beta_t||\nabla_\theta\pi(a_t|s_t,\theta_t)||^2$
$\beta_t = \frac{\overbracket{ q_t(s_t,a_t)}^{\text{exploitation}}}{\underbracket{\pi(a_t|s_t,\theta_t)}_{\text{exploration}}}$ 

cap 10: actor-critic approaches.