# LABORATORIO 3
## DIVE
La tecnica Dive (o Diving Heuristic) è un tipo di **euristica** utilizzata nei risolutori MIP.

>[!note] EURISTICHE
> Le euristiche sono **metodi di ricerca** che cercano di **trovare una soluzione 
> ammissibile rapidamente**, senza garantire che la soluzione sia ottimale. 

Consideriamo un albero di Branch and Bound: 
- L'*approccio classico* esplora un ramo e, se non trova 
    informazioni utili, effettua **backtracking**. 
- L'approccio **Dive**, invece, consiste nel *"tuffarsi"* (*dive*) e arrivare fino in fondo (cioè
    fino ad un *nodo foglia*), senza **mai tornare indietro**. 

Gli step seguiti dal risolutore sono i seguenti:
1. Risolve il problema di **rilassamento lineare** (LP) del MIP.
2. Se la soluzione è ammissibile, termina.
3. Se la soluzione non è ammissibile, *seleziona una variabile fra quelle frazionarie*
    e la **fissa a 0 o 1**, creando un **nuovo problema MIP**.
4. **Ripete i passi 1-3** fino a quando non trova una **soluzione ammissibile** o **non può più procedere**.

## SENSITIVITY ANALYSIS
La **Sensitivity Analysis** (*analisi di sensitività*) consiste nel 
**risolvere varianti del problema** per vedere **come cambia la soluzione 
ottima al variare dei parametri**.

Nel codice di esempio abbiamo:
```python
for cap in range(min(weights), sum(weights)+1):
    model.freeTransform()
    model.chgRhs(cons, cap)         # Cambiamo il vincolo
    # ... resto del codice ...
```

>[!note] NOTA
> Risolviamo varianti del problema cambiando il **valore del vincolo di capacità**
> del knapsack.

## GENERAZIONE COLONNE
Consideriamo il problema **cutting stock**: 

>[!note] CUTTING STOCK
> Dobbiamo *tagliare delle barre di metallo* di *lunghezza standard* per 
> *ottenere pezzi più piccoli*, seguendo le richieste dei clienti. 
> L'obiettivo è **minimizzare lo spreco**, ovvero il *numero di barre standard utilizzate*.

Il problema è che il **numero di modi possibili** (**pattern di taglio**) per tagliare una barra è **enorme**. 
Elencarli tutti esplicitamente sarebbe computazionalmente proibitivo, e la **generazione di colonne** 
è una tecnica che ci aiuta a risolve questo problema.

>[!note] GENERAZIONE COLONNE
> 1. Si inizia con un **piccolo set di pattern "facili"** e si risolve il problema.
> 2. Si usano le informazioni di questa soluzione per **generare nuovi pattern** (le **"colonne"**) 
    che *potrebbero migliorare la soluzione*, e si aggiungono al modello.
> 3. Si **ripete il processo** fino a quando non si riesce più a generare nuovi pattern.

In termini più formali, questa tecnica *scompone il problema originale* in **due sotto-problemi** 
che si **scambiano informazioni**:
1. **Problema Master** Un problema semplificato che considera solo un 
    *sottoinsieme di tutti i pattern di taglio possibili*. La sua soluzione 
    ci fornisce i **"prezzi duali"**, che indicano quanto "vale" soddisfare la domanda di ogni pezzo.
2. **Problema di Pricing** Un problema ausiliario che, usando i prezzi duali del Master, 
    cerca di **costruire un nuovo pattern di taglio** che abbia un **"costo ridotto" negativo**. 
    In pratica, cerca un pattern che, se aggiunto al Master, potrebbe migliorare la soluzione.

Per questo esempio dobbiamo utilizzare una *libreria diversa* (risolutore Gurobi).

```python
import gurobipy as gp
from gurobipy import GRB
```

>[!note] GUROBI
> Nella pratica capita spesso di dover usare **risolutori diversi** a causa di
> limitazioni introdotte dagli altri. Nel nostro caso `pyscipopt` non è la
> scelta migliore per impiegare tecniche di generazione delle colonne, quindi
> nell'esempio usiamo `gurobipy` (che è *proprietario*).

