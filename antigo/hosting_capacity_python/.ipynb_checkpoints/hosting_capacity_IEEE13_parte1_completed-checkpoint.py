#!/usr/bin/env python
# coding: utf-8

# ## <b>OpenDSS</b><br>
# ### <b>Roadmap 13:</b>  Hosting Capacity (HC) - Part 1
# 
# ### <b>Objective:</b> 
# The objective of the HC roadmap series  is to introduce the process of hosting capacity (HC).
# You will apply the HC concepts to the IEEE 13 Node test feeder. The PyCharm project that will be opened for this roadmap will also be used in the next ones.
# 
# #### <b>References:</b> <br>
# DSS-Python: https://dss-extensions.org/DSS-Python/ and 
# https://opendss.epri.com/opendss_documentation.html<br>
# 
# Hosting Capacity: Paper “A Comprehensive Review on Recent Developments of Hosting Capacity Estimation and Optimization for Active Distribution Networks”<br>
# 
# Python Tutorials: <br>
#     Introdução à Computação com Python: um curso interativo:   
#     https://panda.ime.usp.br/cc110/static/cc110/index.html<br>
#     Matplotlib: https://matplotlib.org/<br>
#     Pandas: https://pandas.pydata.org/
# 

# #### 1. Install libraries

# In[2]:


get_ipython().system('pip install numpy')
get_ipython().system('pip install pypiwin32')
get_ipython().system('pip install pandas')
get_ipython().system('pip install matplotlib')
get_ipython().system('pip install dss-python')


# #### 2. Import libraries
# 

# In[3]:


import numpy as np    #np, mpl and pd serve as a nicknames
import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
import os
import dss #OpenDss Module


# #### 3. Define the path where files are located

# In[4]:


os.chdir('C:/Curso_OpenDSS/hosting_capacity')   # force going to the working folder (ADJUST FOR YOUR OWN PATH!)
mydir=os.getcwd()                          # mydir stores the working path
print(mydir)                               # just to check if things worked out


# #### 4. Initialize OpenDSS via dss-python module

# In[ ]:


dss_engine = dss.DSS
DSSText = dss_engine.Text                                                      
DSSCircuit = dss_engine.ActiveCircuit                                            
DSSSolution = dss_engine.ActiveCircuit.Solution                                      
ControlQueue = dss_engine.ActiveCircuit.CtrlQueue   


# #### 5. Compile master_IEEE13.dss file
# 
# Note that in in the dss file (IEEE13_loads.dss) , loads are not modeled for daily simulation.

# In[ ]:


DSSText.Command = 'Compile ' + mydir + '/master_IEEE13.dss'


# <img style="float: middle;" src="diagrama_IEEE13.png" width="40%">

# 
# #### 6. List circuit elements

# In[ ]:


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


# #### 7. Base Case: snapshot power flow, with no PV

# In[ ]:


#Configure power flow options
DSSText.Command = 'reset'
DSSText.Command = 'set controlmode=static'
DSSText.Command = 'set mode=snapshot' 

DSSSolution.Solve()


# #### 7.1 Results - Base Case

# In[ ]:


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


# ##### Unvervoltage and overvoltage are <font color='red'>planning limits</font>. 
# 
# <div class="alert alert-block alert-warning">
# In OpenDSS, parameters normvminpu and normvmaxpu are options for the active circuit. These values default to <b>0.95 and 1.05</b>, respectively. The following commands, when present in the Master_LVNTS.dss file, change the default values:<br>
#  . Set normvminpu=0.90<br>
#  . Set normvmaxpu=1.10
# 
# 
# 

# ##### Tranformer Amps loading is <font color='red'> a planning limit</font>
# The AMPS loading is a metric used as <font color='red'>a planning limit for loadability</font> of a distribution feeder (maximum current at the head of the feeder or in the substation transformer).
# 
# <font color='red'> Important remarks</font><br>
#         . The Amps loading is being related to the amperes in the first winding. It consists in dividing the current by the base to get per unit. The NormAmps property gives the normal ampere rating (base current) for PD elements (power delivery elements, like transformers). In OpenDSS, for transformers, NormAmps is defined for Winding 1, which is usually the HV for a 2-winding transformer (in this test system, all transformers are 2-winding). This is usually not a problem for a 2-winding transformer since the % overload should be the same for either winding (but it could be an issue for transformers with 3 or more windings).
#         . If the transformer is delta/wye and the load is unbalanced, it is necessary to be careful which current from openDSS to use. Normally, when one asks for the current, one gets the line current. But the rating (NormAmps) is being rated on the Delta winding, so it is mandatory to get the winding current or use the wye winding for the base. For most distribution planning problems, knowing the overload in the HV winding is generally adequate.
#         . The winding currents can be obtained through the DSSCircuit.Transformers.WdgCurrents, which gives the currents in the complex form; or by dividing the line currents obtained from DSSCircuit.ActiveElement.CurrentsMagAng by sqrt(3). 
# 

