from pathlib import Path
import pandas as pd
import numpy as np
from scipy.signal import butter, lfilter
from sklearn.preprocessing import StandardScaler

class WristOscillationsData:
    def __init__(self, csv_filename, output_type="angle", rolling_window=2.0, fs=500, excluded_channels = None):
        # Read CSV data
        self.csv_filename = csv_filename
        self.dataframe = pd.read_csv(
            self.csv_filename,
            usecols=["source_time", "_emg_channels", "_force", "_angle"]
        )

        # Extract the data
        self.dataframe["_emg_channels"] = self.dataframe["_emg_channels"].apply(self.parse_emg) # EMG channels
        self.emg = np.vstack(self.dataframe["_emg_channels"].values)

        # Neglect one channel
        # if excluded_channels is not None and 0 <= excluded_channels < self.emg.shape[1]:
        #     self.emg = np.delete(self.emg, excluded_channels, axis=1)
        #     # print(f"Removed EMG channel {ch} from the dataset. Remaining channels: {self.emg.shape[1]}")
        if excluded_channels:
            valid_channels = [c for c in range(self.emg.shape[1]) if c not in excluded_channels]
            self.emg = self.emg[:, valid_channels]
        
        self.time = self.dataframe["source_time"].to_numpy()
        self.angle = self.dataframe["_angle"].to_numpy() 
        self.force = self.dataframe["_force"].to_numpy()

        # --- Data Preprocessing ---
        
        # Time
        self.time = self.time - self.time[0]  # Normalise time to start at 0
        
        # EMG (Causal filtering & Vectorised rolling windows)
        self.emg_lpf = self.lowpass_filter_emg(cutoff_freq=20.0, fs=fs, order=6)
        self.emg_lpf_avg = self.rolling_avg_emg(T=rolling_window, fs=fs, emg=self.emg_lpf)
        self.emg_lpf_max = self.rolling_max_emg(T=rolling_window, fs=fs, emg=self.emg_lpf)
        self.emg_lpf_min = self.rolling_min_emg(T=rolling_window, fs=fs, emg=self.emg_lpf)
        
        # Angle
        self.angle = self.angle - 90.0  # Normalise angle to start at 0
        self.angle = self.angle / np.max(np.abs(self.angle))
        self.angle = self.lowpass_filter_signal(self.angle, cutoff_freq=10.0, fs=fs, order=6)
        self.angle_max = self.rolling_maximum(self.angle, T=rolling_window, fs=fs)
        self.angle_min = self.rolling_minimum(self.angle, T=rolling_window, fs=fs)
        self.angle_range = self.angle_max - self.angle_min
        self.angle_sign = np.sign(self.angle)
        
        # Force
        self.force = (self.force - np.min(self.force))
        self.force = self.force / np.max(self.force)
        self.force_max = self.rolling_maximum(self.force, T=rolling_window, fs=fs)
        self.force_min = self.rolling_minimum(self.force, T=rolling_window, fs=fs)
        self.force_range = self.force_max - self.force_min

        # Define input features (X) and standardise
        self.X = np.hstack((self.emg_lpf, self.emg_lpf_max - self.emg_lpf_min, self.emg_lpf_avg))
        # self.X = np.hstack((self.emg_lpf, self.emg_lpf_max - self.emg_lpf_min))
        # self.X = np.hstack((self.emg_lpf, self.emg_lpf_avg))
        # self.X = np.hstack((self.emg_lpf_max - self.emg_lpf_min, self.emg_lpf_avg))
        self.X = StandardScaler().fit_transform(self.X)
        
        # Assign output labels (y) based on the specified output type
        if output_type == "angle":
            self.y = self.angle
        elif output_type == "discrete":
            self.y = self.angle_sign
        elif output_type == "force":
            self.y = self.force
        else:
            raise ValueError(f"Unsupported output_type: '{output_type}'. Must be 'angle', 'discrete', or 'force'.")

    def parse_emg(self, s):
        """Removes brackets and parses whitespace-separated string into a numpy array."""
        s = s.strip("[]")
        values = [float(x) for x in s.split()]
        return np.array(values)   
    
    def lowpass_filter_emg(self, cutoff_freq, fs, order=4):
        """Applies a causal Butterworth low-pass filter to the 2D EMG array."""
        nyquist = 0.5 * fs
        normal_cutoff = cutoff_freq / nyquist
        b, a = butter(order, normal_cutoff, btype='low', analog=False)
        # Vectorised causal filter along the time axis (axis=0)
        filtered_emg = lfilter(b, a, self.emg, axis=0)
        return filtered_emg

    def lowpass_filter_signal(self, data, cutoff_freq, fs, order=4):
        """Applies a causal Butterworth low-pass filter to a 1D signal."""
        nyquist = 0.5 * fs
        normal_cutoff = cutoff_freq / nyquist
        b, a = butter(order, normal_cutoff, btype='low', analog=False)
        # Replaced filtfilt with causal lfilter
        filtered_data = lfilter(b, a, data)
        return filtered_data

    # --- Vectorised Rolling Window Methods (Pandas Integration) ---
    
    def _rolling_stat(self, data, stat_type, T=1.0, fs=500, use_abs=False):
        """Core helper function to compute vectorised rolling statistics."""
        if use_abs:
            data = np.abs(data)
            
        window_size = int(T * fs)
        
        # Convert to a pandas DataFrame/Series to access highly optimised rolling operations
        df = pd.DataFrame(data)
        rolling_window = df.rolling(window=window_size, min_periods=1)
        
        if stat_type == 'max':
            result = rolling_window.max()
        elif stat_type == 'min':
            result = rolling_window.min()
        elif stat_type == 'mean':
            result = rolling_window.mean()
            
        # If input was 1D, return a 1D numpy array, otherwise return 2D
        if data.ndim == 1:
            return result.iloc[:, 0].to_numpy()
        return result.to_numpy()

    def rolling_max_emg(self, T=1.0, fs=500, emg=None, use_abs=False):
        if emg is None: emg = self.emg
        return self._rolling_stat(emg, 'max', T, fs, use_abs)
    
    def rolling_min_emg(self, T=1.0, fs=500, emg=None, use_abs=False):
        if emg is None: emg = self.emg
        return self._rolling_stat(emg, 'min', T, fs, use_abs)
    
    def rolling_avg_emg(self, T=1.0, fs=500, emg=None, use_abs=False):
        if emg is None: emg = self.emg
        return self._rolling_stat(emg, 'mean', T, fs, use_abs)

    def rolling_maximum(self, data, T=1.0, fs=500, use_abs=False):
        return self._rolling_stat(data, 'max', T, fs, use_abs)
    
    def rolling_minimum(self, data, T=1.0, fs=500, use_abs=False):
        return self._rolling_stat(data, 'min', T, fs, use_abs)
    
    def rolling_average(self, data, T=1.0, fs=500, use_abs=False):
        return self._rolling_stat(data, 'mean', T, fs, use_abs)
    
    def sign(self, data):
        return np.sign(data)

                
if __name__ == "__main__":
    csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG")
    bag_file = "abdullah_20260331_203230"  

    csv_file = f"{csv_directory}/{bag_file}.csv"

    # Changed output_type to "angle" to reflect the removal of "stft"
    Data = WristOscillationsData(csv_file, output_type="angle")
    X_train = Data.X
    y_train = Data.y
    time = Data.time

    print(f"Data loaded from {csv_file}")
    print(f"Feature matrix shape: {X_train.shape}")
    print(f"Target array shape: {y_train.shape}")