import os

start_sq= "\033[90m"
end_sq= "\033[0m"

def log(text):
    if os.getenv("DEBUG") == "True":
        print(f"{start_sq}{text}{end_sq}")