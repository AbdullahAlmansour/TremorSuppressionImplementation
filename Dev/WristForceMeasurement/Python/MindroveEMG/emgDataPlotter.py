import csv
import matplotlib.pyplot as plt

def plot_emg_data(csv_file):
    # Read the CSV file
    data = []
    with open(csv_file, 'r') as file:
        reader = csv.reader(file)
        for row in reader:
            data.append([float(value) for value in row])

    # Transpose the data to get each channel's data in a separate list
    data = list(zip(*data))
    # First column is timestamps, the rest are EMG channels
    timestamps = data[0]
    timestamps = [t - timestamps[0] for t in timestamps]  # Normalize timestamps to start from 0
    emg_channels = data[1:]
    plt.figure()
    for i, channel in enumerate(emg_channels):
        plt.plot(timestamps, channel)
        plt.title(f'EMG Channel {i+1}')
        plt.xlabel('Time (s)')
        plt.ylabel('Amplitude')
        plt.grid()
    plt.show()

if __name__ == "__main__":
    plot_emg_data('datalog.csv')


