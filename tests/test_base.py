import time


class BaseApiTest:
    @staticmethod
    def unique_number() -> int:
        return int(time.time() * 1000) % 1000000000
