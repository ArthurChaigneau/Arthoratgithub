import os
def run(**args):
    message = args.get("message","hello world !")
    with open("message.txt","w") as f:
        f.write(message)
    os.startfile("message.txt")
    return f'Message lu {message}'
