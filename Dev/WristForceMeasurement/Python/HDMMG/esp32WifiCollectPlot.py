import socket
import struct
import sys
from collections import deque
import numpy as np
from PyQt5 import QtCore, QtWidgets
import pyqtgraph as pg

# Network Configuration
UDP_IP = "0.0.0.0"
UDP_PORT = 12346
PACKET_FORMAT = "=BB8HB"  # For 2 start bytes [BB] + 16bit unsigned integer measurements [8H] + 1 byte checksum [B]
PACKET_SIZE = struct.calcsize(PACKET_FORMAT)

# Plotting Configuration
NUM_CHANNELS = 8
WINDOW_SIZE = 1000  # Number of history points to show on screen (1 second at 1kHz)


class DataReceiverThread(QtCore.QThread):
    """Background thread to handle high-speed UDP reception without blocking the GUI."""
    data_received = QtCore.pyqtSignal(list)

    def __init__(self):
        super().__init__()
        self.running = True
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Increase internal OS buffer size so packets aren't dropped during GUI lag
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
        self.sock.bind((UDP_IP, UDP_PORT))
        self.sock.settimeout(0.1)

    def run(self):
        print(f"UDP Socket listening on port {UDP_PORT}...")
        while self.running:
            try:
                data, _ = self.sock.recvfrom(1024)
                if len(data) == PACKET_SIZE:
                    unpacked = struct.unpack(PACKET_FORMAT, data)
                    
                    # Validate headers (0xAA, 0xBB)
                    if unpacked[0] == 170 and unpacked[1] == 187:
                        sensor_data = list(unpacked[2:10])
                        received_checksum = unpacked[10]
                        
                        # Validate checksum
                        calc_checksum = 0
                        for val in sensor_data:
                            calc_checksum ^= (val & 0xFF)
                            calc_checksum ^= ((val >> 8) & 0xFF)
                        
                        if calc_checksum == received_checksum:
                            self.data_received.emit(sensor_data)
            except socket.timeout:
                continue
            except Exception as e:
                print(f"Error in receiver thread: {e}")
                break

    def stop(self):
        self.running = False
        self.wait()
        self.sock.close()


class RealTimePlotter(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ESP32 16-Channel Real-Time Sensor Stream")
        self.resize(1000, 800)

        # Initialize data buffers (one deque per channel)
        self.data_buffers = [deque(maxlen=WINDOW_SIZE) for _ in range(NUM_CHANNELS)]
        for buf in self.data_buffers:
            buf.extend([0] * WINDOW_SIZE)  # Pre-fill buffers with zeros

        # Set up PyQtGraph layout
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QtWidgets.QVBoxLayout(self.central_widget)

        # Create a GraphicsLayoutWidget to stack subplots cleanly
        self.win = pg.GraphicsLayoutWidget()
        self.layout.addWidget(self.win)

        # Generate subplots and link their X-axes so zooming zooms all channels
        self.plots = []
        self.curves = []
        
        # We can split them across columns or stack them vertically. 
        # Here we stack them into a 4x4 grid layout for a clean dashboard view
        for i in range(NUM_CHANNELS):
            row = i // 4
            col = i % 4
            p = self.win.addPlot(row=row, col=col, title=f"Ch {i+1}")
            p.showGrid(x=True, y=True, alpha=0.3)
            p.setClipToView(True)
            p.setDownsampling(auto=True, mode='peak')
            
            # Customise curve colours (cycling through a high-contrast palette)
            color = pg.intColor(i, 16, maxValue=200)
            curve = p.plot(pen=pg.mkPen(color=color, width=1.5))
            
            self.plots.append(p)
            self.curves.append(curve)

        # Buffer to temporarily store incoming data chunks between GUI redraws
        self.pending_data = []
        self.lock = QtCore.QMutex()

        # Start background receiver thread
        self.thread = DataReceiverThread()
        self.thread.data_received.connect(self.handle_new_data)
        self.thread.start()

        # Set up a fast GUI update timer (~60 FPS refresh rate)
        self.timer = QtCore.QTimer()
        self.timer.setInterval(16)  # 16ms
        self.timer.timeout.connect(self.update_plots)
        self.timer.start()

    def handle_new_data(self, sensor_data):
        """Pushes data from the network thread into a temporary storage array."""
        self.lock.lock()
        self.pending_data.append(sensor_data)
        self.lock.unlock()

    def update_plots(self):
        """Flushes pending data to deques and updates the underlying PyQtGraph curves."""
        self.lock.lock()
        if not self.pending_data:
            self.lock.unlock()
            return
        
        # Pop all accumulated samples to prevent GUI step-lag
        current_batch = self.pending_data
        self.pending_data = []
        self.lock.unlock()

        # Append data to respective channel deques
        for sample in current_batch:
            for ch in range(NUM_CHANNELS):
                self.data_buffers[ch].append(sample[ch])

        # Convert to numpy arrays and redraw lines
        for ch in range(NUM_CHANNELS):
            y_data = np.array(self.data_buffers[ch], dtype=np.float32)
            self.curves[ch].setData(y_data)

    def closeEvent(self, event):
        """Clean termination of background tasks on window exit."""
        self.timer.stop()
        self.thread.stop()
        event.accept()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    # Apply a clean dark theme
    pg.setConfigOption('background', '#121212')
    pg.setConfigOption('foreground', 'w')
    pg.setConfigOptions(antialias=True)
    
    plotter = RealTimePlotter()
    plotter.show()
    sys.exit(app.exec_())