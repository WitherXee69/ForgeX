import os

class SystemUtils:
    @staticmethod
    def get_system_info():
        system_info = {
            "os": os.name,
            "platform": os.sys.platform,
            "python_version": os.sys.version,
        }
        return system_info

    @staticmethod
    def is_windows():
        return os.name == 'nt'

    @staticmethod
    def is_linux():
        return os.name == 'posix' and os.sys.platform != 'darwin'