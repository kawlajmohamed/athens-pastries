# Athens Pastries website concept

Every time something changes in this repository, GitHub puts the photos from `photos/` into the page and publishes it with GitHub Pages.

## Adding photos
1. Open the `photos` folder on github.com.
2. Click **Add file → Upload files**, drop your photos in, and click **Commit changes**.
3. About a minute later the site updates. Check the **Actions** tab to watch it run.

Name each photo after its spot on the page (jpg, png or webp):

| Spot | File names |
|---|---|
| Top slideshow | `hero-loukoumades`, `hero-pies`, `hero-coffee`, `hero-cafe` |
| Loukoumades section | `louk-cinnamon`, `louk-chocolate`, `louk-honey` |
| Menu | `menu-loukoumades`, `menu-galaktoboureko`, `menu-bougatsa`, `menu-tiropita`, `menu-spanakopita`, `menu-kreatopita`, `menu-cheese-pocket`, `menu-greek-coffee`, `menu-freddo`, `menu-frappe` |
| Our Story | `story` |

Spots without a photo keep their placeholder.

## Files
- `athens-pastries-redesign.html`: the page design (edit this one for text or design changes)
- `add_photos.py`: puts the photos into the page
- `.github/workflows/publish.yml`: runs the script and publishes the site
