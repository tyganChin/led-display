import os

screens = sorted([
    file for file in os.listdir("screens/")
    if file.lower().endswith(".gif")
])

with open("README.md", "w") as f:
    f.write("# LED Display Screens\n\n")

    for i in range(0, len(screens), 2):
        row = screens[i:i + 2]

        f.write(
            '<table width="100%">\n'
            '<tr>\n'
            '<td width="50%" valign="top">\n'
        )

        for j, screen in enumerate(row):
            name = " ".join(
                os.path.splitext(screen)[0].split("_")[1:]
            ).title()

            f.write(f'<h3>{name}</h3>\n')
            f.write(
                f'<img src="screens/{screen}" width="80%">\n'
            )

            if j == 0 and len(row) == 2:
                f.write('</td>\n<td width="50%" valign="top">\n')

        f.write('</td>\n</tr>\n</table>\n\n')