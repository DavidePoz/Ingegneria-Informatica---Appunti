from pyscipopt import Model, quicksum 

""" Una vetreria produce 3 tipi di bicchieri (1,2,3), in cartoni da 6, 
    ciascuno dei quali richiede una lavorazione su tre macchine (A,B,C) 
    e una rifinitura a mano (U).
    La disponibilità oraria settimanale è di:
        - 320 h per A, 
        - 240 h per B, 
        - 200 h per C, 
        - 400 h per U

    La produzione dei cartone prodotto è associata ad un profitto e ad un costo fitto:
        - 1: guadagno 28/unità, costo fisso 800
        - 2: guadagno 35/unità, costo fisso 900
        - 3: guadagno 32/unità, costo fisso 700

    Inoltre, la produzione di ciascun tipo di bicchiere richiede un tempo specifico su ciascuna macchina:
        - 1: A=3 h, B=1 h, C=2 h, U=4 h
        - 2: A=5 h, B=3 h, C=4 h, U=4 h
        - 3: A=2 h, B=4 h, C=3 h, U=4 h

    Vogliamo pianificare la produzione settimanale che massimizza il guadagno totale.
"""

# Insiemi
I = [1, 2, 3]               # Tipi di bicchieri
J = ['A', 'B', 'C', 'U']    # Macchine

# Parametri
Tempo = {
    "A": {1: 3, 2: 5, 3: 2},
    "B": {1: 1, 2: 3, 3: 4},
    "C": {1: 2, 2: 4, 3: 3},
    "U": {1: 4, 2: 4, 3: 4}
}

Disp = {
    "A": 320, 
    "B": 240, 
    "C": 200, 
    "U": 400
}

Guadagno = {
    1: 28,
    2: 35,
    3: 32
}

CostoFisso = {
    1: 800,
    2: 900,
    3: 700
}

bigM = 10000  # per il vincolo di attivazione


def init_model():
    model = Model()

    # Varibili
    x = {}          # quantità prodotte per ciascun tipo i
    y = {}          # variabili binarie per ciascun tipo i (=1 se prodotto, 0 altrimenti)
    for i in I:
        x[i] = model.addVar("x_%i" % i, vtype="I")       
        y[i] = model.addVar("y_%i" % i, vtype="B")

    # Funzione obiettivo
    model.setObjective(
        quicksum(Guadagno[i] * x[i] - CostoFisso[i] * y[i] for i in I),
        sense="maximize"
    )

    # Vincoli di capacità delle macchine
    for j in J:
        model.addCons(quicksum(Tempo[j][i] * x[i] for i in I) <= Disp[j])

    # Vincoli di attivazione
    for i in I:
        model.addCons(y[i] <= x[i])
        model.addCons(x[i] <= bigM * y[i])

    model.data = x, y
    return model, x, y


if __name__ == "__main__":
    model, x, y = init_model()
    model.hideOutput()
    model.optimize()

    x, y = model.data
    print("Soluzione ottima:", model.getObjVal())
    for i in I:
        print("x[{}] = {}, [{}]".format(i, model.getVal(x[i]), int(model.getVal(y[i]))))
