import papylio as pp
exp = pp.Experiment(r"C:\Users\jkerssemakers\OneDrive - Delft University of Technology\ChJ_recent\Papylio example dataset")

# Filter: only callables, not starting/ending with '__'
methods = [m for m in dir(exp)
           if callable(getattr(exp, m)) and not m.startswith("__")]
print(methods)