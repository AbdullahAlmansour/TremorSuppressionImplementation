import sys
if sys.prefix == '/Users/abdullah/micromamba/envs/ros_humble':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/Users/abdullah/Documents/ImperialCollegeLondon/SoftExoskeletonForTremorControl/Implementation/WristForceMeasurement/ros_ws/install/emg_force_py_pkg'
