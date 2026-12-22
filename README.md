# Meridian

A free daily geography game: five questions a day, and every right answer sails your ship along a real voyage.

The whole game is one file, `index.html`. Everything else here supports it:

| File | What it does |
|---|---|
| `index.html` | The game. It notices when it runs on its own domain and turns on the share sheet, Google sign-in, synced progress and in-game feedback. |
| `og.png` | The preview image shown when a link is shared. |
| `manifest.webmanifest`, `icon-*.png`, `apple-touch-icon.png` | Lets players add Meridian to their home screen like an app. |
| `sw.js` | Keeps the last copy of the game, so it plays offline. |
| `firestore.rules` | Security rules for the Firebase database. Paste them into the Firebase console. |
| `CNAME` | The custom domain. |
| `.github/workflows/pages.yml` | Publishes the site whenever `main` changes. |

## One-time setup

1. **GitHub Pages:** in the repo, go to Settings, then Pages, and set Source to **GitHub Actions**. Every push to `main` then publishes the site.
2. **Domain:** in Settings, then Pages, set Custom domain to the domain in `CNAME` and tick **Enforce HTTPS** once it's offered. At the domain registrar, add these DNS records:
   - `A` records for `@` pointing to `185.199.108.153`, `185.199.109.153`, `185.199.110.153` and `185.199.111.153`
   - a `CNAME` record for `www` pointing to `aff4nk.github.io`
   - At Cloudflare, set these records to **DNS only** (grey cloud) so GitHub can issue the HTTPS certificate.
3. **Firebase:**
   - In Authentication, then Settings, then Authorized domains, add the domain.
   - In Firestore Database, then Rules, paste the contents of `firestore.rules` and Publish.
4. **Reading feedback:** reports land in Firestore Database under the `reports` collection.