Il resto del codice è riportato di seguito:

```python
# --- 1. PRICING MODEL ---
def makePricingModel(lengths, duals, L):
    model = gp.Model()
    model.Params.LogToConsole = 0
    n = len(duals)
    assert(n == len(lengths))
    Items = range(n)
    
    # Variabili
    y = {}
    for j in Items:
        # y[j] = quante volte tagliamo il pezzo j in questo pattern
        y[j] = model.addVar(name="y_{}".format(j), vtype='I')
        
    # Funzione obiettivo
    model.setObjective(sum(duals[j] * y[j] for j in Items), GRB.MAXIMIZE)
    
    # Vincoli
    model.addConstr(sum(lengths[j] * y[j] for j in Items) <= L)
    
    return model

# --- 2. MASTER PROBLEM ---
def makeMasterProblem(items):
    master = gp.Model()
    master.Params.LogToConsole = 0
    m = len(items)
    
    # Creazione variabili per il set iniziale di pattern
    x = {}
    for i in range(m):
        # obj=1.0 perché vogliamo minimizzare il numero di barre
        x[i] = master.addVar(name="x_%i" % i, obj=1.0)
        
    # Vincoli
    for i in range(m):
        # items[i][2] è la domanda richiesta per l'item i
        master.addConstr(x[i] >= items[i][2])
        
    return master

# --- 3. ALGORITMO DI COLUMN GENERATION ---
def cutstockSolve(items, roll_width):
    master = makeMasterProblem(items)
    lengths = [item[1] for item in items] 
    m = len(items)
    
    rc_eps = 1e-6
    obj_eps = 1e-4
    loop_count = 0
    
    while True:
        loop_count += 1
        
        # Risoluzione master
        try:
            master.optimize()
        except:
            print("Error when solving master")
            break
            
        currObj = master.objVal
        print('{}> new column generation iteration, objective={:g}'.format(loop_count, currObj))
        
        # Vincoli duali (dal master)
        duals = [c.Pi for c in master.getConstrs()]
        
        # Costruiamo e risolviamo il pricing problem
        pricing = makePricingModel(lengths, duals, roll_width)
        pricing.optimize()
        
        # Costo ridotto
        rc_cost = 1.0 - pricing.objVal
        
        if rc_cost <= -rc_eps:
            print('{}> pricing found pattern with rc={:g}'.format(loop_count, rc_cost))
        else:
            print('{}> pattern-generator model stops, rc={:g}'.format(loop_count, rc_cost))
            break
            
        # Nuovo pattern
        new_pattern = [y.X for y in pricing.getVars()]
        
        # Aggiunta della nuova colonna al Master
        col = gp.Column(new_pattern, master.getConstrs())
        new_var_idx = master.numVars
        master.addVar(name="x_%i" % new_var_idx, obj=1.0, column=col)

    # --- 4. RISOLUZIONE FINALE COME MIP (INTERO) ---
    master.Params.LogToConsole = 1 
    variables = master.getVars()
    for v in variables:
        v.VType = GRB.INTEGER
        
    master.optimize()
    print("Final solution as MIP: objective = {}".format(master.objVal))
    
    # Stampiamo i pattern usati
    print("\nPatterns used:")
    for v in master.getVars():
        if v.X > 0.1:
            print(f"  Pattern {v.VarName}: used {v.X} times")

# --- ESECUZIONE ---
if __name__ == "__main__":
    # Dati di esempio nel formato (id, lunghezza, domanda): 
    # 25 pezzi lunghi 3, 20 pezzi lunghi 5, 15 pezzi lunghi 9
    items_data = [
        (0, 3, 25), 
        (1, 5, 20), 
        (2, 9, 15)
    ]
    roll_width = 107 # Lunghezza standard della barra
    
    cutstockSolve(items_data, roll_width)
```
