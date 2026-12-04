import os 
import platform
import sys
import csv

# ---------------------------------------------------------------------------------------------------------------------------------
# --- Global Variables
# ---------------------------------------------------------------------------------------------------------------------------------
zDebug: bool = True
slash: str = os.sep
bank_name_dict: dict = {
    "Current": "NatWest",
    "Joint": "Lloyds"
}
gnu_name_list: list = [
    "Current",
    "Joint"
]
acc_pkg_name: str = "Gnu"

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
    if len(args) == 1 or len(args) > 2:
        print("Usage: python csv_chx.py <account_name>")
        print("or: python csv_chx.py <account_name_NatWest> <account_name_Gnu>")
        sys.exit(1)
    
    if zDebug:
        print("Command Line Arguments:", args[1:])
    return args


def get_file_names(args: list) -> tuple:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Get File Names
    # -----------------------------------------------------------------------------------------------------------------------------
    if len(args) == 2: # --- If only one argument is provided, assume it's the account name and construct the file names.
        account_name:str = args[1]
        check_valid_account_name(account_name)

        bank_name:str = bank_name_dict[account_name]
        account_data_bank:str = account_name + "_" + bank_name + ".csv"
        account_data_local:str = account_name + "_" + acc_pkg_name + ".csv"

    if len(args) == 3: # --- If two arguments are provided, assume they are the full file names.
        account_data_bank:str = args[1]
        account_data_local:str = args[2]

    check_file_exists(account_data_bank)
    check_file_exists(account_data_local)

    return account_data_bank, account_data_local


def check_file_exists(file_name: str) -> bool:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Check if File Exists
    # -----------------------------------------------------------------------------------------------------------------------------
    if os.path.isfile(file_name):
        # print(f"File '{file_name}' exists.")
        return True
    else:
        print(f"File '{file_name}' does not exist.")
        sys.exit(1)
        return False


def check_valid_account_name(account_name: str) -> bool:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Check if Account Name is Valid
    # -----------------------------------------------------------------------------------------------------------------------------
    if account_name in bank_name_dict:
        return True
    else:
        print(f"Invalid account name '{account_name}'. Valid names are: {list(bank_name_dict.keys())}")
        sys.exit(1)
        return False


def read_csv_file(file_name: str) -> list:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Read CSV File and Return List of Rows
    # -----------------------------------------------------------------------------------------------------------------------------
    rows: list = []
    with open(file_name, "r") as f:
        data = csv.DictReader(f)
        for row in data:
            rows.append(row)
    return rows




def get_csv_account_name(csv_data: list) -> str:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Get Account Name from CSV Data
    # -----------------------------------------------------------------------------------------------------------------------------
    if len(csv_data) == 0:
        print("CSV data is empty.")
        sys.exit(1)
    
    zFound: bool = False
    for row in csv_data:
        account_name = row["Account Name"]
        payment_type =row["Number"]
        for acc in gnu_name_list:
            if account_name.find(str(acc)) != -1 and payment_type != "Transfer":
                print(f"Match found:{acc}")
                zFound = True
                account_name: str= acc
                break
        if zFound:
            break
    if zFound:
        return account_name
    else:
        print("No matching account name found in CSV data.")
        sys.exit(1)

def main():

    program_name:str = sys.argv[0]
    print("Program Name:", program_name)

    run_env: dict = get_run_env()
    print("Run Environment:", run_env)


    os.chdir(run_env["Bank_Dir"])

    if not run_env["In_VSCode"]:
        args: list = get_args()
        account_data_bank, account_data_local = get_file_names(args)
    else:
        account_data_bank, account_data_local  = "Current_NatWest.csv" , "Current_Gnu.csv" # --- For testing in VSCode, set the account name here.

    files:list = os.listdir()
    print("Files in Current Directory:")
    for file in files:
        i: int = file.find(account_data_bank)
        if i != -1:
            print(file)

    amounts_bank: list = []
    amounts_local: dict = {"Date": [], "Amount": [], "Matched": []}

    account_data_bank_rows: list = read_csv_file(account_data_bank)
    account_data_local_rows: list = read_csv_file(account_data_local)

    account_name: str = get_csv_account_name(account_data_local_rows)

    # --- Load Bank CSV data into a list.
    for row in account_data_bank_rows:
        amounts_bank.append(row["Value"])
        #print(amounts_bank[-1])

    # --- Load GNU CSV data into a list.
    for row in account_data_local_rows:
        #amounts_local["Full Name"].append(row["Full Account Name"])
        if row["Account Name"] == account_name: # --- Gnu's double entry book-keeping system show xactions as credit and debit, only want the main account side.
            amounts_local["Amount"].append(row["Amount Num."])
            amounts_local["Date"].append(row["Date"])
            #amounts_local["Matched"].append(True if row["Amount Num."] in amounts_bank else False)
            #print(amounts_local["Amount"][-1])

    N_amount_matches = sum(amnt in amounts_local["Amount"] for amnt in amounts_bank)
    print(f"Number of matching amounts: {N_amount_matches} out of {len(amounts_bank)}")

if __name__ == "__main__":
    main()


