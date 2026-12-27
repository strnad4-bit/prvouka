# Lesní prvouka

A Czech study app for a second-grader, built around pages 16–32 of the *Prvouka 2* textbook. It runs in a phone browser, works without a signal, and sends nothing anywhere.

- **Na procházku**: three cards at a time for the forest, chosen by season, plus a spotting game (Hledačka).
- **Učíme se doma**: 12 lessons that follow the book pages. Each has short reading cards, games and questions.
- **Můj herbář**: every finished set of cards adds one tree to the collection.
- **Zopakovat si**: questions that did not work out the first time wait here until they do.
- **Pro rodiče**: what each book page covers, and a button to clear progress.

## Put it on GitHub Pages

1. On github.com create a new **public** repository, for example `prvouka`. (Pages on a private repository needs a paid plan.)
2. Choose *uploading an existing file* and drag in everything from this folder, including the `icons`, `data` and `src` folders. Commit.
3. Open *Settings → Pages*. Under *Branch* pick `main` and `/ (root)`, then *Save*.
4. After a minute or two the app is at `https://YOUR-NAME.github.io/prvouka/`.

Do not upload the scanned textbook. The repository is public and the book is copyrighted.

## Put it on the phone

Do this at home, on Wi-Fi:

- **iPhone**: open the address in Safari, then *Share → Add to Home Screen*.
- **Android**: open it in Chrome, then *menu → Add to Home screen* (or *Install app*).

Open it once from the new icon while still online and tap *Na procházku*. When it says **Připraveno i bez signálu**, it will work in the forest. To be sure, turn on airplane mode and open it again.

Progress is saved separately on each phone.

## Change the content

| File | What is in it |
|---|---|
| `data/aktivity.json` | the original 30 cards from the prepared pack |
| `data/aktivity-navic.json` | cards added to cover the rest of the book |
| `data/lekce.json` | reading cards, games, herbarium, spotting lists |
| `data/ucebnice.json` | page-by-page notes, shown under *Pro rodiče* |
| `src/app.html`, `src/sw.js` | the app itself |

After any change run `python build.py`. It checks the data and rebuilds `index.html` and `sw.js`. Upload both, together with the files you changed. Phones pick up the new version the second time the app is opened online.

Do not edit `index.html` directly: the next build overwrites it, and phones would not notice the change.
