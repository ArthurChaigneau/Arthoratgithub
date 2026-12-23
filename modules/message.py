import os
def run(**args):
    message = args.get("message","hello world !")
    with open("message.txt","w") as f:
        f.write(message)
    os.system(f'notepad.exe "message.txt"')
    return f'Message lu {message}'
