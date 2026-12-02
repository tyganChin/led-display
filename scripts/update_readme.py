import os

screens = sorted([
    file for file in os.listdir("screens/")
    if file.lower().endswith(".gif")
])

with open("README.md", "w") as f:
    f.write("# LED Display Screens\n\n")

    for i in range(0, len(screens), 2):
        f.write('<table width="100%"><tr>\n')

        for screen in screens[i:i + 2]:
            name = " ".join(os.path.splitext(screen)[0].split("_")[1:]).title()

            f.write(
                '<td width="50%" align="center" valign="top">\n'
                f'<h3 align="center">{name}</h3>\n'
                f'<img src="screens/{screen}" width="80%" '
                'style="aspect-ratio: 2 / 1; object-fit: contain;">\n'
                '</td>\n'
            )

        f.write('</tr></table>\n\n')