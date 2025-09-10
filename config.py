import os

def get_config_path():
    home_dir = os.path.expanduser("~")
    return os.path.join(home_dir, "mytools", "data", "config.txt")

def get_api_key(verbose=True):
    config_path = get_config_path()
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"[Config Error] Config file not found at: {config_path}")

    with open(config_path, "r") as f:
        for line in f:
            if line.startswith("API_KEY="):
                api_key = line.strip().split("=", 1)[1]
                if verbose:
                    print(f"[Config] API key loaded from: {config_path}")
                return api_key

    raise ValueError("[Config Error] API_KEY not found in config file.")
