# ---------------------------------------------------------------------------------------------------------------------------------
# --- csv_chx.py
# --- Compare bank CSV file with local GnuCash CSV file, and report on matching and non-matching transactions.
# 
# --- Basic working version.  Outputs non-matching entries from Banks and ambiguous amounts in Gnu.
# ---------------------------------------------------------------------------------------------------------------------------------

import os 
import platform
import sys
import csv
from version import __version__

# ---------------------------------------------------------------------------------------------------------------------------------
# --- Global Variables
# ---------------------------------------------------------------------------------------------------------------------------------
zDebug: bool = True
find_fail: int = -1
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

 # --- Dictionaries to hold the bank and local records, to be built up into lists of records from bank and Gnu.
record_bank: dict = {"Date": [], "Amount": [], "Type": [], "Description": [], "Matches": [], "Duplicates1": []}
record_local: dict = {"Date": [], "Amount": [], "Matches": [], "Duplicates1": []}
bank_records: list = []
local_records: list = []


def get_os() -> str:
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
    # --- Get Command Line Arguments as a list.  If no arguments are provided, print usage and exit.
    # -----------------------------------------------------------------------------------------------------------------------------
    args: list = sys.argv
    if len(args) == 1 or len(args) > 2:
        print("Version:", __version__)
        print("Usage: python csv_chx.py <account_name>")
        print("or: python csv_chx.py <account_name_NatWest> <account_name_Gnu>")
        sys.exit(1)
    
    if zDebug:
        print("Command Line Arguments:", args[1:])
    return args


def get_file_names(args: list) -> tuple:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Get file names of bank and local CSV files based on command line arguments.  If only one argument is provided, 
    # --- assume it's the account name and construct the file names.  If two arguments are provided, assume they are the full 
    # --- file names.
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
    # --- Check if supplied file name exists.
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
    # --- Check if account name is valid
    # -----------------------------------------------------------------------------------------------------------------------------
    if account_name in bank_name_dict:
        return True
    else:
        print(f"Invalid account name '{account_name}'. Valid names are: {list(bank_name_dict.keys())}")
        sys.exit(1)
        return False


def read_csv_file(file_name: str) -> list:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Read CSV file and return list of rows
    # -----------------------------------------------------------------------------------------------------------------------------
    rows: list = []
    with open(file_name, "r") as f:
        data = csv.DictReader(f)
        for row in data:
            rows.append(row)
    return rows


def get_accounts_data(file_names: list) -> list:

    print(f"Reading CSV files: {file_names}")

    [account_data_bank, account_data_local] = file_names

    # --- Read CSV files into lists of dictionaries, and then get which account is being checked from the GNU CSV file. 
    account_data_bank_rows: list = read_csv_file(account_data_bank)
    account_data_local_rows: list = read_csv_file(account_data_local)

    account_name: str = get_csv_account_name(account_data_local_rows)

    # --- Load Bank CSV data into a dictionary.
    for row in account_data_bank_rows:
        bank_value: float = float(row["Value"])
        bank_date: str = row["Date"]
        bank_type: str = row["Type"]
        bank_description: str = row["Description"]
        bank_matches: int = 0
        bank_duplicates: int = 0
        record_bank["Date"].append(bank_date)
        record_bank["Amount"].append(bank_value)
        record_bank["Type"].append(bank_type)
        record_bank["Description"].append(bank_description)
        record_bank["Matches"].append(bank_matches)
        record_bank["Duplicates1"].append(bank_duplicates)

        bank_records.append({"Date": bank_date, "Amount": bank_value, "Type": bank_type, "Description": bank_description, "Matches": bank_matches, "Duplicates1": bank_duplicates})
        #print(f"Bank date: {record_bank['Date'][-1]}, Bank amount: {record_bank['Amount'][-1]}")

    # --- Load GNU CSV data into a dictionary.
    for row in account_data_local_rows:
        #amounts_local["Full Name"].append(row["Full Account Name"])
        if row["Account Name"] == account_name: # --- Gnu's double entry book-keeping system shows xactions as source and xfer accounts, only want the source account side.
            local_value: float = float(row["Amount Num."])
            local_date: str = row["Date"]
            local_matches: int = 0
            local_duplicates: int = 0
            record_local["Amount"].append(local_value)
            record_local["Date"].append(local_date)
            record_local["Matches"].append(local_matches)
            record_local["Duplicates1"].append(local_duplicates)

            local_records.append({"Date": local_date, "Amount": local_value, "Matches": local_matches, "Duplicates1": local_duplicates})

    return bank_records, local_records


