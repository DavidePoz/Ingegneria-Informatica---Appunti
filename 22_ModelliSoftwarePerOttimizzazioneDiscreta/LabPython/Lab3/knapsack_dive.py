from pyscipopt import Model, quicksum
""" TECNICA DIVE (DIVING HEURISTIC)
    applicata al problema Knapsack
"""

fp_cmp = 1e-4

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
        x[j] = model.addVar(name = "x[%d]" % j, lb=0.0, ub=1.0)

    model.setObjective(quicksum(profits[j] * x[j] for j in range(n)), sense="maximize")
    model.addCons(quicksum(weights[j] * x[j] for j in range(n)) <= capacity)
    model.data = x

    return model


# Euristica dive
def dive(model):
    x = model.data
    loop = 0

    while True:
        loop += 1
        model.optimize()

        assert model.getStatus() == "optimal"

        print("Iterazione {}".format(loop))
        for j in range(n):
            print("x[{}] = {}".format(j, model.getVal(x[j])))

        fracvar = None 
        for j in range(n):
            xj = model.getVal(x[j])
            if xj > fp_cmp and xj < 1 - fp_cmp:
                fracvar = j
                break 

        if fracvar is None:
            break
        else:
            print("Fixing x[{}]".format(fracvar))
            model.freeTransform()
            model.chgVarUb(x[fracvar], 0.0)


# Main
if __name__ == "__main__":
    
    model = init_model()
    model.hideOutput()
    x = model.data 

    dive(model)
