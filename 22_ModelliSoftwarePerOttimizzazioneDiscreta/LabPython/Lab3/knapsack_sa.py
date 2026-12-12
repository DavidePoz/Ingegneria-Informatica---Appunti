from pyscipopt import Model, quicksum
""" SENSITIVITY ANALYSIS
    Consideriamo un problema semplice (knapsack)
"""

# Parametri
profits = [3, 2, 4, 3, 1]
weights = [2, 1, 3, 2, 1]
n = 5
capacity = 4

# Inizializza modello
def init_model():
    model = Model()

    x = {}
    for j in range(n):
        x[j] = model.addVar(name = "x[%d]" % j, vtype='B')

    model.setObjective(quicksum(profits[j] * x[j] for j in range(n)), sense="maximize")
    cap = model.addCons(quicksum(weights[j] * x[j] for j in range(n)) <= capacity)
    model.data = x, cap

    return model


# Main
if __name__ == "__main__":
    
    model = init_model()
    model.hideOutput()
    x, cons = model.data 

    for cap in range(min(weights), sum(weights)+1):
        model.freeTransform()
        model.chgRhs(cons, cap)         # Cambiamo il vincolo
        model.optimize()
        assert model.getStatus() == "optimal"
        print("Cap = {} Profit = {} ".format(cap, model.getObjVal()))
