
import numpy as np
import matplotlib.pyplot as plt

filepath = '/Users/abdullah/Documents/Soft Exoskeleton - ICL/Implementation/Code/Python/' + 'pseudoRandom1.csv'

data = np.loadtxt(filepath, delimiter=',', skiprows=1)
t = data[:, 0]  
uc = data[:, 1]
uv = data[:, 2]
p = data[:, 3]

t = t/1000  # Convert to seconds
t = t - t[0]  # Normalize time to start from 0

data = np.column_stack((t, uc, uv, p))

# Save data to CSV
output_filepath = '/Users/abdullah/Documents/Soft Exoskeleton - ICL/Implementation/Code/Python/' + 'pseudoRandom1_norm.csv'
np.savetxt(output_filepath, data, delimiter=',', header='Time,uc,uv', comments='')
