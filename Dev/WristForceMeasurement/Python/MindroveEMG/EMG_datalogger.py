import logging
import time
import threading
from threading import Timer
import csv
import matplotlib.pyplot as plt
import numpy as np

from mindrove.board_shim import BoardShim, MindRoveInputParams, BoardIds
from mindrove.data_filter import DataFilter, FilterTypes, WindowOperations, DetrendOperations


class MindroveArmband:
    def __init__(self, board_shim):
        self.board_id = board_shim.get_board_id()
        self.board_shim = board_shim
        self.emg_channels = BoardShim.get_emg_channels(self.board_id)
        self.timestamp_channel = BoardShim.get_timestamp_channel(self.board_id)
        self.sampling_rate = BoardShim.get_sampling_rate(self.board_id)
        self.window_size = 1
        self.num_points = self.window_size * self.sampling_rate
        self.DataLog = [[] for _ in range(len(self.emg_channels)+1)] # +1 for timestamp channel
        self.source_timestamps = []
        self.comp_timestamps = []
        self.transmission_delay_log = []
        self.first_iteration = True

    def get_data(self):
        data = self.board_shim.get_current_board_data(self.num_points)
        if data.size > 0:
            if self.first_iteration:
                self.first_iteration = False
                print("Number of channels: ", data.shape[0])
                print("Number of data points: ", data.shape[1])
                print("Number of bytes per packet", data.nbytes // data.shape[1])
            
            self.comp_timestamps.append(time.time())
            self.source_timestamps.append(data[self.timestamp_channel][-1])
            self.transmission_delay_log.append(self.comp_timestamps[-1] - self.source_timestamps[-1])

            for count, channel in enumerate(self.emg_channels):
                DataFilter.detrend(data[channel], DetrendOperations.CONSTANT.value) 
                DataFilter.perform_highpass(data[channel], self.sampling_rate, 0.1, 2, 
                                        FilterTypes.BUTTERWORTH.value, 0)
                DataFilter.perform_lowpass(data[channel], self.sampling_rate, 200.0, 2, 
                                        FilterTypes.BUTTERWORTH.value, 0)

                self.DataLog[0].append(data[self.timestamp_channel][-1]) # Log timestamp
                self.DataLog[count+1].append(data[channel][-1])

    def transmission_delay_plot(self):

        # Plot transmission delay visualizations as subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        ax1.plot(self.transmission_delay_log)
        ax1.set_title('Transmission Delay Over Time')
        ax1.set_xlabel('Measurement Index')
        ax1.set_ylabel('Transmission Delay (seconds)')
        ax1.grid()
        
        ax2.hist(self.transmission_delay_log, bins=50, alpha=0.75)
        ax2.set_title('Histogram of Transmission Delays')
        # ax2.set_xlim(0, max(self.transmission_delay_log))
        ax2.set_xlabel('Transmission Delay (seconds)')
        ax2.set_ylabel('Frequency')
        ax2.grid()
        plt.tight_layout()
        plt.show()

        plt.figure(figsize=(6, 4))
        plt.plot(self.source_timestamps, self.comp_timestamps, label='Timestamps', alpha=0.5)
        plt.title('Source vs Computed Timestamps and Transmission Delay')
        plt.xlabel('Source Timestamp (seconds)')
        plt.ylabel('Time (seconds)')
        plt.legend()
        plt.grid()
        plt.show()

        # Print mean, median, and standard deviation of transmission delays
        mean_delay = np.mean(self.transmission_delay_log)
        median_delay = np.median(self.transmission_delay_log)
        std_delay = np.std(self.transmission_delay_log)
        print(f"Mean Transmission Delay: {mean_delay:.6f} seconds")
        print(f"Median Transmission Delay: {median_delay:.6f} seconds")
        print(f"Standard Deviation of Transmission Delays: {std_delay:.6f} seconds")

       

        


class RepeatedTimer:
    def __init__(self, interval, function, *args, **kwargs):
        self.interval = interval
        self.function = function
        self.args = args
        self.kwargs = kwargs
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        while not self.stop_event.wait(self.interval):
            self.function(*self.args, **self.kwargs)

    def stop(self):
        self.stop_event.set()
        self.thread.join()

def main():
    BoardShim.enable_dev_board_logger()
    logging.basicConfig(level=logging.DEBUG)

    params = MindRoveInputParams()
    board_shim = None
    rt = None

    try:
        board_shim = BoardShim(BoardIds.MINDROVE_WIFI_BOARD, params)
        board_shim.prepare_session()
        board_shim.start_stream()

        armband = MindroveArmband(board_shim)
        time.sleep(1)
        rt = RepeatedTimer(0.001, armband.get_data)

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        # Plot transmission delay visualizations
        armband.transmission_delay_plot()
        print("Stopping...")

    except BaseException:
        logging.warning('Exception', exc_info=True)

    finally:
        if rt:
            rt.stop()
        if board_shim and board_shim.is_prepared():
            logging.info('Releasing session')
            # Save DataLog to a csv file
            with open('datalog.csv', 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(zip(*armband.DataLog))
            board_shim.release_session()


if __name__ == '__main__':
    main()
