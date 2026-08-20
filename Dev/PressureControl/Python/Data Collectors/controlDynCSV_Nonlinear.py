import serial
import csv
import time
import matplotlib.pyplot as plt

# Adjust these settings to your configuration
port = '/dev/tty.usbmodem1101'
baud = 115200
Test_Number = 2  # Change this number to select different test cases
kpc = "98_560"
kpv = "2_5"
file_path = "Data/SinusoidalTrajectoryTracking_NLTuning/"

if Test_Number == 1:
    CSV_FILENAME = 'step'
elif Test_Number == 2:
    CSV_FILENAME = 'sinusoidal'
elif Test_Number == 3:
    CSV_FILENAME = 'triangular'
elif Test_Number == 4:
    CSV_FILENAME = 'sinusoidalChirp'
else:
    CSV_FILENAME = 'disturbedSinusoidal'

CSV_FILENAME = file_path + CSV_FILENAME + f'_kpc{kpc}_kpv{kpv}.csv'

def is_termination_line(data):
    return data.strip() == '0,0,0,0,0,0,0,0'


def main():
    ser = serial.Serial(port, baud, timeout=1)
    time.sleep(2)  # Wait for Arduino to reset

    with open(CSV_FILENAME, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Write header
        writer.writerow(['t', 'pref', 'pmes', 'uv', 'uc', 'I', 'pm', 'f'])

        try:
            while True:
                line = ser.readline().decode('utf-8').strip()
                if not line:
                    continue

                print("Received:", line)

                if is_termination_line(line):
                    print("Termination line received. Stopping...")
                    break

                try:
                    values = [float(v) for v in line.split('\t')]
                    if len(values) == 8:
                        writer.writerow(values)
                except ValueError:
                    print("Invalid data, skipping:", line)

        finally:
            ser.close()
            print("Serial connection closed.")
            print(f"Data saved to {CSV_FILENAME}")

            # Plot pmes and pref against time
            times, prefs, pmes = [], [], []
            uc, uv = [], []
            with open(CSV_FILENAME, mode='r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    times.append(float(row['t']))
                    prefs.append(float(row['pref']))
                    pmes.append(float(row['pmes']))
                    uc.append(float(row['uc']))
                    uv.append(float(row['uv']))
                    
            plt.figure()
            plt.plot(times, prefs, label='Reference Pressure (pref)')
            plt.plot(times, pmes, label='Measured Pressure (pmes)')
            plt.xlabel('Time (s)')
            plt.ylabel('Pressure (kPa)')
            plt.title('Reference vs Measured Pressure')
            plt.legend()
            plt.grid()
            plt.show()

            plt.figure()
            plt.plot(times, uc, label='Compressor Control (uc)')
            plt.plot(times, uv, label='Valve Control (uv)')
            plt.xlabel('Time (s)')
            plt.ylabel('Control Input (0-1)')
            plt.title('Control Inputs Over Time')
            plt.legend()
            plt.grid()
            plt.show()



if __name__ == '__main__':
    main()
