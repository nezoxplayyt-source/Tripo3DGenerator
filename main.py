import configparser
import os
import sys
import time
from datetime import datetime
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
os.system("")

RED = "\033[91m"
GREEN = "\033[92m"
CYAN = "\033[96m"
RESET = "\033[0m"

BASE_URL = "https://tripo3d.ai"

BANNER = r"""
▐▄▄▄▄▄▄▌▐▄▄▄▄▄▄▌ ▐▄▄▌▐▄▄▄▄▄▄▌  ▐▄▄▄▄▄▌ ▐▄▄▄▄▄▌ ▐▄▄▄▄▄▄▌  ▐▄▄▄▄▄▌  ▐▄▄▄▄▄▌▐▄▄▄▄▄▄▌  ▐▄▄▄▄▄▌▐▄▄▄▄▄▄▌  ▐▄▄▄▄▄▌ ▐▄▄▄▄▄▄▌ ▐▄▄▄▄▄▌ ▐▄▄▄▄▄▄▌ 
  ▐██▌  ▐██▌ ▐██▌▐██▌▐██▌ ▐██▌▐██▌ ▐██▌    ▐██▌▐██▌ ▐██▌▐██▌     ▐██▌    ▐██▌ ▐██▌▐██▌    ▐██▌ ▐██▌▐██▌ ▐██▌  ▐██▌  ▐██▌ ▐██▌▐██▌ ▐██▌
  ▐██▌  ▐██████▌ ▐██▌▐██████▌ ▐██▌ ▐██▌  ▐████▌▐██▌ ▐██▌▐██▌▐███▌▐████▌  ▐██▌ ▐██▌▐████▌  ▐██████▌ ▐███████▌  ▐██▌  ▐██▌ ▐██▌▐██████▌ 
  ▐▀▀▌  ▐▀▀▌ ▐▀▀▌▐▀▀▌▐▀▀▌     ▐▀▀▌ ▐▀▀     ▐▀▀▌▐▀▀▌ ▐▀▀ ▐▀▀▌ ▐▀▀ ▐▀▀▌    ▐▀▀▌ ▐▀▀▌▐▀▀▌    ▐▀▀▌ ▐▀▀▌▐▀▀▌ ▐▀▀▌  ▐▀▀▌  ▐▀▀▌ ▐▀▀ ▐▀▀▌ ▐▀▀▌
  ▐▄▄▌  ▐▄▄▌ ▐▄▄▌▐▄▄▌▐▄▄▌      ▐▄▄▄▄▄▌ ▐▄▄▄▄▄▌ ▐▄▄▄▄▄▄▌  ▐▄▄▄▄▄▄▌ ▐▄▄▄▄▄▌▐▄▄▌ ▐▄▄▌ ▐▄▄▄▄▄▌▐▄▄▌ ▐▄▄▌▐▄▄▌ ▐▄▄▌  ▐▄▄▌   ▐▄▄▄▄▄▌ ▐▄▄▌ ▐▄▄▌
"""


def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


APP_DIR = get_app_dir()
SETTINGS_FILE = os.path.join(APP_DIR, "settings.txt")


def get_default_config():
    config = configparser.ConfigParser()
    config["Settings"] = {
        "api_key": "",
        "save_dir": "models",
    }
    return config


def save_settings(config):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        config.write(f)


def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        config = get_default_config()
        save_settings(config)
        return config

    config = configparser.ConfigParser()
    config.read(SETTINGS_FILE, encoding="utf-8")
    if "Settings" not in config:
        config = get_default_config()
        save_settings(config)
    return config


