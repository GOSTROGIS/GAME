# The forms

[Open the live gallery](https://gostrogis.github.io/HOLLOW-MARCH/models/). The left image opens the illustration. The right opens the orbitable model and its animation timeline beside the painting. Use a catalog key in the query string to share a specific entry, such as [Asta Splice](https://gostrogis.github.io/HOLLOW-MARCH/models/?entry=register/asta_splice).

## How the forms reach the site

Every push to main runs the Gallery Pages workflow, which builds the site and publishes it at [gostrogis.github.io/HOLLOW-MARCH](https://gostrogis.github.io/HOLLOW-MARCH/). The build publishes [the peoples page](https://gostrogis.github.io/HOLLOW-MARCH/peoples/) from `site/peoples/index.html` together with everything it links to: the March roster portraits, the catalog thumbnails and four-view sheets, `forms.css`, `forms.js` and the model viewer. It makes each painting thumbnail under `models/portraits` from the concept art the model gallery shows beside that model, fitted inside 280 by 420. The build fails if the page links to a file it did not publish, and it names every catalog actor the page does not yet show.

After the workflow succeeds, open a portrait and its model, play an attack and follow the Yard link. Check a mobile viewport as well as desktop.

## Add new fighters

Add the fighters to the model catalog and the Yard records in this repository, then add each one's card to `site/peoples/index.html` under its faction. Push to main. The build publishes the new thumbnails, views and painting thumbnails with the page. Confirm the source archive pin, check the published site size and test a fight from the new batch before recording the release.

`export.mjs` still writes the forms gallery on its own to `dist/forms/models` from a local gallery build, for review outside the site.