def get_csv_account_name(csv_data: list) -> str:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Get account name from (bank) CSV data
    # -----------------------------------------------------------------------------------------------------------------------------
    if len(csv_data) == 0:
        print("CSV data is empty.")
        sys.exit(1)

    # --- Check if the account name in the CSV data matches any of the valid account names in gnu_name_list. 
    zFound: bool = False
    for row in csv_data:
        account_name = row["Account Name"]
        payment_type =row["Number"]
        for acc in gnu_name_list:
            if account_name.find(str(acc)) != find_fail and payment_type != "Transfer":
                if zDebug:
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


def format_currency(amount: float) -> str:
    # --- Format amount as currency with £ sign and two decimal places, with + or - sign.
    if amount >= 0:
        return '+£{:,.2f}'.format(amount)
    else:
        return '-£{:,.2f}'.format(abs(amount))


def extract_description(type: str, description: str) -> str:
    # -----------------------------------------------------------------------------------------------------------------------------
    # --- Extract Description from Bank CSV Data
    # -----------------------------------------------------------------------------------------------------------------------------
    if description is None:
        return ""

    if type == "POS":
        # --- For POS transactions, extract the description between the first and second commas.
        first_comma_index = description.find(",")
        if first_comma_index != find_fail:
            second_comma_index = description.find(",", first_comma_index + 1)
            if second_comma_index != find_fail:
                return description[first_comma_index + 1:second_comma_index].strip().title()
            else:
                return description[first_comma_index + 1:].strip().title()
        else:
            return description.strip()

    return description


def match_amounts(records: list) -> int:
    [bank_records, local_records] = records

    for b_recd in bank_records:
        # --- Count how many times the bank amount matches local amounts.
        for l_recd in local_records:
            if b_recd["Amount"] == l_recd["Amount"]:
                b_recd["Matches"] += 1
    
        for b_recd1 in bank_records:
            if b_recd["Amount"] == b_recd1["Amount"]:
                # print(f"Duplicate bank amount found: {b_recd['Amount']} on {b_recd['Date']}")
                b_recd["Duplicates1"] += 1

        description: str = extract_description(b_recd["Type"], b_recd["Description"])  
    
        match b_recd["Matches"]:
            case 0:
                print(f"--- Bank amount {format_currency(b_recd['Amount'])} \t on {b_recd['Date']}  for  {description}  -- not found in local amounts.")
            case 1:
                #print(f"Bank amount {b_recd['Amount']} matched in local amounts.")
                record_bank["Matches"].append(b_recd["Matches"])
            case _:
                if b_recd["Duplicates1"] != b_recd['Matches']:
                    print(f"--- Bank amount {format_currency(b_recd['Amount'])}  on {b_recd['Date']}  matched {b_recd['Matches']} times in local amounts,{b_recd['Duplicates1']} times in bank amounts.")
    
    N_amount_matches = sum(recd in record_local["Amount"] for recd in record_bank["Amount"])
    print(f"--- Number of matching amounts: {N_amount_matches} out of {len(record_bank['Amount'])} bank amounts.   ")
    
    return 0

def main():

    program_name:str = sys.argv[0]
    print("Program Name:", program_name)

    # --- Get run environment.
    run_env: dict = get_run_env()
    print("Run Environment:", run_env)

    os.chdir(run_env["Bank_Dir"])

    # --- For development purposes, if running in VSCode, set the account name here. Otherwise, get it from command line arguments.
    if not run_env["In_VSCode"]:
        args: list = get_args()
        account_data_bank, account_data_local = get_file_names(args)
    else:
        account_data_bank, account_data_local  = "Current_NatWest.csv" , "Current_Gnu.csv" # --- For testing in VSCode, set the account name here.

    # --- Get bank and local records from CSV files.
    bank_records, local_records = get_accounts_data([account_data_bank, account_data_local])

    # --- Use the debit or credit amounts as the main way to match transactions between the bank and local CSV files. 
    match_amounts([bank_records, local_records])
 
if __name__ == "__main__":
    main()


