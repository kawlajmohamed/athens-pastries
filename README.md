# Athens Pastries website concept

Every time something changes in this repository, GitHub puts the photos from `photos/` into the page and publishes it with GitHub Pages.

## Adding photos by pasting links (easiest)
1. Open `photo-links.txt` and click the pencil icon to edit it.
2. On Pinterest, right-click the photo (on a phone, press and hold it) and choose **Copy image address**.
3. Paste it after the right name and delete the `#` at the start of that line, like:
   `menu-spanakopita: https://i.pinimg.com/736x/ab/cd/ef/abcdef.jpg`
4. Click **Commit changes**. The site updates in about a minute.

**Section backgrounds:** at the bottom of `photo-links.txt` there are `bg-…` names (`bg-home`, `bg-menu`, `bg-story`, `bg-catering`, `bg-footer` and more). Paste a pattern or texture link there to put it behind that whole section. A soft veil goes over it automatically so the writing stays readable. To make an image show more or less, change the last number of its veil in `BACKGROUNDS` near the top of `add_photos.py`: lower shows more of the image, higher shows less.

If a photo doesn't show up, open the **Actions** tab, click the latest run, then **build → Run python add_photos.py** to see which link didn't work.

## Adding photos by uploading files
1. Open the `photos` folder on github.com.
2. Click **Add file → Upload files**, drop your photos in, and click **Commit changes**.
3. About a minute later the site updates. Check the **Actions** tab to watch it run.

Name each photo after its spot on the page (jpg, png or webp):

| Spot | File names |
|---|---|
| Top slideshow | `hero-loukoumades`, `hero-pies`, `hero-coffee`, `hero-cafe` |
| Loukoumades section | `louk-honey` (shown first), `louk-cinnamon`, `louk-chocolate` |
| Menu | `menu-loukoumades`, `menu-galaktoboureko`, `menu-bougatsa`, `menu-tiropita`, `menu-spanakopita`, `menu-kreatopita`, `menu-cheese-pocket`, `menu-greek-coffee`, `menu-freddo`, `menu-frappe` |
| Our Story | `story` |
| Catering page | `catering` |

Spots without a photo keep their placeholder.

## Files
- `athens-pastries-redesign.html`: the home page design (edit this one for text or design changes)
- `catering-content.html`: the catering page's content (it shares the home page's header, footer and styles)
- `add_photos.py`: puts the photos into both pages and writes them to `site/`
- `.github/workflows/publish.yml`: runs the script and publishes the site
