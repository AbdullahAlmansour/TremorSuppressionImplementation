import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.signal import butter, filtfilt, lfilter
from sklearn.preprocessing import StandardScaler

class WristOscillationsDataMMG:
    def __init__(self, csv_filename, output_type="angle", rolling_window=0.2, fs=1000.0, normalise=True, limit_samples=False, samples=10000):
        self.csv_filename = csv_filename
        
        # Define channel groups explicitly
        top_channels = [f"mmg_channel_{i}" for i in range(1, 9)]
        bottom_channels = [f"mmg_channel_{i}" for i in range(9, 17)]
        all_cols = ["arrival_time", "force", "angle"] + top_channels + bottom_channels
        

        # Read CSV data
        self.dataframe = pd.read_csv(self.csv_filename, usecols=all_cols)
        
        # Slice DataFrame rows early if limit_samples is requested
        if limit_samples:
            self.dataframe = self.dataframe.iloc[:samples].reset_index(drop=True)
            
        # Extract and normalise time (Zero-indexed)
        self.time = self.dataframe["arrival_time"].to_numpy()
        self.time = self.time - self.time[0]

        # Extract and non-causally filter angle (Ground Truth)
        self.angle = self.dataframe["angle"].to_numpy() 
        self.angle = self.lowpass_filter_signal(self.angle, cutoff_freq=10.0, fs=fs, order=6)
                
        if normalise:
            # Shift to start at 0 based on initial position, then scale max amplitude to 1
            self.angle = self.angle - self.angle[0]  
            max_angle = np.max(np.abs(self.angle))
            if max_angle != 0:
                self.angle = self.angle / max_angle

        self.sign_angle = np.sign(self.angle)

        # Extract and normalise force (Min-Max Scaling to [0, 1])
        self.force = self.dataframe["force"].to_numpy()
        if normalise:
            min_f, max_f = np.min(self.force), np.max(self.force)
            if max_f - min_f != 0:
                self.force = (self.force - min_f) / (max_f - min_f)

        # Extract MMG signals directly as 2D arrays (shape: num_samples x 8)
        self.mmg_top = self.dataframe[top_channels].to_numpy()
        self.mmg_bottom = self.dataframe[bottom_channels].to_numpy()

        # Combine side-by-side into feature matrix (shape: num_samples x 16)
        self.MMG_CHANNELS = np.hstack((self.mmg_top, self.mmg_bottom))
        
        # Note: Be cautious with min-max scaling raw AC vibration signals before feature extraction.
        self.MMG_CHANNELS = self.normalise_mmg(self.MMG_CHANNELS)

        # --- Vectorised Temporal Feature Extraction ---
        self.X7 = self.lpf_mmg(self.MMG_CHANNELS, fc=10.0, fs=fs, order=6)
        self.X1 = self.rms_mmg_in_rolling_window(self.X7, T=rolling_window, fs=fs)
        self.X2 = self.rms_mmg_in_rolling_window(self.MMG_CHANNELS, T=rolling_window*2, fs=fs)
        self.X3 = self.rms_mmg_in_rolling_window(self.MMG_CHANNELS, T=rolling_window*3, fs=fs)
        self.X4 = self.rms_mmg_in_rolling_window(self.MMG_CHANNELS, T=rolling_window*4, fs=fs)
        self.X5 = self.max_mmg_in_rolling_window(self.X7, T=rolling_window, fs=fs)
        self.X6 = self.min_mmg_in_rolling_window(self.X7, T=rolling_window, fs=fs)
        
        
        # Concatenate features horizontally (Yields 112 dimensions)
        # self.X = np.hstack((self.X1, self.X2, self.X3, self.X4, self.X5, self.X6, self.X7))  
        self.X = np.hstack((self.X1, self.X5))  # Reduced to 64 dimensions for efficiency

        # Standardise the final feature matrix X
        self.X = StandardScaler().fit_transform(self.X)

        # Set target variable
        if output_type == "angle":
            self.y = self.angle
        elif output_type == "force":
            self.y = self.force
        else:
            raise ValueError(f"Unsupported output_type: '{output_type}'.")

    def normalise_mmg(self, mmg_data):
        """Applies Min-Max normalisation across all MMG channels."""
        norm_data = np.copy(mmg_data)
        min_vals = np.min(norm_data, axis=0)
        max_vals = np.max(norm_data, axis=0)
        ranges = max_vals - min_vals
        ranges[ranges == 0] = 1.0
        norm_data = (norm_data - min_vals) / ranges
        return norm_data
    
    def rms_mmg_in_rolling_window(self, mmg_data, T=1.0, fs=187.5):
        """Calculates the vectorised rolling Root Mean Square (RMS)."""
        window_size = int(T * fs)
        df = pd.DataFrame(mmg_data)
        rms_df = df.pow(2).rolling(window=window_size, min_periods=1).mean().pow(0.5)
        return rms_df.to_numpy()
    
    def max_mmg_in_rolling_window(self, mmg_data, T=1.0, fs=187.5):
        """Calculates the vectorised rolling maximum."""
        window_size = int(T * fs)
        df = pd.DataFrame(mmg_data)
        max_df = df.rolling(window=window_size, min_periods=1).max()
        return max_df.to_numpy()
    
    def min_mmg_in_rolling_window(self, mmg_data, T=1.0, fs=187.5):
        """Calculates the vectorised rolling minimum."""
        window_size = int(T * fs)
        df = pd.DataFrame(mmg_data)
        min_df = df.rolling(window=window_size, min_periods=1).min()
        return min_df.to_numpy()
    
    def lpf_mmg(self, mmg_data, fc=2.0, fs=187.5, order=6):
        """Applies a strictly causal Butterworth low-pass filter."""
        nyquist = 0.5 * fs
        normal_cutoff = fc / nyquist
        b, a = butter(order, normal_cutoff, btype='low', analog=False)
        filtered_data = lfilter(b, a, mmg_data, axis=0)
        return filtered_data
    
    def lowpass_filter_signal(self, data, cutoff_freq, fs, order=4):
        """Applies a non-causal (zero-phase) filter for ground-truth processing."""
        nyquist = 0.5 * fs
        normal_cutoff = cutoff_freq / nyquist
        b, a = butter(order, normal_cutoff, btype='low', analog=False)
        filtered_data = filtfilt(b, a, data)
        return filtered_data

