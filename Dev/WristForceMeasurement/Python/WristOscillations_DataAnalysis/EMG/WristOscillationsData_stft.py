import matplotlib.pyplot as plt
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.signal import butter, filtfilt
from sklearn.metrics import r2_score
from scipy.signal import ShortTimeFFT
from scipy.signal.windows import gaussian


class WristOscillationsData_stft:
        def __init__(self, csv_filename, fs = 500, fc=20.0, LPF = True, f_min = 0, f_max = 250, f_res = 1.0):
                self.csv_filename = csv_filename

                # Read data from CSV file
                self.dataframe = pd.read_csv(
                    self.csv_filename,
                    usecols=["source_time", "_emg_channels", "_force", "_angle"]
                )
                self.time = self.dataframe["source_time"].to_numpy()
                self.angle = self.dataframe["_angle"].to_numpy() 
                self.force = self.dataframe["_force"].to_numpy()
                self.dataframe["_emg_channels"] = self.dataframe["_emg_channels"].apply(self.parse_emg)
                self.emg = np.vstack(self.dataframe["_emg_channels"].values)

                # Pre-process data                
                ## Normalise time start at 0s
                self.time = self.time - self.time[0]  # Normalize time to start at 0
                ## Normalise angle by removing 90 degree offset (mid-point) and scale (-1 to +1)
                self.angle = self.angle - 90.0  
                self.angle = self.angle / np.max(np.abs(self.angle))
                ## Normalise force by removing offset and dividing by the range to scale it to (0 to 1)
                self.force = (self.force - np.min(self.force)) / (np.max(self.force) - np.min(self.force))
                ## Low-pass Filter the EMG signal, if enabled
                if LPF:
                    self.emg = self.lowpass_filter_emg(fc=fc, fs=fs, order=6)

                # Short-Term Fourier Transform (STFT)
                ## Presets
                time_length = self.time[-1] - self.time[0]  # Time length
                T = 1.0/fs                                  # Sampling Period
                self.N = int(time_length * fs)              # Number of samples
                self.time = np.arange(self.N) * T           # Discretised time
                hop = 10                                    # Samples to hop over
                f_nyq = fs/2.0                              # Nyquist frequency
                mfft = int(f_nyq / f_res)                   # Number of frequencies
                self.min_col_index = int(f_min/f_res)       # Index of minimum frequency of interest
                self.max_col_index = int(f_max/f_res)       # Index of maximum frequency of interest
                ## Guassian window parameters
                g_std = 8                                   # Standard deviation 
                w = gaussian(50, std=g_std, sym=True)       # Symmetric guassian window
                ## Create STFT object
                self.STFT = ShortTimeFFT(w, hop=hop, fs=fs, mfft=mfft, scale_to='magnitude')

                # Input (X) and output (y)
                self.y = self.stft_angle_decomposition(freq_range = True)

                f_res_emg = 5.0
                f_min_emg = 0.0
                f_max_emg = 250.0
                f_min_emg_index = int(f_min_emg/f_res_emg)
                f_max_emg_index = int(f_max_emg/f_res_emg)
                mfft_emg = int(f_nyq / f_res_emg)
                

                self.STFT_emg = ShortTimeFFT(w, hop=hop, fs=fs, mfft=mfft_emg, scale_to='magnitude')

                self.X = self.stft_emg_decomposition(
                     STFT = self.STFT_emg,
                     freq_range = False, 
                     f_min = f_min_emg_index, 
                     f_max = f_max_emg_index
                     )


        def stft_angle_decomposition(self, freq_range = True):
            # Implement STFT
            y = self.STFT.stft(self.angle)
            self.y_s0 = y.shape[0]
            self.y_s1 = y.shape[1]
            # Extract frequencies of interest
            if freq_range:
                y = y[self.min_col_index:self.max_col_index, :]
            # Convert complex values to Magnitude and Phase Angle
            mag = np.abs(y)
            ang = np.angle(y)
            # Convert to standard shape for ML methods (rows correspond to time samples)
            y = np.transpose(np.vstack((mag, ang)))
            return y
                

        def stft_emg_decomposition(self, STFT, freq_range = False, f_min = 0, f_max = 0):
            X = []
            for i in range(self.emg.shape[1]):
                x = STFT.stft(self.emg[:, i])
                X.append(x)
                # if freq_range:
                #     X.append(x[f_min:f_max, :])
                # else:
                    #  X.append(x)
            X = np.vstack(X)
            mag = np.abs(X)
            ang = np.angle(X)
            X = np.transpose(np.vstack((mag, ang)))
            return X
        

        def recompose_array_from_stft(self, array):
            # Convert magnitude and phase back to STFT structure (complex)
            N = array.shape[1]
            M = array.shape[0]
            mag = array[:,:(N//2)]
            ang = array[:,(N//2):]
            array = np.transpose(mag * np.exp(1j * ang))
            # Recreate a zeors matrix with original shape of y
            y = np.zeros((self.y_s0, M))
            # Insert frequencies of interest
            y[self.min_col_index:self.max_col_index, :] = array

            return self.STFT.istft(y)
        

        def parse_emg(self, s):
            # remove brackets
            s = s.strip("[]")
            # split by whitespace
            values = [float(x) for x in s.split()]
            return np.array(values)   
        
            
        def lowpass_filter_emg(self, fc, fs, order=4):
            filtered_emg = self.emg.copy()
            nyquist = 0.5 * fs
            normal_cutoff = fc / nyquist
            b, a = butter(order, normal_cutoff, btype='low', analog=False)
            for i in range(self.emg.shape[1]):
                filtered_emg[:, i] = filtfilt(b, a, self.emg[:, i])
            return filtered_emg

        
        def normalise_emg(self, emg = None):
            if emg is None:
                emg = self.emg
            norm_emg = np.zeros_like(emg)
            
            for i in range(emg.shape[1]):
                max_val = np.max(emg[:, i])
                min_val = np.min(emg[:, i])
                norm_emg[:, i] = (emg[:, i] - min_val) / (max_val - min_val)
            
            # remove mean
            norm_emg = norm_emg - np.mean(norm_emg, axis=0)
            return norm_emg
    
                
if __name__ == "__main__":
    csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG")
    bag_file = "abdullah_stiff_20260407_170927"  

    csv_file = f"{csv_directory}/{bag_file}.csv"

    Data = WristOscillationsData_stft(csv_file)
    y = Data.y
    X = Data.X
    y_rec = Data.recompose_array_from_stft(y)

    # print(f"Shape of y_rec {y_rec.shape}")

    plt.figure()
    plt.plot(y_rec)
    plt.show()

    


    
    