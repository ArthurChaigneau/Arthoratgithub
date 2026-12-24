import os
import tempfile

def run(**args):
    title = str(args.get("title", "Sensibilisation"))
    texte = str(args.get("texte", "Texte"))

    hta = f"""
    <html>
    <head>
        <title>{title}</title>
        <HTA:APPLICATION
            APPLICATIONNAME="Sensibilisation"
            BORDER="dialog"
            CAPTION="yes"
            SHOWINTASKBAR="yes"
            SYSMENU="yes"
        />
        <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #172033;
                color: white;
                text-align: center;
                padding: 35px;
            }}
            h1 {{ color: #ffcc00; }}
            p {{ font-size: 18px; }}
        </style>
    </head>
    <body>
        <h1>{title}</h1>
        <p>{texte}</p>
    </body>
    </html>
    """

    path = os.path.join(
        tempfile.gettempdir(),
        "sensibilisation.hta"
    )

    with open(path, "w", encoding="utf-8") as file:
        file.write(hta)

    os.startfile(path)

    return {"success": True, "file": path}