if __name__ == "__main__":
    # Note: Corrected base directory path resolution to locate 'Data' correctly
    csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_MMG" / "AbdullahStiff")
    bag_file = "abdullahMMG_20260617_202710"  
    csv_file = f"{csv_directory}/{bag_file}.csv"

    # Initialise with proper window size and correct output_type
    Data = WristOscillationsDataMMG(csv_file, output_type="angle", rolling_window=0.2)
    X_train = Data.X
    y_train = Data.y
    time = Data.time

    # --- Visualise the target data (Corrected to plot against Time) ---
    plt.figure(figsize=(12, 6))
    plt.subplot(2, 1, 1)
    plt.plot(time, Data.force, label="Force", color='orange')
    plt.title("Force over Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Normalised Force")
    plt.legend()
    plt.grid()

    plt.subplot(2, 1, 2)
    plt.plot(time, Data.angle, label="Angle", color='green')
    plt.title("Angle over Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Angle (Normalised)")
    plt.legend()
    plt.grid()  

    plt.tight_layout()
    plt.show()
    
    # --- Plot MMG channels (First 16 features representing X1 / Base RMS) ---
    plt.figure(figsize=(12, 8))
    for i in range(16):
        plt.subplot(4, 4, i + 1)
        # Using time vector instead of raw samples for proper temporal alignment
        plt.plot(time, Data.X[:, i], label=f"MMG Ch {i + 1} (RMS)")
        plt.title(f"MMG Ch {i + 1}")
        plt.xlabel("Time (s)")
        plt.ylabel("Standardised Amplitude")
        plt.grid()

    plt.tight_layout()
    plt.show()

    # Print size of X and y
    print(f"Feature matrix X shape: {X_train.shape} (16 Channels x 7 Features)")
    print(f"Target vector y shape: {y_train.shape}")