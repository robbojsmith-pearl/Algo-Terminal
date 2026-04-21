import logging

try:
    from PyQt6.QtCore import QObject, pyqtSignal as Signal

    class SignalManager(QObject):

        # error handling
        raise_oms_error = Signal(tuple)
        exception = Signal(tuple)
        unhandled_exception = Signal(tuple)

        # status changes
        config_update = Signal()
        trade_data_updated = Signal()
        trade_history_generated = Signal(str)  # file path

        # logging
        log_record = Signal(logging.LogRecord)

        # FROM LEGACY GUI WorkerSignals
        start_timers = Signal()
        finished = Signal()
        raw_order_update = Signal()
        result = Signal(object)
        progress = Signal(int)

        # Config file warnings
        config_file_missing = Signal(str)  # Signal with config file path
        config_validation_errors = Signal(object)  # (validation_errors, config_fixed_event)

        # Order file warnings
        order_file_missing = Signal(str)  # order files folder path

        # Order processing progress
        order_processing_progress = Signal(object)  # (current, total, status_text, percent)

except Exception:
    # Fallback headless signal manager when PyQt6 isn't available
    class _MinimalSignal:
        def connect(self, *args, **kwargs):
            pass
        def emit(self, *args, **kwargs):
            pass

    class SignalManager:
        raise_oms_error = _MinimalSignal()
        exception = _MinimalSignal()
        unhandled_exception = _MinimalSignal()
        config_update = _MinimalSignal()
        trade_data_updated = _MinimalSignal()
        trade_history_generated = _MinimalSignal()
        log_record = _MinimalSignal()
        start_timers = _MinimalSignal()
        finished = _MinimalSignal()
        raw_order_update = _MinimalSignal()
        result = _MinimalSignal()
        progress = _MinimalSignal()
        config_file_missing = _MinimalSignal()
        config_validation_errors = _MinimalSignal()
        order_file_missing = _MinimalSignal()
        order_processing_progress = _MinimalSignal()


SIGNALS = SignalManager()
