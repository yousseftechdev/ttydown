class Debugger:
    def __init__(self, mode):
        self.debugMode = mode

    def print(self, message):
        if self.debugMode:
            print(message)
