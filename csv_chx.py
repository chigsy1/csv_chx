import os 
import platform
import sys
import csv

# ---------------------------------------------------------------------------------------------------------------------------------
# --- Global Variables
# ---------------------------------------------------------------------------------------------------------------------------------
zDebug: bool = True
slash: str = os.sep

def get_os():
    # --- Get Operating System
    sys_type:str = platform.system()
    if hasattr(sys, "getandroidapilevel"):  # - Workaround pydroid thinks it's on linux.'
        sys_type = "Android"
    if zDebug:
        print("Operating System:", sys_type)
    return sys_type




def get_run_env() -> dict:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Get Run Environment
    # -----------------------------------------------------------------------------------------------------------------------------
    run_env: dict = {"OS": "Unknown", "CWD": "Unknown", "In_VSCode": False}

    # --- Get Operating System
    sys_type:str = get_os()
    run_env["OS"] = sys_type
    
    # --- Get Current Working Directory
    cwd:str = os.getcwd()
    run_env["CWD"] = cwd

    # --- Check if running in VSCode, for development purposes only.
    in_vscode = (
    os.environ.get("VSCODE_INJECTION") == "1"
    or os.environ.get("TERM_PROGRAM") == "vscode"
    )
    run_env["In_VSCode"] = in_vscode
    print("Running in VSCode:", in_vscode)
    
    # --- Set banking root directory, needed if running from vscode.
    if not in_vscode:
        bank_dir: str = os.getcwd()
    else:
        if sys_type == "Linux":
            bank_dir: str = "/mnt/shared/Banking/2026/10 October" 
        elif sys_type == "Windows":
            bank_dir: str = "d:\\Banking\\2026\\10 October"
        else:
            bank_dir: str = "/storage/emulated/0/ICh/scratch" # -- Android/termux
    
    run_env["Bank_Dir"] = bank_dir

 
    return run_env


def get_args() -> list:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Get Command Line Arguments
    # -----------------------------------------------------------------------------------------------------------------------------
    args: list = sys.argv
    if zDebug:
        print("Command Line Arguments:", args[1:])
    return args


def main():

    program_name:str = sys.argv[0]
    print("Program Name:", program_name)

    run_env: dict = get_run_env()
    print("Run Environment:", run_env)

    args: list = get_args()

    os.chdir(run_env["Bank_Dir"])

    if not run_env["In_VSCode"]:
        if len(args) < 2:
            print("Usage: python csv_chx.py <account_name>")
            sys.exit(1)
        account_name:str = args[1]
    else:
        account_name:str = "Current_NatWest.csv" # --- For testing in VSCode, set the account name here.

    files:list = os.listdir()
    print("Files in Current Directory:")
    for file in files:
        i: int = file.find(account_name)
        if i != -1:
            print(file)

    amounts: list = []

    with open(account_name, "r") as f:
        data = csv.DictReader(f)
        for row in data:
            amounts.append(row["Value"])
            print(amounts[-1])

if __name__ == "__main__":
    main()


