# Tripo3D AI Model Generator

A lightweight console utility for generating untextured 3D models (`.glb`) from text prompts using the [Tripo3D API](https://developers.tripo3d.ai/en).

## Prerequisites

* **API Key & Credits Required:** Using the Tripo3D API requires a valid API key and an active API credit balance (paid tokens). Standard free web-studio credits cannot be used for API requests.

## Folder Structure

Keep the following files in the same directory:
* `Tripo3DGenerator.exe` — main executable file.
* `settings.txt` — configuration file storing your API key and output path (created automatically on first launch if missing).
* `README.md` — usage instructions.

## Setup & Getting an API Key

1. Open the [Tripo3D API Keys page](https://developers.tripo3d.ai/en/keys) and sign in to your account.
2. Click **Create Key** to generate a new secret key (it starts with `tsk_`).
3. **Copy the key immediately** — for security reasons, it is displayed only once and cannot be viewed again after closing the window.
4. Make sure you have topped up your API credit balance on the developer portal.
5. Launch `Tripo3DGenerator.exe`, enter `2` (`Change API key`), and paste your copied key.

## Usage

Run `Tripo3DGenerator.exe` and enter a number to select an action:

* **`1. Generate model`** — Prompts you for a text description in English, sends the task to Tripo3D, waits for completion, and downloads the resulting `.glb` file into your configured save folder.
* **`2. Change API key`** — Updates your Tripo3D API key in `settings.txt`.
* **`3. Change saving directory`** — Sets a custom folder for saving generated models.
* **`4. Reset settings`** — Restores `settings.txt` to default values (clears the API key and resets the output folder to `./models`).
* **`0. Exit`** — Closes the application.

## Configuration (`settings.txt`)

You can also edit `settings.txt` manually using any text editor:

```ini
[Settings]
api_key = your_api_key_here
save_dir = C:\(\Path\To\models\)
```

## MADE BY [NeZoX](https://github.com/nezoxplayyt-source)
