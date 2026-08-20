import serial
import csv
import time
import matplotlib.pyplot as plt

# Adjust these settings to your configuration
port = '/dev/tty.usbmodem1101'
baud = 115200
Test_Number = 2  # Change this number to select different test cases

if Test_Number == 1:
    CSV_FILENAME = 'stepInput_adaptive.csv'
elif Test_Number == 2:
    CSV_FILENAME = 'sinusoidalInput_nonlinear.csv'
elif Test_Number == 3:
    CSV_FILENAME = 'triangularInput_adaptive.csv'
elif Test_Number == 4:
    CSV_FILENAME = 'sinusoidalChirpInput_adaptive.csv'
else:
    CSV_FILENAME = 'disturbed4_sinusoidalInput_adaptive.csv'

def is_termination_line(data):
    return data.strip() == '0,0,0,0,0,0,0,0'

def main():
    ser = serial.Serial(port, baud, timeout=1)
    time.sleep(2)  # Wait for Arduino to reset

    with open(CSV_FILENAME, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Write header
        writer.writerow(['t', 'pref', 'pmes', 'uc', 'uv', 'I', 'pm', 'f'])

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
            with open(CSV_FILENAME, mode='r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    times.append(float(row['t']))
                    prefs.append(float(row['pref']))
                    pmes.append(float(row['pmes']))
            plt.figure()
            plt.plot(times, prefs, label='Reference Pressure (pref)')
            plt.plot(times, pmes, label='Measured Pressure (pmes)')
            plt.xlabel('Time (s)')
            plt.ylabel('Pressure (kPa)')
            plt.title('Reference vs Measured Pressure')
            plt.legend()
            plt.grid()
            plt.show()


if __name__ == '__main__':
    main()
