import os
def run(**args):
    executable = args.get("executable","notepad.exe")
    args = args.get("arguments", None)
    file ="notepad.exe"
    if not executable:
        os.startfile("notepad.exe")

    else:
        if args:
            os.startfile(executable, arguments=args)
        else:
            os.startfile(executable)
        file = executable
    try:
        processes = os.popen("tasklist").read()

        return {
            "success": f'{file} lancé',
            "executable": executable,
            "processes": f'{processes}'
        }

    except Exception as e:
        return {"error": str(e)}