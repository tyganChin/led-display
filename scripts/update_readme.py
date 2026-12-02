import os

screens = sorted([
    file for file in os.listdir("screens/")
    if file.lower().endswith(".gif")
])

with open("README.md", "w") as f:
    f.write("# LED Display Screens\n\n")

    for screen in screens:
        name = os.path.splitext(screen)[0].replace("_", " ").title()

        f.write(f"### {name}\n\n")
        f.write(f"![{name}](screens/{screen})\n\n")