# In[ ]:


#Voltage
# DSSCircuit.AllNodeVmagPUByPhase: gets per unit line-ground voltage magnitudes for each Bus 
#(same order as returned by DSSCircuit.AllNodeNamesByPhase)

busVpuA_BC=(DSSCircuit.AllNodeVmagPUByPhase(1))#phase 1
nodesA=(DSSCircuit.AllNodeNamesByPhase(1))#phase 1

busVpuB_BC=(DSSCircuit.AllNodeVmagPUByPhase(2))#phase 2
nodesB=(DSSCircuit.AllNodeNamesByPhase(2))#phase 2

busVpuC_BC=(DSSCircuit.AllNodeVmagPUByPhase(3))#phase 3
nodesC=(DSSCircuit.AllNodeNamesByPhase(3))#phase 3

#Create figure
plt.figure(figsize=(15,4))
plt.suptitle('Voltage at each node')

plt.subplot(1,3,1)
plt.title('Phase 1')
plt.scatter(nodesA,busVpuA_BC)
plt.xticks(rotation=90)

plt.subplot(1,3,2)
plt.title('Phase 2')
plt.scatter(nodesB,busVpuB_BC,color='g')
plt.xticks(rotation=90)

plt.subplot(1,3,3)
plt.title('Phase 3')
plt.scatter(nodesC,busVpuC_BC, color='r')
plt.xticks(rotation=90)

plt.show()


# In[ ]:


#DSSCircuit.AllNodeVmagPUByPhase(1)
#DSSCircuit.AllNodeNames


# In[ ]:


# Transformers AMPS loading 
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


# In[ ]:


#DSSCircuit.Transformers.Name = 'substation'
#display(DSSCircuit.Transformers.WdgCurrents)


# #### 8. Scenario 1: daily simulation, with no PV

# #### 8.1 Prepare the loads to perform daily simulation

# In[ ]:


ind_loads=['Load.671', 'Load.646']#list of undustrial load, all others are residential

#load the residential profile file
# Initialize an empty list to store the values
resd_profile = []
#read the file
with open(mydir + '/resd_profile.csv', 'r') as file:
    for line in file:
        # Convert each line to a float and append it to the list
        resd_profile.append(float(line.strip()))

#load the industrial profile file
# Initialize an empty list to store the values
ind_profile = []
#read the file
with open(mydir + '/ind_profile.csv', 'r') as file:
    for line in file:
        # Convert each line to a float and append it to the list
        ind_profile.append(float(line.strip()))