def generate_model(api_key, save_dir):
    if not api_key:
        print(f"\n{RED}[Error] API key is not set! Please select option 2 first.{RESET}")
        return

    if not api_key.startswith("tsk_"):
        print(f"\n{RED}[Error] Invalid key. API key must start with 'tsk_'.{RESET}")
        return

    prompt = input("\nEnter 3D model prompt (in English): ").strip()
    if not prompt:
        print(f"{RED}[Error] Prompt cannot be empty.{RESET}")
        return

    target_dir = os.path.abspath(os.path.join(APP_DIR, save_dir))
    os.makedirs(target_dir, exist_ok=True)

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    payload = {
        "prompt": prompt,
        "model": "v3.1-20260211",
        "texture": False,
        "pbr": False,
    }

    try:
        print("Sending request to Tripo3D...")
        res = requests.post(
            f"{BASE_URL}/generation/text-to-model",
            headers=headers,
            json=payload,
            timeout=15,
            verify=False,
        )
        res.raise_for_status()
        task_id = res.json()["data"]["task_id"]
        print(f"Task started (ID: {task_id}). Please wait...")

        while True:
            status_res = requests.get(
                f"{BASE_URL}/tasks/{task_id}",
                headers=headers,
                timeout=15,
                verify=False,
            )
            status_res.raise_for_status()
            data = status_res.json()["data"]
            status = data["status"]
            print(f"Generation status: {status}")

            if status == "success":
                model_url = data["output"]["model_url"]
                break
            elif status in ("failed", "cancelled"):
                print(f"{RED}[Error] Server aborted generation: {status}{RESET}")
                return
            time.sleep(3)

        print("Downloading 3D model...")
        file_res = requests.get(model_url, timeout=30, verify=False)
        file_res.raise_for_status()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"model_{timestamp}.glb"
        filepath = os.path.join(target_dir, filename)

        with open(filepath, "wb") as f:
            f.write(file_res.content)

        print(f"\n{GREEN}[Success] Model saved to: {filepath}{RESET}")

    except requests.exceptions.HTTPError as e:
        print(
            f"\n{RED}[API Error] HTTP {e.response.status_code}: {e.response.text}{RESET}"
        )
    except requests.exceptions.RequestException as e:
        print(f"\n{RED}[Network Error] Failed to connect to the server: {e}{RESET}")


def main():
    config = load_settings()

    print(f"{CYAN}{BANNER}{RESET}")

    while True:
        api_key = config["Settings"].get("api_key", "")
        save_dir = config["Settings"].get("save_dir", "models")
        display_dir = os.path.abspath(os.path.join(APP_DIR, save_dir))

        key_status = f"{GREEN}Set{RESET}" if api_key else f"{RED}NOT SET{RESET}"

        print("-" * 44)
        print(f"API Key:        {key_status}")
        print(f"Save Directory: {display_dir}")
        print("-" * 44)
        print("1. Generate model")
        print("2. Change API key")
        print("3. Change saving directory")
        print("4. Reset settings")
        print("0. Exit")
        print("-" * 44)

        choice = input("Select an action: ").strip()

        if choice == "1":
            generate_model(api_key, save_dir)

        elif choice == "2":
            new_key = input("Enter new Tripo3D API key: ").strip()
            if not new_key:
                print("[Cancelled] API key was not changed.")
            elif not new_key.startswith("tsk_"):
                print(f"{RED}[Error] Invalid key. API key must start with 'tsk_'.{RESET}")
            else:
                config["Settings"]["api_key"] = new_key
                save_settings(config)
                print(f"{GREEN}[OK] API key updated.{RESET}")

        elif choice == "3":
            new_dir = input("Enter new folder path: ").strip().strip('"')
            if new_dir:
                config["Settings"]["save_dir"] = os.path.abspath(new_dir)
                save_settings(config)
                print(
                    f"{GREEN}[OK] Save directory changed to: {config['Settings']['save_dir']}{RESET}"
                )
            else:
                print("[Cancelled] Save directory was not changed.")

        elif choice == "4":
            confirm = (
                input(
                    f"Are you sure you want to reset all settings to default? ({GREEN}y{RESET}/{RED}n{RESET}): "
                )
                .strip()
                .lower()
            )
            if confirm in ("y", "yes"):
                config = get_default_config()
                save_settings(config)
                print(f"{GREEN}[OK] Settings have been reset to defaults.{RESET}")
            else:
                print("[Cancelled] Reset aborted.")

        elif choice == "0":
            print("Exiting program...")
            break

        else:
            print(f"{RED}[!] Invalid input. Please enter a number from 0 to 4.{RESET}")


if __name__ == "__main__":
    main()
