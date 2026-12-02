import os
import random

screens = sorted([
    file for file in os.listdir("screens/")
    if file.lower().endswith(".gif")
])
random.shuffle(screens)

with open("README.md", "w") as f:
    f.write("# LED Display Screens\n\n")

    for i in range(0, len(screens), 2):
        row = screens[i:i + 2]

        f.write('<p align="left">\n')

        for screen in row:
            f.write(
                f'  <img src="screens/{screen}" width="45%">\n'
            )

        f.write('</p>\n\n')