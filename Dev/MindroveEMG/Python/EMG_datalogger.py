import logging
import time
import threading
from threading import Timer
import csv

from mindrove.board_shim import BoardShim, MindRoveInputParams, BoardIds
from mindrove.data_filter import DataFilter, FilterTypes, WindowOperations, DetrendOperations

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

class MindroveArmband:
    def __init__(self, board_shim):
        self.board_id = board_shim.get_board_id()
        self.board_shim = board_shim
        self.emg_channels = BoardShim.get_emg_channels(self.board_id)
        self.timestamp_channel = BoardShim.get_timestamp_channel(self.board_id)
        self.sampling_rate = BoardShim.get_sampling_rate(self.board_id)
        self.window_size = 4
        self.num_points = self.window_size * self.sampling_rate
        self.DataLog = [[] for _ in range(len(self.emg_channels)+1)] # +1 for timestamp channel

    def get_data(self):
        data = self.board_shim.get_current_board_data()
        if data.size > 0:
            for count, channel in enumerate(self.emg_channels):
                DataFilter.detrend(data[channel], DetrendOperations.CONSTANT.value) 
                # DataFilter.perform_highpass(data[channel], self.sampling_rate, 0.1, 2, 
                #                         FilterTypes.BUTTERWORTH.value, 0)
                # DataFilter.perform_lowpass(data[channel], self.sampling_rate, 200.0, 2, 
                #                         FilterTypes.BUTTERWORTH.value, 0)
                # DataFilter.perform_bandstop(data[channel], self.sampling_rate, 49.0, 51.0, 4,
                #                             FilterTypes.BUTTERWORTH.value, 0)
                # self.DataLog[count].extend(data[channel][-1].tolist())
                self.DataLog[0].append(data[self.timestamp_channel][-1]) # Log timestamp
                self.DataLog[count+1].append(data[channel][-1])
       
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
