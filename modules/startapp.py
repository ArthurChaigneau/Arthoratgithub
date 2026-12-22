import os
def run(**args):
    executable = args.get("executable")
    if not executable:
        os.startfile("notepad.exe")
    else:
        os.startfile(executable)
    try:
        os.startfile(executable)

        processes = os.popen("tasklist").read()

        return {
            "success": os.path.basename(executable).lower() in processes.lower(),
            "executable": executable,
            "processes": processes
        }

    except Exception as e:
        return {"error": str(e)}