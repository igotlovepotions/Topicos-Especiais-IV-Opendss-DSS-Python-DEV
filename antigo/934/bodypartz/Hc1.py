#!/usr/bin/env python
# coding: utf-8

# In[218]:


get_ipython().run_line_magic('pip', 'install --upgrade pip')
get_ipython().run_line_magic('pip', 'install -r requirements.txt')


# In[219]:


import numpy as np    #np, mpl and pd serve as a nicknames
import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
import os
import dss #OpenDss Module


# In[220]:


os.chdir('C:\\Users\\amy\\Desktop\\934\\')   # force going to the working folder (ADJUST FOR YOUR OWN PATH!)
mydir=os.getcwd()                          # mydir stores the working path
print(mydir)                               # just to check if things worked out


# In[221]:


dss_engine = dss.DSS
DSSText = dss_engine.Text
DSSCircuit = dss_engine.ActiveCircuit
DSSSolution = dss_engine.ActiveCircuit.Solution


# reset

# In[222]:


#DSSText.Command = 'reset'
DSSText.Command = 'Clear'

DSSText.Command = 'Compile ' + mydir + '/ieee37.dss'

Elenames = DSSCircuit.AllElementNames
Loadnames = DSSCircuit.Loads.AllNames
Busnames = DSSCircuit.AllBusNames
Trafonames = DSSCircuit.Transformers.AllNames
Linenames = DSSCircuit.Lines.AllNames


# All elements

# In[223]:


# Get all element names and store in variant array of strings
Elenames = DSSCircuit.AllElementNames
print('List of elements')
print ('Total:' +  str(len(Elenames)))
print(Elenames)

# Get all load names and store in variant array of strings
Loadnames = DSSCircuit.Loads.AllNames
print('List of Loads')
print ('Total:' +  str(len(Loadnames)))
print(Loadnames)

# Get all bus names and store in variant array of strings
Busnames = DSSCircuit.AllBusNames
print('List of Buses')
print ('Total:' +  str(len(Busnames)))
print(Busnames)

# Get all transformers names and store in variant array of strings
Trafonames = DSSCircuit.Transformers.AllNames
print('List of Transformers')
print ('Total:' +  str(len(Trafonames)))
print(Trafonames)

# Get all line names and store in variant array of strings
Linenames = DSSCircuit.Lines.AllNames
print('List of Lines')
print ('Total:' +  str(len(Linenames)))
print(Linenames)


# prepararcargas

# In[224]:


# industriais (os outros são residenciais), em minúsculo
ind_loads = ['s701a', 's701b', 's701c', 's728', 's737a', 's738a']

resd_profile = [0.45, 0.40, 0.37, 0.35, 0.35, 0.40, 0.55, 0.65, 0.60, 0.50, 0.45, 0.45,
                0.50, 0.48, 0.45, 0.45, 0.50, 0.65, 0.85, 0.95, 1.00, 0.95, 0.80, 0.60]

ind_profile = [0.30, 0.28, 0.27, 0.27, 0.30, 0.35, 0.50, 0.70, 0.88, 0.95, 1.00, 1.00,
               0.90, 0.95, 1.00, 0.98, 0.92, 0.80, 0.65, 0.50, 0.42, 0.38, 0.34, 0.32]

