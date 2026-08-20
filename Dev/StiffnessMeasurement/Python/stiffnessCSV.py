import serial
import csv
import time

# Adjust these settings to your configuration
port = '/dev/tty.usbmodem1101'
baud = 115200
CSV_FILENAME = 'stiffnessJulyPoint2_23.csv'

def is_termination_line(data):
    return data.strip() == '0,0,0,0,0,0'

def main():
    ser = serial.Serial(port, baud, timeout=1)
    time.sleep(2)  # Wait for Arduino to reset

    with open(CSV_FILENAME, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Write header
        writer.writerow(['Time', 'Disp', 'Step', 'Pdes', 'Pact', 'Raw'])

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
                    if len(values) == 6:
                        writer.writerow(values)
                except ValueError:
                    print("Invalid data, skipping:", line)

        finally:
            ser.close()
            print("Serial connection closed.")
            print(f"Data saved to {CSV_FILENAME}")

if __name__ == '__main__':
    main()
