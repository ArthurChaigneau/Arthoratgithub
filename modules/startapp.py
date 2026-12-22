import os
def run(**args):
    executable = args.get("executable")
    file ="notepad.exe"
    if not executable:
        os.startfile("notepad.exe")

    else:
        os.startfile(executable)
        file = executable
    try:
        processes = os.popen("tasklist").read()

        return {
            "success": f'{file} lancé',
            "executable": executable,
            "processes": processes
        }

    except Exception as e:
        return {"error": str(e)}