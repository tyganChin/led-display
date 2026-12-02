import os

screens = sorted([
    file for file in os.listdir("screens/")
    if file.lower().endswith(".gif")
])

with open("README.md", "w") as f:
    f.write("# LED Display Screens\n\n")

    for i in range(0, len(screens), 2):
        f.write('<table><tr>\n')

        for screen in screens[i:i + 2]:
            name = os.path.splitext(screen)[0].replace("_", " ").title()

            f.write(
                f'<td align="center">'
                f'<h3>{name}</h3>'
                f'<img src="screens/{screen}" width="100%">'
                f'</td>\n'
            )

        f.write('</tr></table>\n\n')