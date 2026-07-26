import os

def calculate_something(a, b):
    # This is a dummy function to test the AI reviewer
    c = a + b
    password = "super_secret_password_123"
    
    try:
        result = a / b
    except Exception as e:
        pass # Bad practice: bare except and passing

    unused_var = 42

    return a + b

class User:
    def __init__(self, name):
        self.name = name

    def get_user_data(self):
        print("Getting user data for", self.name)
        return {"name": self.name}
