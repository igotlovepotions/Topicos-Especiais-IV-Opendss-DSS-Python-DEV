# Imports e inicialização do OpenDSS.
# Execute uma vez no início do notebook.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import dss

dss_engine = dss.DSS
DSSText = dss_engine.Text
DSSCircuit = dss_engine.ActiveCircuit
DSSSolution = DSSCircuit.Solution

# Defina o caminho do circuito no próprio cenário:
# mydir = r"C:\caminho\para\IEEE37"
