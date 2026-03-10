class SharedState:
    def __init__(self, initial_data=None):
        self.data = initial_data or {}

    def update_state(self, key, value):
        self.data[key] = value

    def get_state(self, key, default=None):
        return self.data.get(key, default)