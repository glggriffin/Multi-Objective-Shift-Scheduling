import gurobipy as gp
from gurobipy import *
import pandas as pd
import re
import os
import matplotlib.pyplot as plt

os.chdir(r"C:\Users\gabeg\OneDrive\Documents\OU Files\ISE 4623 - Deterministic")

import openpyxl as opxl

doc = opxl.load_workbook("DSM Project Data copy.xlsx", data_only = True)


T = []
R = []
L = []
N = []
S = []
C = []
d = {}
m = {}
w = {}
a = {}
p = {}


column = 5
while doc["Coverage Matrix"].cell(row = 2, column=column + 1).value:
    s = doc["Coverage Matrix"].cell(row = 2, column=column + 1).value
    S.append(s)
    d[s] = doc["Coverage Matrix"].cell(row = 104, column=column + 1).value
    column += 1
column = 5
while doc["Coverage Matrix"].cell(row = 2, column=column + 2).value:
    c = doc["Coverage Matrix"].cell(row = 2, column=column + 2).value
    C.append(c)
    column += 2
row = 2
while doc["Options Matrix"].cell(row = row + 1, column = 1).value:
    t = doc["Options Matrix"].cell(row = row + 1, column = 1).value
    T.append(t)
    w[t] = doc["Options Matrix"].cell(row = row + 1, column = 29).value
    column = 5
    while doc["Options Matrix"].cell(row=2, column=column + 1).value:
        s = doc["Options Matrix"].cell(row=2, column=column + 1).value
        p[s, t] = doc["Options Matrix"].cell(row=row + 1, column=column + 1).value
        column += 1
    row += 1
    column = 1
row = 2
while doc["Coverage Matrix"].cell(row=row + 1, column=1).value:
    t = doc["Coverage Matrix"].cell(row=row + 1, column=1).value
    m[t] = doc["Coverage Matrix"].cell(row=row + 1, column=28).value
    column = 5
    while doc["Coverage Matrix"].cell(row = 2, column=column + 1).value:
        s = doc["Coverage Matrix"].cell(row = 2, column=column + 1).value
        a[s, t] = doc["Coverage Matrix"].cell(row = row + 1, column=column + 1).value
        column += 1
    row += 1
    column = 1
row = 2
while doc["Options Matrix"].cell(row = row + 1, column = 35).value:
    r = doc["Options Matrix"].cell(row = row + 1, column = 35).value
    R.append(r)
    row += 1
row = 2
while doc["Options Matrix"].cell(row = row + 1, column = 36).value:
    l = doc["Options Matrix"].cell(row = row + 1, column = 36).value
    L.append(l)
    row += 1
row = 2
while doc["Options Matrix"].cell(row = row + 1, column = 39).value:
    n = doc["Options Matrix"].cell(row = row + 1, column = 39).value
    N.append(n)
    row += 1
    
mod = Model() 

x = {}
x = mod.addVars(T,S, vtype=GRB.BINARY, name="x")

y = {}
y = mod.addVars(S, vtype=GRB.INTEGER, lb = 0.0, name="y")

u = {}
u = mod.addVars(T, vtype=GRB.INTEGER, lb = 0.0, name="u")

mod.update()

mod.addConstrs((gp.quicksum(x[t,s] for t in T) + y[s] == d[s] for s in S))

mod.addConstrs((gp.quicksum(x[t,s] for s in S) <= m[t] for t in T))

mod.addConstrs((x[t,s] <= a[s,t] for t in T for s in S))

mod.addConstrs((gp.quicksum(x[t,s] for s in S) - u[t] <= w[t] for t in T if t not in N))

mod.addConstrs((gp.quicksum(x[t,s] for t in L) >= 1 for s in S if s not in C))

#eps_constr = mod.addConstr(
    #quicksum((1-p[s, t]) * x[t, s] for s in S for t in T)
    #+ e * quicksum(u[t] for t in T)
    #<= 1,   # temporary RHS, will be overwritten
    #name="epsilon_constraint"
#)

mod.update()
mod.ModelSense = GRB.MINIMIZE

mod.setObjectiveN(quicksum(y[s] for s in S), index=0, priority=1, name="Minimize_Unmet_and_Covered")
#z = quicksum(y[s] for s in S) 
#z = quicksum((1 - p[s, t]) * x[t, s] for s in S for t in T) + (e * quicksum(u[t] for t in T))
mod.setObjectiveN(quicksum((1 - p[s, t]) * x[t, s] for s in S for t in T) + (quicksum(u[t] for t in T)), index=1, priority=2, name="Minimize_Unwanted")

#mod.update()



#mod.setObjective(z)
mod.optimize()


#with open("epsilon_sweep_results.txt", "w") as f:
    #f.write("h, primary_objective, secondary_objective, status\n")

    #for h_val in range(1, 8): 
        #print(f"\n=== Solving for h = {h_val} ===")

        #eps_constr.RHS = h_val
        #mod.update()
        #mod.optimize()

        #if mod.status == GRB.OPTIMAL:
            #Primary objective (the one set with setObjective)
            #obj1 = mod.ObjVal

             #Secondary objective (computed manually)
            #obj2 = (
                #sum((1-p[s, t]) * x[t, s].X for s in S for t in T)
                #+ e * sum(u[t].X for t in T)
            #)

            #print(f"Primary objective: {obj1}")
            #print(f"Secondary objective: {obj2}")

           # f.write(f"{h_val}, {obj1}, {obj2}, OPTIMAL\n")

        #else:
            #print("Infeasible")
            #f.write(f"{h_val}, NA, NA, INFEASIBLE\n")
#h_vals = []
#obj1_vals = []
#obj2_vals = []

#with open("epsilon_sweep_results.txt", "r") as f:
    #next(f)  # skip header
    #for line in f:
       # h, obj1, obj2, status = line.strip().split(", ")
       # if status == "OPTIMAL":
            #h_vals.append(int(h))
            #obj1_vals.append(float(obj1))
            #obj2_vals.append(float(obj2))

#plt.figure()
#plt.plot(obj2_vals, obj1_vals, marker='o')
#plt.xlabel("Secondary objective (unwanted shifts)")
#plt.ylabel("Primary objective (unmet demand)")
#plt.title("ε-Constraint Pareto Frontier")
#plt.grid(True)
#plt.show()


def lex_report(mod):
    print("\n=== Lexicographic Optimality Report ===")
    print(f"Status: {m.Status}")
    if mod.Status != GRB.OPTIMAL:
        print("Not optimal."); return

    print(f"Runtime: {mod.Runtime:.3f}s | Nodes: {mod.NodeCount} | Gap: {mod.MIPGap}")
    print(f"Best bound: {mod.ObjBound} | ObjVal: {mod.ObjVal}")

    if mod.NumObj > 0:
        print("\nObjectives (by priority):")
        for i in range(mod.NumObj):
            mod.setParam(GRB.Param.ObjNumber, i)
            print(f"  Obj {i} | "
                  f"Priority={mod.getAttr(GRB.Attr.ObjNPriority, i)} | "
                  f"Value={mod.ObjNVal}")

    mod.setParam(GRB.Param.ObjNumber, 0)

    print("\nFinal objective values:")
    for i in range(m.NumObj):
        m.setParam(GRB.Param.ObjNumber, i)
        print(f"  {m.getAttr(GRB.Attr.ObjNName, i)} = {m.ObjNVal}")
    print("======================================")

    lex_report(mod)
