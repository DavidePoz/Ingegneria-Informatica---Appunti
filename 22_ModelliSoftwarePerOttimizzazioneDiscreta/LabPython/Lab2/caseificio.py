from pyscipopt import Model, quicksum

""" In un caseificio si vuole pianificare la produzione settimanale di 
    burro, ricotta e mozzarella. I dati relativi a ciascun prodotto sono:
    - Burro: 
        domanda settimanale 230 unità, 
        ricavo 3€/unità, 
        produzione oraria 0.5 unità/ora, 
        latte 1.5 Kg/unità
    - Ricotta: 
        domanda settimanale 150 unità, 
        ricavo 5€/unità, 
        produzione oraria 0.2 unità/ora, 
        latte 1.1 Kg/unità
    - Mozzarella: 
        domanda settimanale 140 unità, 
        ricavo 5€/unità, 
        produzione oraria 0.3 unità/ora, 
        latte 2.0 Kg/unità

    In una settimana sono disponibili fino a 200 ore-macchina e fino a 
    900Kg di latte, al costo di 0.50€/Kg.

    Vogliamo massimizzare il profitto settimanale.
"""

# Insiemi
Formaggi = ['burro', 'ricotta', 'mozzarella']

# Parametri
Domanda     = {'burro': 230, 'ricotta': 150, 'mozzarella': 140}     # domanda settimanale
Ricavo      = {'burro': 3, 'ricotta': 5, 'mozzarella': 5}           # ricavo per unità
ProdOraria  = {'burro': 15, 'ricotta': 6, 'mozzarella': 11}     # produzione oraria
Latte       = {'burro': 1.5, 'ricotta': 1.1, 'mozzarella': 2.0}     # latte per unità

# Limiti
DispOre = 200
DispLatte = 900
CostoLatte = 0.50


def init_model():
    model = Model()

    # x[f] = quantità di formaggio f da produrre (con lower bound dato dalla domanda)
    x = {}
    for f in Formaggi:
        x[f] = model.addVar("x[%s]" % f, vtype="C", lb=Domanda[f])

    # Funzione obiettivo
    model.setObjective(quicksum((Ricavo[f] - CostoLatte * Latte[f]) * x[f] for f in Formaggi), sense="maximize")

    # Vincoli
    model.addCons(quicksum((1 / ProdOraria[f]) * x[f] for f in Formaggi) <= DispOre)   # vincolo ore-macchina
    model.addCons(quicksum(Latte[f] * x[f] for f in Formaggi) <= DispLatte)             # vincolo latte

    model.data = x
    return model


if __name__ == "__main__":
    model = init_model()
    model.hideOutput()
    model.optimize()

    x = model.data
    print("Soluzione ottima:", model.getObjVal())
    print("Quantità da produrre:")
    for f in Formaggi:
        print("{} = {}".format(f, model.getVal(x[f])))
