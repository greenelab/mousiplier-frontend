# MousiPLIER

[Software archive](https://mousiplier.greenelab.com/) ·
[Paper](https://doi.org/10.1523/ENEURO.0313-23.2024) ·
[Model and analysis](https://github.com/greenelab/mousiplier)

The original explorer let researchers inspect mouse gene expression through
196 latent variables. Researchers could compare activity across experiments,
rank participating genes and visualize gene networks. The public instance has
retired. The archive replays the LV41 example from Zhang et al. in the
browser. It makes no API requests, accepts no submissions and includes no
analytics.

## Local setup

### Serve the archive

Clone this repository and open [docs/index.html](docs/index.html) directly,
or serve the static files on loopback with Python 3.

```sh
git clone https://github.com/greenelab/mousiplier-frontend.git
cd mousiplier-frontend
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open <http://127.0.0.1:8000/>. Select **Replay example** or choose an
individual step. With reduced motion enabled, the button advances a step at
a time. The final result and downloadable numbers work without JavaScript.
To host a copy on another domain, publish only the files in `docs/` and
omit or replace `CNAME`. The fallback for old bookmarks in `404.html`
assumes a site served from the domain root.

### Reproduce LV41 from the public model

The public weights are enough to examine mouse genes and gene sets without
a database, a retraining run or the historical API. Run this from the web
repository with a recent Python 3 installation. The script uses only the
standard library.

```sh
git clone https://github.com/greenelab/mousiplier.git ../mousiplier
git -C ../mousiplier checkout --detach 0ef677970c6ba95924221cf2a78b1fc0a3398ee1
python3 scripts/lv41.py ../mousiplier/output > /tmp/mousiplier-lv41.txt
diff -u docs/lv41.txt /tmp/mousiplier-lv41.txt
```

No differences are expected. The script checks the SHA-256 of each source
matrix. In [the published outputs](https://github.com/greenelab/mousiplier/tree/0ef677970c6ba95924221cf2a78b1fc0a3398ee1/output),
`filtered_Z.tsv` contains gene weights and `filtered_U.tsv` contains gene set
weights. Both cover 196 variables. The unfiltered matrices cover a different
184-variable model. For new expression data, see the model repository's
[transformation code](https://github.com/greenelab/mousiplier/blob/0ef677970c6ba95924221cf2a78b1fc0a3398ee1/src/transform.py)
and use the matching `filtered_lambda.txt`.

### Restore the original React interface

The public model and this repository alone do not reproduce the historical
service. The [MousiPLIER backend](https://github.com/greenelab/mousiplier-backend)
requires separate access. To reconstruct the original interface, you need
that API or a compatible implementation, its database schema, model and
organism records, gene metadata, participations, network edges, sample and
experiment metadata, and per-sample activities. See the request definitions
in [src/backend](src/backend). The underlying ADAGE framework used a different
dataset.

1. In an isolated environment, restore a matching database snapshot or load
   reviewed data through the backend import process. Bind your API to
   loopback and verify the model list at `http://127.0.0.1:8000/api/v1/model/`.
   Confirm CORS permits your local web origin. Stop the archive preview
   first if it is using the same port.
2. Use a separate checkout of the [historical client](https://github.com/greenelab/mousiplier-frontend/tree/50a266f13ba2101f6359f0e28e02855805c93cb1).
   In `src/backend/index.js`, enable the local server constant and remove
   the production one. Disable external scripts and telemetry in
   `public/index.html`, `src/index.js` and `src/pages/about/app.js`. The old
   gene set feature expects a Tribe integration. Replace it with local gene
   sets or omit that feature.
3. The historical client targets Node 16 in `.nvmrc` and Yarn Classic. These
   legacy dependencies require review. For isolated development after review,
   use `yarn install --frozen-lockfile`, then
   `HOST=127.0.0.1 BROWSER=none yarn start`. Avoid `yarn build` here because
   its legacy wrapper deletes the lockfile. Keep the legacy app private.
4. Check that the 196-variable model is selected. Compare the displayed
   weights for LV41 against Gpr6 (7.854) and Gpr88 (7.809) and check
   experiment activities before relying on a reconstructed service.

This is a restoration outline. The complete historical stack has not been
verified against the private database.

## Example sources

- The original [Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11154669/figure/eN-NWR-0313-23F4/)
  by Zhang et al., © 2024, appears unchanged under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The reconstructed interface uses the seven selected genes and thirteen
  neighbors shown in panel A. Their arrangement follows the figure.
- [scripts/lv41.py](scripts/lv41.py) recomputes links touching a selected
  gene using Pearson correlation across 196 gene weights, retaining values
  of at least 0.87 for readability. These illustrative links are independent
  of the historical edge list. Gene weights are rounded to three decimals
  and positive gene set weights to four. See [the model license](docs/MODEL-LICENSE.txt).
- The project logo comes from [src/images/logo.svg](src/images/logo.svg).
  Original web code is covered by [LICENSE.md](LICENSE.md).

## Pages handoff for maintainers

Run `python3 scripts/check_archive.py`. Keep the existing `gh-pages`
branch available for rollback. Merging removes the old React deployment
workflow. Once approved, set **Settings → Pages → Deploy from a branch**
to **master → /docs**. Preserve the custom domain in `docs/CNAME` and
verify HTTPS, the replay, downloads and an old deep link. Switch Pages back
to the previous branch to roll back if needed. Changing Pages does not
retire any API, database, credentials or infrastructure. Before separate
service retirement, preserve approved model files, import scripts and a
tested private backup of the database.