#Create the loadshapes objetcs
#residential
DSSCircuit.LoadShapes.New('resd_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = resd_profile

#industrial
DSSCircuit.LoadShapes.New('ind_loadshape')
DSSCircuit.LoadShapes.Npts = 24
DSSCircuit.LoadShapes.HrInterval = 1
DSSCircuit.LoadShapes.Pmult = ind_profile

#Assign loadshape to load
for iload, load in enumerate (Loadnames):
    DSSCircuit.SetActiveElement('load.%s' %(load))
    if load in ind_loads:#industrial
        DSSCircuit.ActiveElement.Properties('daily').Val = str('ind_loadshape')
    else:#residential
        DSSCircuit.ActiveElement.Properties('daily').Val = str('resd_loadshape')


# #### 8.2 Run power flow hour by hour while retrieving data

# In[ ]:


#Configure power flow options
DSSText.Command = 'reset'
DSSText.Command = 'set controlmode=static'
DSSText.Command = 'set mode=daily' 
DSSText.Command = 'set stepsize=1h' 
DSSText.Command = 'set number=1' # this means that the Solve command will solve the power flow for one hour only, whenever it is called.

nodesA=(DSSCircuit.AllNodeNamesByPhase(1))#nodes in phase 1
nodesB=(DSSCircuit.AllNodeNamesByPhase(1))#nodes in phase 2
nodesC=(DSSCircuit.AllNodeNamesByPhase(1))#nodes in phase 3
# Inicialize variables to retrieve network data,
Total_Act_Power = [0 for i in range(24)]
Total_React_Power = [0 for i in range(24)]
Total_Act_Losses = [0 for i in range(24)]
Total_React_Losses = [0 for i in range(24)]
Load_Act_Power = [0 for i in range(24)]
Load_React_Power = [0 for i in range(24)]
busVpuA_SC1=[0 for i in range(24)]
busVpuB_SC1=[0 for i in range(24)]
busVpuC_SC1=[0 for i in range(24)]
All_Wdg_Amp = np.zeros((len(onlytrafo),24,24))#to store all phases winding currents at HV and LV sides in complex form (24 entries for each three phase transformer)

#Solve power flow hour by hour; retrieve data (voltage and trafos current) at each step
for h in range(24): #iterates throught 24 hours (1 to 24)

    DSSSolution.Solve() # solve power flow for the specific hour

    #Power injected, losses
    Total_Act_Power[h] = DSSCircuit.TotalPower[0] #in kW
    Total_React_Power[h] = DSSCircuit.TotalPower[1] #in kVAr
    Total_Act_Losses[h] = DSSCircuit.Losses[0]/1000 #property returns values in W, here stored in kW
    Total_React_Losses[h] = DSSCircuit.Losses[1]/1000 #property returns values in VAr, here stored in kVAr

    #Voltage
    busVpuA_SC1[h]=(DSSCircuit.AllNodeVmagPUByPhase(1))#phase 1
    busVpuB_SC1[h]=(DSSCircuit.AllNodeVmagPUByPhase(2))#phase 2
    busVpuC_SC1[h]=(DSSCircuit.AllNodeVmagPUByPhase(3))#phase 3

    #Transformer winding current
    for itrafo, trafo in enumerate(onlytrafo):
          DSSCircuit.Transformers.Name = trafo
          All_Wdg_Amp[itrafo,h,:] = DSSCircuit.Transformers.WdgCurrents#get all winding currents at HV and LV sides in complex form  
          #display(DSSCircuit.Transformers.WdgCurrents) 


# In[ ]:


#DSSCircuit.Transformers.Name = 'substation'
#DSSCircuit.Transformers.WdgCurrents
#display(onlytrafo)
#display(All_Wdg_Amp[1,:,:])


# #### 8.3. Results - Scenario 1

# In[ ]:


#-------Results for Energy
# Circuit kWh and Losses kWh
kWh_SC1 = np.sum(Total_Act_Power)
kVArh_SC1 = np.sum(Total_React_Power)
kWh_Loss_SC1 = np.sum(Total_Act_Losses) 
kVArh_Loss_SC1 = np.sum(Total_React_Losses)

print("Total kWh delivered to the network: %.3f kW" %kWh_SC1)
print("Total kVAr delivered to the network: %.3f kvar" %kVArh_SC1)
print("Total active losses: %.3f kW" %kWh_Loss_SC1)
print("Percent losses: %.3f" %abs(((kWh_Loss_SC1/kWh_SC1)*100)) + "%")
print("Total reactive losses %.3f kVAr" %kVArh_Loss_SC1)


# In[ ]:


#------Results for Voltage
#get node names
nodesA=(DSSCircuit.AllNodeNamesByPhase(1))#nodes in phase 1
nodesB=(DSSCircuit.AllNodeNamesByPhase(2))#nodes in phase 2
nodesC=(DSSCircuit.AllNodeNamesByPhase(3))#nodes in phase 3

#Each dataframes will have 24 rows and a column for voltages of each node
dfbusVpuA_SC1 = pd.DataFrame(np.row_stack(busVpuA_SC1),columns=nodesA)
dfbusVpuB_SC1 = pd.DataFrame(np.row_stack(busVpuB_SC1),columns=nodesB)
dfbusVpuC_SC1 = pd.DataFrame(np.row_stack(busVpuC_SC1),columns=nodesC)

#plots

ax = dfbusVpuA_SC1.plot(figsize=(6,3))
plt.title('Voltage at all nodes - phase 1',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("p.u.",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfbusVpuB_SC1.plot(figsize=(6,3))
plt.title('Voltage at all nodes - phase 2',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("p.u.",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfbusVpuC_SC1.plot(figsize=(6,3))
plt.title('Voltage at all nodes - phase 3',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("p.u.",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

plt.show()


# In[ ]:


#busVpuA_SC1
#nodesA


# ##### Homework: You should include the analysis for the transformers' Amps Loading<br>
# In the power flow loop, you will include the commands to retrieve the data. Then, in the Results section, you should plot the graphs.

# In[ ]:


#-----Results for Amps Loading
Transf_Wdg1_Amps = np.zeros((len(onlytrafo),24,3))#to store all phases current magnitude at HV side winding )   
Transf_Amps_loading = np.zeros((len(onlytrafo),24,3))#to store all phases Amps loading at HV side 
#Transf_Max_Amps_loading = np.zeros((len(onlytrafo),24))#to store maximun amps loading at HV side (the maximun of the three phases)       
#amp_rate=[0 for i in range(len(onlytrafo))]

#calculate Amps loading in pu for each transformer
for itrafo, trafo in enumerate(onlytrafo):
          DSSCircuit.SetActiveElement('Transformer.%s' %(trafo))
          amp_rate = DSSCircuit.ActiveElement.NormalAmps#get Normal ampere rating (OpenDSS defines it for Winding 1)
          Transf_Wdg1_Amps[itrafo,:,0]=(np.sqrt(All_Wdg_Amp[itrafo,:,0]**2+All_Wdg_Amp[itrafo,:,1]**2))#HV side Wdg current , phase 1
          Transf_Wdg1_Amps[itrafo,:,1]=(np.sqrt(All_Wdg_Amp[itrafo,:,8]**2+All_Wdg_Amp[itrafo,:,9]**2)) #HV side Wdg current , phase 2
          Transf_Wdg1_Amps[itrafo,:,2]=(np.sqrt(All_Wdg_Amp[itrafo,:,16]**2+All_Wdg_Amp[itrafo,:,17]**2))#HV side Wdg current , phase 3

          Transf_Amps_loading[itrafo,:,0]=Transf_Wdg1_Amps[itrafo,:,0]/amp_rate #HV side Wdg current loading, phase 1 
          Transf_Amps_loading[itrafo,:,1]=Transf_Wdg1_Amps[itrafo,:,1]/amp_rate #HV side Wdg current loading, phase 2
          Transf_Amps_loading[itrafo,:,2]=Transf_Wdg1_Amps[itrafo,:,2]/amp_rate #HV side Wdg current loading, phase 3

#Each dataframes will have 24 rows and a column for Amps loading of each transformer
dfAmpsTrafo_phA_SC1 = pd.DataFrame(np.row_stack(Transf_Amps_loading[:,:,0].T),columns=onlytrafo)
dfAmpsTrafo_phB_SC1 = pd.DataFrame(np.row_stack(Transf_Amps_loading[:,:,1].T),columns=onlytrafo)
dfAmpsTrafo_phC_SC1 = pd.DataFrame(np.row_stack(Transf_Amps_loading[:,:,2].T),columns=onlytrafo)

#plots

ax = dfAmpsTrafo_phA_SC1.plot(figsize=(6,3))
plt.title('Transformer Amps Loading - phase 1',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("p.u.",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfAmpsTrafo_phB_SC1.plot(figsize=(6,3))
plt.title('Transformer Amps Loading - phase 2',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("p.u.",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

ax = dfAmpsTrafo_phC_SC1.plot(figsize=(6,3))
plt.title('Transformer Amps Loading - phase 3',fontsize=9)
plt.legend(fontsize=6,loc="upper left") 
plt.yticks(fontsize=8)
plt.xlabel("hour",fontsize=8)
plt.ylabel("p.u.",fontsize=8)
plt.xticks([0,3,6,9,12,15,18,21,24],fontsize=8)

plt.show()


# In[ ]:


#dfAmpsTrafo_phA_SC1


# In[ ]:


#display(All_Wdg_Amp[1,:,:])
#display(All_Wdg_Amp[1,:,0])
#display(Transf_Amps_loading[:,:,0])
#display((Transf_Amps_loading[:,:,1]))
#display(dfAmpsTrafo_phA_SC1)

