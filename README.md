# Desktop Preferences

Export the preferences for a single application into a new folder. Review paths and keyboard shortcuts before copying settings into a live installation. The export excludes executables and DLLs.

## Start here

```sh
python3 bench.py list
python3 bench.py find hotkeys
python3 bench.py export gInk ../gink-preferences
```

Use a Git checkout and Python 3.9 or later. Export creates a new directory outside the checkout and refuses to replace an existing one. It copies tracked working files and restores repeated paths from [aliases.json](aliases.json). Edits to a shared source apply to all its aliases on the next export.

## Projects

| Project | Contents | Original revision |
| --- | --- | --- |
| [MY_sublime](preferences/sublime/) | Sublime Text preferences, themes and shortcuts | [b5ffa90a](https://github.com/ahmelkholy/Desktop-Preferences/tree/b5ffa90a3b1ecdf2e04c75dc314e291a4763c349) |
| [gInk](preferences/gink/) | Annotation pens, keyboard shortcuts and display preferences | [7c4a1824](https://github.com/ahmelkholy/Desktop-Preferences/tree/7c4a18241d58c186884257d746041560ae62acca) |
| [SumatraPdf](preferences/sumatra/) | PDF reader preferences | [00115639](https://github.com/ahmelkholy/Desktop-Preferences/tree/00115639b3e191c8617f7e2a9c9f13fc4f6a6390) |

## Restore an original version

[projects.json](projects.json) records the source branch, commit, tree and files retained only in history. The tag for each project preserves its complete original layout and parent commits. For example,

```sh
git clone --single-branch --branch original/MY_sublime https://github.com/ahmelkholy/Desktop-Preferences.git MY_sublime-original
git -C MY_sublime-original switch -c master
```