# Criar os loadshapes
DSSCircuit.LoadShapes.New('resd_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = resd_profile

DSSCircuit.LoadShapes.New('ind_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = ind_profile

# Atribuir aos loads
for load in Loadnames:
    DSSCircuit.SetActiveElement('load.%s' % load)
    if load.lower() in ind_loads:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'ind_loadshape'
    else:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'resd_loadshape'


# solve

# In[225]:


DSSText.Command = 'set normvminpu=0.93'
DSSText.Command = 'set normvmaxpu=1.05'

#Configure power flow options

#DSSText.Command = 'set controlmode=static'
DSSText.Command = 'set mode=daily'
DSSText.Command = 'set number=24'
DSSText.Command = 'set steps=1h'
DSSText.Command = 'set DemandInterval=true'
DSSText.Command = 'set overloadreport=true'
DSSText.Command = 'set voltexceptionreport=true'
DSSText.Command = 'set DIVerbose=true'
DSSText.Command = 'closeDI'

DSSSolution.Solve()#Solve power flow


# power and losses

# In[226]:


#Power and Losses
kW_BC = DSSCircuit.TotalPower[0] #in kW
kvar_BC = DSSCircuit.TotalPower[1] #in kVAr
kW_Loss_BC = DSSCircuit.Losses[0]/1000 #property returns values in W, here stored in kW
kvar_Loss_BC = DSSCircuit.Losses[1]/1000 #property returns values in VAr, here stored in kVAr
print("Total kW delivered to the network: %.3f kW" %kW_BC)
print("Total kVAr delivered to the network: %.3f kvar" %kvar_BC)
print("Total active losses: %.3f kW" %kW_Loss_BC)
print("Percent losses: %.3f" %abs(((kW_Loss_BC/kW_BC)*100)) + "%")
print("Total reactive losses: %.3f kVAr" %kvar_Loss_BC)


# In[227]:


Load_kW = np.zeros((len(Loadnames), 24))
Load_kvar = np.zeros((len(Loadnames), 24))

for h in range(24):
    DSSSolution.SolveSnap()   # ou o Solve que você usa no loop
    for i, load in enumerate(Loadnames):
        DSSCircuit.SetActiveElement('load.%s' % load)
        p = DSSCircuit.ActiveElement.Powers   # [P1, Q1, P2, Q2, ...]
        Load_kW[i, h] = sum(p[0::2])
        Load_kvar[i, h] = sum(p[1::2])

#each dataframe has a column associated with each load and 24 lines
dfLoad_kW = pd.DataFrame(np.vstack(Load_kW[:,:].T),columns=Loadnames)
dfLoad_kvar = pd.DataFrame(np.vstack(Load_kvar[:,:].T),columns=Loadnames)



ax = dfLoad_kW.plot(figsize=(6,3))
plt.title('Load active power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfLoad_kvar.plot(figsize=(6,3))
plt.title('Load reactive power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)
plt.show()


# voltage exceptions

# In[228]:


#Voltage
# DSSCircuit.AllNodeVmagPUByPhase: gets per unit line-ground voltage magnitudes for each Bus 
#(same order as returned by DSSCircuit.AllNodeNamesByPhase)
nodesA_filtered = []
busVpuA_BC_filtered = []
nodesB_filtered = []
busVpuB_BC_filtered = []
nodesC_filtered = []
busVpuC_BC_filtered = []

busVpuA_BC=(DSSCircuit.AllNodeVmagPUByPhase(1))#phase 1
nodesA=(DSSCircuit.AllNodeNamesByPhase(1))#phase 1
for node, voltage in zip(nodesA, busVpuA_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesA_filtered.append(node)
        busVpuA_BC_filtered.append(voltage)

busVpuB_BC=(DSSCircuit.AllNodeVmagPUByPhase(2))#phase 2
nodesB=(DSSCircuit.AllNodeNamesByPhase(2))#phase 2
for node, voltage in zip(nodesB, busVpuB_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesB_filtered.append(node)
        busVpuB_BC_filtered.append(voltage)

busVpuC_BC=(DSSCircuit.AllNodeVmagPUByPhase(3))#phase 3
nodesC=(DSSCircuit.AllNodeNamesByPhase(3))#phase 3
for node, voltage in zip(nodesC, busVpuC_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesC_filtered.append(node)
        busVpuC_BC_filtered.append(voltage)

#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Voltage at each node')

plt.subplot(1,3,1)
plt.title('Phase 1')
plt.scatter(nodesA_filtered,busVpuA_BC_filtered)
plt.xticks(rotation=90)

plt.subplot(1,3,2)
plt.title('Phase 2')
plt.scatter(nodesB_filtered,busVpuB_BC_filtered,color='g')
plt.xticks(rotation=90)

plt.subplot(1,3,3)
plt.title('Phase 3')
plt.scatter(nodesC_filtered,busVpuC_BC_filtered, color='r')
plt.xticks(rotation=90)

plt.show()


# tranformer amps

# In[229]:


#This function gets transformer current data:all phases current magnitude at HV(wdg1) side winding,
# all phases Amps loading at HV side 

#List of transformers (excluding the voltage regulators)
onlytrafo = [trafo for trafo in Trafonames if not trafo.startswith('reg')]

#Initialize variables
All_Wdg_Amp = np.zeros((len(onlytrafo),24))#to store all phases winding currents at HV and LV sides in complex form (24 entries for each three phase transformer)
Transf_Wdg1_Amps = np.zeros((len(onlytrafo),3))#to store all phases current magnitude at HV side winding )   
Transf_Amps_loading = np.zeros((len(onlytrafo),3))#to store all phases Amps loading at HV side 
Transf_Max_Amps_loading = np.zeros((len(onlytrafo)))#to store maximun amps loading at HV side (the maximun of the three phases)       
#------------------------------
for itrafo, trafo in enumerate(onlytrafo):
          DSSCircuit.SetActiveElement('Transformer.%s' %(trafo))
          DSSCircuit.Transformers.Name = trafo
          DSSCircuit.Transformers.Wdg = 1
          amp_rate = DSSCircuit.ActiveElement.NormalAmps#get Normal ampere rating (OpenDSS defines it for Winding 1)
          All_Wdg_Amp[itrafo,:] = DSSCircuit.Transformers.WdgCurrents#get all winding currents at HV and LV sides in complex form  
          Transf_Wdg1_Amps[itrafo,0]=(np.sqrt(All_Wdg_Amp[itrafo,0]**2+All_Wdg_Amp[itrafo,1]**2))#HV side Wdg current , phase 1
          Transf_Wdg1_Amps[itrafo,1]=(np.sqrt(All_Wdg_Amp[itrafo,8]**2+All_Wdg_Amp[itrafo,9]**2)) #HV side Wdg current , phase 2
          Transf_Wdg1_Amps[itrafo,2]=(np.sqrt(All_Wdg_Amp[itrafo,16]**2+All_Wdg_Amp[itrafo,17]**2))#HV side Wdg current , phase 3

          Transf_Amps_loading[itrafo,0]=Transf_Wdg1_Amps[itrafo,0]/amp_rate #HV side Wdg current loading, phase 1 
          Transf_Amps_loading[itrafo,1]=Transf_Wdg1_Amps[itrafo,1]/amp_rate #HV side Wdg current loading, phase 2
          Transf_Amps_loading[itrafo,2]=Transf_Wdg1_Amps[itrafo,2]/amp_rate #HV side Wdg current loading, phase 3

#Create figure
plt.figure(figsize=(4,2))
plt.suptitle('Transformer Amps Loading',fontsize=9)

X = range(0,len(onlytrafo))#0 1 2 3 ... len(onlytrafo)-1
X = np.array(X) 
bar_width = 0.2

plt.bar(X - bar_width,Transf_Amps_loading[:,0],width=bar_width, label='Phase 1')
plt.bar(X,Transf_Amps_loading[:,1],width=bar_width, label='Phase 2')
plt.bar(X +  bar_width,Transf_Amps_loading[:,2],width=bar_width, label='Phase 3')
plt.xticks(X, onlytrafo)
plt.ylabel("pu",fontsize="small")
plt.legend(fontsize=4)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.legend()
plt.show()


# lineamps
# 

# In[230]:


Line_Max_Amp = np.zeros((len(Linenames)))
for iline, line in enumerate(Linenames):
        DSSCircuit.SetActiveElement('line.%s' %(line))
        amp_rate = DSSCircuit.ActiveElement.NormalAmps
        Line_Max_Amp[iline] = max(DSSCircuit.ActiveElement.CurrentsMagAng[0:12:2])/amp_rate

#Creat e figure
plt.figure(figsize=(4,2))
plt.title('Lines Amps Loading (Maximun of the three phases)',fontsize=9)
plt.scatter(Linenames,Line_Max_Amp, s=10)
plt.ylabel("pu",fontsize="small")
plt.xticks(rotation=90)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.ylim(min(Line_Max_Amp)-0.5, max(Line_Max_Amp) + 0.5)
plt.show()


# substation

# In[231]:


#*******---------Results for the substation
Total_Act_Power = []
Total_React_Power = []
Total_Act_Losses = []
Total_React_Losses = []

for h in range(24):
    DSSSolution.Solve()
    Total_Act_Power.append(abs(DSSCircuit.TotalPower[0]))
    Total_React_Power.append(abs(DSSCircuit.TotalPower[1]))
    Total_Act_Losses.append(DSSCircuit.Losses[0] / 1000)   # W to kW
    Total_React_Losses.append(DSSCircuit.Losses[1] / 1000) # var to kvar
#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Power at the substation')

#Active power
plt.subplot(1,3,1)
plt.plot(Total_Act_Power)
plt.title('Circuit active power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Reactive power
plt.subplot(1,3,2)
plt.plot(Total_React_Power)
plt.title('Circuit reactive power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Losses
# Calculate the percentage of total active losses to total active power
percentage_losses = [abs(loss / power) * 100 for loss, power in zip(Total_Act_Losses, Total_Act_Power)]

plt.subplot(1,3,3)
plt.plot(percentage_losses)
plt.title('Circuit total active losses',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("%",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

plt.show()


# ### Simulação 2
# 
# **PV false, loadmult=0.2**
# 
# ```text
# reset
# Allelements
# prepararcargas
# solve
# power n losses
# loadpower
# voltageexceptions
# tranformeramps
# line amps
# substation
# ```

# reset

# In[232]:


DSSText.Command = 'reset'
DSSText.Command = 'Clear'

DSSText.Command = 'Compile ' + mydir + '/ieee37.dss'

Elenames = DSSCircuit.AllElementNames
Loadnames = DSSCircuit.Loads.AllNames
Busnames = DSSCircuit.AllBusNames
Trafonames = DSSCircuit.Transformers.AllNames
Linenames = DSSCircuit.Lines.AllNames


# all elements
# 

# In[233]:


# Get all element names and store in variant array of strings
Elenames = DSSCircuit.AllElementNames
print('List of elements')
print ('Total:' +  str(len(Elenames)))
print(Elenames)

# Get all load names and store in variant array of strings
Loadnames = DSSCircuit.Loads.AllNames
print('List of Loads')
print ('Total:' +  str(len(Loadnames)))
print(Loadnames)

# Get all bus names and store in variant array of strings
Busnames = DSSCircuit.AllBusNames
print('List of Buses')
print ('Total:' +  str(len(Busnames)))
print(Busnames)

# Get all transformers names and store in variant array of strings
Trafonames = DSSCircuit.Transformers.AllNames
print('List of Transformers')
print ('Total:' +  str(len(Trafonames)))
print(Trafonames)

# Get all line names and store in variant array of strings
Linenames = DSSCircuit.Lines.AllNames
print('List of Lines')
print ('Total:' +  str(len(Linenames)))
print(Linenames)


# ppreparar cargas

# In[234]:


# industriais (os outros são residenciais), em minúsculo
ind_loads = ['s701a', 's701b', 's701c', 's728', 's737a', 's738a']

resd_profile = [0.45, 0.40, 0.37, 0.35, 0.35, 0.40, 0.55, 0.65, 0.60, 0.50, 0.45, 0.45,
                0.50, 0.48, 0.45, 0.45, 0.50, 0.65, 0.85, 0.95, 1.00, 0.95, 0.80, 0.60]

ind_profile = [0.30, 0.28, 0.27, 0.27, 0.30, 0.35, 0.50, 0.70, 0.88, 0.95, 1.00, 1.00,
               0.90, 0.95, 1.00, 0.98, 0.92, 0.80, 0.65, 0.50, 0.42, 0.38, 0.34, 0.32]

# Criar os loadshapes
DSSCircuit.LoadShapes.New('resd_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = resd_profile

DSSCircuit.LoadShapes.New('ind_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = ind_profile

# Atribuir aos loads
for load in Loadnames:
    DSSCircuit.SetActiveElement('load.%s' % load)
    if load.lower() in ind_loads:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'ind_loadshape'
    else:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'resd_loadshape'


# solve
# 

# In[235]:


DSSText.Command = 'set loadmult=0.2'

DSSText.Command = 'set normvminpu=0.93'
DSSText.Command = 'set normvmaxpu=1.05'

#Configure power flow options

#DSSText.Command = 'set controlmode=static'
DSSText.Command = 'set mode=daily'
DSSText.Command = 'set number=24'
DSSText.Command = 'set steps=1h'
DSSText.Command = 'set DemandInterval=true'
DSSText.Command = 'set overloadreport=true'
DSSText.Command = 'set voltexceptionreport=true'
DSSText.Command = 'set DIVerbose=true'
DSSText.Command = 'closeDI'

DSSSolution.Solve()#Solve power flow


# power and losses

# In[236]:


#Power and Losses
kW_BC = DSSCircuit.TotalPower[0] #in kW
kvar_BC = DSSCircuit.TotalPower[1] #in kVAr
kW_Loss_BC = DSSCircuit.Losses[0]/1000 #property returns values in W, here stored in kW
kvar_Loss_BC = DSSCircuit.Losses[1]/1000 #property returns values in VAr, here stored in kVAr
print("Total kW delivered to the network: %.3f kW" %kW_BC)
print("Total kVAr delivered to the network: %.3f kvar" %kvar_BC)
print("Total active losses: %.3f kW" %kW_Loss_BC)
print("Percent losses: %.3f" %abs(((kW_Loss_BC/kW_BC)*100)) + "%")
print("Total reactive losses: %.3f kVAr" %kvar_Loss_BC)


# load power

# In[265]:


Load_kW = np.zeros((len(Loadnames), 24))
Load_kvar = np.zeros((len(Loadnames), 24))

for h in range(24):
    DSSSolution.Solve()   # ou o Solve que você usa no loop
    for i, load in enumerate(Loadnames):
        DSSCircuit.SetActiveElement('load.%s' % load)
        p = DSSCircuit.ActiveElement.Powers   # [P1, Q1, P2, Q2, ...]
        Load_kW[i, h] = sum(p[0::2])
        Load_kvar[i, h] = sum(p[1::2])

#each dataframe has a column associated with each load and 24 lines
dfLoad_kW = pd.DataFrame(np.vstack(Load_kW[:,:].T),columns=Loadnames)
dfLoad_kvar = pd.DataFrame(np.vstack(Load_kvar[:,:].T),columns=Loadnames)



ax = dfLoad_kW.plot(figsize=(6,3))
plt.title('Load active power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfLoad_kvar.plot(figsize=(6,3))
plt.title('Load reactive power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)
plt.show()


# voltage exceptions

# In[238]:


#Voltage
# DSSCircuit.AllNodeVmagPUByPhase: gets per unit line-ground voltage magnitudes for each Bus 
#(same order as returned by DSSCircuit.AllNodeNamesByPhase)
nodesA_filtered = []
busVpuA_BC_filtered = []
nodesB_filtered = []
busVpuB_BC_filtered = []
nodesC_filtered = []
busVpuC_BC_filtered = []

busVpuA_BC=(DSSCircuit.AllNodeVmagPUByPhase(1))#phase 1
nodesA=(DSSCircuit.AllNodeNamesByPhase(1))#phase 1
for node, voltage in zip(nodesA, busVpuA_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesA_filtered.append(node)
        busVpuA_BC_filtered.append(voltage)

busVpuB_BC=(DSSCircuit.AllNodeVmagPUByPhase(2))#phase 2
nodesB=(DSSCircuit.AllNodeNamesByPhase(2))#phase 2
for node, voltage in zip(nodesB, busVpuB_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesB_filtered.append(node)
        busVpuB_BC_filtered.append(voltage)

busVpuC_BC=(DSSCircuit.AllNodeVmagPUByPhase(3))#phase 3
nodesC=(DSSCircuit.AllNodeNamesByPhase(3))#phase 3
for node, voltage in zip(nodesC, busVpuC_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesC_filtered.append(node)
        busVpuC_BC_filtered.append(voltage)

#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Voltage at each node')

plt.subplot(1,3,1)
plt.title('Phase 1')
plt.scatter(nodesA_filtered,busVpuA_BC_filtered)
plt.xticks(rotation=90)

plt.subplot(1,3,2)
plt.title('Phase 2')
plt.scatter(nodesB_filtered,busVpuB_BC_filtered,color='g')
plt.xticks(rotation=90)

plt.subplot(1,3,3)
plt.title('Phase 3')
plt.scatter(nodesC_filtered,busVpuC_BC_filtered, color='r')
plt.xticks(rotation=90)

plt.show()


# tranformer amps

# In[239]:


#This function gets transformer current data:all phases current magnitude at HV(wdg1) side winding,
# all phases Amps loading at HV side 

#List of transformers (excluding the voltage regulators)
onlytrafo = [trafo for trafo in Trafonames if not trafo.startswith('reg')]

#Initialize variables
All_Wdg_Amp = np.zeros((len(onlytrafo),24))#to store all phases winding currents at HV and LV sides in complex form (24 entries for each three phase transformer)
Transf_Wdg1_Amps = np.zeros((len(onlytrafo),3))#to store all phases current magnitude at HV side winding )   
Transf_Amps_loading = np.zeros((len(onlytrafo),3))#to store all phases Amps loading at HV side 
Transf_Max_Amps_loading = np.zeros((len(onlytrafo)))#to store maximun amps loading at HV side (the maximun of the three phases)       
#------------------------------
for itrafo, trafo in enumerate(onlytrafo):
          DSSCircuit.SetActiveElement('Transformer.%s' %(trafo))
          DSSCircuit.Transformers.Name = trafo
          DSSCircuit.Transformers.Wdg = 1
          amp_rate = DSSCircuit.ActiveElement.NormalAmps#get Normal ampere rating (OpenDSS defines it for Winding 1)
          All_Wdg_Amp[itrafo,:] = DSSCircuit.Transformers.WdgCurrents#get all winding currents at HV and LV sides in complex form  
          Transf_Wdg1_Amps[itrafo,0]=(np.sqrt(All_Wdg_Amp[itrafo,0]**2+All_Wdg_Amp[itrafo,1]**2))#HV side Wdg current , phase 1
          Transf_Wdg1_Amps[itrafo,1]=(np.sqrt(All_Wdg_Amp[itrafo,8]**2+All_Wdg_Amp[itrafo,9]**2)) #HV side Wdg current , phase 2
          Transf_Wdg1_Amps[itrafo,2]=(np.sqrt(All_Wdg_Amp[itrafo,16]**2+All_Wdg_Amp[itrafo,17]**2))#HV side Wdg current , phase 3

          Transf_Amps_loading[itrafo,0]=Transf_Wdg1_Amps[itrafo,0]/amp_rate #HV side Wdg current loading, phase 1 
          Transf_Amps_loading[itrafo,1]=Transf_Wdg1_Amps[itrafo,1]/amp_rate #HV side Wdg current loading, phase 2
          Transf_Amps_loading[itrafo,2]=Transf_Wdg1_Amps[itrafo,2]/amp_rate #HV side Wdg current loading, phase 3

#Create figure
plt.figure(figsize=(4,2))
plt.suptitle('Transformer Amps Loading',fontsize=9)

X = range(0,len(onlytrafo))#0 1 2 3 ... len(onlytrafo)-1
X = np.array(X) 
bar_width = 0.2

plt.bar(X - bar_width,Transf_Amps_loading[:,0],width=bar_width, label='Phase 1')
plt.bar(X,Transf_Amps_loading[:,1],width=bar_width, label='Phase 2')
plt.bar(X +  bar_width,Transf_Amps_loading[:,2],width=bar_width, label='Phase 3')
plt.xticks(X, onlytrafo)
plt.ylabel("pu",fontsize="small")
plt.legend(fontsize=4)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.legend()
plt.show()


# lineam amps
# 

# In[240]:


Line_Max_Amp = np.zeros((len(Linenames)))
for iline, line in enumerate(Linenames):
        DSSCircuit.SetActiveElement('line.%s' %(line))
        amp_rate = DSSCircuit.ActiveElement.NormalAmps
        Line_Max_Amp[iline] = max(DSSCircuit.ActiveElement.CurrentsMagAng[0:12:2])/amp_rate

#Creat e figure
plt.figure(figsize=(4,2))
plt.title('Lines Amps Loading (Maximun of the three phases)',fontsize=9)
plt.scatter(Linenames,Line_Max_Amp, s=10)
plt.ylabel("pu",fontsize="small")
plt.xticks(rotation=90)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.ylim(min(Line_Max_Amp)-0.5, max(Line_Max_Amp) + 0.5)
plt.show()


# substation

# In[241]:


#*******---------Results for the substation
Total_Act_Power = DSSCircuit.TotalPower[0]
Total_React_Power = DSSCircuit.TotalPower[1]
Total_Act_Losses = DSSCircuit.Losses[0]
Total_React_Losses = DSSCircuit.Losses[1]

print("Total Active Power:", Total_Act_Power)
print("Total Reactive Power:", Total_React_Power)
print("Total Active Losses:", Total_Act_Losses)
print("Total Reactive Losses:", Total_React_Losses)



# In[242]:


#*******---------Results for the substation
Total_Act_Power = []
Total_React_Power = []
Total_Act_Losses = []
Total_React_Losses = []

for h in range(24):
    DSSSolution.Solve()
    Total_Act_Power.append(abs(DSSCircuit.TotalPower[0]))
    Total_React_Power.append(abs(DSSCircuit.TotalPower[1]))
    Total_Act_Losses.append(DSSCircuit.Losses[0] / 1000)   # W to kW
    Total_React_Losses.append(DSSCircuit.Losses[1] / 1000) # var to kvar
#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Power at the substation')

#Active power
plt.subplot(1,3,1)
plt.plot(Total_Act_Power)
plt.title('Circuit active power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Reactive power
plt.subplot(1,3,2)
plt.plot(Total_React_Power)
plt.title('Circuit reactive power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Losses
# Calculate the percentage of total active losses to total active power
percentage_losses = [abs(loss / power) * 100 for loss, power in zip(Total_Act_Losses, Total_Act_Power)]

plt.subplot(1,3,3)
plt.plot(percentage_losses)
plt.title('Circuit total active losses',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("%",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

plt.show()


# ### Simulação 3
# 
# **PV true, loadmult=1**
# 
# ```text
# reset
# Allelements
# prepararcargas
# pvpsys
# solve
# power n losses
# loadpower
# voltageexceptions
# tranformeramps
# line amps
# substation
# ```

# In[243]:


DSSText.Command = 'reset'
DSSText.Command = 'Clear'
DSSText.Command = 'Compile ' + mydir + '/ieee37.dss'

Elenames = DSSCircuit.AllElementNames
Loadnames = DSSCircuit.Loads.AllNames
Busnames = DSSCircuit.AllBusNames
Trafonames = DSSCircuit.Transformers.AllNames
Linenames = DSSCircuit.Lines.AllNames


# all elements

# In[244]:


# Get all element names and store in variant array of strings
Elenames = DSSCircuit.AllElementNames
print('List of elements')
print ('Total:' +  str(len(Elenames)))
print(Elenames)

# Get all load names and store in variant array of strings
Loadnames = DSSCircuit.Loads.AllNames
print('List of Loads')
print ('Total:' +  str(len(Loadnames)))
print(Loadnames)

# Get all bus names and store in variant array of strings
Busnames = DSSCircuit.AllBusNames
print('List of Buses')
print ('Total:' +  str(len(Busnames)))
print(Busnames)

# Get all transformers names and store in variant array of strings
Trafonames = DSSCircuit.Transformers.AllNames
print('List of Transformers')
print ('Total:' +  str(len(Trafonames)))
print(Trafonames)

# Get all line names and store in variant array of strings
Linenames = DSSCircuit.Lines.AllNames
print('List of Lines')
print ('Total:' +  str(len(Linenames)))
print(Linenames)


# prepararcargas

# In[245]:


# industriais (os outros são residenciais), em minúsculo
ind_loads = ['s701a', 's701b', 's701c', 's728', 's737a', 's738a']

resd_profile = [0.45, 0.40, 0.37, 0.35, 0.35, 0.40, 0.55, 0.65, 0.60, 0.50, 0.45, 0.45,
                0.50, 0.48, 0.45, 0.45, 0.50, 0.65, 0.85, 0.95, 1.00, 0.95, 0.80, 0.60]

ind_profile = [0.30, 0.28, 0.27, 0.27, 0.30, 0.35, 0.50, 0.70, 0.88, 0.95, 1.00, 1.00,
               0.90, 0.95, 1.00, 0.98, 0.92, 0.80, 0.65, 0.50, 0.42, 0.38, 0.34, 0.32]

# Criar os loadshapes
DSSCircuit.LoadShapes.New('resd_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = resd_profile

DSSCircuit.LoadShapes.New('ind_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = ind_profile

# Atribuir aos loads
for load in Loadnames:
    DSSCircuit.SetActiveElement('load.%s' % load)
    if load.lower() in ind_loads:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'ind_loadshape'
    else:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'resd_loadshape'


# pvp sys

# In[246]:


#Define curves fo the PV System: TempxPerature x Output Power(pu) and Output Power(pu) x Inversor efficiency
#(there is no irradiance curce because it won´t be a daily simulation)
DSSText.Command = 'New XYcurve.PvsT npts=4 xarray=[0 25 75 100] yarray=[1.2 1 .8 .6]'


DSSText.Command = 'New XYcurve.Effic npts=4 xarray=[.1 .2 .4 1] yarray=[0.86 .9 .93 .97]'


DSSText.Command = 'New loadshape.Irrad npts=24 interval=1  mult=[0 0 0 0 0 0 .1 .2 .3 .5 .8 .9 1.0 1.0 .99 .9 .7 .4 .1 0 0 0 0 0] '


DSSText.Command = 'New Tshape.Temp npts=24 interval=1 temp=[25 25 25 25 25 25 25 25 35 40 45 50 60 60 55 40 35 30 25 25 25 25 25 25]'
#Install the PV System (no transformer will be used to connect the system to the bus)


DSSText.Command = 'New PVSystem.PV_1 phases=3 bus1=728.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_2 phases=3 bus1=733.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_3 phases=3 bus1=737.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_4 phases=3 bus1=740.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_5 phases=3 bus1=718.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_6 phases=3 bus1=720.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_7 phases=3 bus1=722.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_8 phases=3 bus1=742.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'


# solve

# In[247]:


DSSText.Command = 'reset'

DSSText.Command = 'set normvminpu=0.93'
DSSText.Command = 'set normvmaxpu=1.05'

#Configure power flow options

#DSSText.Command = 'set controlmode=static'
DSSText.Command = 'set mode=daily'
DSSText.Command = 'set number=24'
DSSText.Command = 'set steps=1h'
DSSText.Command = 'set DemandInterval=true'
DSSText.Command = 'set overloadreport=true'
DSSText.Command = 'set voltexceptionreport=true'
DSSText.Command = 'set DIVerbose=true'
DSSText.Command = 'closeDI'

DSSSolution.Solve()#Solve power flow


# power lossses

# In[248]:


#Power and Losses
kW_BC = DSSCircuit.TotalPower[0] #in kW
kvar_BC = DSSCircuit.TotalPower[1] #in kVAr
kW_Loss_BC = DSSCircuit.Losses[0]/1000 #property returns values in W, here stored in kW
kvar_Loss_BC = DSSCircuit.Losses[1]/1000 #property returns values in VAr, here stored in kVAr
print("Total kW delivered to the network: %.3f kW" %kW_BC)
print("Total kVAr delivered to the network: %.3f kvar" %kvar_BC)
print("Total active losses: %.3f kW" %kW_Loss_BC)
print("Percent losses: %.3f" %abs(((kW_Loss_BC/kW_BC)*100)) + "%")
print("Total reactive losses: %.3f kVAr" %kvar_Loss_BC)


# loadpower 

# In[249]:


Load_kW = np.zeros((len(Loadnames), 24))
Load_kvar = np.zeros((len(Loadnames), 24))

for h in range(24):
    DSSSolution.SolveSnap()   # ou o Solve que você usa no loop
    for i, load in enumerate(Loadnames):
        DSSCircuit.SetActiveElement('load.%s' % load)
        p = DSSCircuit.ActiveElement.Powers   # [P1, Q1, P2, Q2, ...]
        Load_kW[i, h] = sum(p[0::2])
        Load_kvar[i, h] = sum(p[1::2])

#each dataframe has a column associated with each load and 24 lines
dfLoad_kW = pd.DataFrame(np.vstack(Load_kW[:,:].T),columns=Loadnames)
dfLoad_kvar = pd.DataFrame(np.vstack(Load_kvar[:,:].T),columns=Loadnames)



ax = dfLoad_kW.plot(figsize=(6,3))
plt.title('Load active power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfLoad_kvar.plot(figsize=(6,3))
plt.title('Load reactive power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)
plt.show()


# voltage excpetions

# In[250]:


#Voltage
# DSSCircuit.AllNodeVmagPUByPhase: gets per unit line-ground voltage magnitudes for each Bus 
#(same order as returned by DSSCircuit.AllNodeNamesByPhase)
nodesA_filtered = []
busVpuA_BC_filtered = []
nodesB_filtered = []
busVpuB_BC_filtered = []
nodesC_filtered = []
busVpuC_BC_filtered = []

busVpuA_BC=(DSSCircuit.AllNodeVmagPUByPhase(1))#phase 1
nodesA=(DSSCircuit.AllNodeNamesByPhase(1))#phase 1
for node, voltage in zip(nodesA, busVpuA_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesA_filtered.append(node)
        busVpuA_BC_filtered.append(voltage)

busVpuB_BC=(DSSCircuit.AllNodeVmagPUByPhase(2))#phase 2
nodesB=(DSSCircuit.AllNodeNamesByPhase(2))#phase 2
for node, voltage in zip(nodesB, busVpuB_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesB_filtered.append(node)
        busVpuB_BC_filtered.append(voltage)

busVpuC_BC=(DSSCircuit.AllNodeVmagPUByPhase(3))#phase 3
nodesC=(DSSCircuit.AllNodeNamesByPhase(3))#phase 3
for node, voltage in zip(nodesC, busVpuC_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesC_filtered.append(node)
        busVpuC_BC_filtered.append(voltage)

#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Voltage at each node')

plt.subplot(1,3,1)
plt.title('Phase 1')
plt.scatter(nodesA_filtered,busVpuA_BC_filtered)
plt.xticks(rotation=90)

plt.subplot(1,3,2)
plt.title('Phase 2')
plt.scatter(nodesB_filtered,busVpuB_BC_filtered,color='g')
plt.xticks(rotation=90)

plt.subplot(1,3,3)
plt.title('Phase 3')
plt.scatter(nodesC_filtered,busVpuC_BC_filtered, color='r')
plt.xticks(rotation=90)

plt.show()


# transformaer amps

# In[251]:


#This function gets transformer current data:all phases current magnitude at HV(wdg1) side winding,
# all phases Amps loading at HV side 

#List of transformers (excluding the voltage regulators)
onlytrafo = [trafo for trafo in Trafonames if not trafo.startswith('reg')]

#Initialize variables
All_Wdg_Amp = np.zeros((len(onlytrafo),24))#to store all phases winding currents at HV and LV sides in complex form (24 entries for each three phase transformer)
Transf_Wdg1_Amps = np.zeros((len(onlytrafo),3))#to store all phases current magnitude at HV side winding )   
Transf_Amps_loading = np.zeros((len(onlytrafo),3))#to store all phases Amps loading at HV side 
Transf_Max_Amps_loading = np.zeros((len(onlytrafo)))#to store maximun amps loading at HV side (the maximun of the three phases)       
#------------------------------
for itrafo, trafo in enumerate(onlytrafo):
          DSSCircuit.SetActiveElement('Transformer.%s' %(trafo))
          DSSCircuit.Transformers.Name = trafo
          DSSCircuit.Transformers.Wdg = 1
          amp_rate = DSSCircuit.ActiveElement.NormalAmps#get Normal ampere rating (OpenDSS defines it for Winding 1)
          All_Wdg_Amp[itrafo,:] = DSSCircuit.Transformers.WdgCurrents#get all winding currents at HV and LV sides in complex form  
          Transf_Wdg1_Amps[itrafo,0]=(np.sqrt(All_Wdg_Amp[itrafo,0]**2+All_Wdg_Amp[itrafo,1]**2))#HV side Wdg current , phase 1
          Transf_Wdg1_Amps[itrafo,1]=(np.sqrt(All_Wdg_Amp[itrafo,8]**2+All_Wdg_Amp[itrafo,9]**2)) #HV side Wdg current , phase 2
          Transf_Wdg1_Amps[itrafo,2]=(np.sqrt(All_Wdg_Amp[itrafo,16]**2+All_Wdg_Amp[itrafo,17]**2))#HV side Wdg current , phase 3

          Transf_Amps_loading[itrafo,0]=Transf_Wdg1_Amps[itrafo,0]/amp_rate #HV side Wdg current loading, phase 1 
          Transf_Amps_loading[itrafo,1]=Transf_Wdg1_Amps[itrafo,1]/amp_rate #HV side Wdg current loading, phase 2
          Transf_Amps_loading[itrafo,2]=Transf_Wdg1_Amps[itrafo,2]/amp_rate #HV side Wdg current loading, phase 3

#Create figure
plt.figure(figsize=(4,2))
plt.suptitle('Transformer Amps Loading',fontsize=9)

X = range(0,len(onlytrafo))#0 1 2 3 ... len(onlytrafo)-1
X = np.array(X) 
bar_width = 0.2

plt.bar(X - bar_width,Transf_Amps_loading[:,0],width=bar_width, label='Phase 1')
plt.bar(X,Transf_Amps_loading[:,1],width=bar_width, label='Phase 2')
plt.bar(X +  bar_width,Transf_Amps_loading[:,2],width=bar_width, label='Phase 3')
plt.xticks(X, onlytrafo)
plt.ylabel("pu",fontsize="small")
plt.legend(fontsize=4)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.legend()
plt.show()


# line ampps

# In[252]:


Line_Max_Amp = np.zeros((len(Linenames)))
for iline, line in enumerate(Linenames):
        DSSCircuit.SetActiveElement('line.%s' %(line))
        amp_rate = DSSCircuit.ActiveElement.NormalAmps
        Line_Max_Amp[iline] = max(DSSCircuit.ActiveElement.CurrentsMagAng[0:12:2])/amp_rate

#Creat e figure
plt.figure(figsize=(4,2))
plt.title('Lines Amps Loading (Maximun of the three phases)',fontsize=9)
plt.scatter(Linenames,Line_Max_Amp, s=10)
plt.ylabel("pu",fontsize="small")
plt.xticks(rotation=90)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.ylim(min(Line_Max_Amp)-0.5, max(Line_Max_Amp) + 0.5)
plt.show()


# substation

# In[253]:


#*******---------Results for the substation
Total_Act_Power = []
Total_React_Power = []
Total_Act_Losses = []
Total_React_Losses = []

for h in range(24):
    DSSSolution.Solve()
    Total_Act_Power.append(abs(DSSCircuit.TotalPower[0]))
    Total_React_Power.append(abs(DSSCircuit.TotalPower[1]))
    Total_Act_Losses.append(DSSCircuit.Losses[0] / 1000)   # W to kW
    Total_React_Losses.append(DSSCircuit.Losses[1] / 1000) # var to kvar
#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Power at the substation')

#Active power
plt.subplot(1,3,1)
plt.plot(Total_Act_Power)
plt.title('Circuit active power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Reactive power
plt.subplot(1,3,2)
plt.plot(Total_React_Power)
plt.title('Circuit reactive power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Losses
# Calculate the percentage of total active losses to total active power
percentage_losses = [abs(loss / power) * 100 for loss, power in zip(Total_Act_Losses, Total_Act_Power)]

plt.subplot(1,3,3)
plt.plot(percentage_losses)
plt.title('Circuit total active losses',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("%",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

plt.show()


# ### Simulação 4
# 
# **PV true, loadmult=0.2**
# 
# ```text
# reset
# Allelements
# prepararcargas
# pvpsys
# solve
# power n losses
# loadpower
# voltageexceptions
# tranformeramps
# line amps
# substation
# ```
# 

# reet
# 

# In[254]:


DSSText.Command = 'reset'
DSSText.Command = 'Clear'

DSSText.Command = 'Compile ' + mydir + '/ieee37.dss'

Elenames = DSSCircuit.AllElementNames
Loadnames = DSSCircuit.Loads.AllNames
Busnames = DSSCircuit.AllBusNames
Trafonames = DSSCircuit.Transformers.AllNames
Linenames = DSSCircuit.Lines.AllNames


# all elemtents

# In[255]:


# Get all element names and store in variant array of strings
Elenames = DSSCircuit.AllElementNames
print('List of elements')
print ('Total:' +  str(len(Elenames)))
print(Elenames)

# Get all load names and store in variant array of strings
Loadnames = DSSCircuit.Loads.AllNames
print('List of Loads')
print ('Total:' +  str(len(Loadnames)))
print(Loadnames)

# Get all bus names and store in variant array of strings
Busnames = DSSCircuit.AllBusNames
print('List of Buses')
print ('Total:' +  str(len(Busnames)))
print(Busnames)

# Get all transformers names and store in variant array of strings
Trafonames = DSSCircuit.Transformers.AllNames
print('List of Transformers')
print ('Total:' +  str(len(Trafonames)))
print(Trafonames)

# Get all line names and store in variant array of strings
Linenames = DSSCircuit.Lines.AllNames
print('List of Lines')
print ('Total:' +  str(len(Linenames)))
print(Linenames)


# preparar cargas 

# In[256]:


# industriais (os outros são residenciais), em minúsculo
ind_loads = ['s701a', 's701b', 's701c', 's728', 's737a', 's738a']

resd_profile = [0.45, 0.40, 0.37, 0.35, 0.35, 0.40, 0.55, 0.65, 0.60, 0.50, 0.45, 0.45,
                0.50, 0.48, 0.45, 0.45, 0.50, 0.65, 0.85, 0.95, 1.00, 0.95, 0.80, 0.60]

ind_profile = [0.30, 0.28, 0.27, 0.27, 0.30, 0.35, 0.50, 0.70, 0.88, 0.95, 1.00, 1.00,
               0.90, 0.95, 1.00, 0.98, 0.92, 0.80, 0.65, 0.50, 0.42, 0.38, 0.34, 0.32]

# Criar os loadshapes
DSSCircuit.LoadShapes.New('resd_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = resd_profile

DSSCircuit.LoadShapes.New('ind_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = ind_profile

# Atribuir aos loads
for load in Loadnames:
    DSSCircuit.SetActiveElement('load.%s' % load)
    if load.lower() in ind_loads:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'ind_loadshape'
    else:
        DSSCircuit.ActiveElement.Properties('daily').Val = 'resd_loadshape'


# pvp sys

# In[257]:


#Define curves fo the PV System: TempxPerature x Output Power(pu) and Output Power(pu) x Inversor efficiency
#(there is no irradiance curce because it won´t be a daily simulation)
DSSText.Command = 'New XYcurve.PvsT npts=4 xarray=[0 25 75 100] yarray=[1.2 1 .8 .6]'


DSSText.Command = 'New XYcurve.Effic npts=4 xarray=[.1 .2 .4 1] yarray=[0.86 .9 .93 .97]'


DSSText.Command = 'New loadshape.Irrad npts=24 interval=1  mult=[0 0 0 0 0 0 .1 .2 .3 .5 .8 .9 1.0 1.0 .99 .9 .7 .4 .1 0 0 0 0 0] '


DSSText.Command = 'New Tshape.Temp npts=24 interval=1 temp=[25 25 25 25 25 25 25 25 35 40 45 50 60 60 55 40 35 30 25 25 25 25 25 25]'
#Install the PV System (no transformer will be used to connect the system to the bus)


DSSText.Command = 'New PVSystem.PV_1 phases=3 bus1=728.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_2 phases=3 bus1=733.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_3 phases=3 bus1=737.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_4 phases=3 bus1=740.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_5 phases=3 bus1=718.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_6 phases=3 bus1=720.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_7 phases=3 bus1=722.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'
DSSText.Command = 'New PVSystem.PV_8 phases=3 bus1=742.1.2.3 kv=4.8 conn=delta irrad=1.0 pmpp=307.125 kva=340 temperature=25 pf=1 %cutin=0.05 %cutout=0.05 effcurve=Effic P-tcurve=PvsT Daily=Irrad Tdaily=Temp'


# solve

# In[258]:


DSSText.Command = 'set loadmult=0.2'

DSSText.Command = 'set normvminpu=0.93'
DSSText.Command = 'set normvmaxpu=1.05'

#Configure power flow options

#DSSText.Command = 'set controlmode=static'
DSSText.Command = 'set mode=daily'
DSSText.Command = 'set number=24'
DSSText.Command = 'set steps=1h'
DSSText.Command = 'set DemandInterval=true'
DSSText.Command = 'set overloadreport=true'
DSSText.Command = 'set voltexceptionreport=true'
DSSText.Command = 'set DIVerbose=true'
DSSText.Command = 'closeDI'

DSSSolution.Solve()#Solve power flow


# power and l osses 

# In[259]:


#Power and Losses
kW_BC = DSSCircuit.TotalPower[0] #in kW
kvar_BC = DSSCircuit.TotalPower[1] #in kVAr
kW_Loss_BC = DSSCircuit.Losses[0]/1000 #property returns values in W, here stored in kW
kvar_Loss_BC = DSSCircuit.Losses[1]/1000 #property returns values in VAr, here stored in kVAr
print("Total kW delivered to the network: %.3f kW" %kW_BC)
print("Total kVAr delivered to the network: %.3f kvar" %kvar_BC)
print("Total active losses: %.3f kW" %kW_Loss_BC)
print("Percent losses: %.3f" %abs(((kW_Loss_BC/kW_BC)*100)) + "%")
print("Total reactive losses: %.3f kVAr" %kvar_Loss_BC)


# load powqer 

# In[260]:


Load_kW = np.zeros((len(Loadnames), 24))
Load_kvar = np.zeros((len(Loadnames), 24))

for h in range(24):
    DSSSolution.SolveSnap()   # ou o Solve que você usa no loop
    for i, load in enumerate(Loadnames):
        DSSCircuit.SetActiveElement('load.%s' % load)
        p = DSSCircuit.ActiveElement.Powers   # [P1, Q1, P2, Q2, ...]
        Load_kW[i, h] = sum(p[0::2])
        Load_kvar[i, h] = sum(p[1::2])

#each dataframe has a column associated with each load and 24 lines
dfLoad_kW = pd.DataFrame(np.vstack(Load_kW[:,:].T),columns=Loadnames)
dfLoad_kvar = pd.DataFrame(np.vstack(Load_kvar[:,:].T),columns=Loadnames)



ax = dfLoad_kW.plot(figsize=(6,3))
plt.title('Load active power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfLoad_kvar.plot(figsize=(6,3))
plt.title('Load reactive power',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)
plt.show()


# voltagfe execepoitioonsa

# In[261]:


#Voltage
# DSSCircuit.AllNodeVmagPUByPhase: gets per unit line-ground voltage magnitudes for each Bus 
#(same order as returned by DSSCircuit.AllNodeNamesByPhase)
nodesA_filtered = []
busVpuA_BC_filtered = []
nodesB_filtered = []
busVpuB_BC_filtered = []
nodesC_filtered = []
busVpuC_BC_filtered = []

busVpuA_BC=(DSSCircuit.AllNodeVmagPUByPhase(1))#phase 1
nodesA=(DSSCircuit.AllNodeNamesByPhase(1))#phase 1
for node, voltage in zip(nodesA, busVpuA_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesA_filtered.append(node)
        busVpuA_BC_filtered.append(voltage)

busVpuB_BC=(DSSCircuit.AllNodeVmagPUByPhase(2))#phase 2
nodesB=(DSSCircuit.AllNodeNamesByPhase(2))#phase 2
for node, voltage in zip(nodesB, busVpuB_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesB_filtered.append(node)
        busVpuB_BC_filtered.append(voltage)

busVpuC_BC=(DSSCircuit.AllNodeVmagPUByPhase(3))#phase 3
nodesC=(DSSCircuit.AllNodeNamesByPhase(3))#phase 3
for node, voltage in zip(nodesC, busVpuC_BC):#remove voltage regulators
    if not node.startswith("reg"):
        nodesC_filtered.append(node)
        busVpuC_BC_filtered.append(voltage)

#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Voltage at each node')

plt.subplot(1,3,1)
plt.title('Phase 1')
plt.scatter(nodesA_filtered,busVpuA_BC_filtered)
plt.xticks(rotation=90)

plt.subplot(1,3,2)
plt.title('Phase 2')
plt.scatter(nodesB_filtered,busVpuB_BC_filtered,color='g')
plt.xticks(rotation=90)

plt.subplot(1,3,3)
plt.title('Phase 3')
plt.scatter(nodesC_filtered,busVpuC_BC_filtered, color='r')
plt.xticks(rotation=90)

plt.show()


# tranformer amps

# In[262]:


#This function gets transformer current data:all phases current magnitude at HV(wdg1) side winding,
# all phases Amps loading at HV side 

#List of transformers (excluding the voltage regulators)
onlytrafo = [trafo for trafo in Trafonames if not trafo.startswith('reg')]

#Initialize variables
All_Wdg_Amp = np.zeros((len(onlytrafo),24))#to store all phases winding currents at HV and LV sides in complex form (24 entries for each three phase transformer)
Transf_Wdg1_Amps = np.zeros((len(onlytrafo),3))#to store all phases current magnitude at HV side winding )   
Transf_Amps_loading = np.zeros((len(onlytrafo),3))#to store all phases Amps loading at HV side 
Transf_Max_Amps_loading = np.zeros((len(onlytrafo)))#to store maximun amps loading at HV side (the maximun of the three phases)       
#------------------------------
for itrafo, trafo in enumerate(onlytrafo):
          DSSCircuit.SetActiveElement('Transformer.%s' %(trafo))
          DSSCircuit.Transformers.Name = trafo
          DSSCircuit.Transformers.Wdg = 1
          amp_rate = DSSCircuit.ActiveElement.NormalAmps#get Normal ampere rating (OpenDSS defines it for Winding 1)
          All_Wdg_Amp[itrafo,:] = DSSCircuit.Transformers.WdgCurrents#get all winding currents at HV and LV sides in complex form  
          Transf_Wdg1_Amps[itrafo,0]=(np.sqrt(All_Wdg_Amp[itrafo,0]**2+All_Wdg_Amp[itrafo,1]**2))#HV side Wdg current , phase 1
          Transf_Wdg1_Amps[itrafo,1]=(np.sqrt(All_Wdg_Amp[itrafo,8]**2+All_Wdg_Amp[itrafo,9]**2)) #HV side Wdg current , phase 2
          Transf_Wdg1_Amps[itrafo,2]=(np.sqrt(All_Wdg_Amp[itrafo,16]**2+All_Wdg_Amp[itrafo,17]**2))#HV side Wdg current , phase 3

          Transf_Amps_loading[itrafo,0]=Transf_Wdg1_Amps[itrafo,0]/amp_rate #HV side Wdg current loading, phase 1 
          Transf_Amps_loading[itrafo,1]=Transf_Wdg1_Amps[itrafo,1]/amp_rate #HV side Wdg current loading, phase 2
          Transf_Amps_loading[itrafo,2]=Transf_Wdg1_Amps[itrafo,2]/amp_rate #HV side Wdg current loading, phase 3

#Create figure
plt.figure(figsize=(4,2))
plt.suptitle('Transformer Amps Loading',fontsize=9)

X = range(0,len(onlytrafo))#0 1 2 3 ... len(onlytrafo)-1
X = np.array(X) 
bar_width = 0.2

plt.bar(X - bar_width,Transf_Amps_loading[:,0],width=bar_width, label='Phase 1')
plt.bar(X,Transf_Amps_loading[:,1],width=bar_width, label='Phase 2')
plt.bar(X +  bar_width,Transf_Amps_loading[:,2],width=bar_width, label='Phase 3')
plt.xticks(X, onlytrafo)
plt.ylabel("pu",fontsize="small")
plt.legend(fontsize=4)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.legend()
plt.show()


# line amps

# In[263]:


Line_Max_Amp = np.zeros((len(Linenames)))
for iline, line in enumerate(Linenames):
        DSSCircuit.SetActiveElement('line.%s' %(line))
        amp_rate = DSSCircuit.ActiveElement.NormalAmps
        Line_Max_Amp[iline] = max(DSSCircuit.ActiveElement.CurrentsMagAng[0:12:2])/amp_rate

#Creat e figure
plt.figure(figsize=(4,2))
plt.title('Lines Amps Loading (Maximun of the three phases)',fontsize=9)
plt.scatter(Linenames,Line_Max_Amp, s=10)
plt.ylabel("pu",fontsize="small")
plt.xticks(rotation=90)
plt.xticks(fontsize=8)
plt.yticks(fontsize=8)
plt.ylim(min(Line_Max_Amp)-0.5, max(Line_Max_Amp) + 0.5)

plt.show()


# substation

# In[264]:


#*******---------Results for the substation
Total_Act_Power = []
Total_React_Power = []
Total_Act_Losses = []
Total_React_Losses = []

for h in range(24):
    DSSSolution.Solve()
    Total_Act_Power.append(abs(DSSCircuit.TotalPower[0]))
    Total_React_Power.append(abs(DSSCircuit.TotalPower[1]))
    Total_Act_Losses.append(DSSCircuit.Losses[0] / 1000)   # W to kW
    Total_React_Losses.append(DSSCircuit.Losses[1] / 1000) # var to kvar
#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Power at the substation')

#Active power
plt.subplot(1,3,1)
plt.plot(Total_Act_Power)
plt.title('Circuit active power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kW",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Reactive power
plt.subplot(1,3,2)
plt.plot(Total_React_Power)
plt.title('Circuit reactive power',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("kvar",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

#Losses
# Calculate the percentage of total active losses to total active power
percentage_losses = [abs(loss / power) * 100 for loss, power in zip(Total_Act_Losses, Total_Act_Power)]

plt.subplot(1,3,3)
plt.plot(percentage_losses)
plt.title('Circuit total active losses',fontsize=9)
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("%",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

plt.show()


# ### Simulação 5
# 
# **PV true, loadmult=1, pmpp=x**
# 
# ```text
# reset
# Allelements
# prepararcargas
# pvpsys
# solve
# power n losses
# loadpower
# voltageexceptions
# tranformeramps
# line amps
# substation
# ```
