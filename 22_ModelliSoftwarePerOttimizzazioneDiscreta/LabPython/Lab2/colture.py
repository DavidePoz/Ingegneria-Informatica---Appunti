from collections import namedtuple
from pyscipopt import Model, quicksum

""" Un'azienda agricola ha a disposizione tre tenute A, B, C con dimensioni e 
    disponibilità di acqua (in migliaia di litri) come segue:
    - Tenuta A: dimensione 600 ettari, capienza acqua 8000
    - Tenuta B: dimensione 700 ettari, capienza acqua 5500
    - Tenuta C: dimensione 500 ettari, capienza acqua 6000
    
    Ciascuna tenuta può inoltre coltivare tre tipi di colture (mais, grano e orzo), 
    ciascuna delle quali ha un profitto e un consumo di acqua (in migliaia d litri) 
    per campo come segue:
    - Mais: profitto 6500, consumo acqua 16
    - Grano: profitto 5000, consumo acqua 12
    - Orzo: profitto 6000, consumo acqua 14

    Infine bisogna lasciar riposare 200 ettari di campi in almeno una tenuta.
    Vogliamo scegliere la quantità di campi da assegnare a ciascuna coltura nelle 
    tre tenute per massimizzare il profitto.
"""

# Insiemi
TENUTE = [
    ("A", 600, 8000),
    ("B", 700, 5500),
    ("C", 500, 6000)
]

COLTURE = [
    ("mais", 6500, 16),
    ("grano", 5000, 12),
    ("orzo", 6000, 14)
]

# Definiamo tenute e colture come namedtuple
Tenuta = namedtuple("Tenuta", ["name", "dimensione", "cap_acqua"])
Coltura = namedtuple("Coltura", ["name", "profitto", "consumo"])

tenute = [Tenuta(*row) for row in TENUTE]
colture = [Coltura(*row) for row in COLTURE]
Tenute = range(len(tenute))
Colture = range(len(colture))


def init_model():
    model = Model()
 
    # x[c, t] = ettari a coltura c nella tenuta t
    x = {}
    for c in Colture:
        for t in Tenute:
            x[c, t] = model.addVar("x[%d,%d]" % (c, t), vtype="I")

    # y[t] = 1 se la tenuta t ha campi a riposo, 0 altrimenti
    y = {}
    for t in Tenute:
        y[t] = model.addVar("y[%d]" % t, vtype="B")

    # Funzione obiettivo
    model.setObjective(quicksum(colture[c].profitto * x[c, t] for c in Colture for t in Tenute), sense="maximize")

    # Ettari a riposo
    Riposo = 200

    # Vincoli (per ogni tenuta)
    for t in Tenute:
        # Vincolo sugli ettari coltivati
        model.addCons(quicksum(x[c, t] for c in Colture) <= tenute[t].dimensione - Riposo * y[t])

        # Vincolo sull'acqua a disposizione
        model.addCons(quicksum(colture[c].consumo * x[c, t] for c in Colture) <= tenute[t].cap_acqua)

    # Almeno una tenuta deve essere a riposo
    model.addCons(quicksum(y[t] for t in Tenute) >= 1)

    model.data = x, y
    return model


if __name__ == "__main__":
    model = init_model()
    model.hideOutput()      # silent mode
    model.optimize()

    x, y = model.data

    print("Profitto ottimo:", model.getObjVal())

    print("Ettari( # coltura, # tenuta):")
    for (c,t) in x:
        print("x[{}] = {}".format((c,t), model.getVal(x[c,t])))

    print("Tenute a riposo:")
    for t in y:
        print("y[{}] = {}".format(t, model.getVal(y[t])))
